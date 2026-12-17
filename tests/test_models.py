"""The forecasting models: their parts behave as documented."""

import math

import pandas as pd
import pytest

from aviation import models as m


def test_history_has_every_region_and_no_gaps():
    h = m.history()
    assert set(h["region"]) == set(m.REGIONS)
    years = h[(h["year"] >= 1995) & (h["year"] <= 2023)]
    assert len(years) == len(m.REGIONS) * (2023 - 1995 + 1)
    assert (years["per_person"] > 0).all()


def test_projected_population_matches_history_in_the_start_year():
    start = m.assumptions()["start_year"]
    h = m.history().set_index(["region", "year"])["population"]
    p = m.population_projection()
    for region in m.REGIONS:
        assert p.loc[start, region] == pytest.approx(h[(region, start)], rel=0.001)


def test_income_model_recovers_a_known_effect():
    rows = []
    for region, effect in [("North America", 0.8), ("South Asia", 2.0)]:
        for i, income in enumerate([1000, 2000, 4000, 8000]):
            rows.append(
                {
                    "region": region,
                    "year": 2000 + i,
                    "income": income,
                    "per_person": 0.01 * income**effect,
                }
            )
    model = m.IncomeModel().fit(pd.DataFrame(rows))
    assert model.elasticity("North America") == pytest.approx(0.8)
    assert model.elasticity("South Asia") == pytest.approx(2.0)


def test_fade_moves_large_effects_to_the_target_and_leaves_small_ones():
    a = m.assumptions()
    start, end = a["start_year"], a["income_effect_fade"]["by_year"]
    target = a["income_effect_fade"]["fade_to"]
    assert m.faded_effect(2.5, start) == pytest.approx(2.5)
    assert m.faded_effect(2.5, end) == pytest.approx(target)
    assert m.faded_effect(2.5, (start + end) // 2) < 2.5
    assert m.faded_effect(0.8, end) == pytest.approx(0.8)
    assert m.faded_effect(2.5, end, fade=False) == pytest.approx(2.5)


def test_forecast_starts_from_the_actual_start_year():
    start = m.assumptions()["start_year"]
    f = m.forecast("central")
    h = m.history()
    first = f[f["year"] == start].set_index("region")["passengers"]
    actual = h[h["year"] == start].set_index("region")["passengers"]
    pd.testing.assert_series_equal(first.sort_index(), actual.sort_index(), check_names=False)


def test_scenarios_are_ordered():
    far = m.assumptions()["scenarios_to"]
    totals = {}
    for sc in ("low", "central", "high"):
        f = m.forecast(sc)
        totals[sc] = f[f["year"] == far]["passengers"].sum()
    assert totals["low"] < totals["central"] < totals["high"]


def test_fan_widens_with_time_and_beyond_the_backtest():
    errors = pd.Series({1: 0.05, 2: 0.1})
    central = pd.Series({2023: 100.0, 2024: 110.0, 2025: 120.0, 2027: 140.0})
    fan = m.fan(central, errors, 2023).set_index("year")
    assert fan.loc[2023, "low_80"] == fan.loc[2023, "high_80"] == 100.0
    width = (fan["high_95"] / fan["low_95"]).apply(math.log)
    assert width[2024] < width[2025] < width[2027]
    assert fan.loc[2027, "high_80"] == pytest.approx(140 * math.exp(1.2816 * 0.1 * math.sqrt(2)))


def test_flat_co2_rate():
    rate = m.flat_co2_rate(2.0, 10)
    assert (1 - rate) ** 10 * 2.0 == pytest.approx(1.0)
