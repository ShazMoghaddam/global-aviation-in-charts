"""The parts every chapter shares: the Chapter record, number formats and template filling."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field

import pandas as pd

PLACEHOLDER = re.compile(r"\{\{\s*([a-z0-9_]+)\s*\}\}")


@dataclass
class Chapter:
    """One chapter's results.

    ``tables`` feed the charts. ``facts`` are the numbers the text quotes, already formatted.
    ``claims`` are statements the text makes in words (``"North America's share fell"``) with
    whether the data supports them. A chapter is only written if every claim holds.
    """

    number: int
    slug: str
    title: str
    tables: dict[str, pd.DataFrame] = field(default_factory=dict)
    facts: dict[str, str] = field(default_factory=dict)
    claims: dict[str, bool] = field(default_factory=dict)

    def claim(self, text: str, holds: bool) -> None:
        self.claims[text] = bool(holds)

    @property
    def stem(self) -> str:
        return f"{self.number:02d}-{self.slug}"

    def failed_claims(self) -> list[str]:
        return [text for text, holds in self.claims.items() if not holds]


def render(template: str, facts: dict[str, str]) -> str:
    """Fill ``{{ name }}`` placeholders. Unknown names fail loudly; unused facts are fine."""
    missing = sorted({m for m in PLACEHOLDER.findall(template) if m not in facts})
    if missing:
        raise KeyError(f"template uses facts that were not computed: {', '.join(missing)}")
    return PLACEHOLDER.sub(lambda m: facts[m.group(1)], template)


# Number formats. Text should read naturally, so numbers are rounded the way a person would say
# them, and the tables keep the full values.


def millions(n: float, digits: int = 0) -> str:
    """4.46e9 -> '4,456 million'; small numbers keep a decimal."""
    return f"{n / 1e6:,.{digits}f} million"


def billions(n: float, digits: int = 1) -> str:
    return f"{n / 1e9:,.{digits}f} billion"


def pct(x: float, digits: int = 0, sign: bool = False) -> str:
    """0.123 -> '12%'. With sign, '+12%' or '−12%' (a true minus sign)."""
    value = x * 100
    text = f"{abs(value):,.{digits}f}%"
    if not sign:
        return text if value >= 0 else f"−{text}"
    return f"+{text}" if value >= 0 else f"−{text}"


def times(x: float, digits: int = 1) -> str:
    """3.37 -> '3.4 times'."""
    return f"{x:,.{digits}f} times"


def ratio_text(x: float) -> str:
    """A growth ratio said in words: 1.19 -> 'up 19%', 0.85 -> 'down 15%'."""
    change = x - 1
    return f"up {pct(change)}" if change >= 0 else f"down {pct(-change)}"


def number(x: float, digits: int = 2) -> str:
    if isinstance(x, float) and math.isnan(x):
        raise ValueError("a fact is missing (NaN)")
    return f"{x:,.{digits}f}"


def year_or_not_yet(year: int | None, last: int) -> str:
    return str(year) if year is not None else f"not yet (by {last})"
