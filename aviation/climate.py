"""Aviation and climate: long-run world series from Our World in Data and country CO2 from the OECD.

Our World in Data (CC BY 4.0) publishes the long-run world series built on Lee et al. (2021),
Bergero et al. (2023) and the Global Carbon Project:
- aviation-demand-efficiency: passenger-km, freight tonne-km, energy and carbon intensity, CO2.
- aviation-share-co2: aviation's share of all CO2 emissions, 1940 onwards.

The OECD's experimental air transport emissions database (https://sdmx.oecd.org) estimates CO2
by country from flight-tracking data, 2013 onwards. We use the territorial (UN climate inventory)
view: domestic flights in each country, and international flights departing from it.
"""

from __future__ import annotations

from io import StringIO

import pandas as pd

from .http import Fetcher

OWID = "https://ourworldindata.org/grapher"
OECD_FLOW = "OECD.SDD.NAD.SEEA,DSD_AIR_TRANSPORT@DF_AIR_TRANSPORT,1.1"
OECD_KEY = ".A.EMISSIONS.T.N.CO2._T+P.TER_DOM+TER_INT."
OECD = (
    f"https://sdmx.oecd.org/public/rest/data/{OECD_FLOW}/{OECD_KEY}"
    "?format=csvfilewithlabels&dimensionAtObservation=AllDimensions"
)


def _owid(fetcher: Fetcher, slug: str, refresh: bool) -> pd.DataFrame:
    url = f"{OWID}/{slug}.csv?v=1&csvType=full&useColumnShortNames=true"
    return pd.read_csv(StringIO(fetcher.get_text(url, refresh)))


def world_efficiency(fetcher: Fetcher, refresh: bool = False) -> pd.DataFrame:
    """World passenger-km, freight, energy and carbon intensity, and CO2, 1990 onwards."""
    df = _owid(fetcher, "aviation-demand-efficiency", refresh)
    df = df[df["code"] == "OWID_WRL"].rename(
        columns={
            "aviation_passengers_billionkm": "passenger_km_bn",
            "aviation_freight_milliontonkm": "freight_tonne_km_mn",
            "aviation_energy_intensity": "energy_mj_per_rtk",
            "aviation_carbon_per_energy": "co2_g_per_mj",
            "aviation_carbon_intensity": "co2_g_per_rpk",
            "aviation_co2": "co2_gt",
        }
    )
    cols = [
        "year",
        "passenger_km_bn",
        "freight_tonne_km_mn",
        "energy_mj_per_rtk",
        "co2_g_per_mj",
        "co2_g_per_rpk",
        "co2_gt",
    ]
    return df[cols].sort_values("year").reset_index(drop=True)


def world_co2_share(fetcher: Fetcher, refresh: bool = False) -> pd.DataFrame:
    """Aviation's share of all CO2 emissions worldwide, %, 1940 onwards."""
    df = _owid(fetcher, "aviation-share-co2", refresh)
    df = df[df["code"] == "OWID_WRL"].rename(columns={"aviation_share_total_co2": "share_pct"})
    return df[["year", "share_pct"]].sort_values("year").reset_index(drop=True)


def country_co2(fetcher: Fetcher, refresh: bool = False) -> pd.DataFrame:
    """Aviation CO2 by country and year (tonnes), 2013 onwards, from the OECD.

    One row per country, year, flight type (all flights or passenger flights) and scope
    (domestic, or international departing).
    """
    df = pd.read_csv(StringIO(fetcher.get_text(OECD, refresh)), low_memory=False)
    out = pd.DataFrame(
        {
            "iso3": df["REF_AREA"],
            "country": df["Reference area"],
            "year": df["TIME_PERIOD"].astype(int),
            "flights": df["FLIGHT_TYPE"].map({"_T": "all", "P": "passenger"}),
            "scope": df["EMISSIONS_SOURCE"].map(
                {"TER_DOM": "domestic", "TER_INT": "international_departing"}
            ),
            "co2_tonnes": df["OBS_VALUE"].astype(float),
        }
    )
    out.loc[out["iso3"] == "W", ["iso3", "country"]] = ["WLD", "World"]
    out = out.dropna(subset=["co2_tonnes"])
    return out.sort_values(["iso3", "flights", "scope", "year"]).reset_index(drop=True)
