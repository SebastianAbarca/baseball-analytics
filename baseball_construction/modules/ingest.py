"""
ingest.py — Data pull, cache, normalize, reliability scoring.

All data is cached to parquet/CSV on first pull. Subsequent calls
load from cache — never re-pull if cache exists.

Master join key: key_mlbam (MLBAM ID). Never join on player name strings.
"""

from __future__ import annotations

import datetime as _dt
import logging
import os
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd
import pybaseball

logging.basicConfig(level=logging.INFO, format="%(levelname)s  %(message)s")
log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR       = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
REF_DIR       = ROOT / "data" / "reference"

RAW_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
REF_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Stabilization thresholds
# ---------------------------------------------------------------------------

# Canonical home is reliability.py — imported rather than redefined so the
# shrinkage path here and the tag GATE there can never drift apart.
from reliability import STABILIZATION  # noqa: E402,F401

# Default league-mean shrinkage target (percentile space: 0–1 scale)
LEAGUE_MEAN_DEFAULT: float = 0.50

# ---------------------------------------------------------------------------
# Season date helpers
# ---------------------------------------------------------------------------

# First and last day a regular-season game was played, each checked against
# MLB's own schedule (statsapi gameType=R, completed games). The start is the
# first game anywhere, not the domestic Opening Day: international openers are
# regular-season games, and four entries had them wrong — 2019 and 2025
# (Tokyo, Mar 20-21 / Mar 18-19) and 2026's Mar 25 opener were missing, and
# 2024 ended a day early, losing the Sep 30 Mets-Braves doubleheader. Seven
# games in all. regular_season_games() is the completeness check; these
# dates only bound the requests.
SEASON_DATES: dict[int, tuple[str, str]] = {
    2015: ("2015-04-05", "2015-10-04"),
    2016: ("2016-04-03", "2016-10-02"),
    2017: ("2017-04-02", "2017-10-01"),
    2018: ("2018-03-29", "2018-10-01"),   # incl. two tiebreaker games (Oct 1)
    2019: ("2019-03-20", "2019-09-29"),   # Tokyo: SEA-OAK Mar 20-21
    2020: ("2020-07-23", "2020-09-27"),
    2021: ("2021-04-01", "2021-10-03"),
    2022: ("2022-04-07", "2022-10-05"),
    2023: ("2023-03-30", "2023-10-01"),
    2024: ("2024-03-20", "2024-09-30"),   # Seoul Mar 20-21; NYM-ATL DH Sep 30
    2025: ("2025-03-18", "2025-09-28"),   # Tokyo: LAD-CHC Mar 18-19
    2026: ("2026-03-25", "2026-09-27"),
}


def season_state(today: Optional[_dt.date] = None) -> tuple[list[int], Optional[int]]:
    """
    (finished seasons, the season in progress or None), from SEASON_DATES.

    Finished means its last regular-season game is behind us and the morning
    after it, when that game's data is collected, has passed. Finished seasons
    are frozen: their portraits share one era pool and never move until the
    next season finishes and joins it. Only the season in progress changes from
    night to night, which is what lets the nightly job rebuild 30 portraits
    instead of 360. A season with no SEASON_DATES entry does not exist here —
    add next year's dates before its Opening Day.
    """
    today = today or _dt.date.today()
    finished, in_progress = [], None
    for s, (start, end) in sorted(SEASON_DATES.items()):
        # Finished from the SECOND day after the last game. On the morning
        # after it, that night's games are still to be collected — the top-up
        # targets yesterday — and if the season already counted as finished
        # the nightly job would stand down and never fetch them.
        if _dt.date.fromisoformat(end) + _dt.timedelta(days=1) < today:
            finished.append(s)
        elif _dt.date.fromisoformat(start) <= today:
            in_progress = s
    return finished, in_progress


def era_pool_seasons(season: int, today: Optional[_dt.date] = None) -> list[int]:
    """
    The seasons a portrait's era percentiles are ranked against: every
    finished season, plus its own. Replaces query_seeded_seasons(), which read
    player_batting through the API's 1,000-row cap and so returned whichever
    seasons happened to come back first — 2015-2025, missing 2026, when this
    was written.
    """
    finished, _ = season_state(today)
    return sorted(set(finished) | {int(season)})

# ---------------------------------------------------------------------------
# Chadwick crosswalk
# ---------------------------------------------------------------------------

def load_chadwick() -> pd.DataFrame:
    """
    Load the Chadwick Bureau player register.

    Returns columns: key_mlbam, key_fangraphs, key_bbref,
                     name_first, name_last.
    """
    path = REF_DIR / "chadwick_crosswalk.csv"
    if not path.exists():
        raise FileNotFoundError(
            f"Chadwick crosswalk not found at {path}. "
            "Download from https://github.com/chadwickbureau/register"
        )

    cols = ["key_mlbam", "key_fangraphs", "key_bbref", "name_first", "name_last"]
    df = pd.read_csv(path, usecols=cols, low_memory=False)

    # Coerce ID columns to nullable int where possible
    for col in ("key_mlbam", "key_fangraphs"):
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Only keep rows that have at least one usable ID
    df = df[df["key_mlbam"].notna() | df["key_fangraphs"].notna()].copy()

    log.info("Chadwick loaded — %d rows with at least one ID", len(df))
    return df


# ---------------------------------------------------------------------------
# Statcast pull / cache
# ---------------------------------------------------------------------------

_STATCAST_KEY = ["game_pk", "at_bat_number", "pitch_number"]

# Seasons already topped up in this process. build_team_portrait calls
# pull_statcast_season once per TEAM, so without this a 30-team rebuild would
# fire 30 network requests per season — and the cache can never reach today
# while today's games are still being played, so the "is it current?" test
# would never go quiet on its own.
_TOPPED_UP: set[int] = set()


def statcast_gap(season: int, df: Optional[pd.DataFrame] = None):
    """
    (last_cached_date, target_date) when a season's cache is behind, else None.

    The single definition of "is this season's Statcast current?", so callers
    that only want to REPORT staleness cannot drift from the one that acts on
    it. Clamping to the season end is the part that matters: without it every
    finished season looks perpetually behind, because its last game is always
    older than yesterday.
    """
    _, end_s = SEASON_DATES.get(season, (None, None))
    if end_s is None:
        return None
    if df is None:
        cache = RAW_DIR / f"statcast_{season}.parquet"
        if not cache.exists():
            return None
        df = pd.read_parquet(cache, columns=["game_date"])
    if "game_date" not in df.columns or df.empty:
        return None

    last = pd.to_datetime(df["game_date"]).max().normalize()
    # Yesterday, not today: today's games are still being played, so a cache
    # holding yesterday is as current as it can be.
    target = min(pd.Timestamp(end_s),
                 pd.Timestamp.today().normalize() - pd.Timedelta(days=1))
    if last >= target:
        return None
    return last.date(), target.date()


def _regular_season(df: Optional[pd.DataFrame]) -> Optional[pd.DataFrame]:
    """
    Regular-season pitches only (game_type "R").

    The pulls are bounded by SEASON_DATES, and that used to be the only thing
    keeping postseason games out — which held only while the end date was
    right. For an in-progress season it is a projection (2026's says Oct 4),
    so a top-up after the season ends would have appended wild-card and
    division-series pitches to the season the portraits describe. Filtering
    on the field Statcast itself records makes the dates a bound on the
    request, not the definition of the season.
    """
    if df is None or df.empty or "game_type" not in df.columns:
        return df
    return df[df["game_type"] == "R"]


def _top_up_statcast(df: pd.DataFrame, season: int, cache: Path) -> pd.DataFrame:
    """
    Append any games played since this cache was written.

    No-op once the cached data reaches the end of the season or today,
    whichever is earlier, so finished seasons never touch the network.
    """
    if season in _TOPPED_UP:
        return df
    gap = statcast_gap(season, df)
    _TOPPED_UP.add(season)
    if gap is None:
        return df
    last, target = gap

    frm = (last + _dt.timedelta(days=1)).isoformat()
    to  = target.isoformat()
    log.info("statcast_%d: cache ends %s, topping up %s → %s",
             season, last, frm, to)
    try:
        pybaseball.cache.enable()
        new = _regular_season(pybaseball.statcast(start_dt=frm, end_dt=to, verbose=True))
    except Exception as e:
        log.warning("statcast_%d top-up failed (%s) — serving cache as-is", season, e)
        return df
    if new is None or new.empty:
        log.info("statcast_%d: nothing new between %s and %s", season, frm, to)
        return df

    if not df.empty:
        new = new.reindex(columns=df.columns)   # see backfill_statcast_games
    merged = pd.concat([df, new], ignore_index=True)
    key = [c for c in _STATCAST_KEY if c in merged.columns]
    if key:
        merged = merged.drop_duplicates(subset=key, keep="last")
    merged.to_parquet(cache, index=False)
    log.info("statcast_%d: +%d rows (%d → %d), cache now through %s",
             season, len(merged) - len(df), len(df), len(merged),
             pd.to_datetime(merged["game_date"]).max().date())
    return merged


# ---------------------------------------------------------------------------
# Completeness against MLB's schedule
# ---------------------------------------------------------------------------
# A maximum cached date says nothing about the days before it. Topping up
# only after the last cached game could never recover an opening series the
# season's start date skipped (both Tokyo openers), nor a game played after
# the end date (2024's Sep 30 doubleheader). MLB's schedule lists every
# completed regular-season game by game_pk, which Statcast shares, so the
# question "is this season's cache complete?" has an exact answer.

_SCHEDULE_URL = "https://statsapi.mlb.com/api/v1/schedule"
# statsapi codedGameState: F final, O game over. Postponed (D), cancelled (C)
# and suspended (T/U) games are not played games; a suspended game appears
# again as F on the day it was completed.
_COMPLETED_STATES = {"F", "O"}


def regular_season_games(season: int) -> pd.DataFrame:
    """
    Completed regular-season games per MLB: game_pk, date (the day it was
    completed) and official_date (the day it was scheduled — differs for a
    suspended game). Cached to data/processed/schedule_{season}.csv once the
    season is finished; a season in progress is fetched fresh (one request).
    """
    cache = PROCESSED_DIR / f"schedule_{season}.csv"
    finished, _ = season_state()
    if season in finished and cache.exists():
        return pd.read_csv(cache)

    import requests
    r = requests.get(_SCHEDULE_URL, timeout=60,
                     params={"sportId": 1, "season": season, "gameType": "R"})
    r.raise_for_status()
    rows = [
        {"game_pk": g["gamePk"], "date": d["date"],
         "official_date": g.get("officialDate", d["date"])}
        for d in r.json().get("dates", [])
        for g in d.get("games", [])
        if g.get("status", {}).get("codedGameState") in _COMPLETED_STATES
    ]
    games = pd.DataFrame(rows, columns=["game_pk", "date", "official_date"])
    games = games.drop_duplicates("game_pk", keep="last")
    if season in finished:
        PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
        games.to_csv(cache, index=False)
    return games


def statcast_missing_games(season: int, df: Optional[pd.DataFrame] = None) -> pd.DataFrame:
    """
    Completed regular-season games absent from the season's Statcast cache,
    up to yesterday (today's are still being played). Empty = complete.
    """
    if df is None:
        cache = RAW_DIR / f"statcast_{season}.parquet"
        df = (pd.read_parquet(cache, columns=["game_pk"]) if cache.exists()
              else pd.DataFrame(columns=["game_pk"]))
    games = regular_season_games(season)
    yesterday = (_dt.date.today() - _dt.timedelta(days=1)).isoformat()
    games = games[games["date"] <= yesterday]
    have = set(pd.to_numeric(df["game_pk"], errors="coerce").dropna().astype(int))
    return games[~games["game_pk"].astype(int).isin(have)].reset_index(drop=True)


def backfill_statcast_games(season: int) -> int:
    """
    Fetch the specific games statcast_missing_games finds — by their dates,
    keeping only those game_pks so no cached game is rewritten — and append
    them to the cache. Returns the number of games added; games MLB lists
    that Statcast still does not have are logged and left for the next run.
    """
    cache = RAW_DIR / f"statcast_{season}.parquet"
    if not cache.exists():
        return 0
    df = pd.read_parquet(cache)
    missing = statcast_missing_games(season, df)
    if missing.empty:
        return 0
    want = set(missing["game_pk"].astype(int))
    dates = sorted(set(missing["date"]) | set(missing["official_date"]))
    log.info("statcast_%d: %d game(s) missing from the cache — fetching %s",
             season, len(want), ", ".join(dates))
    pybaseball.cache.enable()
    frames = []
    for d in dates:
        try:
            got = _regular_season(pybaseball.statcast(start_dt=d, end_dt=d, verbose=False))
        except Exception as e:
            log.warning("statcast_%d: fetching %s failed (%s)", season, d, e)
            continue
        if got is not None and not got.empty:
            # The cache's own columns: Savant adds fields over time
            # (miss_distance, 2026), and 2 games should not widen a season's
            # schema with a column that is null on the other 2,428.
            got = got[got["game_pk"].astype(int).isin(want)]
            frames.append(got.reindex(columns=df.columns))
    new = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    added = set(new["game_pk"].astype(int)) if not new.empty else set()
    if added:
        merged = pd.concat([df, new], ignore_index=True)
        merged = merged.drop_duplicates(subset=_STATCAST_KEY, keep="first")
        merged.to_parquet(cache, index=False)
        log.info("statcast_%d: +%d game(s), +%d pitches", season, len(added),
                 len(merged) - len(df))
    still = sorted(want - added)
    if still:
        log.warning("statcast_%d: %d game(s) MLB lists as completed are not in "
                    "Statcast yet: %s", season, len(still), still)
    return len(added)


def pull_statcast_season(season: int, top_up: bool = True) -> pd.DataFrame:
    """
    Pull full-season Statcast pitch data.

    Caches to data/raw/statcast_{season}.parquet. A finished season is
    immutable and the cache is served forever. A season still in progress is
    NOT immutable, and this used to serve its cache forever too: the 2026 file
    was written on 21 May holding games through 20 May, and every read after
    that returned 49 games per team no matter how much of the season had been
    played. So an in-progress season is topped up — the missing days are
    fetched and appended, rather than re-pulling months already on disk.

    Falls back to the cache if the top-up fails, since stale data beats no
    data and the caller may be offline.

    If the cache file is corrupt (e.g. from a failed prior download),
    deletes it and re-pulls.

    Args:
        season: season year
        top_up: fetch days played since the cache was written (in-progress
                seasons only). Set False for reproducible offline runs.
    """
    cache = RAW_DIR / f"statcast_{season}.parquet"
    df = None
    if cache.exists():
        try:
            log.info("Loading statcast_%d from cache: %s", season, cache)
            df = pd.read_parquet(cache)
        except Exception as e:
            log.warning(
                "Cache file %s is corrupt (%s) — deleting and re-pulling", cache, e
            )
            cache.unlink()
    if df is not None:
        # Regular season on EVERY load, not just on new pulls. The filter used
        # to run only when pulling, so whatever a cache already held was
        # served as-is: 2024's file carried 20,583 spring-training pitches
        # (88 games) and 2016's 252. A cache holding anything else is
        # rewritten once, so every direct reader of the file is clean too.
        # Outside the try above on purpose: that handler deletes the cache.
        rs = _regular_season(df)
        if len(rs) < len(df):
            dropped = df.loc[~df.index.isin(rs.index), "game_type"].value_counts().to_dict()
            log.warning("statcast_%d: removing %d non-regular-season pitches %s "
                        "from the cache", season, len(df) - len(rs), dropped)
            df = rs.reset_index(drop=True)
            df.to_parquet(cache, index=False)
        if top_up:
            df = _top_up_statcast(df, season, cache)
        return df

    if season not in SEASON_DATES:
        raise ValueError(f"Season {season} not in SEASON_DATES — add dates manually.")

    start, end = SEASON_DATES[season]
    log.info("Pulling Statcast %d  (%s → %s) — this may take several minutes", season, start, end)
    pybaseball.cache.enable()
    df = _regular_season(pybaseball.statcast(start_dt=start, end_dt=end, verbose=True))
    df.to_parquet(cache, index=False)
    log.info("Saved %d rows to %s", len(df), cache)
    return df


def pull_statcast_range(start: str, end: str, label: str = "test") -> pd.DataFrame:
    """
    Pull Statcast for an arbitrary date range.

    Caches to data/raw/statcast_{label}.parquet.
    """
    cache = RAW_DIR / f"statcast_{label}.parquet"
    if cache.exists():
        try:
            log.info("Loading statcast_%s from cache: %s", label, cache)
            return pd.read_parquet(cache)
        except Exception as e:
            log.warning("Cache file %s is corrupt (%s) — deleting and re-pulling", cache, e)
            cache.unlink()

    log.info("Pulling Statcast %s → %s", start, end)
    pybaseball.cache.enable()
    df = pybaseball.statcast(start_dt=start, end_dt=end, verbose=True)
    df.to_parquet(cache, index=False)
    log.info("Saved %d rows to %s", len(df), cache)
    return df


# ---------------------------------------------------------------------------
# FanGraphs batting / pitching
# ---------------------------------------------------------------------------

def _savant_batting_aggregate(season: int, min_pa: int = 100) -> pd.DataFrame:
    """
    Assemble a batting aggregate from Baseball Savant endpoints.

    Uses statcast_batter_expected_stats + statcast_batter_percentile_ranks.
    player_id in these endpoints IS the MLBAM ID — no crosswalk join needed.
    """
    expected = pybaseball.statcast_batter_expected_stats(season, minPA=min_pa)
    pct_ranks = pybaseball.statcast_batter_percentile_ranks(season)

    expected = expected.rename(columns={"player_id": "key_mlbam"})
    pct_ranks = pct_ranks.rename(columns={"player_id": "key_mlbam"})

    # Split 'last_name, first_name' into Name
    if "last_name, first_name" in expected.columns:
        expected["Name"] = expected["last_name, first_name"].str.replace(
            r"^(.*?),\s*(.*)$", r"\2 \1", regex=True
        )

    # The percentile table's sprint_speed is a RANK (Soto 2022: 32), and it was
    # merged in under the measurement's name: thresholds in ft/s then tagged
    # slow runners whose rank fell in 20-32 as elite. The measurement comes
    # from the sprint-speed leaderboard (Soto 2022: 26.6 ft/s).
    df = expected.merge(
        pct_ranks.drop(columns=["player_name", "year", "sprint_speed"], errors="ignore"),
        on="key_mlbam",
        how="left",
    )
    try:
        sprint = pybaseball.statcast_sprint_speed(season, SPRINT_MIN_RUNS)
        sprint = sprint.rename(columns={"player_id": "key_mlbam"})
        df = df.merge(sprint[["key_mlbam", "sprint_speed", "competitive_runs"]],
                      on="key_mlbam", how="left")
    except Exception as exc:
        log.warning("Sprint speed leaderboard %d unavailable: %s", season, exc)
        df["sprint_speed"] = np.nan
    # The join_source is trivially 'savant' for all rows (player_id = MLBAM)
    df["join_source"] = "savant"
    return df


def _savant_pitching_aggregate(season: int, min_pa: int = 30) -> pd.DataFrame:
    """
    Assemble a pitching aggregate from Baseball Savant endpoints.

    Uses statcast_pitcher_expected_stats + statcast_pitcher_percentile_ranks.
    player_id IS the MLBAM ID.
    """
    expected = pybaseball.statcast_pitcher_expected_stats(season, minPA=min_pa)
    pct_ranks = pybaseball.statcast_pitcher_percentile_ranks(season)

    expected = expected.rename(columns={"player_id": "key_mlbam"})
    pct_ranks = pct_ranks.rename(columns={"player_id": "key_mlbam"})

    if "last_name, first_name" in expected.columns:
        expected["Name"] = expected["last_name, first_name"].str.replace(
            r"^(.*?),\s*(.*)$", r"\2 \1", regex=True
        )

    df = expected.merge(
        pct_ranks.drop(columns=["player_name", "year"], errors="ignore"),
        on="key_mlbam",
        how="left",
    )
    df["join_source"] = "savant"
    return df


# ---------------------------------------------------------------------------
# Savant percentile columns → Statcast true rates
# ---------------------------------------------------------------------------
# The Savant leaderboard serves these columns as PERCENTILE RANKS (1–100), not
# as rates or physical units — the same trap that had already been noticed for
# k_percent/bb_percent and later for chase_percent. Measured across the whole
# database, every one of them read min 1 / median ~50 / max 100: `exit_velocity`
# had a median of 49 where it should be ~88 mph.
#
# Uniform percentiles are at least monotonic, so ranking survived — but any
# ABSOLUTE threshold written against them is silently meaningless, which is
# exactly how 26% of `elite speed` tags ended up on pitchers via sprint_speed.
#
# pitch_aggregates derives each one from raw Statcast as a true rate under an
# `_sc` name; here the percentile version is dropped and the honest one takes
# the canonical name, so the database and every downstream consumer get units
# that mean what they say.
_SC_REPLACEMENTS_BATTING: dict[str, str] = {
    "exit_velo_sc":    "exit_velocity",
    "hard_hit_sc_pct": "hard_hit_pct",
    "barrel_sc_pct":   "barrel_pct",
    "whiff_sc_pct":    "whiff_pct",
    "chase_sc_pct":    "chase_pct",
    "xwoba_sc":        "xwoba",
    "xba_sc":          "xba",
}
# Include k_percent/bb_percent/xiso/xobp/xslg too: _bref_savant_*_merge
# drops them in favour of BRef, and Savant-only fallbacks must also strip
# them so team_portrait cannot map 1–100 percentile ranks as raw rates.
_SAVANT_PERCENTILE_BATTING = [
    "exit_velocity", "hard_hit_percent", "brl_percent", "whiff_percent",
    "chase_percent", "xwoba", "xba",
    "k_percent", "bb_percent", "xiso", "xobp", "xslg",
]

_SC_REPLACEMENTS_PITCHING: dict[str, str] = {
    "hard_hit_sc_pct":  "hard_hit_pct",
    "barrel_sc_pct":    "barrel_pct",
    "whiff_sc_pct":     "whiff_pct",
    "xwoba_allowed_sc": "xwoba_allowed",
    "fb_velo_sc":       "fb_velocity",
}
_SAVANT_PERCENTILE_PITCHING = [
    "hard_hit_percent", "brl_percent", "whiff_percent", "fb_velocity", "xwoba",
    "k_percent", "bb_percent",
]

# Statcast sprint speed is a running metric, not a pitch measurement, so it
# cannot be re-derived from the pitch-level cache; it comes from Savant's
# sprint-speed leaderboard, in ft/s. The band is a sanity check on that
# measurement, NOT a unit test: a percentile of 20-32 passes it, which is how
# percentile ranks posed as speeds until 2026-10 (V21 checks the unit).
SPRINT_SPEED_MIN_FTS = 20.0
SPRINT_SPEED_MAX_FTS = 32.0
# Savant's own default floor for its leaderboard: competitive runs.
SPRINT_MIN_RUNS = 10


def _apply_sc_replacements(df: pd.DataFrame, drop: list[str],
                           rename: dict[str, str], label: str) -> pd.DataFrame:
    """Drop the Savant percentile columns and promote the Statcast true-rate
    `_sc` columns into their canonical names."""
    present = [c for c in drop if c in df.columns]
    df = df.drop(columns=present, errors="ignore")
    usable = {src: dst for src, dst in rename.items() if src in df.columns}
    df = df.rename(columns=usable)
    log.info("%s — dropped %d Savant percentile cols, promoted %d Statcast rates",
             label, len(present), len(usable))
    return df


def _sanitize_sprint_speed(df: pd.DataFrame) -> pd.DataFrame:
    """Null sprint_speed values that cannot be feet per second."""
    if "sprint_speed" not in df.columns:
        return df
    ss = pd.to_numeric(df["sprint_speed"], errors="coerce")
    bad = ss.notna() & ~ss.between(SPRINT_SPEED_MIN_FTS, SPRINT_SPEED_MAX_FTS)
    if bad.any():
        log.warning("sprint_speed — nulled %d value(s) outside %.0f–%.0f ft/s "
                    "(percentile contamination)",
                    int(bad.sum()), SPRINT_SPEED_MIN_FTS, SPRINT_SPEED_MAX_FTS)
    df["sprint_speed"] = ss.where(~bad)
    return df


def _attach_sc_rates(df: pd.DataFrame, season: int, side: str,
                     strict: bool = False) -> pd.DataFrame:
    """Merge pitch-level Statcast rates and strip Savant percentile ranks.

    Even when pitch aggregation fails in non-strict mode (or on a Savant-only
    fallback), the percentile columns are still dropped so 1–100 ranks can
    never leak downstream as rates.
    """
    is_bat = side == "batting"
    drop_cols = _SAVANT_PERCENTILE_BATTING if is_bat else _SAVANT_PERCENTILE_PITCHING
    replacements = _SC_REPLACEMENTS_BATTING if is_bat else _SC_REPLACEMENTS_PITCHING
    probe_col = "gb_pct" if is_bat else "zone_pct"
    try:
        from pitch_aggregates import compute_pitch_aggregates
        bat_agg, pit_agg = compute_pitch_aggregates(season)
        agg = bat_agg if is_bat else pit_agg
        df = df.merge(agg, on="key_mlbam", how="left")
        log.info("Pitch agg (%s) merged — %d / %d rows have %s",
                 side, df[probe_col].notna().sum(), len(df), probe_col)
    except Exception as exc:
        # strict (the database seed): these aggregates also swap Savant's
        # percentile columns for true rates, so carrying on without them
        # leaves those metrics missing rather than writing wrong units.
        if strict:
            raise
        log.warning("Pitch aggregates (%s) unavailable: %s", side, exc)

    df = _apply_sc_replacements(df, drop_cols, replacements, side)
    if is_bat:
        df = _sanitize_sprint_speed(df)
    return df


def _bref_season_range(season: int) -> tuple[str, str]:
    """
    The regular season's dates for BRef's date-range leaderboards.

    pybaseball's batting_stats_bref / pitching_stats_bref request March 1 to
    November 30, which is the postseason too: Soto 2022 came back with 716 PA
    and 165 G (MLB: 664, 153), Scherzer 2021 with 761 BF (693). Those totals
    are joined to regular-season Statcast metrics, so a postseason team's
    players carried inflated workloads and denominators. Bounded by
    SEASON_DATES instead — which is why its first date has to be the first
    game anywhere, international openers included.
    """
    if season not in SEASON_DATES:
        raise ValueError(f"Season {season} not in SEASON_DATES — add dates manually.")
    return SEASON_DATES[season]


# BRef rate-limits hard: after the burst of pulls in `refresh --stages sources`
# it answered 429 for about an hour, and pybaseball surfaces that as an
# IndexError on a page with no table. Back off rather than give up.
_BREF_RETRY_WAITS = (300, 600, 900)


def bref_range_path(season: int, kind: str) -> Path:
    return PROCESSED_DIR / f"bref_{kind}_range_{season}.csv"


def pull_bref_range(season: int, kind: str) -> pd.DataFrame:
    """
    BRef's regular-season leaderboard for `kind` ("batting" or "pitching"),
    every player, unfiltered — the one BRef request behind both the qualified
    fg_* roots and the full-league database seed.

    Cached to data/processed/bref_{kind}_range_{season}.csv so the seed reads
    what `sources` just pulled instead of asking BRef again; `sources` moves
    the cache aside to refresh it.
    """
    cache = bref_range_path(season, kind)
    if cache.exists():
        log.info("Loading bref_%s_range_%d from cache", kind, season)
        return pd.read_csv(cache, low_memory=False)

    fetch = {"batting": pybaseball.batting_stats_range,
             "pitching": pybaseball.pitching_stats_range}[kind]
    import time
    for attempt, wait in enumerate((*_BREF_RETRY_WAITS, None), start=1):
        try:
            log.info("Pulling Baseball Reference %s %d", kind, season)
            df = fetch(*_bref_season_range(season))
            break
        except Exception as exc:
            if wait is None:
                raise
            log.warning("BRef %s %d failed (%s) — retry %d in %d min",
                        kind, season, str(exc)[:60], attempt, wait // 60)
            time.sleep(wait)

    df.to_csv(cache, index=False)
    log.info("Saved %d rows to %s", len(df), cache)
    return df


def _bref_savant_batting_merge(season: int, min_pa: int = 100,
                               strict: bool = False) -> pd.DataFrame:
    """
    Merge Baseball Reference batting (traditional stats) with Baseball Savant
    (Statcast advanced metrics) using MLBAM ID as the join key.

    BRef provides clean raw rates (K%, BB%, ISO, OBP, AVG, SB, CS, Age).
    Savant provides Statcast metrics (xwOBA, Barrel%, Hard Hit%, whiff%, sprint speed).
    k_percent/bb_percent are dropped from Savant because BRef's raw rates are better.
    """
    bref = pull_bref_range(season, "batting")
    bref = bref.rename(columns={"mlbID": "key_mlbam", "BA": "AVG"})
    bref["key_mlbam"] = pd.to_numeric(bref["key_mlbam"], errors="coerce")
    bref = bref[bref["key_mlbam"].notna() & (bref["PA"] >= min_pa)].copy()

    # Compute raw rate columns (will be percentile-ranked later by normalize_df).
    # Use K_rate/BB_rate to avoid collision with the normalization column naming
    # convention (BATTING_COL_MAP keys ending in _pct get misread as percentiles).
    bf_safe = bref["PA"].replace(0, np.nan)
    bref["K_rate"]  = bref["SO"] / bf_safe
    bref["BB_rate"] = bref["BB"] / bf_safe
    bref["ISO"]     = bref["SLG"] - bref["AVG"]

    log.info("BRef batting %d — %d qualifying rows", season, len(bref))

    # Savant Statcast columns (xwOBA, Barrel%, Hard Hit%, whiff%, sprint speed, etc.)
    savant = _savant_batting_aggregate(season, min_pa=min_pa)
    # Drop columns BRef covers with cleaner raw rates, and duplicates
    drop_savant = [
        "k_percent", "bb_percent",   # percentile ranks — use BRef raw rates instead
        "xiso", "xobp", "ba",        # BRef provides actual OBP/ISO/AVG
        "pa",                        # BRef has PA directly (avoids duplicate column after rename)
        "slg",                       # Savant has lowercase slg; BRef has SLG — drop to avoid dupe
        "Name", "join_source",
    ]
    savant = savant.drop(columns=[c for c in drop_savant if c in savant.columns], errors="ignore")

    df = bref.merge(savant, on="key_mlbam", how="left")
    df["join_source"] = "bref_savant"

    df = _attach_sc_rates(df, season, "batting", strict=strict)

    log.info("BRef+Savant batting %d — %d rows after merge", season, len(df))
    return df


def _bref_savant_pitching_merge(season: int, min_pa: int = 30,
                                strict: bool = False) -> pd.DataFrame:
    """
    Merge Baseball Reference pitching (traditional stats) with Baseball Savant
    (Statcast metrics) using MLBAM ID as the join key.

    BRef provides GS (crucial for starter identification), BF, K%, BB%, Age.
    Savant provides fb_velocity, whiff%, hard_hit%, xwOBA_allowed, Barrel_allowed.
    """
    bref = pull_bref_range(season, "pitching")
    bref = bref.rename(columns={"mlbID": "key_mlbam"})
    bref["key_mlbam"] = pd.to_numeric(bref["key_mlbam"], errors="coerce")
    bref = bref[bref["key_mlbam"].notna() & (bref["BF"] >= min_pa)].copy()

    bf_safe = bref["BF"].replace(0, np.nan)
    bref["K_rate_pitch"]  = bref["SO"] / bf_safe
    bref["BB_rate_pitch"] = bref["BB"] / bf_safe

    # FIP from BRef component stats
    FIP_CONSTANTS: dict[int, float] = {
        2015: 3.134, 2016: 3.147, 2017: 3.158, 2018: 3.161,
        2019: 3.214, 2020: 3.191, 2021: 3.170, 2022: 3.098,
        2023: 3.188, 2024: 3.145, 2025: 3.15,  2026: 3.15,
    }
    if all(c in bref.columns for c in ["HR", "BB", "SO", "IP"]):
        ip_safe = pd.to_numeric(bref["IP"], errors="coerce").replace(0, np.nan)
        hbp = pd.to_numeric(bref["HBP"], errors="coerce").fillna(0) if "HBP" in bref.columns else 0
        bref["fip"] = (
            (13 * pd.to_numeric(bref["HR"], errors="coerce")
             + 3 * (pd.to_numeric(bref["BB"], errors="coerce") + hbp)
             - 2 * pd.to_numeric(bref["SO"], errors="coerce"))
            / ip_safe
        ) + FIP_CONSTANTS.get(season, 3.15)

    log.info("BRef pitching %d — %d qualifying rows", season, len(bref))

    savant = _savant_pitching_aggregate(season, min_pa=min_pa)
    drop_savant = [
        "k_percent", "bb_percent",  # replaced by BRef raw rates
        "pa",                        # BRef has BF directly
        "Name", "join_source",
    ]
    savant = savant.drop(columns=[c for c in drop_savant if c in savant.columns], errors="ignore")

    df = bref.merge(savant, on="key_mlbam", how="left")
    df["join_source"] = "bref_savant"

    df = _attach_sc_rates(df, season, "pitching", strict=strict)

    log.info("BRef+Savant pitching %d — %d rows after merge", season, len(df))
    return df


# Season aggregates written before every fallback path stripped Savant's 1-100
# percentile ranks may hold ranks under rate names, and nothing in the file
# says which path wrote it. Each cache is stamped on save; an unstamped or
# older one is re-pulled rather than trusted. Bump when that cleanup changes.
AGG_CACHE_VERSION = 1


def _cached_aggregate(cache: Path, label: str) -> Optional[pd.DataFrame]:
    if not cache.exists():
        return None
    df = pd.read_csv(cache, low_memory=False)
    if ("agg_cache_version" in df.columns
            and (df["agg_cache_version"] == AGG_CACHE_VERSION).all()):
        log.info("Loading %s from cache", label)
        return df.drop(columns="agg_cache_version")
    log.info("%s cache predates rank-safe fallbacks — re-pulling", label)
    return None


def _save_aggregate(df: pd.DataFrame, cache: Path) -> None:
    if df.empty:
        raise ValueError(f"refusing to cache an empty aggregate as {cache.name}")
    df.assign(agg_cache_version=AGG_CACHE_VERSION).to_csv(cache, index=False)
    log.info("Saved %d rows to %s", len(df), cache)


def pull_fg_batting(season: int, qual: int = 100) -> pd.DataFrame:
    """
    Pull season batting aggregates.

    Fallback chain:
      1. FanGraphs (blocked as of 2024+ with 403)
      2. Baseball Reference + Savant merge (BRef raw rates + Statcast advanced)
      3. Baseball Savant aggregates alone

    Caches to data/processed/fg_batting_{season}.csv.
    """
    cache = PROCESSED_DIR / f"fg_batting_{season}.csv"
    hit = _cached_aggregate(cache, f"fg_batting_{season}")
    if hit is not None:
        return hit

    # ── 1. Try FanGraphs ─────────────────────────────────────────────────────
    try:
        log.info("Pulling FanGraphs batting %d (qual=%d)", season, qual)
        df = pybaseball.batting_stats(season, season, qual=qual)
        if df.empty:
            # FanGraphs now answers 200 with an empty table, not a 403.
            raise ValueError("FanGraphs returned no rows")
        log.info("FanGraphs batting %d — %d rows", season, len(df))
    except Exception as e:
        log.warning("FanGraphs batting unavailable (%s) — trying Baseball Reference", e)
        # ── 2. Try BRef + Savant merge ────────────────────────────────────────
        try:
            df = _bref_savant_batting_merge(season, min_pa=qual)
        except Exception as e2:
            log.warning("BRef batting unavailable (%s) — falling back to Savant only", e2)
            # ── 3. Savant alone ───────────────────────────────────────────────
            df = _attach_sc_rates(
                _savant_batting_aggregate(season, min_pa=qual),
                season, "batting", strict=False,
            )
            log.info("Savant batting %d — %d rows", season, len(df))

    _save_aggregate(df, cache)
    return df


def pull_fg_pitching(season: int, qual: int = 30) -> pd.DataFrame:
    """
    Pull season pitching aggregates.

    Fallback chain:
      1. FanGraphs
      2. Baseball Reference + Savant merge
      3. Baseball Savant alone

    Caches to data/processed/fg_pitching_{season}.csv.
    """
    cache = PROCESSED_DIR / f"fg_pitching_{season}.csv"
    hit = _cached_aggregate(cache, f"fg_pitching_{season}")
    if hit is not None:
        return hit

    # ── 1. Try FanGraphs ─────────────────────────────────────────────────────
    try:
        log.info("Pulling FanGraphs pitching %d (qual=%d)", season, qual)
        df = pybaseball.pitching_stats(season, season, qual=qual)
        if df.empty:
            # FanGraphs now answers 200 with an empty table, not a 403.
            raise ValueError("FanGraphs returned no rows")
        log.info("FanGraphs pitching %d — %d rows", season, len(df))
    except Exception as e:
        log.warning("FanGraphs pitching unavailable (%s) — trying Baseball Reference", e)
        # ── 2. Try BRef + Savant merge ────────────────────────────────────────
        try:
            df = _bref_savant_pitching_merge(season, min_pa=qual)
        except Exception as e2:
            log.warning("BRef pitching unavailable (%s) — falling back to Savant only", e2)
            # ── 3. Savant alone ───────────────────────────────────────────────
            df = _attach_sc_rates(
                _savant_pitching_aggregate(season, min_pa=qual),
                season, "pitching", strict=False,
            )
            log.info("Savant pitching %d — %d rows", season, len(df))

    _save_aggregate(df, cache)
    return df


# ---------------------------------------------------------------------------
# Multi-season historical pools (for cross-year percentile normalization)
# ---------------------------------------------------------------------------

def pull_batting_history(seasons: list[int]) -> pd.DataFrame:
    """
    Load batting aggregates for all specified seasons and concatenate into
    one DataFrame.  Used as the normalization pool for player-level metrics
    so that percentile ranks are stable across years.

    Caches to data/processed/batting_history_{min}_{max}.csv.
    """
    if not seasons:
        return pd.DataFrame()

    s_min, s_max = min(seasons), max(seasons)
    cache = PROCESSED_DIR / f"batting_history_{s_min}_{s_max}.csv"
    if cache.exists():
        log.info("Loading batting history %d–%d from cache", s_min, s_max)
        return pd.read_csv(cache, low_memory=False)

    frames = []
    for s in seasons:
        try:
            df = pull_fg_batting(s)
            if not df.empty:
                df = df.copy()
                df["_history_season"] = s
                frames.append(df)
        except Exception as exc:
            log.warning("pull_batting_history: season %d failed: %s", s, exc)

    if not frames:
        return pd.DataFrame()

    combined = pd.concat(frames, ignore_index=True)
    combined.to_csv(cache, index=False)
    log.info("Batting history %d–%d — %d rows across %d seasons",
             s_min, s_max, len(combined), len(frames))
    return combined


def pull_pitching_history(seasons: list[int]) -> pd.DataFrame:
    """
    Load pitching aggregates for all specified seasons and concatenate.
    Same pattern as pull_batting_history.
    """
    if not seasons:
        return pd.DataFrame()

    s_min, s_max = min(seasons), max(seasons)
    cache = PROCESSED_DIR / f"pitching_history_{s_min}_{s_max}.csv"
    if cache.exists():
        log.info("Loading pitching history %d–%d from cache", s_min, s_max)
        return pd.read_csv(cache, low_memory=False)

    frames = []
    for s in seasons:
        try:
            df = pull_fg_pitching(s)
            if not df.empty:
                df = df.copy()
                df["_history_season"] = s
                frames.append(df)
        except Exception as exc:
            log.warning("pull_pitching_history: season %d failed: %s", s, exc)

    if not frames:
        return pd.DataFrame()

    combined = pd.concat(frames, ignore_index=True)
    combined.to_csv(cache, index=False)
    log.info("Pitching history %d–%d — %d rows across %d seasons",
             s_min, s_max, len(combined), len(frames))
    return combined


# ---------------------------------------------------------------------------
# Fielding OAA (team-level)
# ---------------------------------------------------------------------------

_FIELDING_OAA_POSITIONS = [3, 4, 5, 6, 7, 8, 9]  # 1B–RF (catchers unsupported by API)

# MLBAM team_id → our internal abbreviation (matches Statcast home_team/away_team)
_OAA_TEAM_ID_MAP: dict[int, str] = {
    108: "LAA", 109: "AZ",  110: "BAL", 111: "BOS", 112: "CHC",
    113: "CIN", 114: "CLE", 115: "COL", 116: "DET", 117: "HOU",
    118: "KC",  119: "LAD", 120: "WSH", 121: "NYM", 133: "OAK",
    134: "PIT", 135: "SD",  136: "SEA", 137: "SF",  138: "STL",
    139: "TB",  140: "TEX", 141: "TOR", 142: "MIN", 143: "PHI",
    144: "ATL", 145: "CWS", 146: "MIA", 147: "NYY", 158: "MIL",
}


def pull_fielding_oaa(season: int) -> pd.DataFrame:
    """
    Team-level Outs Above Average summed across fielding positions 1B–RF.
    Cached at data/processed/fielding_oaa_{season}.csv.
    Returns DataFrame with columns: team, oaa_total.
    """
    cache = PROCESSED_DIR / f"fielding_oaa_{season}.csv"
    if cache.exists():
        log.info("Loading fielding_oaa_%d from cache", season)
        return pd.read_csv(cache)

    try:
        from pybaseball import statcast_outs_above_average
    except ImportError:
        log.warning("pybaseball statcast_outs_above_average not available")
        return pd.DataFrame(columns=["team", "oaa_total"])

    frames = []
    for pos in _FIELDING_OAA_POSITIONS:
        try:
            df = statcast_outs_above_average(season, pos, view="Fielding_Team")
            if df is not None and not df.empty and "outs_above_average" in df.columns:
                if "team_id" in df.columns:
                    df = df[["team_id", "outs_above_average"]].copy()
                    df["team"] = df["team_id"].map(_OAA_TEAM_ID_MAP)
                    df = df.dropna(subset=["team"])
                    frames.append(df[["team", "outs_above_average"]])
        except Exception as exc:
            log.warning("OAA pos %d season %d failed: %s", pos, season, exc)

    if not frames:
        log.warning("No OAA data retrieved for season %d", season)
        return pd.DataFrame(columns=["team", "oaa_total"])

    combined = (
        pd.concat(frames, ignore_index=True)
        .groupby("team", as_index=False)["outs_above_average"]
        .sum()
        .rename(columns={"outs_above_average": "oaa_total"})
    )
    combined.to_csv(cache, index=False)
    log.info("OAA %d — %d teams saved to cache", season, len(combined))
    return combined


# ---------------------------------------------------------------------------
# Baseball Reference WAR (bWAR) via pybaseball
# ---------------------------------------------------------------------------

_WAR_DAILY: dict[str, pd.DataFrame] = {}


def _war_daily(kind: str) -> pd.DataFrame:
    """
    BRef's whole WAR file for `kind` ("bat" or "pitch"): every player-stint of
    every season. pull_bwar and pull_def_runs each slice one season from it,
    and used to download it each time — 36 requests in a 12-season `sources`
    run for two distinct files, enough to trip BRef's ~20/minute rate limit.
    Fetched once per process, retried like pull_bref_range; a failure is not
    remembered, so the next caller tries again.
    """
    if kind not in _WAR_DAILY:
        fetch = {"bat": pybaseball.bwar_bat, "pitch": pybaseball.bwar_pitch}[kind]
        import time
        for attempt, wait in enumerate((*_BREF_RETRY_WAITS, None), start=1):
            try:
                _WAR_DAILY[kind] = fetch(return_all=False)
                break
            except Exception as exc:
                if wait is None:
                    raise
                log.warning("bwar_%s failed (%s) — retry %d in %d min",
                            kind, str(exc)[:60], attempt, wait // 60)
                time.sleep(wait)
    return _WAR_DAILY[kind].copy()


def pull_bwar(season: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Return (bat_war, pitch_war) DataFrames for the given season, ONE ROW PER
    TEAM STINT: key_mlbam (int), team (Statcast code), war (float).

    BRef's WAR file is already split by stint (Soto 2022: 3.73 WSH, 1.74 SD).
    It used to be summed per player, and each team's portrait then credited
    the player's whole-season WAR to itself — 5.47 on both. Sum over `team`
    for a season total.

    Cached at data/processed/bwar_bat_{season}.csv and bwar_pitch_{season}.csv;
    a cache from before the split (no `team` column) is re-pulled.
    """
    bat_cache   = PROCESSED_DIR / f"bwar_bat_{season}.csv"
    pitch_cache = PROCESSED_DIR / f"bwar_pitch_{season}.csv"

    if bat_cache.exists() and pitch_cache.exists():
        bat_war, pitch_war = pd.read_csv(bat_cache), pd.read_csv(pitch_cache)
        if "team" in bat_war.columns and "team" in pitch_war.columns:
            log.info("Loading bWAR %d from cache", season)
            return bat_war, pitch_war
        log.info("bWAR %d cache predates team stints — re-pulling", season)

    def _stints(raw: pd.DataFrame) -> pd.DataFrame:
        out = (raw[raw["year_ID"] == season][["mlb_ID", "team_ID", "WAR"]]
               .rename(columns={"mlb_ID": "key_mlbam", "team_ID": "team", "WAR": "war"})
               .dropna(subset=["key_mlbam", "war"]))
        out["key_mlbam"] = out["key_mlbam"].astype(int)
        out["team"] = out["team"].map(lambda t: _BREF_TEAM_MAP.get(t, t))
        return out.groupby(["key_mlbam", "team"], as_index=False)["war"].sum()

    try:
        bat = _stints(_war_daily("bat"))
        bat.to_csv(bat_cache, index=False)
        log.info("bWAR batting %d — %d player-team stints", season, len(bat))
    except Exception as exc:
        log.warning("bwar_bat failed for season %d: %s", season, exc)
        bat = pd.DataFrame(columns=["key_mlbam", "team", "war"])

    try:
        pitch = _stints(_war_daily("pitch"))
        pitch.to_csv(pitch_cache, index=False)
        log.info("bWAR pitching %d — %d player-team stints", season, len(pitch))
    except Exception as exc:
        log.warning("bwar_pitch failed for season %d: %s", season, exc)
        pitch = pd.DataFrame(columns=["key_mlbam", "team", "war"])

    return bat, pitch


# ---------------------------------------------------------------------------
# Baseball Reference defensive runs (bWAR component)
# ---------------------------------------------------------------------------

# BRef team abbreviations → our internal abbreviations (Statcast style)
# SDP, not SDN, is BRef's code for San Diego: with only "SDN" here the Padres
# never matched, and had no defensive-runs percentile in any season.
_BREF_TEAM_MAP: dict[str, str] = {
    "WSN": "WSH", "ARI": "AZ",  "TBR": "TB",  "CHW": "CWS",
    "SFG": "SF",  "KCR": "KC",  "SDP": "SD",  "SDN": "SD",  "OAK": "ATH",
    # Most others match directly; pass through unchanged
}


def pull_def_runs(season: int) -> pd.DataFrame:
    """
    Team-level defensive runs above average from Baseball Reference (bWAR component).
    Sums ``runs_above_avg_def`` for all position players (pitcher == 'N') per team.

    Returns DataFrame with columns: team, def_runs_total.
    Cached at data/processed/def_runs_{season}.csv.
    """
    cache = PROCESSED_DIR / f"def_runs_{season}.csv"
    if cache.exists():
        log.info("Loading def_runs_%d from cache", season)
        return pd.read_csv(cache)

    try:
        raw = _war_daily("bat")
    except Exception as exc:
        log.warning("bwar_bat (def_runs) failed for season %d: %s", season, exc)
        return pd.DataFrame(columns=["team", "def_runs_total"])

    df = raw[
        (raw["year_ID"] == season) &
        (raw["pitcher"] == "N")
    ][["team_ID", "runs_above_avg_def"]].copy()

    df = df.dropna(subset=["runs_above_avg_def"])
    df["team"] = df["team_ID"].apply(lambda t: _BREF_TEAM_MAP.get(t, t))
    result = (
        df.groupby("team", as_index=False)["runs_above_avg_def"]
        .sum()
        .rename(columns={"runs_above_avg_def": "def_runs_total"})
    )
    result.to_csv(cache, index=False)
    log.info("def_runs %d — %d teams", season, len(result))
    return result


# ---------------------------------------------------------------------------
# MLBAM ID attachment
# ---------------------------------------------------------------------------

def attach_mlbam_ids(df: pd.DataFrame, chadwick: pd.DataFrame) -> pd.DataFrame:
    """
    Join df to Chadwick to ensure every row has a valid MLBAM ID.

    Tries:
      1. Direct join on IDfg → key_fangraphs (FanGraphs ID)
      2. Name-based fallback on name_first + name_last

    Adds:
      key_mlbam     — MLBAM ID (NaN if join failed)
      join_source   — 'fangraphs_id' | 'name_fallback' | 'failed'
    """
    # Standardise Chadwick IDs
    cw = chadwick.copy()
    cw["key_fangraphs"] = pd.to_numeric(cw["key_fangraphs"], errors="coerce")
    cw["key_mlbam"]     = pd.to_numeric(cw["key_mlbam"],     errors="coerce")

    # ---- Pass 1: FanGraphs ID join ----------------------------------------
    if "IDfg" in df.columns:
        df["IDfg_num"] = pd.to_numeric(df["IDfg"], errors="coerce")
        fg_map = (
            cw[cw["key_fangraphs"].notna()]
            .drop_duplicates("key_fangraphs")
            [["key_fangraphs", "key_mlbam"]]
        )
        df = df.merge(
            fg_map.rename(columns={"key_fangraphs": "IDfg_num", "key_mlbam": "key_mlbam_fg"}),
            on="IDfg_num",
            how="left",
        )
        df["key_mlbam"]   = df.get("key_mlbam_fg")
        df["join_source"] = np.where(df["key_mlbam"].notna(), "fangraphs_id", "failed")
        df.drop(columns=["IDfg_num", "key_mlbam_fg"], errors="ignore", inplace=True)
    else:
        df["key_mlbam"]   = np.nan
        df["join_source"] = "failed"

    # ---- Pass 2: name fallback for unjoined rows --------------------------
    needs_name = df["join_source"] == "failed"
    if needs_name.any() and "Name" in df.columns:
        # Build name lookup from Chadwick
        cw["full_name"] = (
            cw["name_first"].fillna("").str.strip()
            + " "
            + cw["name_last"].fillna("").str.strip()
        ).str.lower()
        name_map = (
            cw[cw["key_mlbam"].notna()]
            .drop_duplicates("full_name")
            [["full_name", "key_mlbam"]]
        )
        df.loc[needs_name, "_name_lookup"] = df.loc[needs_name, "Name"].str.lower()
        df = df.merge(
            name_map.rename(columns={"full_name": "_name_lookup", "key_mlbam": "key_mlbam_name"}),
            on="_name_lookup",
            how="left",
        )
        recovered = df["key_mlbam"].isna() & df["key_mlbam_name"].notna()
        df.loc[recovered, "key_mlbam"]   = df.loc[recovered, "key_mlbam_name"]
        df.loc[recovered, "join_source"] = "name_fallback"
        df.drop(columns=["_name_lookup", "key_mlbam_name"], errors="ignore", inplace=True)

    # ---- Report ------------------------------------------------------------
    n_total   = len(df)
    n_ok      = df["key_mlbam"].notna().sum()
    n_failed  = n_total - n_ok
    log.info(
        "MLBAM join — total: %d | success: %d (%.1f%%) | failed: %d",
        n_total, n_ok, 100 * n_ok / max(n_total, 1), n_failed,
    )
    if n_failed:
        log.warning(
            "Failed rows (sample): %s",
            df[df["key_mlbam"].isna()][["Name"] if "Name" in df.columns else []].head(5).to_dict("records"),
        )

    return df


# ---------------------------------------------------------------------------
# Reliability scoring
# ---------------------------------------------------------------------------

def compute_reliability(sample_size: int, metric: str) -> float:
    """
    reliability = min(1.0, sample_size / threshold)

    Returns 0.0 if metric not in STABILIZATION.
    """
    threshold = STABILIZATION.get(metric)
    if threshold is None:
        log.debug("Metric '%s' not in STABILIZATION — returning 0.0", metric)
        return 0.0
    return min(1.0, sample_size / threshold)


def apply_reliability_weight(
    observed: float,
    reliability: float,
    league_mean: float = LEAGUE_MEAN_DEFAULT,
) -> float:
    """
    Shrink observed value toward league_mean by (1 - reliability).

    weighted = (reliability × observed) + ((1 - reliability) × league_mean)
    """
    return (reliability * observed) + ((1.0 - reliability) * league_mean)


# ---------------------------------------------------------------------------
# Percentile normalization
# ---------------------------------------------------------------------------

def normalize_percentile(series: pd.Series, invert: bool = False) -> pd.Series:
    """
    Rank each value within series as a percentile 0–100.

    invert=True for metrics where lower is better (K%, BB allowed, etc.).
    NaN values remain NaN.
    """
    ranked = series.rank(pct=True, na_option="keep") * 100
    if invert:
        ranked = 100 - ranked
    return ranked


# ---------------------------------------------------------------------------
# Convenience: normalize multiple columns in a DataFrame
# ---------------------------------------------------------------------------

INVERT_METRICS: set[str] = {
    "K_pct", "BB_pct_pitch", "HardHit_allowed", "Barrel_allowed",
    "Chase_pct", "BB_pct_allowed",
    "fip",   # lower FIP = better pitcher
}


def normalize_df(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    """
    Add a '{col}_pct' column for each col in columns.

    Inverts automatically for known lower-is-better metrics.
    """
    out = df.copy()
    for col in columns:
        if col not in out.columns:
            log.warning("normalize_df: column '%s' not found — skipping", col)
            continue
        invert = col in INVERT_METRICS
        out[f"{col}_pct"] = normalize_percentile(out[col], invert=invert)
    return out


# ---------------------------------------------------------------------------
# IL / Injured List data from MLB Stats API
# ---------------------------------------------------------------------------

# MLB team ID → our internal abbreviation
_MLB_TEAM_ID_MAP: dict[int, str] = {
    133: "ATH", 134: "PIT", 135: "SD",  136: "SEA", 137: "SF",
    138: "STL", 139: "TB",  140: "TEX", 141: "TOR", 142: "MIN",
    143: "PHI", 144: "ATL", 145: "CWS", 146: "MIA", 147: "NYY",
    158: "MIL", 108: "LAA", 109: "AZ",  110: "BAL", 111: "BOS",
    112: "CHC", 113: "CIN", 114: "CLE", 115: "COL", 116: "DET",
    117: "HOU", 118: "KC",  119: "LAD", 120: "WSH", 121: "NYM",
}


def pull_il_data(season: int, force: bool = False) -> pd.DataFrame:
    """
    Pull IL (Injured List) transaction data for all teams from the MLB Stats API.

    Returns a DataFrame with columns:
        team          — team abbreviation (e.g. 'HOU')
        key_mlbam     — player MLBAM ID
        player_name   — player full name
        date          — date of transaction (YYYY-MM-DD)
        transaction   — 'placed' or 'activated'
        il_type       — '10-Day IL', '60-Day IL', etc.
        description   — raw transaction description (includes injury notes)
        season        — season year

    Data is cached at data/processed/il_{season}.csv.
    Free and public — no authentication required.
    """
    import ssl, urllib.request, json

    cache = PROCESSED_DIR / f"il_{season}.csv"
    if cache.exists() and not force:
        log.info("Loading IL data %d from cache", season)
        return pd.read_csv(cache)

    # MLB regular season date ranges
    season_dates = {
        2015: ("2015-04-05", "2015-10-04"), 2016: ("2016-04-03", "2016-10-02"),
        2017: ("2017-04-02", "2017-10-01"), 2018: ("2018-03-29", "2018-10-01"),
        2019: ("2019-03-28", "2019-09-29"), 2020: ("2020-07-23", "2020-09-27"),
        2021: ("2021-04-01", "2021-10-03"), 2022: ("2022-04-07", "2022-10-05"),
        2023: ("2023-03-30", "2023-10-01"), 2024: ("2024-03-20", "2024-09-29"),
        2025: ("2025-03-27", "2025-09-28"), 2026: ("2026-03-26", "2026-09-27"),
    }
    start, end = season_dates.get(season, (f"{season}-04-01", f"{season}-10-01"))

    ctx = ssl._create_unverified_context()
    all_rows = []

    for team_id, team_abbr in _MLB_TEAM_ID_MAP.items():
        url = (f"https://statsapi.mlb.com/api/v1/transactions"
               f"?teamId={team_id}&startDate={start}&endDate={end}&limit=500")
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=15, context=ctx) as resp:
                data = json.loads(resp.read())
        except Exception as exc:
            log.warning("IL API failed for team %s season %d: %s", team_abbr, season, exc)
            continue

        for t in data.get("transactions", []):
            desc = t.get("description", "")
            # Filter to IL/DL-related transactions only.
            # Note: MLB renamed "disabled list" → "injured list" for the 2019 season.
            # Pre-2019 transactions say "disabled list"; both must be accepted.
            desc_lower = desc.lower()
            _roster_list = "injured list" in desc_lower or "disabled list" in desc_lower
            has_il = _roster_list or any(kw in desc_lower for kw in
                                         ["10-day", "15-day", "60-day", "7-day"])
            if not has_il:
                continue

            is_placed    = (
                "placed" in desc_lower and _roster_list
            ) or "transferred to" in desc_lower
            is_activated = "activated" in desc_lower and _roster_list

            if not is_placed and not is_activated:
                continue

            # IL type
            if "60-day" in desc_lower:
                il_type = "60-Day IL"
            elif "15-day" in desc_lower:
                il_type = "15-Day IL"
            elif "10-day" in desc_lower:
                il_type = "10-Day IL"
            else:
                il_type = "IL"

            person = t.get("person", {})
            all_rows.append({
                "team":         team_abbr,
                "key_mlbam":    person.get("id"),
                "player_name":  person.get("fullName", ""),
                "date":         t.get("date", ""),
                "transaction":  "placed" if is_placed else "activated",
                "il_type":      il_type,
                "description":  desc[:200],
                "season":       season,
            })

    if not all_rows:
        log.warning("No IL data found for season %d", season)
        return pd.DataFrame(columns=["team","key_mlbam","player_name","date",
                                     "transaction","il_type","description","season"])

    df = pd.DataFrame(all_rows)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.sort_values(["team", "player_name", "date"]).reset_index(drop=True)
    # Deduplicate: the API sometimes returns the same transaction multiple times
    # (e.g. duplicate activations on the same date for the same player).
    df = df.drop_duplicates(subset=["key_mlbam", "date", "transaction"], keep="first")
    df.to_csv(cache, index=False)
    log.info("IL data %d — %d transactions across %d teams",
             season, len(df), df["team"].nunique())
    return df


def compute_il_summary(season: int) -> pd.DataFrame:
    """
    Summarise IL data into per-player days-missed for a season.

    Pairs each 'placed' transaction with the next 'activated' transaction
    for the same player to compute days on IL. If no activation found,
    uses the season end date.

    Returns DataFrame with columns:
        team, key_mlbam, player_name, total_il_days, il_stints, injuries
    """
    df = pull_il_data(season)
    if df.empty:
        return pd.DataFrame(columns=["team","key_mlbam","player_name",
                                     "total_il_days","il_stints","injuries"])

    season_end = pd.to_datetime(
        {"2015":"2015-10-04","2016":"2016-10-02","2017":"2017-10-01",
         "2018":"2018-10-01","2019":"2019-09-29","2020":"2020-09-27",
         "2021":"2021-10-03","2022":"2022-10-05","2023":"2023-10-01",
         "2024":"2024-09-29","2025":"2025-09-28","2026":"2026-09-27"}.get(
             str(season), f"{season}-10-01"))

    rows = []
    for (team, mlbam), grp in df.groupby(["team", "key_mlbam"]):
        grp = grp.sort_values("date")
        name   = grp["player_name"].iloc[0]
        stints = 0
        total_days = 0
        injuries   = []

        placed_rows = grp[grp["transaction"] == "placed"]
        for _, p_row in placed_rows.iterrows():
            stints += 1
            # Find the next activation after this placement
            activations = grp[(grp["transaction"] == "activated") &
                               (grp["date"] > p_row["date"])]
            end_date = activations["date"].iloc[0] if not activations.empty else season_end
            days = max(0, (end_date - p_row["date"]).days)
            total_days += days
            # Extract brief injury note from description
            desc = p_row["description"]
            if "." in desc:
                note = desc.split(".")[-1].strip()[:80]
                if note:
                    injuries.append(note)

        rows.append({
            "team":          team,
            "key_mlbam":     int(mlbam) if mlbam else None,
            "player_name":   name,
            "total_il_days": total_days,
            "il_stints":     stints,
            "injuries":      "; ".join(injuries[:3]) if injuries else "",
        })

    return pd.DataFrame(rows).sort_values(["team","total_il_days"],
                                           ascending=[True, False])
