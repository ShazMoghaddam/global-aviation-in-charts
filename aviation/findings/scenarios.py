"""Chapter 10. Scenarios to 2035 and 2045: passengers and CO2."""

from __future__ import annotations

import pandas as pd

from .. import models as m
from ..config import PROCESSED
from .core import Chapter, number, pct, times
from .regions import join

SCENARIOS = ["low", "central", "high"]


def world(f: pd.DataFrame) -> pd.Series:
    return f.groupby("year")["passengers"].sum()


def bn(x: float, digits: int = 1) -> str:
    return f"{x / 1e9:.{digits}f} billion"


def build() -> Chapter:
    ch = Chapter(10, "scenarios", "Scenarios to 2035 and 2045")
    f = ch.facts
    a = m.assumptions()
    start, to, far = a["start_year"], a["forecast_to"], a["scenarios_to"]
    first_fit, last_fit = a["fit_years"]
    f.update(
        {
            "start": str(start),
            "to": str(to),
            "far": str(far),
            "fit_from": str(first_fit),
            "fit_to": str(last_fit),
        }
    )

    # 10.1 What drives flying: each region's income effect.
    model = m.IncomeModel().fit(m.fit_rows(first_fit, last_fit))
    effects = pd.Series(model.b).sort_values(ascending=False)
    ch.tables["income_effects"] = (
        effects.rename("income_effect").rename_axis("region").reset_index()
    )
    f["effects_list"] = join([f"{r} {number(v, 1)}" for r, v in effects.items()], keep_order=True)
    f["na_effect"] = number(model.b["North America"], 2)
    f["eca_effect"] = number(model.b["Europe & Central Asia"], 1)
    f["eap_effect"] = number(model.b["East Asia & Pacific"], 1)
    f["fit_r2"] = pct(model.r2)
    fade = a["income_effect_fade"]
    f["fade_to"] = number(fade["fade_to"], 0)
    f["fade_by"] = str(fade["by_year"])
    ch.claim(
        "North America is the only region below 1",
        list(effects[effects < 1].index) == ["North America"],
    )
    ch.claim(
        "Latin America has the highest effect", effects.index[0] == "Latin America & Caribbean"
    )

    # Forecasts.
    runs = {sc: m.forecast(sc) for sc in SCENARIOS}
    unfaded = {sc: m.forecast(sc, fade=False) for sc in SCENARIOS}
    w = {sc: world(runs[sc]) for sc in SCENARIOS}
    wu = {sc: world(unfaded[sc]) for sc in SCENARIOS}
    hist = m.history().groupby("year")["passengers"].sum()
    ch.tables["regional_forecast"] = pd.concat(runs.values(), ignore_index=True)
    ch.tables["world_scenarios"] = (
        pd.DataFrame(
            {
                **{f"{sc}": w[sc] for sc in SCENARIOS},
                **{f"{sc}_no_fade": wu[sc] for sc in SCENARIOS},
            }
        )
        .rename_axis("year")
        .reset_index()
    )

    # 10.2 Central forecast to 2035, with the backtest range.
    bt = {cls.name: m.backtest(cls) for cls in m.MODELS}
    errors = m.error_by_horizon(bt["income"])
    band = m.fan(w["central"].loc[start:to], errors, start)
    history_rows = pd.DataFrame(
        {"year": hist.loc[1995:start].index, "actual": hist.loc[1995:start].values}
    )
    ch.tables["fan_to_2035"] = history_rows.merge(band, on="year", how="outer")
    b = band.set_index("year")
    f["pax_2019"] = bn(hist[last_fit], 2)
    f["pax_start"] = bn(hist[start], 2)
    f["pax_2025"] = bn(w["central"][2025], 1)
    f["central_to"] = bn(w["central"][to])
    f["low80_to"] = bn(b.loc[to, "low_80"])
    f["high80_to"] = bn(b.loc[to, "high_80"])
    f["low95_to"] = bn(b.loc[to, "low_95"])
    f["high95_to"] = bn(b.loc[to, "high_95"])
    growth = (w["central"][to] / w["central"][start]) ** (1 / (to - start)) - 1
    f["central_growth"] = pct(growth, 1)
    f["central_vs_2019"] = times(w["central"][to] / hist[last_fit])
    f["error_h12"] = pct(errors[to - start])
    ch.claim("central 2035 is above 2019", w["central"][to] > hist[last_fit])
    ch.claim("2025 forecast is about 5 billion", 4.8e9 < w["central"][2025] < 5.2e9)

    # Cross-checks: the other two models, same central income.
    trend = world(m.forecast("central", m.TrendModel))
    ml = world(m.forecast("central", m.MachineLearningModel))
    f["trend_to"] = bn(trend[to])
    f["ml_to"] = bn(ml[to])
    ch.tables["models_compared"] = (
        pd.DataFrame({"income": w["central"], "trend": trend, "machine_learning": ml})
        .rename_axis("year")
        .reset_index()
    )
    ch.claim(
        "the trend model is inside the 95% range",
        b.loc[to, "low_95"] <= trend[to] <= b.loc[to, "high_95"],
    )

    # 10.3 Where growth comes from.
    central = runs["central"].pivot(index="year", columns="region", values="passengers")
    shares = central.div(central.sum(axis=1), axis=0)
    added = central.loc[to] - central.loc[start]
    share_of_growth = (added / added.sum()).sort_values(ascending=False)
    ch.tables["regional_shares_forecast"] = (
        shares.loc[[start, to, far]].T.rename_axis("region").reset_index()
    )
    f["growth_top2"] = join(
        [f"{r} ({pct(v)})" for r, v in share_of_growth.head(2).items()], keep_order=True
    )
    f["eap_share_start"] = pct(shares.loc[start, "East Asia & Pacific"])
    f["eap_share_to"] = pct(shares.loc[to, "East Asia & Pacific"])
    f["sa_share_start"] = pct(shares.loc[start, "South Asia"], 1)
    f["sa_share_far"] = pct(shares.loc[far, "South Asia"])
    f["na_share_start"] = pct(shares.loc[start, "North America"])
    f["na_share_far"] = pct(shares.loc[far, "North America"])
    f["sa_growth_far"] = times(central.loc[far, "South Asia"] / central.loc[start, "South Asia"])
    f["ssa_share_far"] = pct(shares.loc[far, "Sub-Saharan Africa"], 1)
    passes = [
        y for y in central.index if central.loc[y, "South Asia"] > central.loc[y, "North America"]
    ]
    f["sa_passes_na"] = str(passes[0]) if passes else f"not by {far}"
    asia = share_of_growth[["East Asia & Pacific", "South Asia"]].sum()
    f["asia_growth_share"] = pct(asia)
    ch.claim("Asia provides most of the growth", asia > 0.5)
    ch.claim("East Asia & Pacific adds the most", share_of_growth.index[0] == "East Asia & Pacific")
    ch.claim(
        "Sub-Saharan Africa stays under 3% of passengers",
        shares.loc[far, "Sub-Saharan Africa"] < 0.03,
    )

    # 10.4 Scenarios to 2045, and the sensitivity to the fade.
    for sc in SCENARIOS:
        f[f"{sc}_far"] = bn(w[sc][far])
        f[f"{sc}_far_nofade"] = bn(wu[sc][far])
        f[f"{sc}_growth_far"] = pct((w[sc][far] / w[sc][2025]) ** (1 / (far - 2025)) - 1, 1)
    f["central_far_vs_start"] = times(w["central"][far] / w["central"][start])
    ch.claim(
        "Airbus's 10 billion sits between low and central", w["low"][far] < 10e9 < w["central"][far]
    )
    africa_shares = []
    for sc in SCENARIOS:
        by_region = runs[sc][runs[sc]["year"] == far].set_index("region")["passengers"]
        africa_shares.append(by_region["Sub-Saharan Africa"] / by_region.sum())
    sub_saharan = max(africa_shares) < 0.03
    ch.claim("Sub-Saharan Africa stays under 3% in every scenario", sub_saharan)
    ch.claim("fade lowers the central case", w["central"][far] < wu["central"][far])

    # 10.5 CO2.
    co2 = m.co2_paths({sc: w[sc].loc[start:far] for sc in SCENARIOS})
    ch.tables["co2_scenarios"] = co2
    grid = co2[co2["year"] == far].pivot(index="traffic", columns="efficiency", values="co2_gt")
    e = pd.read_csv(PROCESSED / "climate_world_efficiency.csv").set_index("year")
    co2_2019 = e.loc[a["co2_base_year"], "co2_gt"]
    f["co2_2019"] = number(co2_2019, 2)
    f["co2_central"] = number(grid.loc["central", "central"], 2)
    f["co2_central_change"] = pct(grid.loc["central", "central"] / co2_2019 - 1, sign=True)
    f["co2_best"] = number(grid.loc["low", "fast"], 2)
    f["co2_worst"] = number(grid.loc["high", "slow"], 2)
    ratio = w["central"][far] / hist[a["co2_base_year"]]
    needed = m.flat_co2_rate(ratio, far - a["co2_base_year"])
    f["flat_rate"] = pct(needed, 1)
    f["eff_central"] = pct(a["efficiency_per_year"]["central"], 1)
    f["eff_fast"] = pct(a["efficiency_per_year"]["fast"], 1)
    f["eff_slow"] = pct(a["efficiency_per_year"]["slow"], 1)
    below = [(t, p) for t in grid.index for p in grid.columns if grid.loc[t, p] < co2_2019]
    f["below_2019_cases"] = (
        join([f"{t} traffic with {p} efficiency" for t, p in below]) if below else "none"
    )
    per = e["co2_g_per_rpk"]
    past_best = max(1 - (per[2010] / per[1995]) ** (1 / 15), 1 - (per[2019] / per[2010]) ** (1 / 9))
    ch.claim("keeping CO2 flat needs a faster pace than any past period", needed > past_best)
    ch.claim("no combination ends below 2019", not below)
    ch.claim("central CO2 in 2045 is above 2019", grid.loc["central", "central"] > co2_2019)
    ch.claim(
        "keeping CO2 flat needs faster gains than the 2010s",
        needed > a["efficiency_per_year"]["central"],
    )

    # 10.6 How good are the models.
    rows = []
    for name, frame in bt.items():
        e_h = m.error_by_horizon(frame)
        bias = frame[frame["region"] == "World"]["log_error"].mean()
        rows.append(
            {
                "model": name,
                "error_1_year": e_h[1],
                "error_5_years": e_h[5],
                "error_10_years": e_h[10],
                "average_bias": bias,
            }
        )
    quality = pd.DataFrame(rows).set_index("model")
    ch.tables["backtest"] = quality.reset_index()
    for name in quality.index:
        for col, key in [
            ("error_1_year", "e1"),
            ("error_5_years", "e5"),
            ("error_10_years", "e10"),
        ]:
            f[f"{name}_{key}"] = pct(quality.loc[name, col])
    f["income_bias"] = pct(-quality.loc["income", "average_bias"])
    f["bt_from"], f["bt_to"] = (str(x) for x in a["backtest_origins_from_to"])
    ch.claim(
        "machine learning is worst at 10 years",
        quality["error_10_years"].idxmax() == "machine_learning",
    )
    ch.claim("every model under-forecast the past", (quality["average_bias"] < 0).all())
    ch.claim(
        "trend beats income at 5 years",
        quality.loc["trend", "error_5_years"] < quality.loc["income", "error_5_years"],
    )
    return ch
