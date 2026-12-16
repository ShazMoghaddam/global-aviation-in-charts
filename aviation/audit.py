"""Data audit: what each dataset covers, how complete it is, and anything that looks odd.

The audit is built from the processed files only, so it always describes the data the report uses.
It writes data/processed/coverage.csv and data/COVERAGE.md.
"""

from __future__ import annotations

import pandas as pd

from .config import DATA, PROCESSED, STORY_START, load_sources

# A year-on-year change bigger than this in a world total is flagged for a human to check.
# Real shocks (2020) trip it too: the point is that every big move gets looked at and explained.
JUMP_FLAG = 0.35


def _completeness(df: pd.DataFrame, entity: str, real: set[str], last: int) -> float | None:
    """Share of country-years with a value, real countries only.

    Counted from STORY_START, or from the series' first year if it starts later, to its last year.
    """
    if not real:
        return None
    start = max(STORY_START, int(df["year"].min()))
    sub = df[df[entity].isin(real) & df["year"].between(start, last)]
    have = sub.groupby(entity)["year"].nunique().reindex(sorted(real), fill_value=0)
    expected = len(real) * (last - start + 1)
    return round(100 * have.sum() / expected, 1)


def _jumps(series: pd.Series) -> list[str]:
    s = series.sort_index()
    change = s.pct_change()
    flagged = change[change.abs() > JUMP_FLAG]
    return [f"{year}: {pct:+.0%}" for year, pct in flagged.items()]


def build() -> pd.DataFrame:
    countries = pd.read_csv(PROCESSED / "countries.csv")
    real = set(countries.loc[~countries["is_aggregate"], "iso3"])
    rows = []

    wb = pd.read_csv(PROCESSED / "worldbank_indicators.csv")
    for name, sub in wb.groupby("indicator"):
        sub_real = sub[sub["iso3"].isin(real)]
        world = sub[sub["iso3"] == "WLD"].set_index("year")["value"]
        last = int(sub_real["year"].max())
        rows.append(
            {
                "file": "worldbank_indicators.csv",
                "series": name,
                "first_year": int(sub_real["year"].min()),
                "last_year": last,
                "entities": int(sub_real["iso3"].nunique()),
                "complete_pct": _completeness(sub_real, "iso3", real, last),
                "world_last_year": int(world.index.max()) if len(world) else None,
                "flags": "; ".join(_jumps(world)),
            }
        )

    eu = pd.read_csv(PROCESSED / "eurostat_country_passengers.csv")
    for cov, sub in eu.groupby("coverage"):
        reporters = set(sub["geo_code"]) - {c for c in sub["geo_code"] if c.startswith("EU")}
        last = int(sub["year"].max())
        rows.append(
            {
                "file": "eurostat_country_passengers.csv",
                "series": f"passengers_{cov}",
                "first_year": int(sub["year"].min()),
                "last_year": last,
                "entities": len(reporters),
                "complete_pct": _completeness(sub, "geo_code", reporters, last),
                "world_last_year": None,
                "flags": "",
            }
        )

    ap = pd.read_csv(PROCESSED / "eurostat_airport_traffic.csv")
    for col in ("passengers", "flights"):
        sub = ap.dropna(subset=[col])
        rows.append(
            {
                "file": "eurostat_airport_traffic.csv",
                "series": col,
                "first_year": int(sub["year"].min()),
                "last_year": int(sub["year"].max()),
                "entities": int(sub["airport_code"].nunique()),
                "complete_pct": None,
                "world_last_year": None,
                "flags": "",
            }
        )

    eff = pd.read_csv(PROCESSED / "climate_world_efficiency.csv").set_index("year")
    for col in eff.columns:
        s = eff[col].dropna()
        rows.append(
            {
                "file": "climate_world_efficiency.csv",
                "series": col,
                "first_year": int(s.index.min()),
                "last_year": int(s.index.max()),
                "entities": 1,
                "complete_pct": None,
                "world_last_year": int(s.index.max()),
                "flags": "; ".join(_jumps(s)),
            }
        )

    share = pd.read_csv(PROCESSED / "climate_world_co2_share.csv").set_index("year")["share_pct"]
    rows.append(
        {
            "file": "climate_world_co2_share.csv",
            "series": "share_pct",
            "first_year": int(share.index.min()),
            "last_year": int(share.index.max()),
            "entities": 1,
            "complete_pct": None,
            "world_last_year": int(share.index.max()),
            "flags": "; ".join(_jumps(share[share.index >= STORY_START])),
        }
    )

    co2 = pd.read_csv(PROCESSED / "climate_country_co2.csv")
    for (flights, scope), sub in co2.groupby(["flights", "scope"]):
        sub_real = sub[sub["iso3"].isin(real)]
        world = sub[sub["iso3"] == "WLD"].set_index("year")["co2_tonnes"]
        rows.append(
            {
                "file": "climate_country_co2.csv",
                "series": f"co2_{flights}_{scope}",
                "first_year": int(sub["year"].min()),
                "last_year": int(sub["year"].max()),
                "entities": int(sub_real["iso3"].nunique()),
                "complete_pct": None,
                "world_last_year": int(world.index.max()) if len(world) else None,
                "flags": "; ".join(_jumps(world)),
            }
        )

    pop = pd.read_csv(PROCESSED / "population_projections.csv")
    pop_real = pop[pop["iso3"].isin(real)]
    rows.append(
        {
            "file": "population_projections.csv",
            "series": "population (estimates and projections)",
            "first_year": int(pop_real["year"].min()),
            "last_year": int(pop_real["year"].max()),
            "entities": int(pop_real["iso3"].nunique()),
            "complete_pct": None,
            "world_last_year": int(pop[pop["iso3"] == "WLD"]["year"].max()),
            "flags": "",
        }
    )
    out = pd.DataFrame(rows)
    for col in ("first_year", "last_year", "entities", "world_last_year"):
        out[col] = out[col].astype("Int64")
    return out


def _md_cell(value) -> str:
    if (
        value is None
        or value is pd.NA
        or (isinstance(value, float) and pd.isna(value))
        or value == ""
    ):
        return "–"
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def write_markdown(coverage: pd.DataFrame) -> str:
    sources = load_sources()
    lines = [
        "# Data coverage",
        "",
        "Built by `python data/fetch.py` from the processed files. Do not edit by hand.",
        "",
        "**Complete** is the share of country-years with a value, from "
        f"{STORY_START} (or the series' first year, if later) to its last year, counting real "
        "countries only (not regions or income groups). **Flags** are year-on-year moves of "
        f"more than {JUMP_FLAG:.0%} in the world total. Each one is checked and explained in "
        "the report, whether it is a real shock (2020) or a problem in the source.",
        "",
        "| File | Series | From | To | Countries or airports | "
        "Complete (%) | World data to | Flags |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in coverage.itertuples(index=False):
        lines.append(
            "| "
            + " | ".join(
                _md_cell(v)
                for v in (
                    f"`{r.file}`",
                    r.series,
                    r.first_year,
                    r.last_year,
                    r.entities,
                    r.complete_pct,
                    r.world_last_year,
                    r.flags,
                )
            )
            + " |"
        )
    lines += ["", "## Known gaps and caveats", ""]
    for name, info in sources["processed"].items():
        lines.append(f"### `{name}`")
        lines.append("")
        lines.append(
            f"{info['title']}. Source: [{info['provider']}]({info['url']}), {info['licence']}."
        )
        lines.append("")
        for caveat in info.get("caveats", []):
            lines.append(f"- {caveat}")
        lines.append("")
    lines += ["## Not yet included", ""]
    for item in sources.get("pending", []):
        lines.append(f"- **{item['name']}:** {item['status']}")
    lines.append("")
    return "\n".join(lines)


def run() -> pd.DataFrame:
    coverage = build()
    coverage.to_csv(PROCESSED / "coverage.csv", index=False)
    (DATA / "COVERAGE.md").write_text(write_markdown(coverage))
    return coverage
