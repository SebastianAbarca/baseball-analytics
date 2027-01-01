"""
app.py — Dash application entry point.

Run with:
    python baseball_construction/dashboard/app.py

Or with auto-reload:
    python baseball_construction/dashboard/app.py --debug
"""

from __future__ import annotations

import logging
import os
import sys
from pathlib import Path

import dash
import dash_bootstrap_components as dbc

# Ensure modules are on the path — and this directory too. `python app.py`
# puts it there implicitly; gunicorn loading `dashboard.app:server` (the
# Dockerfile CMD) does not, so the image could never import `layout` and died
# on boot until this line existed.
_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_ROOT / "modules"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import layout
import callbacks  # registers all @callback decorators

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s  %(name)s  %(message)s",
)

# ---------------------------------------------------------------------------
# App init
# ---------------------------------------------------------------------------

_DESCRIPTION = ("How every MLB roster since 2015 is built, read from pitch-level "
                "Statcast: what each team is made of, what each player does, "
                "and who plays like whom.")

# Link previews need an absolute image URL. The screenshot is SD 2025 on the
# Identity tab, taken at 1200x630 from the live site.
_SITE_URL = os.environ.get("SITE_URL",
                           "https://baseball-construction-production.up.railway.app")
_PREVIEW_IMAGE = f"{_SITE_URL}/assets/og-image.png"

app = dash.Dash(
    __name__,
    external_stylesheets=[
        dbc.themes.DARKLY,
        dbc.icons.BOOTSTRAP,
    ],
    title="Baseball Construction",
    suppress_callback_exceptions=True,
    # What a pasted link shows in a chat or a feed. Without these it shows a
    # bare URL.
    meta_tags=[
        {"name": "viewport", "content": "width=device-width, initial-scale=1"},
        {"name": "description", "content": _DESCRIPTION},
        {"property": "og:type", "content": "website"},
        {"property": "og:title", "content": "Baseball Construction"},
        {"property": "og:description", "content": _DESCRIPTION},
        {"property": "og:image", "content": _PREVIEW_IMAGE},
        {"property": "og:image:width", "content": "1200"},
        {"property": "og:image:height", "content": "630"},
        {"name": "twitter:card", "content": "summary_large_image"},
        {"name": "twitter:image", "content": _PREVIEW_IMAGE},
        {"name": "twitter:title", "content": "Baseball Construction"},
        {"name": "twitter:description", "content": _DESCRIPTION},
    ],
)

# A function, not a tree: built per page load, so the default season and the
# season pickers follow what is published rather than what was there at boot.
app.layout = layout.full_layout

server = app.server   # for WSGI deployment (gunicorn, etc.)

# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import os
    debug = "--debug" in sys.argv
    app.run(debug=debug, port=int(os.environ.get("PORT", 8050)))
