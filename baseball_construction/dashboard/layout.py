"""
layout.py — Bootstrap component builders for the dashboard layout.

All functions return Dash/DBC component trees. No callbacks here.
"""

from __future__ import annotations

import json
from pathlib import Path

import dash_bootstrap_components as dbc
from dash import dcc, html, dash_table

import charts   # KIND_COLORS — the tag palette lives with the charts
import store

# ---------------------------------------------------------------------------
# Theme constants
# ---------------------------------------------------------------------------

CARD_STYLE  = {"backgroundColor": "#1f2937", "border": "1px solid #374151", "borderRadius": "8px"}
BADGE_STYLE = {"fontSize": "0.75rem", "fontWeight": "600", "letterSpacing": "0.05em"}

# Full names used in philosophy collapse buttons (layout-local copy to avoid import cycle)
_PHIL_FULL: dict[str, str] = {
    "A1": "Three True Outcomes",
    "A2": "Contact / Speed",
    "A3": "Aggressive Approach",
    "A4": "Lineup Power",
    "B1": "Stuff Dominance",
    "B2": "Command & Defense",
    "B3": "Pitch Design",
    "B4": "Defensive Infrastructure",
    "C1": "bWAR Distribution",
    "C2": "Roster Continuity",
    "C3": "Youth and Development",
    "C4": "Veteran Experience",
}

MODE_LABELS = {
    "early":      ("EARLY SEASON", "Too few games for this season alone — "
                                   "blended with the team's recent history"),
    "historical": ("PRE-SEASON", "Not enough of this season yet — "
                                 "shown from the team's recent history"),
}

MODE_COLORS = {
    "historical": "secondary",
    "early":      "warning",
    "current":    "success",
}


# ---------------------------------------------------------------------------
# Navbar
# ---------------------------------------------------------------------------

def navbar() -> dbc.Navbar:
    return dbc.Navbar(
        dbc.Container([
            # No MLB or club marks anywhere: this is an independent site, and
            # a league logo in the corner reads as an official one. The
            # toggler went too — there was never a collapse for it to open.
            html.A(
                dbc.NavbarBrand(
                    "Baseball Construction", className="fw-bold text-white",
                ),
                href="#", style={"textDecoration": "none"},
            ),
            html.Small(
                "Team Construction Analytics · Statcast Era (2015+)",
                className="text-secondary ms-auto d-none d-md-block",
                style={"fontSize": "0.75rem"},
            ),
        ], fluid=True),
        color="#111827",
        dark=True,
        className="mb-3 border-bottom border-secondary",
    )


# ---------------------------------------------------------------------------
# Controls row (team selector + season)
# ---------------------------------------------------------------------------

MLB_TEAMS = [
    "ATH", "ATL", "AZ", "BAL", "BOS", "CHC", "CIN", "CLE", "COL", "CWS",
    "DET", "HOU", "KC", "LAA", "LAD", "MIA", "MIL", "MIN", "NYM", "NYY",
    "PHI", "PIT", "SD", "SEA", "SF", "STL", "TB", "TEX", "TOR", "WSH",
]

FIRST_SEASON = 2015


def seasons() -> list[int]:
    """Published seasons, read at page load, so a new season appears in every
    picker once its first portraits are published, without a deploy."""
    import datetime as _dt
    return store.published_seasons() or list(range(FIRST_SEASON, _dt.date.today().year + 1))


def default_season() -> int:
    return store.default_season() or seasons()[-1]


def _season_label(s: int) -> str:
    return f"⚡ {s} (60G)" if s == 2020 else str(s)


def _season_options() -> list[dict]:
    return [{"label": _season_label(s), "value": s} for s in seasons()]


def controls_row() -> dbc.Row:
    return dbc.Row([
        # One team picker and one season picker for the whole app. Each tab
        # shows only the ones it reads (see the clientside callback on
        # main-tabs): a picker that changes nothing on the tab in front of
        # the reader should not be there.
        dbc.Col([
            html.Label("Team", className="text-secondary small mb-1"),
            dbc.Select(
                id="team-dropdown",
                options=[{"label": t, "value": t} for t in MLB_TEAMS],
                value="HOU",
            ),
        ], md=3, xs=6, id="team-picker-col"),
        dbc.Col([
            html.Label("Season", className="text-secondary small mb-1"),
            dbc.Select(
                id="season-dropdown",
                options=_season_options(),
                value=str(default_season()),
            ),
        ], md=2, xs=6, id="season-picker-col"),
        dbc.Col([
            html.Div(id="status-banner", className="mt-1"),
        ], md=7, xs=12),
    ], className="mb-3 align-items-end")


# ---------------------------------------------------------------------------
# Status / header badges
# ---------------------------------------------------------------------------

def team_header(portrait: dict) -> html.Div:
    """
    Team name + season + temporal mode badge + data coverage bar.
    Called from callback to populate #team-header.
    """
    team   = portrait.get("team", "—")
    season = portrait.get("season", "—")
    temp   = portrait.get("temporal", {})
    mode   = temp.get("mode", "unknown")
    pa     = temp.get("pa", 0)
    games  = temp.get("games", 0)
    cov    = portrait.get("data_coverage", 0.0)

    badge_color = MODE_COLORS.get(mode, "secondary")

    return html.Div([
        html.H4(
            [f"{team}  ", html.Span(str(season), className="text-secondary fw-normal")],
            className="mb-1 text-white",
        ),
        dbc.Row([
            dbc.Col([
                # `mode` is the sample-size mode (temporal.py), not "this is
                # the current season": a full season reads "current" forever.
                # So a full sample says nothing, and only a thin one is marked.
                *([dbc.Badge(
                    MODE_LABELS[mode][0], color=badge_color, className="me-2",
                    style=BADGE_STYLE, title=MODE_LABELS[mode][1],
                )] if mode in MODE_LABELS else []),
                *([dbc.Badge(
                    "⚡ 60-GAME SEASON", color="warning", className="me-2",
                    style={**BADGE_STYLE, "fontSize": "0.65rem"},
                )] if int(season) == 2020 else []),
                html.Small(
                    f"{games} games · {pa} PA",
                    className="text-secondary",
                ),
            ], width="auto"),
            dbc.Col([
                html.Small("Data coverage", className="text-secondary me-2"),
                dbc.Progress(
                    value=int(cov * 100), color="primary", striped=False,
                    className="d-inline-block", style={"width": "120px", "height": "8px"},
                ),
                html.Small(f" {cov:.0%}", className="text-secondary ms-1"),
            ], width="auto", className="d-flex align-items-center"),
        ], className="g-2"),
    ])


# ---------------------------------------------------------------------------
# Tab layout
# ---------------------------------------------------------------------------

def _roster_card(title: str, unit: str) -> dbc.Card:
    """
    A roster with a column per tag kind, paginated.

    No legend strip above it — the kind columns are headed in their own
    colours, so the header row IS the legend. Pattern-matching ids let one
    callback drive all three rosters.
    """
    def _pager_btn(kind: str, label: str):
        return dbc.Button(
            label, id={"type": f"roster-{kind}", "unit": unit},
            size="sm", color="secondary", outline=True, n_clicks=0,
            style={"fontSize": "0.66rem", "padding": "1px 9px",
                   "borderColor": "#374151", "color": "#9ca3af"},
        )

    return dbc.Card([
        dbc.CardHeader(
            html.Div([
                html.Small(title, className="text-secondary fw-semibold text-uppercase",
                           style={"letterSpacing": "0.07em", "fontSize": "0.7rem"}),
                html.Div([
                    html.Span(id={"type": "roster-pageinfo", "unit": unit},
                              className="text-secondary",
                              style={"fontSize": "0.66rem", "marginRight": "8px"}),
                    _pager_btn("prev", "‹"),
                    html.Span(" "),
                    _pager_btn("next", "›"),
                ], style={"display": "flex", "alignItems": "center", "gap": "4px"}),
            ], style={"display": "flex", "justifyContent": "space-between",
                      "alignItems": "center"}),
            style={"backgroundColor": "#1a2233", "borderBottom": "1px solid #374151"},
        ),
        dbc.CardBody(html.Div(id={"type": "roster-body", "unit": unit}),
                     style={"padding": "10px"}),
    ], style=CARD_STYLE, className="mb-3")


def _card(title: str, graph_id: str, height: int = 380,
          caption: str | None = None) -> dbc.Card:
    return dbc.Card([
        dbc.CardHeader(
            html.Small(title, className="text-secondary fw-semibold text-uppercase",
                       style={"letterSpacing": "0.07em", "fontSize": "0.7rem"}),
            style={"backgroundColor": "#1a2233", "borderBottom": "1px solid #374151"},
        ),
        dbc.CardBody([
            dcc.Graph(
                id=graph_id,
                config={"displayModeBar": False},
                style={"height": f"{height}px"},
            ),
            *([html.Div(caption, className="text-secondary", style={
                "fontSize": "0.72rem", "maxWidth": "820px",
                "padding": "6px 8px 2px", "lineHeight": "1.5"})] if caption else []),
        ], style={"padding": "8px"}),
    ], style=CARD_STYLE, className="mb-3")


_NUMBERS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six",
            7: "seven", 8: "eight"}


def tag_footer() -> html.Div:
    """
    The vocabulary, explained where the reader is: what each kind means, which
    tags live in it, and how a player earns one.

    Built from dashboard/tag_reference.json, which scripts/tag_reference.py
    generates from the live tag maps and the built portraits. The previous
    hand-written guide drifted badly — it was still describing `complete`,
    `elite discipline` and `gyro-heavy` months after all three were retired,
    and still defined `free swinger` as a walk-rate composite after it became
    chase rate alone. Generating it means the UI cannot disagree with the code.

    "How it is earned" is the gate's OWN evidence sentence, taken from a real
    firing, rather than a description written alongside the gate that can fall
    out of step with it.
    """
    try:
        data = json.loads(
            (Path(__file__).resolve().parent / "tag_reference.json").read_text(encoding="utf-8"))
    except Exception:
        return html.Div()

    sections = []
    for blk in data.get("kinds", []):
        kind = blk["kind"]
        color = charts.KIND_COLORS.get(kind, "#9ca3af")
        rows = []
        for t in blk["tags"]:
            detail = " · ".join(x for x in [
                f"{t['fires']:,} firings",
                f"eligible: {t['population']}" if t["population"] != "all" else None,
                f"needs {t['floor']}" if t["floor"] != "—" else None,
            ] if x)
            rows.append(html.Div([
                html.Span(t["tag"], style={
                    "color": color, "fontWeight": "700", "fontSize": "0.72rem",
                    "display": "inline-block", "minWidth": "150px"}),
                html.Span(t["earned"] or "—", style={
                    "color": "#d1d5db", "fontSize": "0.7rem"}),
                html.Span(f"  ({detail})", style={
                    "color": "#6b7280", "fontSize": "0.64rem"}),
            ], style={"marginBottom": "3px", "lineHeight": "1.45"}))

        sections.append(dbc.AccordionItem(
            html.Div(rows),
            title=f"{kind}  ·  {len(blk['tags'])} tags  —  {blk['definition']}",
            item_id=f"kind-{kind}",
        ))

    return html.Div([
        html.Hr(style={"borderColor": "#374151", "marginTop": "28px"}),
        html.Div([
            html.Small("The vocabulary",
                       className="text-secondary fw-semibold text-uppercase",
                       style={"letterSpacing": "0.08em", "fontSize": "0.7rem"}),
            html.Div(
                f"Every tag is one of {_NUMBERS.get(len(sections), len(sections))} "
                "kinds, ordered by who controls the "
                "thing it describes — from what nobody chose to what the club "
                "decided. A player carries a tag only when the evidence clears "
                "its gate and the sample can support the claim; the middle of "
                "any distribution is deliberately untagged, so carrying no tag "
                "is a finding rather than a gap.",
                className="text-secondary",
                style={"fontSize": "0.72rem", "maxWidth": "820px",
                       "marginTop": "4px", "marginBottom": "10px"}),
        ]),
        # always_open expects active_item to be a list; combining it with
        # start_collapsed made dbc hand React an unexpected value.
        dbc.Accordion(sections, start_collapsed=True,
                      flush=True, id="tag-footer-accordion"),
        # Regenerated by scripts/tag_reference.py after any change to a gate.
        html.Div(style={"marginBottom": "18px"}),
    ], className="mt-3")


# Defined in charts, which owns the zone constants and the era-aware fallback
# that depends on it. Re-exported here so the existing references keep working.
ABS_FIRST_SEASON = charts.ABS_FIRST_SEASON


def site_footer() -> html.Footer:
    """
    Where the numbers come from, and that none of it is official.

    Every source the build pulls from is named, not just Statcast: bWAR and
    the range totals are Baseball-Reference's, and the ID crosswalk behind
    every join is the Chadwick Bureau's register.
    """
    link = {"color": "#9ca3af"}
    return html.Footer([
        html.Hr(style={"borderColor": "#374151", "marginTop": "24px"}),
        html.Div([
            "Data: MLB Advanced Media via ",
            html.A("Baseball Savant", href="https://baseballsavant.mlb.com",
                   target="_blank", rel="noopener", style=link),
            " and the MLB Stats API; ",
            html.A("Baseball-Reference", href="https://www.baseball-reference.com",
                   target="_blank", rel="noopener", style=link),
            "; player IDs from the ",
            html.A("Chadwick Baseball Bureau", href="https://github.com/chadwickbureau/register",
                   target="_blank", rel="noopener", style=link),
            ".",
        ]),
        html.Div(
            "Not affiliated with, endorsed by, or sponsored by Major League "
            "Baseball, MLB Advanced Media, or any MLB club. Team names are used "
            "only to identify the data.",
        ),
    ], className="text-secondary pb-4",
       style={"fontSize": "0.72rem", "maxWidth": "820px"})


def data_notes() -> html.Div:
    """
    Footnotes for measurements whose DEFINITION moved, not just their value.

    A chart's own subtitle cannot carry this: the axis still reads "Height
    (ft)" on both sides of the change, so a reader comparing 2025 to 2026 has
    no way to see that the two numbers were produced by different methods.

    Zone heights are read back through charts.strike_zone rather than written
    out here, so the note cannot drift from the table refresh.py builds.
    """
    try:
        pre_t, pre_b = charts.strike_zone(ABS_FIRST_SEASON - 1)
        abs_t, abs_b = charts.strike_zone(ABS_FIRST_SEASON)
        pre_h, abs_h = (pre_t - pre_b) * 12, (abs_t - abs_b) * 12
        heights = (f"The zone lost {pre_h - abs_h:.1f} inches of height across "
                   f"that line ({pre_h:.2f} in in {ABS_FIRST_SEASON - 1}, "
                   f"{abs_h:.2f} in in {ABS_FIRST_SEASON}). ")
    except Exception:
        heights = ""

    para = {"fontSize": "0.72rem", "maxWidth": "820px", "marginTop": "4px",
            "marginBottom": "8px"}
    return html.Div([
        html.Hr(style={"borderColor": "#374151", "marginTop": "24px"}),
        html.Small("Notes on the data",
                   className="text-secondary fw-semibold text-uppercase",
                   style={"letterSpacing": "0.08em", "fontSize": "0.7rem"}),
        html.Div([
            html.Span("Strike zone — the definition changed in "
                      f"{ABS_FIRST_SEASON}, not just the value. ",
                      style={"fontWeight": "600", "color": "#d1d5db"}),
            f"Through {ABS_FIRST_SEASON - 1}, Statcast's sz_top/sz_bot were set "
            "per pitch from the batter's stance — 600–850 distinct values per "
            "batter per season, with about an inch of scatter within a single "
            f"batter. From opening day {ABS_FIRST_SEASON} they are a formula: "
            "53.5% and 27% of the batter's height, which puts the top/bottom "
            "ratio at exactly 1.98148 for every hitter in the league and gives "
            f"each batter one value all year. {heights}"
            "That is a change of definition rather than a change in how the "
            "zone is enforced, so any season-over-season comparison straddling "
            f"{ABS_FIRST_SEASON} is comparing two different measurements.",
        ], className="text-secondary", style=para),
        html.Div([
            html.Span("Zone width. ",
                      style={"fontWeight": "600", "color": "#d1d5db"}),
            "Drawn at the plate — 17 inches, ±0.708 ft — because that is where "
            "the zone ends. A pitch is a strike if any part of the ball passes "
            "through it, so a ball merely tangent to the edge counts, its "
            "centre one ball radius (1.45 in) further out: centres to ±0.829 ft "
            "are strikes. The 3-D view plots centres, so a strike can land just "
            "outside the drawn box.",
        ], className="text-secondary", style=para),
        html.Div([
            html.Span("Where it is judged. ",
                      style={"fontWeight": "600", "color": "#d1d5db"}),
            "At the front of the plate, 1.42 ft from the back tip — not the "
            "plate's midpoint, as had been reported. Measured against 2,350 "
            "ABS challenge verdicts from 2026, where the call recorded after "
            "adjudication is the machine's own: a front-plane zone grown by "
            "exactly one ball radius on all four sides reproduces 99.8% of "
            "them, against 84.2% at the midpoint and 56.9% with no radius at "
            "all. Requiring the whole ball inside the line scores 29.6%, the "
            "worst of every variant tried.",
        ], className="text-secondary", style=para),
        html.Div([
            html.Span("Umpires have converged on it. ",
                      style={"fontWeight": "600", "color": "#d1d5db"}),
            "The 50% called-strike edge — the distance off centre at which a "
            "taken pitch through the middle of the zone is as likely to be "
            "called a strike as a ball — was 0.945 ft in 2019 and 0.843 ft in "
            "2026, against the rule's 0.829. A gap of 1.4 inches closing to "
            "0.17.",
        ], className="text-secondary", style=para),
        html.Div([
            html.Span("Catcher framing has less room with it. ",
                      style={"fontWeight": "600", "color": "#d1d5db"}),
            "The framing tags rank catchers within each season on taken pitches "
            "within three inches of the zone edge: called-strike rate above the "
            "league's. As the called zone closed on the rule's, the differences "
            "between catchers shrank — a spread of 3.06 points in 2022 and 2.22 "
            f"in {ABS_FIRST_SEASON}, with ABS challenges in place (an overturned "
            "call is recorded as the machine's). The top 15% that earns elite "
            "framer started at +3.4 points in 2022 and +2.3 in "
            f"{ABS_FIRST_SEASON}, and how well a catcher's odd-numbered games "
            "predict his even-numbered ones fell from 0.77 to 0.60. A framing "
            "tag still marks the "
            "season's outliers, but outliers by less: compare them within a "
            "season, not across the change.",
        ], className="text-secondary", style=para),
    ], className="mt-2", style={"marginBottom": "18px"})


def team_comps_card() -> dbc.Card:
    """
    The team comps, as the picture they are computed from (team_similarity
    dots-v1): this unit and a comparison unit on every metric, and every other
    team ranked by approach + results. Clicking a bar picks the comparison.
    """
    _small = {"fontSize": "0.72rem", "color": "#9ca3af"}
    return dbc.Card([
        dbc.CardHeader(
            html.Span([
                html.Small("Team comps", className="fw-semibold text-uppercase",
                           style={"fontSize": "0.7rem", "letterSpacing": "0.07em",
                                  "color": "#9ca3af"}),
                html.Small(" — how closely two teams sit on every metric",
                           style={"fontSize": "0.65rem", "color": "#6b7280"}),
            ]),
            style={"backgroundColor": "#1a2233", "borderBottom": "1px solid #374151"},
        ),
        dbc.CardBody([
            html.Div([
                dbc.RadioItems(
                    id="comps-unit", inline=True, value="offense",
                    options=[{"label": "Offense", "value": "offense"},
                             {"label": "Rotation", "value": "rotation"},
                             {"label": "Bullpen", "value": "bullpen"}],
                    style={"fontSize": "0.8rem"}),
                html.Span("compare with", style=_small),
                dcc.Dropdown(id="comps-team", clearable=False, searchable=True,
                             style={"width": "110px", "fontSize": "0.8rem", "color": "#111827"}),
                html.Span(id="comps-summary", style={**_small, "marginLeft": "auto"}),
            ], style={"display": "flex", "alignItems": "center", "gap": "12px",
                      "flexWrap": "wrap", "marginBottom": "8px"}),
            dbc.Row([
                dbc.Col(dcc.Graph(id="comps-dots", config={"displayModeBar": False}), md=8),
                dbc.Col([
                    html.Div("Closest teams — approach + results, each out of 100",
                             style={**_small, "margin": "2px 0 0 4px"}),
                    dcc.Graph(id="comps-ranking", config={"displayModeBar": False}),
                ], md=4),
            ], className="g-2"),
            html.Div(
                "Each dot is a team's average on that metric, in league standard deviations "
                "from the 30-team average. A section's score is the share of this season's "
                "team pairs that sit farther apart on average, so 100 is the closest pair in "
                "the league. * shown for context, not scored: exit velocity (hard contact is "
                "the one that counts) and expected wOBA / average (the team's quality). "
                "Offense results are compared after removing each lineup's overall level, so "
                "they read how it produces rather than how much.",
                style={**_small, "fontSize": "0.68rem", "lineHeight": "1.5", "marginTop": "6px"}),
        ], style={"padding": "12px"}),
    ], style=CARD_STYLE, className="mb-3")


def identity_tab() -> dbc.Tab:
    """Landing tab — the team's identity, fingerprint first."""
    return dbc.Tab(label="Identity", tab_id="tab-identity", children=[
        dbc.Card([
            dbc.CardHeader(
                html.Small("Who this team is",
                           className="fw-semibold text-uppercase",
                           style={"fontSize": "0.7rem", "letterSpacing": "0.07em",
                                  "color": "#9ca3af"}),
                style={"backgroundColor": "#1a2233", "borderBottom": "1px solid #374151"},
            ),
            dbc.CardBody(
                html.Div(id="team-identity-card"),
                style={"padding": "14px"},
            ),
        ], style=CARD_STYLE, className="mb-3"),
        team_comps_card(),
        _card("The lineup — share of plate appearances", "hitter-pie", height=520),
        _card("The rotation — share of batters faced", "rotation-trait-density", height=520),
        _card("The bullpen — share of batters faced", "bullpen-trait-density", height=520),
        split_resistance_card(),
    ])


def league_tab() -> dbc.Tab:
    """
    The League Identity Board — every team in a season, side by side.

    Its own tab, for now. It started in Compare, then sat at the bottom of
    Identity; both are views of one team or player, and this is the one view
    of the whole league, independent of the team picked above.
    """
    return dbc.Tab(label="League", tab_id="tab-league", children=[
        dbc.Card([
            dbc.CardHeader(
                html.Small("League Identity Board", className="text-secondary fw-semibold text-uppercase",
                           style={"fontSize": "0.7rem", "letterSpacing": "0.07em"}),
                style={"backgroundColor": "#1a2233", "borderBottom": "1px solid #374151"},
            ),
            dbc.CardBody([
                # Follows the season picker at the top of the page.
                html.Div(id="league-board-table"),
                html.Small(
                    "Click a column header to sort.",
                    className="text-secondary",
                    style={"fontSize": "0.65rem"},
                ),
            ], style={"padding": "10px"}),
        ], style=CARD_STYLE, className="mb-3"),
    ])


def years_tab() -> dbc.Tab:
    """Identity drift — the team's defining traits vs league, 2015–2026."""
    return dbc.Tab(label="Through the Years", tab_id="tab-years", children=[
        html.P(
            "Each line is one of this franchise's defining traits — how far above "
            "or below the league it sat, season by season. The dotted line is the "
            "league average; identity is departure from it.",
            className="text-secondary", style={"fontSize": "0.85rem"},
        ),
        _drift_card("The lineup through the years",  "offense"),
        _drift_card("The rotation through the years", "rotation"),
        _drift_card("The bullpen through the years",  "bullpen"),
    ])


def split_resistance_card() -> dbc.Card:
    """Team split resistance — LHP vs RHP. Moved out of the retired Deep Data
    tab. The hitter split tags are retired (a season's split does not carry
    forward), so this card is where a reader sees the split itself."""
    return dbc.Card([
        dbc.CardHeader(
            html.Small("Team Split Resistance — LHP vs RHP",
                       className="fw-semibold text-uppercase",
                       style={"fontSize": "0.7rem", "letterSpacing": "0.07em",
                              "color": "#9ca3af"}),
            style={"backgroundColor": "#1a2233", "borderBottom": "1px solid #374151"},
        ),
        dbc.CardBody(html.Div(id="team-split-card"), style={"padding": "12px"}),
    ], style=CARD_STYLE, className="mb-3")


def arsenal_3d_card() -> dbc.Card:
    """
    Pitch Arsenal — 3D trajectories. Moved out of the retired Deep Data tab to
    sit under the bullpen roster, beside the arsenal column it illustrates:
    that column says WHAT a pitcher throws and how often, this says what the
    pitch actually does on the way to the plate.
    """
    return dbc.Card([
        dbc.CardHeader(
            dbc.Row([
                dbc.Col(
                    html.Small("Pitch Arsenal — 3D Trajectories",
                               className="text-secondary fw-semibold text-uppercase",
                               style={"fontSize": "0.7rem", "letterSpacing": "0.07em"}),
                    width="auto", className="d-flex align-items-center",
                ),
                # Pitcher first, pitches second: the unit of the chart is one
                # arm's arsenal. Multi-select so a second pitcher can be laid
                # over the first deliberately, rather than by default.
                dbc.Col(
                    dcc.Dropdown(
                        id="arsenal-pitcher-dropdown",
                        options=[], value=[], multi=True, clearable=False,
                        placeholder="Load a portrait…",
                        style={"backgroundColor": "#1f2937", "color": "#111827",
                               "minWidth": "300px"},
                    ),
                    width="auto",
                ),
            ], justify="between", className="g-2 align-items-center"),
            style={"backgroundColor": "#1a2233", "borderBottom": "1px solid #374151"},
        ),
        dbc.CardBody([
            dbc.Checklist(
                id="arsenal-pitch-filter",
                options=[], value=[], inline=True,
                inputStyle={"marginRight": "4px"},
                labelStyle={"fontSize": "0.68rem", "marginRight": "12px",
                            "color": "#d1d5db"},
                className="mb-2",
            ),
            dcc.Graph(id="arsenal-3d-chart", config={"displayModeBar": True},
                      style={"height": "520px"}),
            # Same pitcher, same pitch filter, second question. The 3D view
            # shows where each pitch goes; this shows how long it looked like
            # the fastball on the way there. One set of controls drives both,
            # plus the baseline, which only this chart has: which pitch the
            # others are measured against. Defaults to the primary fastball.
            dbc.Row([
                dbc.Col(html.Small("Baseline pitch", className="text-secondary",
                                   style={"fontSize": "0.7rem"}),
                        width="auto", className="d-flex align-items-center"),
                dbc.Col(dbc.Select(id="tunnel-baseline", options=[], value="auto",
                                   size="sm", style={"minWidth": "220px"}),
                        width="auto"),
                dbc.Col(dbc.Switch(id="tunnel-league-avg", value=True,
                                   label="League average",
                                   label_style={"fontSize": "0.7rem",
                                                "color": "#d1d5db"},
                                   className="mb-0"),
                        width="auto", className="d-flex align-items-center ms-2"),
            ], className="g-2 mt-2 mb-1 align-items-center"),
            dcc.Graph(id="tunnel-profile-chart", config={"displayModeBar": False},
                      style={"height": "380px"}),
        ], style={"padding": "8px"}),
    ], style=CARD_STYLE, className="mb-3")


def _drift_card(title: str, unit: str) -> dbc.Card:
    """
    One unit's drift, with the tag choice handed to the reader.

    The chart used to pick its own six tags — largest deviation reached
    anywhere in the window — and gave no indication that it had chosen, let
    alone why those six. Picking a kind first narrows 94 tags to a coherent
    handful, and the checklist then shows exactly what is on the chart.
    """
    kind_opts = [{"label": "most defining", "value": "all"}] + [
        {"label": k, "value": k} for k in charts.KIND_ORDER
    ]
    return dbc.Card([
        dbc.CardHeader(
            html.Div([
                html.Small(title, className="text-secondary fw-semibold text-uppercase",
                           style={"letterSpacing": "0.07em", "fontSize": "0.7rem"}),
                dbc.RadioItems(
                    id={"type": "drift-kind", "unit": unit},
                    options=kind_opts, value="all",
                    inline=True, className="drift-kind",
                    inputStyle={"marginRight": "3px"},
                    labelStyle={"fontSize": "0.66rem", "marginRight": "9px",
                                "color": "#9ca3af"},
                ),
            ], style={"display": "flex", "justifyContent": "space-between",
                      "alignItems": "center", "flexWrap": "wrap", "gap": "8px"}),
            style={"backgroundColor": "#1a2233", "borderBottom": "1px solid #374151"},
        ),
        dbc.CardBody([
            # A dropdown rather than a checklist: 41 tags as inline checkboxes
            # was a wall of text above the chart, and the reader only ever has
            # eight of them on at once.
            dcc.Dropdown(
                id={"type": "drift-tags", "unit": unit},
                options=[], value=[], multi=True,
                placeholder=f"Pick up to {charts.DRIFT_MAX_TAGS} tags…",
                className="drift-tag-picker mb-2",
                style={"backgroundColor": "#1f2937", "color": "#111827",
                       "fontSize": "0.75rem"},
            ),
            dcc.Graph(id={"type": "drift-chart", "unit": unit},
                      config={"displayModeBar": False},
                      style={"height": "430px"}),
        ], style={"padding": "10px"}),
    ], style=CARD_STYLE, className="mb-3")


def players_tab() -> dbc.Tab:
    """The people behind the identity — rosters with trait tags."""
    return dbc.Tab(label="The Players", tab_id="tab-players", children=[
        # HTML rather than a Plotly table: traits are kind-coloured chips with
        # evidence on hover, which go.Table cannot render. The legend sits
        # above so the colours mean something before the first chip.
        _roster_card("The lineup",  "hitters"),
        # Two absolute axes instead of the one ratio between them — see
        # charts.hitter_plane for why the spectrum could not do this.
        _card("How the lineup is built — power against contact",
              "hitter-plane", height=520, caption=(
                  "Each dot is a hitter, placed by two percentiles against the "
                  "league: across, power (isolated power); up, contact (how "
                  "often a swing makes contact). The colour is how well it "
                  "worked: expected wOBA, from the quality of contact. Two "
                  "axes rather than one power-to-contact ratio, because a "
                  "ratio cannot tell a hitter who is good at both from one who "
                  "is bad at both. Arraez sits top left, all contact; Judge "
                  "2024 bottom right, all power; Soto 2024 top right, both.")),
        _roster_card("The rotation", "starters"),
        _roster_card("The bullpen",  "bullpen_arms"),
        # Under the bullpen, beside the arsenal column it illustrates.
        arsenal_3d_card(),
        # The hitter head-to-head and the hand-written trait guide that sat
        # here are gone: Compare does the first for any player-seasons, and
        # the vocabulary under every tab is the second, generated from the
        # tag maps so it cannot drift as the hand-written one did.
    ])


def _philosophy_collapse(code: str) -> html.Div:
    """Collapsible row for one philosophy dimension with click-to-expand breakdown."""
    label = _PHIL_FULL.get(code, code)
    return html.Div([
        dbc.Button(
            [
                html.Span(f"{code} — {label}", className="fw-semibold me-2",
                          style={"fontSize": "0.85rem"}),
                html.Small("▼ show breakdown", className="text-secondary",
                           style={"fontSize": "0.72rem"}),
            ],
            id={"type": "phil-btn", "code": code},
            color="link",
            className="text-white text-start p-2 w-100",
            style={
                "textDecoration": "none",
                "backgroundColor": "#1a2233",
                "border": "1px solid #374151",
                "borderRadius": "6px",
            },
        ),
        dbc.Collapse(
            html.Div(
                id={"type": "phil-collapse-content", "code": code},
                style={
                    "backgroundColor": "#1a2233",
                    "border": "1px solid #374151",
                    "borderTop": "none",
                    "borderRadius": "0 0 6px 6px",
                },
            ),
            id={"type": "phil-collapse", "code": code},
            is_open=False,
        ),
    ], className="mb-2")


def compare_tab() -> dbc.Tab:
    """
    Put player-seasons side by side.

    This was two TEAMS: a philosophy radar, dimension bars, batting bars, an
    archetype mix and a league board. The radar and the dimension bars read
    portrait["scores"], a path that stopped existing when the schema nested it
    under `philosophy`, so both drew flat zero for every team and had done for
    as long as the nesting — 13 and 12 values, every one 0.0. The archetype
    mix was the retired vocabulary. Team identity has its own tab already.

    So Compare is now the other half of Scout: find player-seasons by tag,
    then see where they actually differ.
    """
    _lbl = {"className": "text-secondary small mb-1"}

    return dbc.Tab(label="Compare", tab_id="tab-compare", children=[
        dbc.Card([
            dbc.CardHeader(
                html.Small("Compare player-seasons", className="fw-semibold text-uppercase",
                           style={"fontSize": "0.7rem", "letterSpacing": "0.07em",
                                  "color": "#93c5fd"}),
                style={"backgroundColor": "#1a2233", "borderBottom": "1px solid #374151"},
            ),
            dbc.CardBody([
                dbc.Row([
                    dbc.Col([
                        html.Label("Side", **_lbl),
                        dbc.Select(id="cmp-side", value="H", options=[
                            {"label": "Hitters", "value": "H"},
                            {"label": "Pitchers", "value": "P"}]),
                    ], md=2),
                    dbc.Col([
                        html.Label(f"Player-seasons (up to {charts.COMPARE_MAX})", **_lbl),
                        # Searches itself — see the note in scout_tab.
                        dcc.Dropdown(id="cmp-players", multi=True,
                                     placeholder="type a player's name…",
                                     className="dash-dropdown"),
                    ], md=10),
                ], className="g-2"),
                html.Small(
                    "Hitters and pitchers share no percentile axes, so a comparison "
                    "holds one side at a time.",
                    className="text-secondary", style={"fontSize": "0.66rem"}),
                html.Div(id="cmp-status", className="mt-2"),
            ], style={"padding": "12px"}),
        ], style=CARD_STYLE, className="mb-3"),

        dbc.Card([
            dbc.CardHeader(
                html.Small("What only one of them has",
                           className="text-secondary fw-semibold text-uppercase",
                           style={"fontSize": "0.7rem", "letterSpacing": "0.07em"}),
                style={"backgroundColor": "#1a2233", "borderBottom": "1px solid #374151"},
            ),
            dbc.CardBody(html.Div(id="cmp-summary"), style={"padding": "10px"}),
        ], style=CARD_STYLE, className="mb-3"),

        dbc.Card([
            dbc.CardHeader(
                dbc.Row([
                    dbc.Col(html.Small("Tags, by kind",
                                       className="text-secondary fw-semibold text-uppercase",
                                       style={"fontSize": "0.7rem", "letterSpacing": "0.07em"}),
                            width="auto"),
                    dbc.Col(charts.kind_legend(), width=True),
                ], className="align-items-center g-2"),
                style={"backgroundColor": "#1a2233", "borderBottom": "1px solid #374151"},
            ),
            dbc.CardBody(dcc.Loading(html.Div(id="cmp-matrix"), type="default"),
                         style={"padding": "10px"}),
        ], style=CARD_STYLE, className="mb-3"),

        dbc.Card([
            dbc.CardHeader(
                html.Small("Percentiles side by side",
                           className="text-secondary fw-semibold text-uppercase",
                           style={"fontSize": "0.7rem", "letterSpacing": "0.07em"}),
                style={"backgroundColor": "#1a2233", "borderBottom": "1px solid #374151"},
            ),
            dbc.CardBody(dcc.Graph(id="cmp-metrics", config={"displayModeBar": False}),
                         style={"padding": "6px"}),
        ], style=CARD_STYLE, className="mb-3"),


    ])

def scout_tab() -> dbc.Tab:
    """
    Find player-seasons by tag.

    Rebuilt on the portrait index. The previous Scout queried Postgres and
    re-derived every trait through hitter_traits — a second implementation of
    the tag system, free to disagree with every other tab, with a live
    database in the serving path. It also filtered on the power/contact
    spectrum, which was retired from the rest of the UI.

    Tags are side-scoped by construction: 40 fire only for hitters, 53 only
    for pitchers, and exactly one for both. So the side control comes first
    and everything below it narrows.
    """
    _lbl = {"className": "text-secondary small mb-1"}

    return dbc.Tab(label="Scout", tab_id="tab-scout", children=[
        dbc.Card([
            dbc.CardHeader(
                html.Small("Find players by tag", className="fw-semibold text-uppercase",
                           style={"fontSize": "0.7rem", "letterSpacing": "0.07em",
                                  "color": "#93c5fd"}),
                style={"backgroundColor": "#1a2233", "borderBottom": "1px solid #374151"},
            ),
            dbc.CardBody([
                dbc.Row([
                    dbc.Col([
                        html.Label("Side", **_lbl),
                        dbc.Select(id="scout-side", value="H", options=[
                            {"label": "Hitters", "value": "H"},
                            {"label": "Pitchers", "value": "P"}]),
                    ], md=2),
                    dbc.Col([
                        html.Label("Kind", **_lbl),
                        dcc.Dropdown(id="scout-kinds", multi=True, placeholder="any kind",
                                     options=[{"label": k, "value": k} for k in charts.KIND_ORDER],
                                     className="dash-dropdown"),
                    ], md=4),
                    dbc.Col([
                        html.Label("Tags", **_lbl),
                        dcc.Dropdown(id="scout-tags", multi=True,
                                     placeholder="pick one or more tags",
                                     className="dash-dropdown"),
                    ], md=6),
                ], className="g-2"),

                dbc.Row([
                    dbc.Col([
                        html.Label("Match", **_lbl),
                        dbc.Select(id="scout-match", value="all", options=[
                            {"label": "all tags", "value": "all"},
                            {"label": "any tag", "value": "any"}]),
                    ], md=2),
                    dbc.Col([
                        html.Label("Seasons", **_lbl),
                        dbc.Row([
                            dbc.Col(dbc.Select(id="scout-season-min", value=str(seasons()[0]),
                                options=[{"label": str(s), "value": str(s)} for s in seasons()]), width=6),
                            dbc.Col(dbc.Select(id="scout-season-max", value=str(seasons()[-1]),
                                options=[{"label": str(s), "value": str(s)} for s in seasons()]), width=6),
                        ], className="g-1"),
                    ], md=3),
                    dbc.Col([
                        html.Label("Min PA / BF", **_lbl),
                        dbc.Input(id="scout-min-vol", type="number", value=200, min=0, step=25),
                    ], md=2),
                    dbc.Col([
                        html.Label("Rank by", **_lbl),
                        dbc.Select(id="scout-sort", value="extreme", options=[
                            {"label": "most extreme", "value": "extreme"},
                            {"label": "WAR", "value": "war"},
                            {"label": "playing time", "value": "volume"},
                            {"label": "most recent", "value": "recent"},
                            {"label": "name", "value": "name"}]),
                    ], md=3),
                    dbc.Col([
                        html.Label(" ", className="text-secondary small mb-1 d-block"),
                        dbc.Button("Search", id="scout-btn", color="primary", className="w-100"),
                    ], md=2),
                ], className="g-2 mt-1 align-items-end"),

                dbc.Checklist(
                    id="scout-flags", inline=True, className="mt-2",
                    options=[{"label": "exclude limited samples", "value": "lim"}],
                    value=["lim"],
                    inputStyle={"marginRight": "5px"},
                    labelStyle={"color": "#9ca3af", "fontSize": "0.72rem",
                                "marginRight": "14px"},
                ),
                html.Div(id="scout-status", className="mt-2"),
            ], style={"padding": "12px"}),
        ], style=CARD_STYLE, className="mb-3"),

        # ── Plays like ────────────────────────────────────────────────────
        # The second way to find a player: not "who has this tag" but "who
        # resembles this one". Same comparison the team comps use — the
        # measurements and a cosine (team_similarity) — one level down.
        dbc.Card([
            dbc.CardHeader(
                html.Small("Or find players who play like one",
                           className="fw-semibold text-uppercase",
                           style={"fontSize": "0.7rem", "letterSpacing": "0.07em",
                                  "color": "#93c5fd"}),
                style={"backgroundColor": "#1a2233", "borderBottom": "1px solid #374151"},
            ),
            dbc.CardBody([
                dbc.Row([
                    dbc.Col([
                        html.Label("Player-season", **_lbl),
                        # The dropdown does its own searching, via search_value.
                        # It used to sit beside a separate "search by name" box
                        # that loaded its options, which meant the search box
                        # inside the dropdown filtered a list that was empty
                        # until you had typed somewhere else first. Nobody
                        # would find that, and it read as simply broken.
                        dcc.Dropdown(id="comp-player",
                                     placeholder="type a player's name…",
                                     className="dash-dropdown"),
                    ], md=9),
                    dbc.Col([
                        html.Label("Min PA / BF", **_lbl),
                        dbc.Input(id="comp-min-vol", type="number", value=300, min=0, step=25),
                    ], md=3),
                ], className="g-2"),
                dbc.Row([
                    dbc.Col([
                        html.Label("Restrict comps to", **_lbl),
                        dcc.Dropdown(id="comp-require", multi=True,
                                     placeholder="any handedness or slot",
                                     className="dash-dropdown"),
                    ], md=9),
                    dbc.Col(dbc.Switch(id="comp-own", value=False,
                                       label="include this player's other seasons",
                                       style={"fontSize": "0.72rem", "marginTop": "26px"}),
                            md=3),
                ], className="g-2 mt-1"),
                html.Small(
                    "Handedness is left out of the comparison — it fires on everyone "
                    "and would sort the league by which side they stand on before "
                    "anything about how they play counted.",
                    className="text-secondary", style={"fontSize": "0.66rem"}),
                dcc.Store(id="comp-store"),
                # The comparison the scores are read off (team_similarity
                # dots-v1, player side): the target and one comp on every
                # row, and every comp ranked. Clicking a bar picks the comp.
                html.Div(id="comp-figs", style={"display": "none"}, children=[
                    html.Div(id="comp-summary", className="mt-2 mb-1",
                             style={"fontSize": "0.72rem", "color": "#9ca3af"}),
                    dbc.Row([
                        dbc.Col(dcc.Graph(id="comp-dots", config={"displayModeBar": False}),
                                md=8),
                        dbc.Col([
                            html.Div("Closest players — approach + results, each out of 100",
                                     style={"fontSize": "0.72rem", "color": "#9ca3af",
                                            "margin": "2px 0 0 4px"}),
                            dcc.Graph(id="comp-ranking", config={"displayModeBar": False}),
                        ], md=4),
                    ], className="g-2"),
                    html.Div(
                        "Each dot is the player's percentile on that metric. A section "
                        "scores 100 when the dots sit on top of each other and 0 when "
                        "they are as far apart as two random players (33 percentile "
                        "points on average). * shown for context, not scored: exit "
                        "velocity (hard contact is the one that counts) and expected "
                        "wOBA / average (the player's quality). Hitter results are "
                        "compared after removing each hitter's overall level, so they "
                        "read how he produces rather than how much.",
                        style={"fontSize": "0.68rem", "color": "#9ca3af",
                               "lineHeight": "1.5", "marginTop": "6px"}),
                ]),
                dcc.Loading(html.Div(id="comp-results", className="mt-2"), type="default"),
            ], style={"padding": "12px"}),
        ], style=CARD_STYLE, className="mb-3"),

        dbc.Card([
            dbc.CardHeader(
                dbc.Row([
                    dbc.Col(html.Small("Results", className="fw-semibold text-uppercase",
                                       style={"fontSize": "0.7rem", "letterSpacing": "0.07em",
                                              "color": "#93c5fd"}), width="auto"),
                    dbc.Col(charts.kind_legend(), width=True),
                    dbc.Col(dbc.ButtonGroup([
                        dbc.Button("‹", id="scout-prev", size="sm", outline=True,
                                   color="secondary"),
                        dbc.Button("›", id="scout-next", size="sm", outline=True,
                                   color="secondary"),
                    ]), width="auto"),
                ], className="align-items-center g-2"),
                style={"backgroundColor": "#1a2233", "borderBottom": "1px solid #374151"},
            ),
            dbc.CardBody(
                dcc.Loading(html.Div(id="scout-results"), type="default"),
                style={"padding": "10px"},
            ),
        ], style=CARD_STYLE, className="mb-3"),

        dcc.Store(id="scout-store"),
        dcc.Store(id="scout-page", data=0),
    ])


def tabs_layout() -> dbc.Tabs:
    return dbc.Tabs(
        id="main-tabs",
        active_tab="tab-identity",
        # Deep Data retired: its philosophy radars and archetype-mix charts
        # scored the vocabulary the trait layer replaced. The two pieces worth
        # keeping moved to where they are read — split resistance to Identity
        # (the platoon tags are live), 3D trajectories under the bullpen roster
        # beside the arsenal column.
        children=[identity_tab(), years_tab(), players_tab(),
                  compare_tab(), scout_tab(), league_tab()],
        className="mb-3",
    )


# ---------------------------------------------------------------------------
# Full page layout
# ---------------------------------------------------------------------------

def full_layout() -> html.Div:
    return html.Div([
        navbar(),
        dbc.Container([
            controls_row(),
            html.Div(id="team-header", className="mb-3 p-3 rounded",
                     style={"backgroundColor": "#1f2937", "border": "1px solid #374151"}),
            dcc.Store(id="portrait-store"),
            # The player card: opens from any player's name (rosters, Scout,
            # Compare) and slides over the page, so the reader keeps their place.
            dbc.Offcanvas(id="player-card", is_open=False, placement="end",
                          scrollable=True, className="bc-player-card",
                          children=html.Div()),
            # No dcc.Loading around the tabs. It hid every tab whenever ANY
            # callback inside one ran — a keystroke in a player search
            # included — and hiding the box being typed in took its focus,
            # so a search stopped after one letter. Loading is shown instead
            # by the bar across the top of the window (assets/overrides.css),
            # which reads the data-dash-is-loading flag Dash sets on each
            # component it is updating; Compare and Scout keep their own
            # spinners around their results.
            tabs_layout(),
            # Sits below every tab rather than inside one: the vocabulary is
            # what the whole app is written in, so it should be reachable from
            # wherever the reader hits a tag they do not recognise.
            tag_footer(),
            data_notes(),
            site_footer(),
        ], fluid=True),
    ], style={"backgroundColor": "#111827", "minHeight": "100vh", "color": "#f9fafb"})
