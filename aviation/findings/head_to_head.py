"""Chapter 4. Head to head: continents, countries, and airports in the same country."""

from __future__ import annotations

import pandas as pd

from . import data
from .core import Chapter, number, pct, times
from .regions import join

FROM, PEAK, LATEST = 1995, 2019, 2023
EUROPE_LATEST = 2025
BIG_EUROPE = 12  # the biggest European markets by 2019 airport passengers

# Airports in the same country, from Eurostat (ICAO codes), compared with 2019.
PAIRS = [
    ("Paris", "LFPG", "Charles de Gaulle", "LFPO", "Orly"),
    ("Germany", "EDDF", "Frankfurt", "EDDM", "Munich"),
    ("Spain", "LEMD", "Madrid", "LEBL", "Barcelona"),
    ("Italy", "LIRF", "Rome Fiumicino", "LIMC", "Milan Malpensa"),
]


def build() -> Chapter:
    ch = Chapter(4, "head-to-head", "Head to head")
    f = ch.facts
    pax = data.indicator("air_passengers")
    pop = data.indicator("population")
    c = data.countries().set_index("iso3")

    # 4.1 Continents. Per person uses only the population of countries that report that year.
    rows = []
    for year in range(FROM, LATEST + 1):
        reporting = pax[year].dropna().index
        p = pax.loc[reporting, year].groupby(c["continent"]).sum()
        n = pop.loc[reporting, year].groupby(c["continent"]).sum()
        for cont in p.index:
            rows.append(
                {"continent": cont, "year": year, "passengers_per_person": p[cont] / n[cont]}
            )
    conts = pd.DataFrame(rows)
    ch.tables["continents_per_person"] = conts
    pp = conts.pivot(index="year", columns="continent", values="passengers_per_person")
    index = data.group_index(pax, c["continent"])
    growth = (index.loc[PEAK] / index.loc[FROM]).sort_values(ascending=False)
    ch.tables["continents_growth_index"] = (
        (index.loc[FROM:LATEST] / index.loc[FROM]).rename_axis("year").reset_index()
    )
    for key, cont in [
        ("af", "Africa"),
        ("as", "Asia"),
        ("eu", "Europe"),
        ("na", "North America"),
        ("sa", "South America"),
        ("oc", "Oceania"),
    ]:
        f[f"{key}_pp_2019"] = number(pp.loc[PEAK, cont], 2)
        f[f"{key}_growth"] = times(growth[cont])
    reporting = pax[PEAK].dropna().index
    asia_africa_pop = pop.loc[reporting, PEAK].groupby(c["continent"]).sum()[["Asia", "Africa"]]
    extra = (asia_africa_pop * (pp.loc[PEAK, "Europe"] - pp.loc[PEAK, ["Asia", "Africa"]])).sum()
    world = pax[PEAK].sum()
    f["like_europe_multiple"] = times((world + extra) / world)
    ch.claim("Asia and Africa flying like Europe would more than double the world", extra > world)
    f["na_vs_af"] = f"{pp.loc[PEAK, 'North America'] / pp.loc[PEAK, 'Africa']:.0f}"
    f["eu_vs_as"] = f"{pp.loc[PEAK, 'Europe'] / pp.loc[PEAK, 'Asia']:.1f}"
    f["eu_vs_as_1995"] = f"{pp.loc[FROM, 'Europe'] / pp.loc[FROM, 'Asia']:.1f}"
    ch.claim("Asia grew fastest of the continents", growth.index[0] == "Asia")
    ch.claim("North America grew slowest of the continents", growth.index[-1] == "North America")
    ch.claim("Oceania flies most per person", pp.loc[PEAK].idxmax() == "Oceania")
    ch.claim("Africa flies least per person", pp.loc[PEAK].idxmin() == "Africa")
    ch.claim(
        "Europe-Asia gap narrowed",
        pp.loc[PEAK, "Europe"] / pp.loc[PEAK, "Asia"]
        < pp.loc[FROM, "Europe"] / pp.loc[FROM, "Asia"],
    )

    # 4.2 China against the US, India against China.
    rows = [
        {
            "year": y,
            "china_vs_us": pax.loc["CHN", y] / pax.loc["USA", y],
            "india_vs_china": pax.loc["IND", y] / pax.loc["CHN", y],
        }
        for y in range(FROM, LATEST + 1)
    ]
    pairs = pd.DataFrame(rows).set_index("year")
    ch.tables["china_us_india"] = pairs.reset_index()
    for y in [FROM, 2005, PEAK, LATEST]:
        f[f"chn_us_{y}"] = pct(pairs.loc[y, "china_vs_us"])
        f[f"ind_chn_{y}"] = pct(pairs.loc[y, "india_vs_china"])
    f["ind_pop_vs_chn"] = pct(pop.loc["IND", PEAK] / pop.loc["CHN", PEAK])
    ch.claim(
        "China caught up with the US 1995-2019",
        pairs.loc[PEAK, "china_vs_us"] > 5 * pairs.loc[FROM, "china_vs_us"],
    )
    ch.claim(
        "China fell back against the US 2019-2023",
        pairs.loc[LATEST, "china_vs_us"] < pairs.loc[PEAK, "china_vs_us"],
    )
    ch.claim(
        "India did not gain on China 1995-2019",
        pairs.loc[PEAK, "india_vs_china"] < pairs.loc[FROM, "india_vs_china"],
    )

    # 4.3 Europe's countries, by passengers at their airports (Eurostat), 2025 against 2019.
    e = data.eurostat_countries()
    e = e[~e["geo"].str.startswith("European Union")]
    t = e.pivot(index="geo", columns="year", values="passengers")
    big = t[[PEAK, EUROPE_LATEST]].dropna().sort_values(PEAK, ascending=False).head(BIG_EUROPE)
    big["vs_2019"] = big[EUROPE_LATEST] / big[PEAK]
    big = big.sort_values("vs_2019", ascending=False)
    ch.tables["europe_countries_vs_2019"] = big.rename_axis("country").reset_index()
    up = big[big["vs_2019"] >= 1.1]
    down = big[big["vs_2019"] < 1]
    f["eu_n"] = str(BIG_EUROPE)
    f["eu_latest_year"] = str(EUROPE_LATEST)
    f["eu_up"] = join(
        [f"{g} ({pct(v - 1, sign=True)})" for g, v in up["vs_2019"].items()], keep_order=True
    )
    f["eu_down"] = join(
        [f"{g} ({pct(v - 1, sign=True)})" for g, v in down["vs_2019"].items()], keep_order=True
    )
    f["eu_flat_n"] = str(len(big) - len(up) - len(down))
    f["deu_vs_2019"] = pct(1 - big.loc["Germany", "vs_2019"])
    f["esp_vs_2019"] = pct(big.loc["Spain", "vs_2019"] - 1)
    f["deu_esp_2019"] = (
        "about the same"
        if abs(t.loc["Germany", PEAK] / t.loc["Spain", PEAK] - 1) < 0.02
        else "different"
    )
    f["esp_more_than_deu"] = (
        f"{(t.loc['Spain', EUROPE_LATEST] - t.loc['Germany', EUROPE_LATEST]) / 1e6:.0f} million"
    )
    f["uk_last"] = str(int(t.loc["United Kingdom"].dropna().index.max()))
    ch.claim("Germany is below 2019", big.loc["Germany", "vs_2019"] < 1)
    ch.claim(
        "southern and eastern markets lead",
        {"Greece", "Poland", "Portugal", "Spain", "Italy"} <= set(up.index),
    )
    ch.claim("Germany and Spain were level in 2019", f["deu_esp_2019"] == "about the same")
    ch.claim("UK is not in the Eurostat comparison", "United Kingdom" not in big.index)

    # 4.4 Airports in the same country.
    a = data.eurostat_airports()
    rows = []
    for place, code1, name1, code2, name2 in PAIRS:
        for code, name in [(code1, name1), (code2, name2)]:
            s = a[a["icao"] == code].set_index("year")["passengers"]
            rows.append(
                {
                    "place": place,
                    "airport": name,
                    "icao": code,
                    "passengers_2019": s[PEAK],
                    "passengers_2025": s[EUROPE_LATEST],
                    "vs_2019": s[EUROPE_LATEST] / s[PEAK],
                }
            )
    ap = pd.DataFrame(rows)
    ch.tables["airport_pairs_vs_2019"] = ap
    v = ap.set_index("airport")["vs_2019"]
    for name in v.index:
        key = name.lower().replace(" ", "_")
        f[f"{key}_vs"] = pct(v[name] - 1, sign=True)
    ch.claim("Orly grew while Charles de Gaulle fell", v["Orly"] > 1 > v["Charles de Gaulle"])
    ch.claim("both big German hubs are below 2019", (v[["Frankfurt", "Munich"]] < 1).all())
    ch.claim(
        "the capital grew faster in Spain and Italy",
        v["Madrid"] > v["Barcelona"] and v["Rome Fiumicino"] > v["Milan Malpensa"],
    )
    return ch
