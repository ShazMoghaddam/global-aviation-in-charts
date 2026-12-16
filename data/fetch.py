"""Fetch and tidy every open dataset behind Global Aviation in Charts, then audit it.

Usage (from the repo root):

    python data/fetch.py                       # everything
    python data/fetch.py --only worldbank      # some steps
    python data/fetch.py --refresh             # download again instead of using the cache
    python data/fetch.py --only audit          # rebuild the coverage audit from processed files
    python data/fetch.py --only manual         # check the hand-collected tables

No API keys are needed. The SEC step needs a contact email (SEC_CONTACT_EMAIL in a .env file),
because the SEC asks every automated request for one. Without it, that step is skipped.

Raw downloads are cached in data/raw/ (git-ignored). Tidy CSVs go to data/processed/ and are
described in data/README.md. The audit writes data/COVERAGE.md.
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from aviation import (  # noqa: E402
    audit,
    climate,
    eurostat,
    hubs,
    manual,
    official_hubs,
    sec,
    worldbank,
)
from aviation.config import PROCESSED  # noqa: E402
from aviation.http import Fetcher  # noqa: E402

STEPS = ("worldbank", "eurostat", "climate", "sec", "manual", "hubs", "audit")


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def tidy(df: pd.DataFrame) -> pd.DataFrame:
    """Counts as whole numbers where they are whole; other numbers to 6 significant figures."""
    df = df.copy()
    for col in df.columns:
        if not pd.api.types.is_float_dtype(df[col]):
            continue
        values = df[col].dropna()
        if len(values) and (values == values.round()).all():
            df[col] = df[col].round().astype("Int64")
        else:
            df[col] = df[col].map(lambda v: float(f"{v:.6g}") if pd.notna(v) else v)
    return df


def write(df: pd.DataFrame, name: str) -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    path = PROCESSED / name
    tidy(df).to_csv(path, index=False)
    log(f"wrote data/processed/{name} ({len(df):,} rows)")


def step_worldbank(fetcher: Fetcher, refresh: bool) -> None:
    write(worldbank.countries(fetcher, refresh), "countries.csv")
    write(worldbank.indicators(fetcher, refresh), "worldbank_indicators.csv")
    write(worldbank.population_projections(fetcher, refresh), "population_projections.csv")


def step_eurostat(fetcher: Fetcher, refresh: bool) -> None:
    write(eurostat.country_passengers(fetcher, refresh), "eurostat_country_passengers.csv")
    write(eurostat.airport_traffic(fetcher, refresh), "eurostat_airport_traffic.csv")


def step_climate(fetcher: Fetcher, refresh: bool) -> None:
    write(climate.world_efficiency(fetcher, refresh), "climate_world_efficiency.csv")
    write(climate.world_co2_share(fetcher, refresh), "climate_world_co2_share.csv")
    write(climate.country_co2(fetcher, refresh), "climate_country_co2.csv")


def step_sec(_fetcher: Fetcher, refresh: bool) -> None:
    try:
        fetcher = sec.sec_fetcher()
    except sec.MissingContactError as err:
        log(f"skipped: {err}")
        return
    write(sec.results(fetcher, refresh), "sec_company_results.csv")


def step_manual(_fetcher: Fetcher, _refresh: bool) -> None:
    problems = manual.validate()
    if problems:
        for p in problems:
            log(f"problem: {p}")
        raise SystemExit(f"{len(problems)} problem(s) in data/manual. Fix them and run again.")
    log("hand-collected tables pass every check")
    sec_file = PROCESSED / "sec_company_results.csv"
    sec_results = pd.read_csv(sec_file) if sec_file.exists() else None
    write(manual.airline_table(sec_results), "airlines.csv")
    write(manual.read("company_results.csv"), "company_results.csv")


def step_hubs(fetcher: Fetcher, refresh: bool) -> None:
    official = official_hubs.traffic(fetcher, refresh)
    write(official, "hub_traffic_official.csv")
    write(official_hubs.monthly(fetcher, refresh), "hub_traffic_monthly.csv")
    combined, crosscheck = hubs.combine(official, manual.read("hub_traffic.csv"))
    write(combined, "hub_traffic.csv")
    write(crosscheck, "hub_crosscheck.csv")
    write(hubs.series(combined), "hubs.csv")
    write(official_hubs.us_departures(fetcher, refresh), "us_hub_departures.csv")


def step_audit(_fetcher: Fetcher, _refresh: bool) -> None:
    coverage = audit.run()
    log(f"wrote data/processed/coverage.csv and data/COVERAGE.md ({len(coverage)} series)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--only", nargs="+", choices=STEPS, help="run only these steps")
    parser.add_argument("--refresh", action="store_true", help="ignore the download cache")
    args = parser.parse_args()
    fetcher = Fetcher()
    for step in args.only or STEPS:
        log(f"step: {step}")
        globals()[f"step_{step}"](fetcher, args.refresh)


if __name__ == "__main__":
    main()
