"""Build every chapter and write its tables and text into ``findings/``."""

from __future__ import annotations

import pandas as pd

from ..config import ROOT
from . import (
    airlines,
    climate,
    economy,
    flying,
    head_to_head,
    hubs,
    regions,
    scenarios,
    shocks,
    technology,
)
from .core import Chapter, render

FINDINGS = ROOT / "findings"
TEMPLATES = FINDINGS / "templates"
TABLES = FINDINGS / "tables"

CHAPTERS = [
    flying.build,
    regions.build,
    hubs.build,
    head_to_head.build,
    airlines.build,
    economy.build,
    technology.build,
    climate.build,
    shocks.build,
    scenarios.build,
]


class ClaimError(RuntimeError):
    """The text says something the data no longer supports."""


def build_all() -> list[Chapter]:
    chapters = [build() for build in CHAPTERS]
    failed = [f"chapter {ch.number}: {c}" for ch in chapters for c in ch.failed_claims()]
    if failed:
        raise ClaimError("claims the data does not support:\n" + "\n".join(failed))
    return chapters


def tidy(df: pd.DataFrame) -> pd.DataFrame:
    """Whole numbers without '.0', ratios to 4 decimal places, so the CSVs read cleanly."""
    out = df.copy()
    for col in out.columns:
        s = out[col]
        if pd.api.types.is_float_dtype(s):
            whole = s.dropna()
            if len(whole) and (whole.abs() >= 1000).all() and (whole == whole.round()).all():
                out[col] = s.round().astype("Int64")
            else:
                out[col] = s.round(4)
    return out


def index_page(chapters: list[Chapter]) -> str:
    lines = [
        "# Findings",
        "",
        "What the data says, chapter by chapter. Every number in these pages is computed by",
        "`python findings/build.py` from the processed data, and the build stops if the text",
        "says something the data no longer supports. Each key finding sets out what the data",
        "shows, what it doesn't tell us, why it matters, possible explanations, what we can",
        "conclude and what is uncertain. The tables behind every chart are in",
        "[`tables/`](tables).",
        "",
    ]
    for ch in chapters:
        lines.append(f"- [{ch.number}. {ch.title}]({ch.stem}.md)")
    return "\n".join(lines) + "\n"


def outputs() -> dict:
    """Every file the build writes, as {path: text}. Tests compare these with the files on disk."""
    chapters = build_all()
    files = {FINDINGS / "README.md": index_page(chapters)}
    for ch in chapters:
        template = (TEMPLATES / f"{ch.stem}.md").read_text(encoding="utf-8")
        files[FINDINGS / f"{ch.stem}.md"] = render(template, ch.facts)
        for name, table in ch.tables.items():
            path = TABLES / f"{ch.number:02d}_{name}.csv"
            files[path] = tidy(table).to_csv(index=False, lineterminator="\n")
    return files


def write() -> list:
    files = outputs()
    TABLES.mkdir(parents=True, exist_ok=True)
    for path, text in files.items():
        path.write_text(text, encoding="utf-8")
    return sorted(files)
