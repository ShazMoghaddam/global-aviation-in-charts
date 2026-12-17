"""Chapter 5. The airlines: who makes money, who recovered, and how the models compare.

Airlines report in their own currencies and financial years. Margins (operating profit divided
by revenue) need no currency conversion, so comparisons between airlines use margins. Growth is
measured in each airline's own currency. US dollars are used only to show size, converted at the
World Bank's average exchange rate for the year, and always labelled as converted.
"""

from __future__ import annotations

import math

import pandas as pd
import yaml

from ..config import MANUAL, PROCESSED
from . import data
from .core import Chapter, pct
from .regions import join

BEFORE = 2019  # last financial year that ended before COVID, for every airline
US_NETWORK = ["delta", "united", "american"]

# World Bank country whose exchange rate stands for each reporting currency.
CURRENCY_ISO3 = {
    "EUR": "EMU",
    "AED": "ARE",
    "QAR": "QAT",
    "SGD": "SGP",
    "HKD": "HKG",
    "JPY": "JPN",
    "CNY": "CHN",
    "AUD": "AUS",
    "INR": "IND",
    "MYR": "MYS",
    "ETB": "ETH",
}


def definitions() -> pd.DataFrame:
    y = yaml.safe_load((MANUAL / "airlines.yaml").read_text())["airlines"]
    return pd.DataFrame(y).T.rename_axis("airline")


def first_covid_year(year_end: int) -> int:
    """The first financial year mostly inside COVID: 2020 for calendar years, else 2021."""
    return 2020 if year_end == 12 else 2021


def build() -> Chapter:
    ch = Chapter(5, "the-airlines", "The airlines")
    f = ch.facts
    a = pd.read_csv(PROCESSED / "airlines.csv")
    d = definitions()
    a["operating_margin"] = a["operating_profit_local_mn"] / a["revenue_local_mn"]
    a["year_end"] = a["airline"].map(d["year_end"]).astype(int)
    margin = a.pivot(index="airline", columns="year", values="operating_margin")
    revenue = a.pivot(index="airline", columns="year", values="revenue_local_mn")
    name = d["name"].str.replace(r" \(.*\)", "", regex=True)
    ch.tables["margins"] = a[
        ["airline", "name", "model", "group", "currency", "year_end", "year", "operating_margin"]
    ].dropna(subset=["operating_margin"])

    # 5.1 Who makes money now: each airline's latest year, against 2019.
    rows = []
    for airline, s in margin.iterrows():
        s = s.dropna()
        if s.empty or s.index.max() < 2024:
            continue
        latest = int(s.index.max())
        rows.append(
            {
                "airline": airline,
                "name": name[airline],
                "model": d.loc[airline, "model"],
                "group": bool(d.loc[airline, "group"]),
                "latest_year": latest,
                "latest_margin": s[latest],
                "margin_2019": s.get(BEFORE, math.nan),
            }
        )
    now = pd.DataFrame(rows).sort_values("latest_margin", ascending=False).set_index("airline")
    ch.tables["latest_margins"] = now.reset_index()
    f["latest_n"] = str(len(now))
    f["top3"] = join(
        [f"{now.loc[x, 'name']} ({pct(now.loc[x, 'latest_margin'])})" for x in now.index[:3]],
        keep_order=True,
    )
    f["bottom3"] = join(
        [
            f"{now.loc[x, 'name']} ({pct(now.loc[x, 'latest_margin'], 1)})"
            for x in now.index[-3:][::-1]
        ],
        keep_order=True,
    )
    both = now.dropna(subset=["margin_2019"])
    better = both[both["latest_margin"] > both["margin_2019"] + 0.02]
    worse = both[both["latest_margin"] < both["margin_2019"] - 0.02]
    f["both_n"] = str(len(both))
    f["better_n"] = str(len(better))
    f["worse_n"] = str(len(worse))
    f["better_list"] = join(
        [
            f"{r['name']} ({pct(r['margin_2019'], 1)} to {pct(r['latest_margin'], 1)})"
            for _, r in better.sort_values("latest_margin", ascending=False).iterrows()
        ],
        keep_order=True,
    )
    f["worse_list"] = join(
        [
            f"{r['name']} ({pct(r['margin_2019'], 1)} to {pct(r['latest_margin'], 1)})"
            for _, r in worse.sort_values("latest_margin").iterrows()
        ],
        keep_order=True,
    )
    for x in [
        "emirates",
        "qatar",
        "ryanair",
        "iag",
        "lufthansa",
        "air_france_klm",
        "cathay",
        "delta",
        "southwest",
    ]:
        f[f"{x}_latest"] = pct(now.loc[x, "latest_margin"], 1)
        f[f"{x}_latest_year"] = str(int(now.loc[x, "latest_year"]))
    us_airlines = set(d[d["iso3"] == "USA"].index)
    ch.claim("every airline clearly worse than 2019 is American", set(worse.index) <= us_airlines)
    top5 = {"qatar", "emirates", "latam", "ryanair", "iag"}
    ch.claim("top five are Qatar, Emirates, LATAM, Ryanair, IAG", set(now.index[:5]) == top5)
    bottom3 = {"southwest", "american", "lufthansa"}
    ch.claim("bottom three are Southwest, American, Lufthansa", set(now.index[-3:]) == bottom3)
    last_year = now["latest_year"].max()
    f["latest_2026"] = join(list(now[now["latest_year"] == last_year]["name"]))
    ch.claim(
        "a connector airline has the highest margin", d.loc[now.index[0], "model"] == "connector"
    )
    ch.claim("Southwest has the lowest margin", now.index[-1] == "southwest")
    ch.claim(
        "IAG beats Lufthansa and Air France-KLM",
        now.loc["iag", "latest_margin"]
        > max(now.loc[["lufthansa", "air_france_klm"], "latest_margin"]),
    )
    ch.claim("Emirates and Cathay improved on 2019", {"emirates", "cathay"} <= set(better.index))
    ch.claim("Southwest and Delta are worse than 2019", {"southwest", "delta"} <= set(worse.index))

    # 5.2 The US: Southwest against the three network airlines.
    us = margin.loc[["southwest", *US_NETWORK], 2008:].T.dropna(subset=["southwest"])
    us["network_average"] = us[US_NETWORK].mean(axis=1)
    ch.tables["us_margins"] = us.rename_axis("year").reset_index()
    pre = us.loc[2008:2019]
    post = us.loc[2022:]
    ahead_pre = int((pre["southwest"] > pre["network_average"]).sum())
    ahead_post = int((post["southwest"] > post["network_average"]).sum())
    f["sw_ahead_pre"] = str(ahead_pre)
    f["sw_pre_years"] = str(len(pre))
    f["sw_ahead_post"] = str(ahead_post)
    f["sw_post_years"] = str(len(post))
    f["sw_post_first"] = str(int(post.index.min()))
    f["us_last"] = str(int(us.index.max()))
    f["sw_2019"] = pct(us.loc[BEFORE, "southwest"], 1)
    f["sw_last"] = pct(us.loc[us.index.max(), "southwest"], 1)
    f["net_2019"] = pct(us.loc[BEFORE, "network_average"], 1)
    f["net_last"] = pct(us.loc[us.index.max(), "network_average"], 1)
    f["sw_pre_avg"] = pct(pre["southwest"].mean(), 1)
    f["net_pre_avg"] = pct(pre["network_average"].mean(), 1)
    f["sw_post_avg"] = pct(post["southwest"].mean(), 1)
    f["net_post_avg"] = pct(post["network_average"].mean(), 1)
    ch.claim(
        "Southwest beat the network average in most years before COVID", ahead_pre > len(pre) / 2
    )
    ch.claim("Southwest has trailed in every year since 2022", ahead_post == 0)
    ch.claim(
        "Southwest's 2008-2019 average beat the networks'",
        pre["southwest"].mean() > pre["network_average"].mean(),
    )

    # 5.3 COVID: the worst year, and when revenue got back to 2019 (in each airline's currency).
    rows = []
    for airline in margin.index:
        if BEFORE not in revenue.columns or pd.isna(revenue.loc[airline, BEFORE]):
            continue
        ye = int(d.loc[airline, "year_end"])
        covid = margin.loc[airline, 2020:2022].dropna()
        if covid.empty:
            continue
        r = revenue.loc[airline].dropna()
        back = r[(r.index > BEFORE) & (r >= r[BEFORE])]
        rows.append(
            {
                "airline": airline,
                "name": name[airline],
                "year_end": ye,
                "first_covid_year": first_covid_year(ye),
                "worst_margin": covid.min(),
                "worst_year": int(covid.idxmin()),
                "revenue_back_to_2019": int(back.index[0]) if len(back) else None,
            }
        )
    covid = pd.DataFrame(rows).sort_values("worst_margin").set_index("airline")
    ch.tables["covid"] = covid.reset_index()
    f["covid_n"] = str(len(covid))
    worst = []
    for x in covid.index[:3]:
        r = covid.loc[x]
        worst.append(f"{r['name']} ({pct(r['worst_margin'])} in {r['worst_year']})")
    f["worst3"] = join(worst, keep_order=True)
    f["mildest"] = f"{covid.iloc[-1]['name']} ({pct(covid.iloc[-1]['worst_margin'])})"
    by_year = covid["revenue_back_to_2019"].value_counts().sort_index()
    f["back_by_2022"] = str(int(by_year[by_year.index <= 2022].sum()))
    f["back_by_2023"] = str(int(by_year[by_year.index <= 2023].sum()))
    f["back_last"] = join(
        sorted(covid[covid["revenue_back_to_2019"] == by_year.index.max()]["name"])
    )
    f["back_last_year"] = str(int(by_year.index.max()))
    f["ryanair_rev_growth"] = pct(
        revenue.loc["ryanair"].dropna().iloc[-1] / revenue.loc["ryanair", BEFORE] - 1
    )
    f["ryanair_rev_year"] = str(int(revenue.loc["ryanair"].dropna().index.max()))
    last_back = covid[covid["revenue_back_to_2019"] == by_year.index.max()].index
    ch.claim("the last to recover were Asian", (d.loc[last_back, "region"] == "Asia-Pacific").all())
    ch.claim("most were back by 2023", by_year[by_year.index <= 2023].sum() > len(covid) / 2)
    ch.claim("every airline lost money in its worst COVID year", (covid["worst_margin"] < 0).all())
    ch.claim("LATAM had the deepest loss", covid.index[0] == "latam")

    # 5.4 Size, in US dollars (converted), for each airline's latest year.
    fx = data.indicator("usd_exchange_rate_lcu", aggregates=True)
    rows = []
    for airline in d.index:
        r = revenue.loc[airline].dropna() if airline in revenue.index else pd.Series(dtype=float)
        r = r[r.index <= int(fx.columns.max())]
        if r.empty:
            continue
        year = int(r.index.max())
        cur = d.loc[airline, "currency"]
        rate = 1.0 if cur == "USD" else fx.loc[CURRENCY_ISO3[cur], year]
        rows.append(
            {
                "airline": airline,
                "name": name[airline],
                "group": bool(d.loc[airline, "group"]),
                "year": year,
                "currency": cur,
                "revenue_local_mn": r[year],
                "usd_per_unit": 1 / rate,
                "revenue_usd_bn_converted": r[year] / rate / 1000,
            }
        )
    size = pd.DataFrame(rows)
    no_rate = size[size["revenue_usd_bn_converted"].isna()]
    f["size_no_rate"] = join(list(no_rate["name"]))
    size = size.dropna(subset=["revenue_usd_bn_converted"])
    size = size.sort_values("revenue_usd_bn_converted", ascending=False)
    f["size_year"] = join(sorted({str(y) for y in size["year"]}))
    ch.tables["size_usd_converted"] = size
    s = size.set_index("airline")
    f["size_top"] = join(
        [
            f"{s.loc[x, 'name']} (${s.loc[x, 'revenue_usd_bn_converted']:.0f} billion)"
            for x in size["airline"][:3]
        ],
        keep_order=True,
    )
    f["size_n"] = str(len(size))
    f["ryanair_usd"] = f"${s.loc['ryanair', 'revenue_usd_bn_converted']:.0f} billion"
    f["emirates_usd"] = f"${s.loc['emirates', 'revenue_usd_bn_converted']:.0f} billion"
    f["size_groups"] = join([s.loc[x, "name"] for x in size["airline"][:6] if s.loc[x, "group"]])
    ch.claim(
        "the three US network airlines are the biggest", set(size["airline"][:3]) == set(US_NETWORK)
    )
    return ch
