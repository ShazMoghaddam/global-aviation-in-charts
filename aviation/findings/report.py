"""Build every chapter and write its tables and text into ``findings/``."""

from __future__ import annotations

import math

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


SIGNIFICANT = 6


def significant(x: float, digits: int = SIGNIFICANT) -> float:
    """Round to a number of significant figures (1234567.8 -> 1234570.0 at 6)."""
    if pd.isna(x) or x == 0:
        return x
    return round(x, digits - 1 - math.floor(math.log10(abs(x))))


def tidy(df: pd.DataFrame) -> pd.DataFrame:
    """Readable CSVs that are the same on every computer.

    Whole numbers lose their '.0'. Other numbers keep 6 significant figures: far more than any
    chart needs, and few enough that tiny floating-point differences between machines (an
    Apple chip against an Intel one, say) never change a file.
    """
    out = df.copy()
    for col in out.columns:
        s = out[col]
        if pd.api.types.is_float_dtype(s):
            rounded = s.map(significant)
            values = rounded.dropna()
            if len(values) and (values.abs() >= 1000).all() and (values == values.round()).all():
                out[col] = rounded.round().astype("Int64")
            else:
                out[col] = rounded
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
