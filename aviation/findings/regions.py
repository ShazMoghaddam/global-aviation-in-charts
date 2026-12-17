"""Chapter 2. Where the world flies: the shift towards Asia, the Gulf and Türkiye."""

from __future__ import annotations

import pandas as pd

from . import data
from .core import Chapter, pct, times

FROM, PEAK, LATEST = 1995, 2019, 2023
SHARE_YEARS = [FROM, PEAK, LATEST]
TOP = 10


def build() -> Chapter:
    ch = Chapter(2, "where-the-world-flies", "Where the world flies")
    pax = data.indicator("air_passengers")
    c = data.countries().set_index("iso3")
    f = ch.facts

    # Shares: only countries that report in all three years, so the shares compare like with like.
    panel = data.balanced(pax, SHARE_YEARS)
    by_region = panel.groupby(c["region"]).sum()
    shares = by_region / by_region.sum()
    table = shares.reset_index().melt(id_vars="region", var_name="year", value_name="share")
    ch.tables["regional_shares"] = table.sort_values(["year", "region"])
    coverage = panel.sum() / pax[SHARE_YEARS].sum()
    f["share_countries"] = str(len(panel))
    f["share_coverage"] = pct(coverage.min())
    left_out = pax[SHARE_YEARS][~pax.index.isin(panel.index)].max(axis=1).dropna()
    biggest = left_out.sort_values(ascending=False).index[0]
    f["share_biggest_left_out"] = short_name(c.loc[biggest, "country"])

    def share(region: str, year: int) -> str:
        value = shares.loc[region, year]
        return pct(value, digits=1 if value < 0.1 else 0)

    for key, region in [
        ("na", "North America"),
        ("eap", "East Asia & Pacific"),
        ("eca", "Europe & Central Asia"),
        ("mena", "Middle East & North Africa"),
        ("sa", "South Asia"),
        ("ssa", "Sub-Saharan Africa"),
        ("lac", "Latin America & Caribbean"),
    ]:
        for year in SHARE_YEARS:
            f[f"{key}_share_{year}"] = share(region, year)

    ch.claim(
        "North America's share fell 1995-2019",
        shares.loc["North America", PEAK] < shares.loc["North America", FROM],
    )
    ch.claim(
        "East Asia & Pacific overtook North America",
        shares.loc["East Asia & Pacific", PEAK] > shares.loc["North America", PEAK],
    )
    ch.claim(
        "East Asia & Pacific is the largest region in 2019",
        shares[PEAK].idxmax() == "East Asia & Pacific",
    )
    ch.claim(
        "South Asia's share at least doubled",
        shares.loc["South Asia", PEAK] >= 2 * shares.loc["South Asia", FROM],
    )
    ch.claim("Sub-Saharan Africa stays under 2%", (shares.loc["Sub-Saharan Africa"] < 0.02).all())

    # Growth by region from the chain index (immune to reporting gaps).
    index = data.group_index(pax, c["region"])
    growth = (index.loc[PEAK] / index.loc[FROM]).sort_values(ascending=False)
    ch.tables["regional_growth_index"] = (
        (index.loc[FROM:LATEST] / index.loc[FROM]).rename_axis("year").reset_index()
    )
    f["fastest_region"] = growth.index[0]
    f["fastest_growth"] = times(growth.iloc[0])
    f["slowest_region"] = growth.index[-1]
    f["slowest_growth"] = times(growth.iloc[-1])
    f["eap_growth"] = times(growth["East Asia & Pacific"])
    f["mena_growth"] = times(growth["Middle East & North Africa"])
    f["eca_growth"] = times(growth["Europe & Central Asia"])
    f["ssa_growth"] = times(growth["Sub-Saharan Africa"])
    world, _ = data.chain_index(pax)
    world_growth = world[PEAK] / world[FROM]
    f["world_growth"] = times(world_growth)
    ch.claim(
        "Sub-Saharan Africa grew faster than the world", growth["Sub-Saharan Africa"] > world_growth
    )
    ch.claim("South Asia grew fastest", growth.index[0] == "South Asia")
    ch.claim("North America grew slowest", growth.index[-1] == "North America")

    # The airline nations: whose airlines carry the most passengers.
    rows = []
    for year in SHARE_YEARS:
        top = pax[year].dropna().sort_values(ascending=False).head(TOP)
        for rank, (iso, value) in enumerate(top.items(), start=1):
            rows.append(
                {
                    "year": year,
                    "rank": rank,
                    "iso3": iso,
                    "country": c.loc[iso, "country"],
                    "passengers": value,
                }
            )
    ranks = pd.DataFrame(rows)
    ch.tables["top_airline_countries"] = ranks
    r = ranks.pivot(index="iso3", columns="year", values="rank")
    china_1995 = int(r.loc["CHN", FROM])
    f["china_rank_1995"] = ordinal(china_1995)
    f["china_rank_2019"] = ordinal(int(r.loc["CHN", PEAK]))
    f["china_pax_1995"] = f"{pax.loc['CHN', FROM] / 1e6:.0f} million"
    f["china_pax_2019"] = f"{pax.loc['CHN', PEAK] / 1e6:.0f} million"
    f["usa_pax_2019"] = f"{pax.loc['USA', PEAK] / 1e6:.0f} million"
    joined = [i for i in r.index if pd.isna(r.loc[i, FROM]) and pd.notna(r.loc[i, PEAK])]
    dropped = [i for i in r.index if pd.notna(r.loc[i, FROM]) and pd.isna(r.loc[i, PEAK])]
    f["new_in_top_2019"] = join([short_name(c.loc[i, "country"]) for i in joined])
    f["dropped_from_top_2019"] = join([short_name(c.loc[i, "country"]) for i in dropped])
    f["tur_rank_2023"] = ordinal(int(r.loc["TUR", LATEST]))
    f["tur_pax_1995"] = f"{pax.loc['TUR', FROM] / 1e6:.0f} million"
    f["tur_pax_2023"] = f"{pax.loc['TUR', LATEST] / 1e6:.0f} million"
    ch.claim("China was second in 2019", r.loc["CHN", PEAK] == 2)
    ch.claim(
        "Ireland and Türkiye are in the 2019 top ten",
        {"IRL", "TUR"} <= set(r[r[PEAK].notna()].index),
    )
    return ch


def short_name(country: str) -> str:
    """World Bank names as people say them."""
    return (
        country.replace("Russian Federation", "Russia")
        .replace("Turkiye", "Türkiye")
        .replace(", Rep.", "")
        .replace(" SAR, China", "")
    )


def ordinal(n: int) -> str:
    return {1: "first", 2: "second", 3: "third", 4: "fourth", 5: "fifth", 6: "sixth",
            7: "seventh", 8: "eighth", 9: "ninth", 10: "tenth"}.get(n, f"{n}th")  # fmt: skip


def join(items: list[str], keep_order: bool = False) -> str:
    """'a, b and c'. Sorted alphabetically unless the order carries meaning."""
    items = list(items) if keep_order else sorted(items)
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " and " + items[-1]
