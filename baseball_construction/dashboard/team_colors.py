"""
team_colors.py — each club drawn in its own colours, where they can be seen.

A club's colours are identity a reader already knows: HOU in orange, TB in
navy. But half the league's primaries are navy or black, which vanish on the
dark chart surface, and two clubs compared side by side can share a colour
(DET and NYY are both navy). So the colour a team is drawn in is chosen, not
looked up:

  1. its colours in club order — primary, secondary, then any third —
     the first that stands off the chart surface (contrast >= MIN_CONTRAST);
  2. in a pair, if the second team's choice sits too close to the first's
     (OKLab distance under MIN_PAIR_DE), its next visible colour instead.

Colours only identify the data, as the team abbreviations do. No logos.
"""

from __future__ import annotations

import math

SURFACE = "#1f2937"        # charts.COLORS["surface"]: the plot background
MIN_CONTRAST = 3.0         # WCAG non-text minimum against the surface
MIN_PAIR_DE = 20.0         # OKLab x100 between the two teams of a comparison
MIN_PAIR_CVD = 10.0        # the same, with the red-green axis taken away
MIN_CHROMA = 0.11          # below this a colour reads as grey on the surface

# Club colours, in club order. Published hex values.
TEAM_COLORS: dict[str, list[str]] = {
    "ATH": ["#003831", "#EFB21E"],
    "ATL": ["#13274F", "#CE1141"],
    "AZ":  ["#A71930", "#E3D4AD", "#30CED8"],
    "BAL": ["#DF4601", "#000000"],
    "BOS": ["#BD3039", "#0C2340"],
    "CHC": ["#0E3386", "#CC3433"],
    "CIN": ["#C6011F", "#000000"],
    "CLE": ["#00385D", "#E50022"],
    "COL": ["#333366", "#C4CED4"],
    "CWS": ["#27251F", "#C4CED4"],
    "DET": ["#0C2340", "#FA4616"],
    "HOU": ["#EB6E1F", "#002D62"],
    "KC":  ["#004687", "#BD9B60"],
    "LAA": ["#BA0021", "#003263", "#C4CED4"],
    "LAD": ["#005A9C", "#EF3E42"],
    "MIA": ["#00A3E0", "#EF3340"],
    "MIL": ["#12284B", "#FFC52F"],
    "MIN": ["#002B5C", "#D31145"],
    "NYM": ["#002D72", "#FF5910"],
    "NYY": ["#0C2340", "#C4CED3"],
    "PHI": ["#E81828", "#002D72"],
    "PIT": ["#27251F", "#FDB827"],
    "SD":  ["#2F241D", "#FFC425"],
    "SEA": ["#0C2C56", "#005C5C", "#C4CED4"],
    "SF":  ["#FD5A1E", "#27251F"],
    "STL": ["#C41E3A", "#0C2340", "#FEDB00"],
    "TB":  ["#092C5C", "#8FBCE6", "#F5D130"],
    "TEX": ["#003278", "#C0111F"],
    "TOR": ["#134A8E", "#E8291C"],
    "WSH": ["#AB0003", "#14225A"],
}

FALLBACK = "#9ca3af"


# --- colour maths ----------------------------------------------------------

def _rgb(h: str) -> tuple[float, float, float]:
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def _lin(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _luminance(h: str) -> float:
    r, g, b = (_lin(c) for c in _rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a: str, b: str = SURFACE) -> float:
    la, lb = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def _oklab(h: str) -> tuple[float, float, float]:
    r, g, b = (_lin(c) for c in _rgb(h))
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l, m, s = (math.copysign(abs(x) ** (1 / 3), x) for x in (l, m, s))
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)


def delta_e(a: str, b: str) -> float:
    return 100 * math.dist(_oklab(a), _oklab(b))


def cvd_delta_e(a: str, b: str) -> float:
    """Distance left once the red-green (OKLab a) axis is removed: what a
    protan or deutan reader still has, lightness and blue-yellow. A proxy for
    simulating the deficiency, and the conservative side of it."""
    (La, _, ba), (Lb, _, bb) = _oklab(a), _oklab(b)
    return 100 * math.hypot(La - Lb, ba - bb)


def _from_oklab(L: float, a: float, b: float) -> str:
    l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    rgb = (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
           -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
           -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)

    def enc(c):
        c = min(1.0, max(0.0, c))
        c = 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
        return round(c * 255)
    return "#" + "".join(f"{enc(c):02X}" for c in rgb)


def _chroma(h: str) -> float:
    _, a, b = _oklab(h)
    return math.hypot(a, b)


def lifted(h: str) -> str:
    """The colour itself if it stands off the surface; otherwise the same hue
    and chroma made lighter, a step at a time, until it does. Red Sox red
    stays red and Braves navy becomes a mid blue, rather than either being
    swapped for a colour the club does not wear."""
    if contrast(h) >= MIN_CONTRAST:
        return h
    L, a, b = _oklab(h)
    # Lightening a navy alone drifts it toward slate grey; hold the chroma
    # at a floor so the hue is still the club's.
    c0 = math.hypot(a, b)
    if 0 < c0 < MIN_CHROMA:
        a, b = a * MIN_CHROMA / c0, b * MIN_CHROMA / c0
    while L < 0.9:
        L += 0.02
        c = _from_oklab(L, a, b)
        if contrast(c) >= MIN_CONTRAST:
            return c
    return FALLBACK


# --- choosing --------------------------------------------------------------

def candidates(team: str) -> list[str]:
    """The club's colours, lifted to be seen, in club order — hues first.
    Black, white and silver carry no identity once lightened (black lifts to
    grey), so they come after every real colour, and count only when the
    club has nothing else."""
    cols = TEAM_COLORS.get(team, [])
    hued = [c for c in cols if _chroma(c) >= 0.04]
    plain = [c for c in cols if _chroma(c) < 0.04 and contrast(c) >= MIN_CONTRAST]
    out = []
    for c in [lifted(c) for c in hued] + plain:
        if c != FALLBACK and c not in out:
            out.append(c)
    return out


def team_color(team: str) -> str:
    v = candidates(team)
    return v[0] if v else FALLBACK


def pair_colors(team_a: str, team_b: str) -> tuple[str, str]:
    """(colour of a, colour of b): a in its first colour, b in the first of
    its own a reader can tell apart from a's."""
    a = team_color(team_a)
    for c in candidates(team_b):
        if delta_e(a, c) >= MIN_PAIR_DE and cvd_delta_e(a, c) >= MIN_PAIR_CVD:
            return a, c
    # Nothing of b's is far enough from a's: b goes neutral grey, which the
    # legend still names.
    return a, FALLBACK
