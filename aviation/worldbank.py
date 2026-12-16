"""World Bank open data: air traffic (from ICAO), the economy, population, tourism and CO2.

Uses the World Bank API v2 (https://api.worldbank.org), which needs no key. Licence: CC BY 4.0.

Two databases are used:
- World Development Indicators (source 2): history, mostly 1970 onwards.
- Population estimates and projections (source 40): population to 2050, for the scenarios.
"""

from __future__ import annotations

import pandas as pd

from .config import FIRST_YEAR
from .http import Fetcher

API = "https://api.worldbank.org/v2"

# code -> short column name used everywhere in the project
INDICATORS = {
    # Air transport (ICAO, via the World Bank). Counted by where the airline is registered.
    "IS.AIR.PSGR": "air_passengers",
    "IS.AIR.DPRT": "air_departures",
    "IS.AIR.GOOD.MT.K1": "air_freight_mtkm",
    # Economy and people
    "NY.GDP.MKTP.KD": "gdp_usd_2015",
    "NY.GDP.PCAP.KD": "gdp_per_person_usd_2015",
    "NY.GDP.PCAP.PP.KD": "gdp_per_person_ppp_2021",
    "SP.POP.TOTL": "population",
    "SP.URB.TOTL.IN.ZS": "urban_share_pct",
    "NE.TRD.GNFS.ZS": "trade_share_of_gdp_pct",
    # Tourism (UN Tourism, via the World Bank)
    "ST.INT.ARVL": "tourist_arrivals",
    "ST.INT.DPRT": "tourist_departures",
    "ST.INT.RCPT.CD": "tourism_receipts_usd",
    "ST.INT.XPND.CD": "tourism_spending_usd",
    "ST.INT.TRNR.CD": "tourism_transport_receipts_usd",
    # Exchange rate, to convert airlines' results to US dollars (yearly average)
    "PA.NUS.FCRF": "usd_exchange_rate_lcu",
    # Climate: all CO2 from fossil fuels and industry, so aviation can be shown as a share
    "EN.GHG.CO2.MT.CE.AR5": "co2_total_mt",
}


def _pages(fetcher: Fetcher, url: str, refresh: bool) -> list[dict]:
    """All rows from a paged World Bank endpoint."""
    rows: list[dict] = []
    page = 1
    while True:
        payload = fetcher.get_json(f"{url}&page={page}", refresh=refresh)
        if not isinstance(payload, list) or len(payload) < 2:
            raise RuntimeError(f"Unexpected World Bank response for {url}: {str(payload)[:200]}")
        meta, data = payload[0], payload[1] or []
        rows.extend(data)
        if page >= int(meta["pages"]):
            return rows
        page += 1


def countries(fetcher: Fetcher, refresh: bool = False) -> pd.DataFrame:
    """Every country and aggregate, with region, income group and capital coordinates."""
    rows = _pages(fetcher, f"{API}/country?format=json&per_page=400", refresh)
    out = pd.DataFrame(
        {
            "iso3": [r["id"] for r in rows],
            "country": [r["name"].strip() for r in rows],
            "region": [r["region"]["value"].strip() for r in rows],
            "income_group": [r["incomeLevel"]["value"].strip() for r in rows],
            "is_aggregate": [r["region"]["value"].strip() == "Aggregates" for r in rows],
            "capital_lat": pd.to_numeric([r["latitude"] for r in rows], errors="coerce"),
            "capital_lon": pd.to_numeric([r["longitude"] for r in rows], errors="coerce"),
        }
    )
    return out.sort_values("iso3").reset_index(drop=True)


def indicator(
    fetcher: Fetcher,
    code: str,
    source: int = 2,
    start: int = FIRST_YEAR,
    end: int = 2050,
    refresh: bool = False,
) -> pd.DataFrame:
    """One indicator for every country and aggregate, long format, missing values dropped."""
    url = (
        f"{API}/country/all/indicator/{code}?format=json&per_page=20000"
        f"&date={start}:{end}&source={source}"
    )
    rows = _pages(fetcher, url, refresh)
    out = pd.DataFrame(
        {
            "iso3": [r["countryiso3code"] for r in rows],
            "year": [int(r["date"]) for r in rows],
            "value": [r["value"] for r in rows],
        }
    )
    out = out[(out["iso3"] != "") & out["value"].notna()].copy()
    out["value"] = out["value"].astype(float)
    return out


def indicators(fetcher: Fetcher, refresh: bool = False) -> pd.DataFrame:
    """Every indicator in INDICATORS, long format: iso3, year, indicator, value."""
    frames = []
    for code, name in INDICATORS.items():
        df = indicator(fetcher, code, refresh=refresh)
        df.insert(2, "indicator", name)
        frames.append(df)
    out = pd.concat(frames, ignore_index=True)
    return out.sort_values(["indicator", "iso3", "year"]).reset_index(drop=True)


def population_projections(fetcher: Fetcher, refresh: bool = False) -> pd.DataFrame:
    """Population estimates and projections to 2050 (source 40). Projections, not observations."""
    df = indicator(fetcher, "SP.POP.TOTL", source=40, start=2000, end=2050, refresh=refresh)
    return df.rename(columns={"value": "population"}).sort_values(["iso3", "year"])
