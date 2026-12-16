"""Loading the processed data for the findings, and the shared methods the chapters use.

The World Bank passenger series (from ICAO) counts passengers carried by the airlines registered
in each country. Two things follow, and every chapter respects them:

1. It measures where airlines are based, not how much a country's people fly. Ireland (Ryanair)
   and the Gulf hubs look huge; countries served mainly by foreign airlines look tiny. So the
   series is used for the world, regions, income groups and large home markets, never to rank
   small countries by how much their people fly.
2. Countries start and stop reporting, and some series have one-year breaks (Indonesia and
   Mexico double in 2010, Japan jumps and falls back). Totals that simply add up the countries
   would mistake those breaks for growth. So growth is measured with a chain index (see
   :func:`chain_index`).
"""

from __future__ import annotations

from functools import cache

import pandas as pd

from ..config import PROCESSED

# Years when very large real moves happened (COVID and the recovery). Outside these years a
# country moving by more than BREAK_LIMIT in a year is treated as a break in its series.
FREE_YEARS = frozenset({2020, 2021, 2022, 2023})
BREAK_LIMIT = 0.5

# Continents follow the UN M49 geographic regions (https://unstats.un.org/unsd/methodology/m49/),
# built from World Bank regions plus the countries that sit on the other side of a continent line.
# The Americas are split at Panama: Central America and the Caribbean count as North America.
_OCEANIA = set(
    "ASM AUS FJI FSM GUM KIR MHL MNP NCL NRU NZL PLW PNG PYF SLB TON TUV VUT WSM".split()
)
_ECA_IN_ASIA = set("ARM AZE CYP GEO KAZ KGZ TJK TKM TUR UZB".split())
_MENA_IN_AFRICA = set("DJI DZA EGY LBY MAR TUN".split())
_SOUTH_AMERICA = set("ARG BOL BRA CHL COL ECU GUY PER PRY SUR URY VEN".split())

REGION_CONTINENT = {
    "East Asia & Pacific": "Asia",
    "Europe & Central Asia": "Europe",
    "Middle East, North Africa, Afghanistan & Pakistan": "Asia",
    "Latin America & Caribbean": "North America",
    "North America": "North America",
    "South Asia": "Asia",
    "Sub-Saharan Africa": "Africa",
}

# Short names for charts and text, in the order the report shows the regions.
REGION_SHORT = {
    "East Asia & Pacific": "East Asia & Pacific",
    "Europe & Central Asia": "Europe & Central Asia",
    "North America": "North America",
    "Latin America & Caribbean": "Latin America & Caribbean",
    "Middle East, North Africa, Afghanistan & Pakistan": "Middle East & North Africa",
    "South Asia": "South Asia",
    "Sub-Saharan Africa": "Sub-Saharan Africa",
}

INCOME_ORDER = ["High income", "Upper middle income", "Lower middle income", "Low income"]


def continent(iso3: str, region: str) -> str:
    if iso3 == "MLT":
        return "Europe"  # Malta is in the World Bank's Middle East region
    if iso3 == "GRL":
        return "North America"
    if iso3 in _OCEANIA:
        return "Oceania"
    if iso3 in _ECA_IN_ASIA:
        return "Asia"
    if iso3 in _MENA_IN_AFRICA:
        return "Africa"
    if iso3 in _SOUTH_AMERICA:
        return "South America"
    return REGION_CONTINENT[region]


@cache
def countries() -> pd.DataFrame:
    """Countries only (no aggregates), with short region names and continents."""
    c = pd.read_csv(PROCESSED / "countries.csv")
    c = c[~c["is_aggregate"]].copy()
    c["continent"] = [continent(i, r) for i, r in zip(c["iso3"], c["region"], strict=True)]
    c["region"] = c["region"].map(REGION_SHORT)
    return c[["iso3", "country", "region", "continent", "income_group"]].reset_index(drop=True)


@cache
def _indicators() -> pd.DataFrame:
    return pd.read_csv(PROCESSED / "worldbank_indicators.csv")


def indicator(name: str, aggregates: bool = False) -> pd.DataFrame:
    """One World Bank indicator as a wide table: one row per country, one column per year."""
    d = _indicators()
    d = d[d["indicator"] == name]
    wide = d.pivot(index="iso3", columns="year", values="value")
    if not aggregates:
        wide = wide[wide.index.isin(countries()["iso3"])]
    return wide


def chain_index(panel: pd.DataFrame) -> tuple[pd.Series, pd.DataFrame]:
    """Growth of a group of countries that is not fooled by gaps and breaks in the series.

    For each pair of years, growth is measured only across the countries that report in both,
    then the yearly growth rates are chained together (first year = 1). Outside FREE_YEARS, a
    country moving by more than BREAK_LIMIT in one year is left out of that one link, because
    a real change that size in a normal year is very rare and a reporting break is common.

    Returns the index and the links that were left out (iso3, year, ratio), so they can be shown.
    """
    years = sorted(panel.columns)
    index = {years[0]: 1.0}
    left_out = []
    for a, b in zip(years, years[1:], strict=False):
        both = panel[[a, b]].dropna()
        both = both[(both[a] > 0) & (both[b] > 0)]
        ratio = both[b] / both[a]
        if b not in FREE_YEARS:
            breaks = (ratio > 1 + BREAK_LIMIT) | (ratio < 1 / (1 + BREAK_LIMIT))
            left_out += [(i, b, round(r, 3)) for i, r in ratio[breaks].items()]
            both = both[~breaks]
        index[b] = index[a] * both[b].sum() / both[a].sum() if len(both) else float("nan")
    return pd.Series(index, name="index"), pd.DataFrame(left_out, columns=["iso3", "year", "ratio"])


def group_index(panel: pd.DataFrame, groups: pd.Series) -> pd.DataFrame:
    """A chain index per group (``groups`` maps iso3 to a group name). Rows are years."""
    out = {}
    for name in groups.dropna().unique():
        members = groups[groups == name].index
        out[name] = chain_index(panel[panel.index.isin(members)])[0]
    return pd.DataFrame(out)


def balanced(panel: pd.DataFrame, years: list[int]) -> pd.DataFrame:
    """Only countries reporting in every one of ``years``, so shares compare like with like."""
    sub = panel[years].dropna()
    return sub[(sub > 0).all(axis=1)]


def first_year_back(index: pd.Series, base_year: int) -> int | None:
    """The first year after ``base_year`` when the index is back at or above its base level."""
    base = index[base_year]
    later = index[(index.index > base_year) & (index >= base)]
    return int(later.index[0]) if len(later) else None


@cache
def hubs() -> pd.DataFrame:
    return pd.read_csv(PROCESSED / "hubs.csv")


@cache
def hub_monthly() -> pd.DataFrame:
    m = pd.read_csv(PROCESSED / "hub_traffic_monthly.csv")
    m["year"] = m["month"].str[:4].astype(int)
    m["month_number"] = m["month"].str[5:7].astype(int)
    return m


@cache
def eurostat_airports() -> pd.DataFrame:
    return pd.read_csv(PROCESSED / "eurostat_airport_traffic.csv")


@cache
def eurostat_countries() -> pd.DataFrame:
    e = pd.read_csv(PROCESSED / "eurostat_country_passengers.csv")
    return e[e["coverage"] == "total"]


@cache
def passenger_km() -> pd.Series:
    """World passenger-km (Our World in Data, from ICAO-based estimates), a clean growth check."""
    e = pd.read_csv(PROCESSED / "climate_world_efficiency.csv")
    return e.set_index("year")["passenger_km_bn"]
