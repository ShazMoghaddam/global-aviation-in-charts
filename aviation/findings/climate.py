"""Chapter 8. Climate: emissions growing despite efficiency, and who emits."""

from __future__ import annotations

import pandas as pd

from ..config import PROCESSED
from . import data
from .core import Chapter, number, pct, times
from .regions import join, short_name

FROM, PEAK, LAST_FIRM = 1995, 2019, 2020
OECD_FROM, OECD_LAST = 2019, 2024  # OECD world totals start in 2019; 2025 covers few countries
TOP = 10
MIN_POPULATION = 1e6


def build() -> Chapter:
    ch = Chapter(8, "climate", "Climate")
    f = ch.facts

    # 8.1 Emissions grew while efficiency improved (Our World in Data, to 2020).
    e = pd.read_csv(PROCESSED / "climate_world_efficiency.csv").set_index("year").loc[:LAST_FIRM]
    co2 = e["co2_gt"]
    pkm = e["passenger_km_bn"]
    per = e["co2_g_per_rpk"]
    f["co2_1995"] = number(co2[FROM], 2)
    f["co2_2019"] = number(co2[PEAK], 2)
    f["co2_2020"] = number(co2[2020], 2)
    f["co2_growth"] = pct(co2[PEAK] / co2[FROM] - 1)
    f["pkm_growth"] = times(pkm[PEAK] / pkm[FROM])
    f["per_fall"] = pct(1 - per[PEAK] / per[FROM])
    f["co2_2020_fall"] = pct(1 - co2[2020] / co2[PEAK])
    ch.tables["world_co2"] = e[["co2_gt", "passenger_km_bn", "co2_g_per_rpk"]].reset_index()
    ch.claim(
        "CO2 rose although CO2 per passenger-km fell",
        co2[PEAK] > co2[FROM] and per[PEAK] < per[FROM],
    )
    ch.claim("2019 was the highest CO2 year", co2.idxmax() == PEAK)

    # 8.2 Share of all CO2.
    share = pd.read_csv(PROCESSED / "climate_world_co2_share.csv").set_index("year")["share_pct"]
    ch.tables["share_of_world_co2"] = share.rename_axis("year").reset_index()
    f["share_1970"] = number(share[1970], 1)
    f["share_1995"] = number(share[FROM], 1)
    f["share_2019"] = number(share[PEAK], 1)
    f["share_2020"] = number(share[2020], 1)
    f["share_last"] = number(share[share.index.max()], 1)
    f["share_last_year"] = str(int(share.index.max()))
    f["share_peak_year"] = str(int(share.idxmax()))
    ch.claim("aviation's share peaked in 2019", share.idxmax() == PEAK)
    ch.claim("aviation's share stayed under 3%", share.max() < 3)

    # 8.3 Countries (OECD, flights departing each country and domestic flights).
    o = pd.read_csv(PROCESSED / "climate_country_co2.csv")
    o = o[o["flights"] == "all"]
    countries = data.countries().set_index("iso3")
    world = o[o["iso3"] == "WLD"].pivot(index="year", columns="scope", values="co2_tonnes")
    world_total = world.sum(axis=1)
    by = o[o["iso3"].isin(countries.index)].groupby(["iso3", "year"])["co2_tonnes"].sum().unstack()
    f["oecd_world_2019"] = f"{world_total[OECD_FROM] / 1e6:.0f}"
    f["oecd_world_last"] = f"{world_total[OECD_LAST] / 1e6:.0f}"
    f["oecd_last"] = str(OECD_LAST)
    f["oecd_world_change"] = pct(world_total[OECD_LAST] / world_total[OECD_FROM] - 1, sign=True)
    intl = world["international_departing"]
    dom = world["domestic"]
    f["intl_change"] = pct(intl[OECD_LAST] / intl[OECD_FROM] - 1, sign=True)
    f["dom_change"] = pct(dom[OECD_LAST] / dom[OECD_FROM] - 1, sign=True)
    f["intl_share"] = pct(intl[OECD_LAST] / world_total[OECD_LAST])
    ch.tables["world_by_scope_oecd"] = world.reset_index()
    ch.claim("world aviation CO2 still below 2019", world_total[OECD_LAST] < world_total[OECD_FROM])
    ch.claim(
        "international below 2019, domestic above",
        intl[OECD_LAST] < intl[OECD_FROM] and dom[OECD_LAST] > dom[OECD_FROM],
    )

    top = by[OECD_LAST].dropna().sort_values(ascending=False).head(TOP)
    names = countries["country"].map(short_name).replace({"China (People’s Republic of)": "China"})
    tt = pd.DataFrame(
        {
            "country": names[top.index],
            "co2_mt_2019": by.loc[top.index, OECD_FROM] / 1e6,
            "co2_mt_latest": top / 1e6,
            "share_of_world": top / world_total[OECD_LAST],
            "change_vs_2019": by.loc[top.index, OECD_LAST] / by.loc[top.index, OECD_FROM] - 1,
        }
    )
    ch.tables["top_countries"] = tt.rename_axis("iso3").reset_index()
    f["usa_share"] = pct(tt.loc["USA", "share_of_world"])
    f["chn_share"] = pct(tt.loc["CHN", "share_of_world"])
    f["usa_vs_chn"] = times(tt.loc["USA", "co2_mt_latest"] / tt.loc["CHN", "co2_mt_latest"], 1)
    f["top_list"] = ", ".join(
        f"{r['country']} ({r['co2_mt_latest']:.0f})" for _, r in tt.iterrows()
    )
    f["top_share"] = pct(tt["share_of_world"].sum())
    ch.claim("the US emits the most", top.index[0] == "USA")
    ch.claim("China is second", top.index[1] == "CHN")

    big = by[OECD_FROM].sort_values(ascending=False).head(15).index
    change = (by.loc[big, OECD_LAST] / by.loc[big, OECD_FROM] - 1).sort_values()
    ch.tables["change_biggest_15"] = (
        pd.DataFrame({"country": names[change.index], "change_vs_2019": change})
        .rename_axis("iso3")
        .reset_index()
    )
    f["change_n"] = "15"
    f["change_down"] = join(
        [f"{names[i]} ({pct(v, sign=True)})" for i, v in change.head(4).items()], keep_order=True
    )
    up = change[change > 0].sort_values(ascending=False)
    f["change_up"] = join(
        [f"{names[i]} ({pct(v, sign=True)})" for i, v in up.items()], keep_order=True
    )
    ch.claim("Russia fell most", change.index[0] == "RUS")
    ch.claim("India grew most", up.index[0] == "IND")

    pop = data.indicator("population")
    per_person = (by[OECD_LAST] / pop[OECD_LAST]).dropna()
    per_person = per_person[pop.loc[per_person.index, OECD_LAST] >= MIN_POPULATION].sort_values(
        ascending=False
    )
    ch.tables["per_person"] = (
        pd.DataFrame({"country": names[per_person.index], "tonnes_per_person": per_person})
        .rename_axis("iso3")
        .reset_index()
    )
    f["pp_top"] = join(
        [f"{names[i]} ({v:.1f} tonnes)" for i, v in per_person.head(4).items()], keep_order=True
    )
    f["pp_usa"] = number(per_person["USA"], 2)
    f["pp_chn"] = number(per_person["CHN"], 2)
    f["pp_ind"] = number(per_person["IND"], 3)
    f["pp_world"] = number(
        world_total[OECD_LAST]
        / data.indicator("population", aggregates=True).loc["WLD", OECD_LAST],
        2,
    )
    f["pp_usa_vs_ind"] = f"{per_person['USA'] / per_person['IND']:.0f}"
    pax = data.indicator("air_passengers")
    pax_year = int(pax.loc[["USA", "IND"]].dropna(axis=1).columns.max())
    pax_ratio = (pax.loc["USA", pax_year] / pop.loc["USA", pax_year]) / (
        pax.loc["IND", pax_year] / pop.loc["IND", pax_year]
    )
    f["pax_usa_vs_ind"] = f"{pax_ratio:.0f}"
    f["pax_ratio_year"] = str(pax_year)
    gap = per_person["USA"] / per_person["IND"]
    ch.claim("the CO2 gap is larger than the flying gap", gap > pax_ratio)
    ch.claim(
        "hub states lead per person", set(per_person.index[:4]) == {"QAT", "ARE", "SGP", "HKG"}
    )
    return ch
