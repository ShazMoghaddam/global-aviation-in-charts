"""Chapter 6. Beyond the runway: tourism, online travel, hotels and the plane makers."""

from __future__ import annotations

import pandas as pd

from ..config import PROCESSED
from . import data
from .core import Chapter, pct, times

FROM, PEAK = 1995, 2019


def sec_results() -> pd.DataFrame:
    s = pd.read_csv(PROCESSED / "sec_company_results.csv")
    wide = s.pivot_table(index=["company", "year"], columns="metric", values="value").reset_index()
    wide["operating_margin"] = wide["operating_profit_usd"] / wide["revenue_usd"]
    return wide


def build() -> Chapter:
    ch = Chapter(6, "beyond-the-runway", "Beyond the runway")
    f = ch.facts

    # 6.1 Tourism (World Bank, from UN Tourism). World totals end in 2019.
    arrivals = data.indicator("tourist_arrivals", aggregates=True).loc["WLD"].dropna()
    receipts = data.indicator("tourism_receipts_usd", aggregates=True).loc["WLD"].dropna()
    pax_index, _ = data.chain_index(data.indicator("air_passengers"))
    tourism = pd.DataFrame(
        {
            "tourist_arrivals": arrivals,
            "tourism_receipts_usd": receipts,
            "air_passenger_index": pax_index,
        }
    ).loc[FROM : int(arrivals.index.max())]
    ch.tables["world_tourism"] = tourism.rename_axis("year").reset_index()
    last = int(arrivals.index.max())
    arr_growth = arrivals[PEAK] / arrivals[FROM]
    pax_growth = pax_index[PEAK] / pax_index[FROM]
    f["tourism_last"] = str(last)
    f["arrivals_1995"] = f"{arrivals[FROM] / 1e9:.1f} billion"
    f["arrivals_2019"] = f"{arrivals[PEAK] / 1e9:.1f} billion"
    f["arrivals_growth"] = times(arr_growth)
    f["pax_growth"] = times(pax_growth)
    f["receipts_1995"] = f"${receipts[FROM] / 1e9:,.0f} billion"
    f["receipts_2019"] = f"${receipts[PEAK] / 1e9:,.0f} billion"
    f["arrivals_2009"] = pct(1 - arrivals[2009] / arrivals[2008], 1)
    f["receipts_2009"] = pct(1 - receipts[2009] / receipts[2008])
    ch.claim("world tourism totals end in 2019", last == PEAK)
    ch.claim("air passengers grew faster than tourist arrivals", pax_growth > arr_growth)
    pop = data.indicator("population", aggregates=True).loc["WLD"]
    ch.claim("tourism grew faster than population", arr_growth > pop[PEAK] / pop[FROM])
    ch.claim("arrivals more than doubled", arr_growth > 2)
    ch.claim("arrivals fell in 2009", arrivals[2009] < arrivals[2008])

    # 6.2 to 6.4 Companies (SEC filings in US dollars; Airbus hand-collected in euros).
    sec = sec_results()
    m = sec.pivot(index="year", columns="company", values="operating_margin")
    rev = sec.pivot(index="year", columns="company", values="revenue_usd")
    last_year = int(m["booking"].dropna().index.max())
    f["company_last"] = str(last_year)
    companies = ["booking", "expedia", "marriott", "hilton", "boeing"]
    ch.tables["travel_company_margins"] = m[companies].loc[2008:].rename_axis("year").reset_index()
    ch.tables["travel_company_revenue_usd"] = (
        rev[companies].loc[2008:].rename_axis("year").reset_index()
    )

    airlines = pd.read_csv(PROCESSED / "airlines.csv")
    airlines = airlines[airlines["year"] == last_year].dropna(subset=["operating_profit_local_mn"])
    best_airline = (airlines["operating_profit_local_mn"] / airlines["revenue_local_mn"]).max()
    f["best_airline_margin"] = pct(best_airline)
    for c in companies:
        f[f"{c}_m2019"] = pct(m.loc[PEAK, c], 1)
        f[f"{c}_mlast"] = pct(m.loc[last_year, c], 1)
        f[f"{c}_rev_growth"] = pct(rev.loc[last_year, c] / rev.loc[PEAK, c] - 1)
        f[f"{c}_rev_last"] = f"${rev.loc[last_year, c] / 1e9:.1f} billion"
    pre = m.loc[2010:2019, "booking"]
    f["booking_pre_min"] = pct(pre.min())
    f["booking_pre_max"] = pct(pre.max())
    f["booking_vs_expedia_2019"] = times(rev.loc[PEAK, "booking"] / rev.loc[PEAK, "expedia"], 2)
    f["booking_vs_expedia_last"] = times(
        rev.loc[last_year, "booking"] / rev.loc[last_year, "expedia"], 2
    )
    f["booking_2020"] = pct(m.loc[2020, "booking"], 1)
    ch.claim(
        "Booking's margin is about twice the best airline's",
        m.loc[last_year, "booking"] > 1.7 * best_airline,
    )
    ch.claim(
        "Booking out-earned Expedia every year since 2010",
        (m.loc[2010:last_year, "booking"] > m.loc[2010:last_year, "expedia"]).all(),
    )
    ch.claim(
        "Booking pulled further ahead of Expedia in size",
        rev.loc[last_year, "booking"] / rev.loc[last_year, "expedia"]
        > rev.loc[PEAK, "booking"] / rev.loc[PEAK, "expedia"],
    )
    ch.claim(
        "Booking lost money only in 2020",
        (m.loc[2010:last_year, "booking"] < 0).sum() == 1 and m.loc[2020, "booking"] < 0,
    )
    ch.claim(
        "both hotel groups have higher margins than in 2019",
        (m.loc[last_year, ["marriott", "hilton"]] > m.loc[PEAK, ["marriott", "hilton"]]).all(),
    )

    # 6.4 Boeing against Airbus.
    boeing_losses = [
        int(y) for y in m.loc[2019:last_year, "boeing"].index if m.loc[y, "boeing"] < 0
    ]
    f["boeing_loss_years"] = f"{min(boeing_losses)} to {max(boeing_losses)}"
    f["boeing_loss_n"] = str(len(boeing_losses))
    f["boeing_2024"] = pct(m.loc[2024, "boeing"], 1)
    f["boeing_pre_avg"] = pct(m.loc[2010:2018, "boeing"].mean(), 1)
    ch.claim("Boeing lost money every year 2019-2024", boeing_losses == list(range(2019, 2025)))
    ch.claim("Boeing was profitable again in the latest year", m.loc[last_year, "boeing"] > 0)

    airbus = pd.read_csv(PROCESSED / "company_results.csv")
    airbus = airbus[airbus["company"] == "airbus"].set_index("year")
    airbus["operating_margin"] = airbus["operating_profit_local_mn"] / airbus["revenue_local_mn"]
    fx = data.indicator("usd_exchange_rate_lcu", aggregates=True).loc["EMU"]
    airbus["revenue_usd_bn_converted"] = airbus["revenue_local_mn"] / fx[airbus.index].values / 1000
    ch.tables["airbus"] = airbus[
        ["revenue_local_mn", "operating_margin", "deliveries", "revenue_usd_bn_converted"]
    ].reset_index()
    years = [y for y in airbus.index if y in m.index]
    makers = pd.DataFrame(
        {
            "boeing_margin": m.loc[years, "boeing"],
            "airbus_margin": airbus.loc[years, "operating_margin"],
            "boeing_revenue_usd_bn": rev.loc[years, "boeing"] / 1e9,
            "airbus_revenue_usd_bn_converted": airbus.loc[years, "revenue_usd_bn_converted"],
        }
    )
    ch.tables["boeing_airbus"] = makers.rename_axis("year").reset_index()
    for y in years:
        f[f"airbus_m{y}"] = pct(airbus.loc[y, "operating_margin"], 1)
        f[f"airbus_del{y}"] = f"{int(airbus.loc[y, 'deliveries'])}"
    f["airbus_rev_last_usd"] = f"${airbus.loc[last_year, 'revenue_usd_bn_converted']:.0f} billion"
    f["airbus_years"] = ", ".join(str(y) for y in years)
    ch.claim(
        "Airbus out-earned Boeing in every year compared",
        (makers["airbus_margin"] > makers["boeing_margin"]).all(),
    )
    ch.claim(
        "Airbus lost money only in 2020 of these years",
        list(airbus[airbus["operating_margin"] < 0].index) == [2020],
    )
    ch.claim(
        "Airbus delivered fewer aircraft in 2025 than in 2019",
        airbus.loc[2025, "deliveries"] < airbus.loc[2019, "deliveries"],
    )
    return ch
