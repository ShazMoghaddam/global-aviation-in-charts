"""Forecasting models for chapter 10: flying per person explained by income, by region.

Three models are compared on the same backtest:

- **Income model** (the main one). For each World Bank region r and year t,

      log(passengers per person) = a_r + b_r * log(income)

  with income = GDP per person (PPP, constant 2021 dollars). Each region has its own income
  effect b_r, so a mature market (North America) can respond less to income than a fast-opening
  one. A single shared effect was tried first and rejected: it overstated growth in North
  America and implied world traffic doubling by 2035.
- **Trend model**: a straight line in log(passengers per person) for each region, ignoring income.
- **Machine-learning model**: gradient boosting on the same inputs as the income model. It is
  included as a check only. Tree models cannot go beyond the incomes they were trained on, which
  is a known weakness for forecasting.

Passenger levels come from the chain index of chapter 1, anchored to each region's 2019 total,
so reporting gaps and breaks do not distort the history the models learn from.

Forecasts are anchored to each region's actual level in the last fitted year: the model supplies
the growth from there, not the level. This stops a model's fitting error becoming a jump.
"""

from __future__ import annotations

import math
from functools import cache

import numpy as np
import pandas as pd
import yaml
from sklearn.ensemble import GradientBoostingRegressor

from .config import PROCESSED, ROOT
from .findings import data

ASSUMPTIONS = ROOT / "models" / "assumptions.yaml"

# World Bank aggregate codes for the regions (for income per person).
REGION_CODES = {
    "East Asia & Pacific": "EAS",
    "Europe & Central Asia": "ECS",
    "Latin America & Caribbean": "LCN",
    "Middle East & North Africa": "MEA",
    "North America": "NAC",
    "South Asia": "SAS",
    "Sub-Saharan Africa": "SSF",
}
REGIONS = list(REGION_CODES)


@cache
def assumptions() -> dict:
    return yaml.safe_load(ASSUMPTIONS.read_text())


@cache
def history() -> pd.DataFrame:
    """One row per region and year: passengers (break-free), population, income, per person."""
    pax = data.indicator("air_passengers")
    c = data.countries().set_index("iso3")
    index = data.group_index(pax, c["region"])
    anchor = pax[2019].groupby(c["region"]).sum()
    passengers = index.div(index.loc[2019]).mul(anchor)
    population = data.indicator("population").groupby(c["region"]).sum().T
    income = data.indicator("gdp_per_person_ppp_2021", aggregates=True).loc[
        list(REGION_CODES.values())
    ]
    income.index = REGIONS
    rows = []
    for region in REGIONS:
        for year in passengers.index:
            if year < 1990 or pd.isna(income.loc[region].get(year)):
                continue
            rows.append(
                {
                    "region": region,
                    "year": int(year),
                    "passengers": passengers.loc[year, region],
                    "population": population.loc[year, region],
                    "income": income.loc[region, year],
                }
            )
    h = pd.DataFrame(rows)
    h["per_person"] = h["passengers"] / h["population"]
    return h


@cache
def population_projection() -> pd.DataFrame:
    """Population by region and year (rows: years, columns: regions), to 2050."""
    c = data.countries().set_index("iso3")
    p = pd.read_csv(PROCESSED / "population_projections.csv")
    p = p[p["iso3"].isin(c.index)].merge(c["region"].reset_index(), on="iso3")
    return p.groupby(["year", "region"])["population"].sum().unstack()[REGIONS]


@cache
def income_history() -> pd.DataFrame:
    """Income per person by region (rows: years), every year the World Bank has."""
    g = data.indicator("gdp_per_person_ppp_2021", aggregates=True).loc[list(REGION_CODES.values())]
    g.index = REGIONS
    return g.T.dropna(how="all")


# ---------------------------------------------------------------------------------------------
# Models. Each has fit(history rows) and predict(region, year, income) -> per person.


class IncomeModel:
    """log(per person) = a_r + b_r * log(income): each region has its own income effect."""

    name = "income"

    def fit(self, h: pd.DataFrame) -> IncomeModel:
        self.a, self.b, ss_res, ss_tot = {}, {}, 0.0, 0.0
        for region, g in h.groupby("region"):
            x, y = np.log(g["income"].to_numpy()), np.log(g["per_person"].to_numpy())
            self.b[region], self.a[region] = np.polyfit(x, y, 1)
            ss_res += ((y - (self.a[region] + self.b[region] * x)) ** 2).sum()
            ss_tot += ((y - y.mean()) ** 2).sum()
        self.r2 = 1 - ss_res / ss_tot  # within-region fit
        return self

    def predict(self, region: str, year: int, income: float) -> float:
        return math.exp(self.a[region] + self.b[region] * math.log(income))

    def elasticity(self, region: str) -> float:
        """How many % flying per person rises for a 1% rise in income, in this region."""
        return self.b[region]


class TrendModel:
    name = "trend"

    def fit(self, h: pd.DataFrame) -> TrendModel:
        self.line = {}
        for region, g in h.groupby("region"):
            slope, intercept = np.polyfit(g["year"], np.log(g["per_person"]), 1)
            self.line[region] = (slope, intercept)
        return self

    def predict(self, region: str, year: int, income: float) -> float:
        slope, intercept = self.line[region]
        return math.exp(intercept + slope * year)


class MachineLearningModel:
    name = "machine_learning"

    def fit(self, h: pd.DataFrame) -> MachineLearningModel:
        self.model = GradientBoostingRegressor(random_state=0, n_estimators=300, max_depth=2)
        self.model.fit(self._features(h["region"], h["income"]), np.log(h["per_person"]))
        return self

    @staticmethod
    def _features(regions, incomes) -> np.ndarray:
        dummies = np.array([[1.0 if r == reg else 0.0 for reg in REGIONS] for r in regions])
        return np.column_stack([np.log(np.asarray(incomes, dtype=float)), dummies])

    def predict(self, region: str, year: int, income: float) -> float:
        return math.exp(self.model.predict(self._features([region], [income]))[0])


MODELS = [IncomeModel, TrendModel, MachineLearningModel]


def fit_rows(first: int, last: int) -> pd.DataFrame:
    h = history()
    return h[(h["year"] >= first) & (h["year"] <= last)]


# ---------------------------------------------------------------------------------------------
# Backtest: refit on data up to each origin, forecast every year to 2019 with the actual income
# and population, and record the errors (in logs, so 0.1 is about 10%).


def backtest(model_class) -> pd.DataFrame:
    a = assumptions()
    first_fit, last_fit = a["fit_years"]
    first_origin, last_origin = a["backtest_origins_from_to"]
    h = history().set_index(["region", "year"])
    rows = []
    for origin in range(first_origin, last_origin + 1):
        model = model_class().fit(fit_rows(first_fit, origin))
        for year in range(origin + 1, last_fit + 1):
            predicted, actual = 0.0, 0.0
            for region in REGIONS:
                r = h.loc[(region, year)]
                o = h.loc[(region, origin)]
                anchor = o["per_person"] / model.predict(region, origin, o["income"])
                p = model.predict(region, year, r["income"]) * anchor * r["population"]
                rows.append(
                    {
                        "model": model_class.name,
                        "origin": origin,
                        "year": year,
                        "horizon": year - origin,
                        "region": region,
                        "log_error": math.log(p / r["passengers"]),
                    }
                )
                predicted += p
                actual += r["passengers"]
            rows.append(
                {
                    "model": model_class.name,
                    "origin": origin,
                    "year": year,
                    "horizon": year - origin,
                    "region": "World",
                    "log_error": math.log(predicted / actual),
                }
            )
    return pd.DataFrame(rows)


def error_by_horizon(bt: pd.DataFrame, region: str = "World") -> pd.Series:
    """Root mean square log error at each horizon (years ahead)."""
    w = bt[bt["region"] == region]
    return w.groupby("horizon")["log_error"].apply(lambda e: math.sqrt((e**2).mean()))


# ---------------------------------------------------------------------------------------------
# Forecasts.


def income_path(scenario: str, last_year: int) -> pd.DataFrame:
    """Income per person by region: actual while the World Bank has it, then assumed growth."""
    a = assumptions()["income"]
    hist = income_history()
    first, last = a["central_from_years"]
    central = (hist.loc[last] / hist.loc[first]) ** (1 / (last - first)) - 1
    shift = {"low": -a["low_minus_points"], "central": 0.0, "high": a["high_plus_points"]}[scenario]
    growth = central + shift / 100
    path = hist.copy()
    for year in range(int(hist.index.max()) + 1, last_year + 1):
        path.loc[year] = path.loc[year - 1] * (1 + growth)
    return path.sort_index()


def faded_effect(effect: float, year: int, fade: bool = True) -> float:
    """The income effect used in a forecast year, after the fade in the assumptions."""
    settings = assumptions()["income_effect_fade"]
    target = settings["fade_to"]
    if not fade or target is None or effect <= target:
        return effect
    start = assumptions()["start_year"]
    share = min(1.0, max(0.0, (year - start) / (settings["by_year"] - start)))
    return effect + (target - effect) * share


def forecast(scenario: str = "central", model_class=IncomeModel, fade: bool = True) -> pd.DataFrame:
    """Passengers by region and year from the start year to the scenario horizon.

    For the income model, each year's flying per person grows with income at that year's
    (faded) income effect. The other models give a level for each year directly.
    """
    a = assumptions()
    first_fit, last_fit = a["fit_years"]
    start, end = a["start_year"], a["scenarios_to"]
    model = model_class().fit(fit_rows(first_fit, last_fit))
    income = income_path(scenario, end)
    pop = population_projection()
    h = history().set_index(["region", "year"])
    close = a["covid_gap_close_years"]
    rows = []
    for region in REGIONS:
        last = h.loc[(region, last_fit)]
        anchor = last["per_person"] / model.predict(region, last_fit, income.loc[last_fit, region])
        modelled_start = model.predict(region, start, income.loc[start, region]) * anchor
        gap = h.loc[(region, start), "per_person"] / modelled_start
        modelled = modelled_start
        for year in range(start, end + 1):
            weight = max(0.0, 1 - (year - start) / close)
            if year > start and isinstance(model, IncomeModel):
                effect = faded_effect(model.elasticity(region), year, fade)
                modelled *= (income.loc[year, region] / income.loc[year - 1, region]) ** effect
            elif year > start:
                modelled = model.predict(region, year, income.loc[year, region]) * anchor
            per_person = modelled * gap**weight
            if year == start:
                per_person = h.loc[(region, start), "per_person"]
            rows.append(
                {
                    "scenario": scenario,
                    "model": model_class.name,
                    "region": region,
                    "year": year,
                    "income": income.loc[year, region],
                    "population": pop.loc[year, region],
                    "per_person": per_person,
                    "passengers": per_person * pop.loc[year, region],
                }
            )
    return pd.DataFrame(rows)


def fan(central: pd.Series, errors: pd.Series, start: int) -> pd.DataFrame:
    """80% and 95% ranges around a world forecast, from backtest errors by horizon.

    Beyond the longest backtest horizon, the error grows with the square root of time, the
    usual assumption for errors that build up year by year.
    """
    longest = int(errors.index.max())
    rows = []
    for year, value in central.items():
        h = year - start
        if h <= 0:
            sigma = 0.0
        elif h <= longest:
            sigma = errors[h]
        else:
            sigma = errors[longest] * math.sqrt(h / longest)
        rows.append(
            {
                "year": year,
                "central": value,
                "low_80": value * math.exp(-1.2816 * sigma),
                "high_80": value * math.exp(1.2816 * sigma),
                "low_95": value * math.exp(-1.96 * sigma),
                "high_95": value * math.exp(1.96 * sigma),
            }
        )
    return pd.DataFrame(rows)


def co2_paths(world: dict[str, pd.Series]) -> pd.DataFrame:
    """World aviation CO2 for each traffic scenario and efficiency path.

    CO2 = 2019 CO2 x (passengers / 2019 passengers) x (1 - yearly improvement)^(years since 2019).
    """
    a = assumptions()
    base_year = a["co2_base_year"]
    e = pd.read_csv(PROCESSED / "climate_world_efficiency.csv").set_index("year")
    base_co2 = e.loc[base_year, "co2_gt"]
    base_pax = history().groupby("year")["passengers"].sum()[base_year]
    rows = []
    for traffic, series in world.items():
        for pace, rate in a["efficiency_per_year"].items():
            for year, pax in series.items():
                factor = (1 - rate) ** (year - base_year)
                rows.append(
                    {
                        "traffic": traffic,
                        "efficiency": pace,
                        "year": year,
                        "co2_gt": base_co2 * pax / base_pax * factor,
                    }
                )
    return pd.DataFrame(rows)


def flat_co2_rate(passenger_ratio: float, years: int) -> float:
    """Yearly efficiency gain needed to keep CO2 flat while passengers grow by this ratio."""
    return 1 - passenger_ratio ** (-1 / years)
