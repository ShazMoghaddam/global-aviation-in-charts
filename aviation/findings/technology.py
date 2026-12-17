"""Chapter 7. Technology and efficiency: less fuel per passenger, bigger and fuller planes."""

from __future__ import annotations

import pandas as pd

from ..config import PROCESSED
from . import data
from .core import Chapter, number, pct

FROM, PEAK = 1995, 2019
LAST_FIRM = 2020  # Our World in Data's 2021 figures are provisional (see data/sources.yaml)


def build() -> Chapter:
    ch = Chapter(7, "technology-and-efficiency", "Technology and efficiency")
    f = ch.facts
    e = pd.read_csv(PROCESSED / "climate_world_efficiency.csv").set_index("year").loc[:LAST_FIRM]
    ch.tables["world_efficiency"] = e.reset_index()

    # 7.1 CO2 per passenger-km.
    per_rpk = e["co2_g_per_rpk"]
    fall = 1 - per_rpk[PEAK] / per_rpk[FROM]
    yearly = (per_rpk[PEAK] / per_rpk[FROM]) ** (1 / (PEAK - FROM)) - 1
    f["rpk_1990"] = number(per_rpk[1990], 0)
    f["rpk_1995"] = number(per_rpk[FROM], 0)
    f["rpk_2019"] = number(per_rpk[PEAK], 0)
    f["rpk_fall"] = pct(fall)
    f["rpk_yearly"] = pct(-yearly, 1)
    energy = e["energy_mj_per_rtk"]
    f["energy_1995"] = number(energy[FROM], 2)
    f["energy_2019"] = number(energy[PEAK], 2)
    f["energy_fall"] = pct(1 - energy[PEAK] / energy[FROM])
    later = (per_rpk[PEAK] / per_rpk[2010]) ** (1 / (PEAK - 2010)) - 1
    earlier = (per_rpk[2010] / per_rpk[FROM]) ** (1 / (2010 - FROM)) - 1
    f["yearly_1995_2010"] = pct(-earlier, 1)
    f["yearly_2010_2019"] = pct(-later, 1)
    ch.claim("CO2 per passenger-km nearly halved 1995-2019", 0.4 < fall < 0.55)
    changes = per_rpk.loc[FROM:PEAK].diff().dropna()
    f["fell_years"] = str(int((changes < 0).sum()))
    f["all_years"] = str(len(changes))
    f["rose_years"] = ", ".join(str(int(y)) for y in changes[changes >= 0].index)
    ch.claim("CO2 per passenger-km fell in most years", (changes < 0).sum() > 0.8 * len(changes))
    ch.claim("improvement slowed after 2010", -later < -earlier)

    # 7.2 The fuel itself did not change.
    per_mj = e["co2_g_per_mj"]
    f["mj_1995"] = number(per_mj[FROM], 1)
    f["mj_2019"] = number(per_mj[PEAK], 1)
    f["mj_range_low"] = number(per_mj.loc[1990:LAST_FIRM].min(), 1)
    f["mj_range_high"] = number(per_mj.loc[1990:LAST_FIRM].max(), 1)
    spread = per_mj.loc[1990:LAST_FIRM].max() / per_mj.loc[1990:LAST_FIRM].min() - 1
    f["mj_spread"] = pct(spread, 1)
    ch.claim("CO2 per unit of fuel energy barely changed", spread < 0.02)

    # 7.3 Bigger and fuller planes.
    dep = data.indicator("air_departures", aggregates=True).loc["WLD"]
    pax = data.indicator("air_passengers", aggregates=True).loc["WLD"]
    per_flight = (pax / dep).dropna().loc[1975:]
    ch.tables["passengers_per_flight"] = (
        per_flight.rename("passengers_per_departure").rename_axis("year").reset_index()
    )
    last = int(per_flight.index.max())
    f["ppf_1975"] = number(per_flight[1975], 0)
    f["ppf_1995"] = number(per_flight[FROM], 0)
    f["ppf_2019"] = number(per_flight[PEAK], 0)
    f["ppf_2020"] = number(per_flight[2020], 0)
    f["ppf_last"] = number(per_flight[last], 0)
    f["ppf_last_year"] = str(last)
    f["ppf_vs_1975"] = f"about {per_flight[last] / per_flight[1975]:.1f} times"
    ch.claim("passengers per flight rose 1995-2019", per_flight[PEAK] > per_flight[FROM] * 1.4)
    ch.claim("passengers per flight hit a record in the latest year", per_flight.idxmax() == last)

    a = pd.read_csv(PROCESSED / "airlines.csv")
    lf = a.pivot(index="airline", columns="year", values="load_factor_pct")
    names = (
        a.drop_duplicates("airline")
        .set_index("airline")["name"]
        .str.replace(r" \(.*\)", "", regex=True)
    )
    rows = []
    for airline, s in lf.iterrows():
        s = s.dropna()
        if PEAK in s.index and s.index.max() > 2022:
            rows.append(
                {
                    "airline": airline,
                    "name": names[airline],
                    "load_factor_2019": s[PEAK],
                    "latest_year": int(s.index.max()),
                    "load_factor_latest": s[s.index.max()],
                }
            )
    lft = pd.DataFrame(rows).set_index("airline")
    ch.tables["load_factors"] = a[["airline", "name", "year", "load_factor_pct"]].dropna()
    at_or_above = lft[lft["load_factor_latest"] >= lft["load_factor_2019"] - 0.5]
    f["lf_n"] = str(len(lft))
    f["lf_back_n"] = str(len(at_or_above))
    f["lf_low"] = number(lft["load_factor_latest"].min(), 0)
    f["lf_high"] = number(lft["load_factor_latest"].max(), 0)
    f["ryanair_lf"] = number(lft.loc["ryanair", "load_factor_latest"], 0)
    f["ana_lf_2019"] = number(lft.loc["ana", "load_factor_2019"], 1)
    f["ana_lf_latest"] = number(lft.loc["ana", "load_factor_latest"], 1)
    ch.claim("Ryanair fills its planes fullest", lft["load_factor_latest"].idxmax() == "ryanair")
    ch.claim("most airlines are back to their 2019 load factor", len(at_or_above) > len(lft) / 2)

    # 7.4 COVID ran efficiency backwards.
    f["rpk_2020"] = number(per_rpk[2020], 0)
    f["rpk_2020_rise"] = pct(per_rpk[2020] / per_rpk[PEAK] - 1)
    f["years_undone"] = str(
        PEAK - max(y for y in per_rpk.index if y < PEAK and per_rpk[y] >= per_rpk[2020])
    )
    ch.claim("CO2 per passenger-km rose in 2020", per_rpk[2020] > per_rpk[PEAK])
    return ch
