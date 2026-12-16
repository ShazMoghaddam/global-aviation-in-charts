"""Paths and project-wide settings.

No secrets are needed: every source used in this project is open and needs no API key.
"""

from __future__ import annotations

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RAW = DATA / "raw"
PROCESSED = DATA / "processed"
MANUAL = DATA / "manual"
SOURCES_FILE = DATA / "sources.yaml"

# Every request names the project, so data providers can see who is calling and why.
USER_AGENT = (
    "global-aviation-in-charts/0.1 "
    "(open research project; https://github.com/ShazMoghaddam/global-aviation-in-charts)"
)

# The story starts in 1990 where the data allows. Some sources reach back further (the World Bank
# series start in 1970) and are kept in full, so a chart can show the longer view when it helps.
FIRST_YEAR = 1970
STORY_START = 1990


def load_sources() -> dict:
    """The source register: where each processed file comes from, its licence and its caveats."""
    return yaml.safe_load(SOURCES_FILE.read_text())
