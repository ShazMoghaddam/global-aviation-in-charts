"""Checks on the committed processed data. Offline: they never download anything."""

import pandas as pd
import pytest

from aviation import audit
from aviation.config import DATA, PROCESSED, load_sources

KEYS = {
    "countries.csv": ["iso3"],
    "worldbank_indicators.csv": ["iso3", "indicator", "year"],
    "population_projections.csv": ["iso3", "year"],
    "eurostat_country_passengers.csv": ["geo_code", "coverage", "year"],
    "eurostat_airport_traffic.csv": ["airport_code", "year"],
    "climate_world_efficiency.csv": ["year"],
    "climate_world_co2_share.csv": ["year"],
    "climate_country_co2.csv": ["iso3", "flights", "scope", "year"],
    "hub_traffic_official.csv": ["hub", "iata", "year"],
    "hub_traffic_monthly.csv": ["hub", "month"],
    "hub_traffic.csv": ["hub", "iata", "year"],
    "hub_crosscheck.csv": ["hub", "iata", "year"],
    "hubs.csv": ["hub", "year"],
    "us_hub_departures.csv": ["hub", "year"],
    "sec_company_results.csv": ["company", "metric", "year"],
    "airlines.csv": ["airline", "year"],
    "company_results.csv": ["company", "year"],
}
VALUES = {
    "worldbank_indicators.csv": ["value"],
    "population_projections.csv": ["population"],
    "eurostat_country_passengers.csv": ["passengers"],
    "eurostat_airport_traffic.csv": ["passengers", "flights"],
    "climate_world_efficiency.csv": ["passenger_km_bn", "co2_gt"],
    "climate_world_co2_share.csv": ["share_pct"],
    "climate_country_co2.csv": ["co2_tonnes"],
    "hub_traffic.csv": ["passengers"],
    "hubs.csv": ["passengers"],
    "airlines.csv": ["passengers", "revenue_local_mn"],
    "company_results.csv": ["revenue_local_mn", "deliveries"],
    "us_hub_departures.csv": [
        "departing_passengers",
        "domestic_departing",
        "international_departing",
    ],
}


def load(name: str) -> pd.DataFrame:
    return pd.read_csv(PROCESSED / name, low_memory=False)


def test_every_processed_file_is_in_the_source_register():
    registered = set(load_sources()["processed"])
    on_disk = {p.name for p in PROCESSED.glob("*.csv")} - {"coverage.csv"}
    assert on_disk == registered
    assert set(KEYS) == registered


def test_every_source_has_a_licence_and_caveats():
    for name, info in load_sources()["processed"].items():
        for field in ("title", "provider", "url", "licence"):
            assert info.get(field), f"{name} is missing {field}"
        assert info["url"].startswith("https://"), name
        assert info.get("caveats"), f"{name} has no caveats"


@pytest.mark.parametrize("name,keys", KEYS.items())
def test_no_duplicate_rows(name, keys):
    df = load(name)
    assert not df.duplicated(keys).any(), f"{name} has duplicate {keys}"


@pytest.mark.parametrize("name,cols", VALUES.items())
def test_values_are_present_and_not_negative(name, cols):
    df = load(name)
    for col in cols:
        values = df[col].dropna()
        assert len(values), f"{name}.{col} is empty"
        if name == "worldbank_indicators.csv":
            continue  # some indicators (none yet) could be negative; checked per indicator below
        assert (values >= 0).all(), f"{name}.{col} has negative values"


def test_world_bank_counts_are_not_negative():
    df = load("worldbank_indicators.csv")
    assert (df["value"] >= 0).all()


def test_years_are_in_range():
    for name in KEYS:
        df = load(name)
        if "year" in df:
            assert df["year"].between(1940, 2050).all(), name


def test_aggregates_are_marked():
    countries = load("countries.csv").set_index("iso3")
    assert countries.loc["WLD", "is_aggregate"]
    assert not countries.loc["GBR", "is_aggregate"]


def test_world_air_passengers_cover_the_story_years():
    df = load("worldbank_indicators.csv")
    world = df[(df["iso3"] == "WLD") & (df["indicator"] == "air_passengers")]
    assert world["year"].min() <= 1990 and world["year"].max() >= 2023


def test_coverage_report_is_up_to_date():
    """Run `python data/fetch.py --only audit` if this fails."""
    coverage = audit.build()
    assert (PROCESSED / "coverage.csv").read_text() == coverage.to_csv(index=False)
    assert (DATA / "COVERAGE.md").read_text() == audit.write_markdown(coverage)
