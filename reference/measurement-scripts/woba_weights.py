"""2025 single weight and league wOBA from Statcast's own columns.
Terminal pitches (non-null events), regular season. League wOBA =
sum(woba_value) / sum(woba_denom). Single weight = mean woba_value on
events == 'single'."""
import pandas as pd
d = pd.read_parquet("baseball_construction/data/raw/statcast_2025.parquet",
                    columns=["events", "woba_value", "woba_denom", "game_type"])
d = d[(d.game_type == "R") & d.events.notna()]
s = d[d.events == "single"]["woba_value"]
print("singles", len(s), "weight mean", round(s.mean(), 4), "unique", sorted(s.dropna().unique())[:5])
den = d["woba_denom"].fillna(0)
print("PA with woba_denom>0", int((den > 0).sum()), "league wOBA", round(d["woba_value"].fillna(0).sum() / den.sum(), 4))
