"""Chapter 1. Flying for everyone? Passengers against population and income."""

from __future__ import annotations

import math

import pandas as pd

from . import data
from .core import Chapter, number, pct, times

FROM, PEAK, LATEST = 1995, 2019, 2023

# Eurostat uses two-letter codes (with EL for Greece and UK for the United Kingdom).
EUROSTAT_ISO3 = {
    "IE": "IRL", "UK": "GBR", "DE": "DEU", "FR": "FRA", "ES": "ESP", "IT": "ITA", "NL": "NLD",
    "AT": "AUT", "HU": "HUN", "EE": "EST", "LT": "LTU", "LV": "LVA", "PL": "POL", "SE": "SWE",
}  # fmt: skip

BIG_MARKETS = ["USA", "CHN", "IND", "BRA", "IDN", "NGA"]


def build() -> Chapter:
    ch = Chapter(1, "flying-for-everyone", "Flying for everyone?")
    pax = data.indicator("air_passengers")
    pop = data.indicator("population")
    gdp = data.indicator("gdp_per_person_ppp_2021", aggregates=True)
    world_pax = data.indicator("air_passengers", aggregates=True).loc["WLD"]
    world_pop = data.indicator("population", aggregates=True).loc["WLD"]

    # World: levels as reported, growth from the chain index (immune to reporting gaps).
    index, left_out = data.chain_index(pax)
    pkm = data.passenger_km()
    world = pd.DataFrame(
        {
            "passengers": world_pax,
            "population": world_pop,
            "passengers_per_person": world_pax / world_pop,
            "growth_index": index,
            "gdp_per_person_ppp_2021": gdp.loc["WLD"],
            "passenger_km_bn": pkm,
        }
    ).loc[1970:LATEST]
    world.index.name = "year"
    ch.tables["world"] = world.reset_index()
    ch.tables["series_breaks_left_out"] = left_out.merge(
        data.countries()[["iso3", "country"]], on="iso3"
    )

    growth = index[PEAK] / index[FROM]
    pop_growth = world_pop[PEAK] / world_pop[FROM]
    per_person_growth = growth / pop_growth
    income_growth = gdp.loc["WLD", PEAK] / gdp.loc["WLD", FROM]
    elasticity = math.log(per_person_growth) / math.log(income_growth)
    pkm_growth = pkm[PEAK] / pkm[FROM]

    f = ch.facts
    f["world_pax_1995"] = f"{world_pax[FROM] / 1e9:.1f} billion"
    f["world_pax_2019"] = f"{world_pax[PEAK] / 1e9:.1f} billion"
    f["world_pax_2023"] = f"{world_pax[LATEST] / 1e9:.1f} billion"
    f["world_pp_1995"] = number(world_pax[FROM] / world_pop[FROM])
    f["world_pp_2019"] = number(world_pax[PEAK] / world_pop[PEAK])
    f["world_pp_2023"] = number(world_pax[LATEST] / world_pop[LATEST])
    f["world_growth"] = times(growth)
    f["world_growth_raw"] = times(world_pax[PEAK] / world_pax[FROM])
    f["pop_growth"] = pct(pop_growth - 1)
    f["per_person_growth"] = times(per_person_growth)
    f["income_growth"] = pct(income_growth - 1)
    f["elasticity"] = number(elasticity, 1)
    f["pkm_growth"] = times(pkm_growth)
    f["breaks_left_out"] = str(int((left_out["year"] >= FROM).sum()))
    f["latest_below_peak"] = pct(1 - index[LATEST] / index[PEAK])
    ch.claim("flying per person more than doubled 1995-2019", per_person_growth > 2)
    ch.claim("flying per person grew faster than income", elasticity > 1)
    ch.claim("passenger-km grew faster than passengers", pkm_growth > growth)
    ch.claim("2023 still below 2019", index[LATEST] < index[PEAK])

    # Income groups (today's World Bank classification, applied to every year).
    c = data.countries().set_index("iso3")
    groups = c["income_group"].dropna()
    rows = []
    for group in data.INCOME_ORDER:
        members = groups[groups == group].index
        p = pax[pax.index.isin(members)].sum()
        n = pop[pop.index.isin(members)].sum()
        for year in range(FROM, LATEST + 1):
            rows.append(
                {"income_group": group, "year": year, "passengers_per_person": p[year] / n[year]}
            )
    income = pd.DataFrame(rows)
    ch.tables["income_groups"] = income
    by = income.pivot(index="year", columns="income_group", values="passengers_per_person")
    group_index = data.group_index(pax, groups)
    group_pop = {g: pop[pop.index.isin(groups[groups == g].index)].sum() for g in data.INCOME_ORDER}
    pp_growth = {
        g: (group_index[g][PEAK] / group_index[g][FROM]) / (group_pop[g][PEAK] / group_pop[g][FROM])
        for g in data.INCOME_ORDER
    }
    f["high_pp_2019"] = number(by.loc[PEAK, "High income"], 1)
    f["upper_pp_2019"] = number(by.loc[PEAK, "Upper middle income"])
    f["lower_pp_2019"] = number(by.loc[PEAK, "Lower middle income"])
    f["low_pp_2019"] = number(by.loc[PEAK, "Low income"])
    f["high_vs_lower"] = f"{by.loc[PEAK, 'High income'] / by.loc[PEAK, 'Lower middle income']:.0f}"
    f["high_vs_low"] = f"{by.loc[PEAK, 'High income'] / by.loc[PEAK, 'Low income']:.0f}"
    f["upper_pp_growth"] = times(pp_growth["Upper middle income"])
    f["high_pp_growth"] = times(pp_growth["High income"])
    f["lower_pp_growth"] = times(pp_growth["Lower middle income"])
    f["high_share_pop_2019"] = pct(group_pop["High income"][PEAK] / world_pop[PEAK])
    high_pax = pax[pax.index.isin(groups[groups == "High income"].index)].sum()[PEAK]
    f["high_share_pax_2019"] = pct(high_pax / world_pax[PEAK])
    ch.claim(
        "upper-middle income grew fastest per person",
        pp_growth["Upper middle income"] == max(pp_growth.values()),
    )
    ch.claim(
        "high income flies over 20 times as much as lower-middle",
        by.loc[PEAK, "High income"] / by.loc[PEAK, "Lower middle income"] > 20,
    )

    # Big home markets, where airline registration and where people live mostly line up.
    big = []
    for iso in BIG_MARKETS:
        for year in range(FROM, LATEST + 1):
            if year in pax.columns and not math.isnan(pax.loc[iso, year]):
                big.append(
                    {
                        "iso3": iso,
                        "country": c.loc[iso, "country"],
                        "year": year,
                        "passengers": pax.loc[iso, year],
                        "passengers_per_person": pax.loc[iso, year] / pop.loc[iso, year],
                    }
                )
    big = pd.DataFrame(big)
    ch.tables["big_markets"] = big
    bp = big.pivot(index="year", columns="iso3", values="passengers_per_person")
    for iso in ["CHN", "IND", "USA", "BRA", "NGA"]:
        f[f"{iso.lower()}_pp_1995"] = number(bp.loc[FROM, iso], 3 if bp.loc[FROM, iso] < 0.1 else 2)
        f[f"{iso.lower()}_pp_2019"] = number(bp.loc[PEAK, iso])
    f["chn_vs_usa_2019"] = pct(bp.loc[PEAK, "CHN"] / bp.loc[PEAK, "USA"])
    f["chn_pp_growth"] = times(bp.loc[PEAK, "CHN"] / bp.loc[FROM, "CHN"], 0)
    f["ind_pp_growth"] = times(bp.loc[PEAK, "IND"] / bp.loc[FROM, "IND"], 0)
    ch.claim("China per person grew over ten times", bp.loc[PEAK, "CHN"] / bp.loc[FROM, "CHN"] > 10)
    ch.claim("US still flies more per person than China", bp.loc[PEAK, "USA"] > bp.loc[PEAK, "CHN"])

    # Where the airline is based versus where the passengers fly from: Europe has both.
    euro = data.eurostat_countries()
    euro = euro[euro["geo_code"].isin(EUROSTAT_ISO3) & (euro["year"] == PEAK)].copy()
    euro["iso3"] = euro["geo_code"].map(EUROSTAT_ISO3)
    rows = []
    for _, r in euro.iterrows():
        rows.append(
            {
                "iso3": r["iso3"],
                "country": c.loc[r["iso3"], "country"],
                "airline_passengers_per_person": pax.loc[r["iso3"], PEAK] / pop.loc[r["iso3"], PEAK]
                if not math.isnan(pax.loc[r["iso3"], PEAK])
                else float("nan"),
                "airport_passengers_per_person": r["passengers"] / pop.loc[r["iso3"], PEAK],
            }
        )
    reg = pd.DataFrame(rows).sort_values("airline_passengers_per_person", ascending=False)
    ch.tables["airline_base_vs_airports_2019"] = reg
    r = reg.set_index("iso3")
    f["irl_airline_pp"] = number(r.loc["IRL", "airline_passengers_per_person"], 0)
    f["irl_airport_pp"] = number(r.loc["IRL", "airport_passengers_per_person"], 1)
    est = r.loc["EST", "airline_passengers_per_person"]
    f["est_airline_pp"] = "almost zero" if est < 0.01 else number(est, 2)
    f["est_airport_pp"] = number(r.loc["EST", "airport_passengers_per_person"], 1)
    f["hun_airline_pp"] = number(r.loc["HUN", "airline_passengers_per_person"], 1)
    f["hun_airport_pp"] = number(r.loc["HUN", "airport_passengers_per_person"], 1)
    qat = pax.loc["QAT", PEAK] / pop.loc["QAT", PEAK]
    f["qat_airline_pp"] = number(qat, 0)
    ch.claim(
        "Ireland's airline figure is far above its airport figure",
        r.loc["IRL", "airline_passengers_per_person"]
        > 3 * r.loc["IRL", "airport_passengers_per_person"],
    )
    ch.claim(
        "Estonia's airline figure is far below its airport figure",
        r.loc["EST", "airline_passengers_per_person"]
        < r.loc["EST", "airport_passengers_per_person"] / 10,
    )
    return ch
