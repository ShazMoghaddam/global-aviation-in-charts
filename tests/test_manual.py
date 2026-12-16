"""The hand-collected tables must pass every rule. See aviation/manual.py for the rules."""

import pandas as pd

from aviation import manual


def test_hand_collected_tables_follow_the_rules():
    problems = manual.validate()
    assert not problems, "\n".join(str(p) for p in problems)


def test_every_hub_is_well_defined():
    regions = {"North America", "Latin America", "Europe", "Middle East", "Africa", "Asia-Pacific"}
    for key, hub in manual.hubs().items():
        assert hub["region"] in regions, key
        assert hub["kind"] in {"airport", "replacement", "city_system"}, key
        assert len(hub["iso3"]) == 3, key
        assert hub["airports"], key
        if hub["kind"] != "airport":
            assert hub.get("note"), f"{key} joins airports, so it needs a note saying how"


def test_every_airline_is_well_defined():
    for key, airline in manual.airlines().items():
        assert airline["model"] in {"network", "connector", "low_cost", "emerging"}, key
        assert airline["source"] in {"sec", "manual"}, key
        assert 1 <= airline["year_end"] <= 12, key
        assert len(airline["currency"]) == 3, key


def test_airport_years():
    hub = manual.hubs()["HKG"]
    assert manual.airport_years(hub, "HKG") == (1900, 2100)  # two spans with the same code
    seoul = manual.hubs()["ICN"]
    assert manual.airport_years(seoul, "ICN")[0] == 2001
    assert manual.airport_years(seoul, "XXX") == (0, -1)


def test_jumps_need_a_note():
    df = pd.DataFrame(
        {
            "hub": ["A", "A", "A"],
            "iata": ["A", "A", "A"],
            "year": [2010, 2011, 2012],
            "passengers": [100, 200, 210],
            "note": pd.array([None, None, None], dtype="string"),
        }
    )
    problems = manual._jumps(df, ["hub", "iata"], "passengers", "t")
    assert len(problems) == 1 and "2011" in problems[0].message
    df.loc[1, "note"] = "New terminal opened"
    assert not manual._jumps(df, ["hub", "iata"], "passengers", "t")


def test_shock_years_need_no_note():
    df = pd.DataFrame(
        {
            "hub": ["A", "A"],
            "iata": ["A", "A"],
            "year": [2019, 2020],
            "passengers": [100, 30],
            "note": pd.array([None, None], dtype="string"),
        }
    )
    assert not manual._jumps(df, ["hub", "iata"], "passengers", "t")


def test_sources_must_be_https_with_a_title():
    df = pd.DataFrame(
        {"source_url": ["http://x.org", "https://x.org"], "source_title": ["T", None]}
    )
    assert len(manual._sources(df, "t")) == 2


def test_rows_after_an_airlines_last_year_are_rejected(monkeypatch):
    row = {
        "airline": "airasia",
        "year": 2025,
        "passengers": 1,
        "revenue_local_mn": 1,
        "operating_profit_local_mn": 1,
        "net_profit_local_mn": 1,
        "load_factor_pct": 80,
        "source_url": "https://example.org/report.pdf",
        "source_title": "Example",
        "note": pd.NA,
    }
    real_read = manual.read

    def fake_read(name):
        if name == "airline_results.csv":
            return pd.DataFrame([row])
        return real_read(name)

    monkeypatch.setattr(manual, "read", fake_read)
    problems = [str(p) for p in manual.validate()]
    assert any("no results after 2024" in p for p in problems)


def test_airline_table_joins_hand_and_sec_rows():
    sec = pd.DataFrame(
        [
            {"company": "delta", "year": 2024, "metric": "revenue_usd", "value": 61_643_000_000},
            {"company": "delta", "year": 2024, "metric": "net_profit_usd", "value": 3_457_000_000},
            {"company": "boeing", "year": 2024, "metric": "revenue_usd", "value": 1.0},
        ]
    )
    out = manual.airline_table(sec)
    delta = out[out["airline"] == "delta"].iloc[0]
    assert delta["revenue_local_mn"] == 61643.0
    assert delta["currency"] == "USD" and delta["region"] == "North America"
    assert "boeing" not in set(out["airline"])  # not an airline
    assert set(manual.read("airline_results.csv")["airline"]) <= set(out["airline"])
