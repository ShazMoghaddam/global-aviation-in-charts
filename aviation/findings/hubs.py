"""Chapter 3. The hubs: the major airports and city airport systems in every region."""

from __future__ import annotations

import statistics

import pandas as pd

from . import data
from .core import Chapter, pct, times
from .regions import join

PEAK, LONG_FROM = 2019, 2005
TOP = 10


def build() -> Chapter:
    ch = Chapter(3, "the-hubs", "The hubs")
    f = ch.facts
    h = data.hubs()
    names = h.drop_duplicates("hub").set_index("hub")["name"]
    complete = h[h["complete"]]
    wide = complete.pivot(index="hub", columns="year", values="passengers")
    region = h.drop_duplicates("hub").set_index("hub")["region"]
    ch.tables["hub_passengers"] = h[
        ["hub", "name", "region", "kind", "year", "passengers", "complete"]
    ]

    # The latest complete year for each hub.
    latest = complete.sort_values("year").groupby("hub").tail(1).set_index("hub")
    latest = latest.sort_values("passengers", ascending=False)
    latest["rank"] = range(1, len(latest) + 1)
    ch.tables["latest_ranking"] = latest[
        ["rank", "name", "region", "year", "passengers"]
    ].reset_index()
    never = sorted(set(h["hub"]) - set(latest.index))
    f["hubs_total"] = str(h["hub"].nunique())
    f["hubs_ranked"] = str(len(latest))
    f["never_complete"] = join([names[x] for x in never])
    top = latest.head(TOP)
    f["top1_name"] = top["name"].iloc[0]
    f["top1_pax"] = millions_text(top["passengers"].iloc[0])
    f["top1_year"] = str(int(top["year"].iloc[0]))
    f["top2_name"] = top["name"].iloc[1]
    f["top2_pax"] = millions_text(top["passengers"].iloc[1])
    f["top_years"] = join(sorted({str(int(y)) for y in top["year"]}))
    counts = top["region"].value_counts()
    f["top_na"] = words(counts.get("North America", 0))
    f["top_ap"] = words(counts.get("Asia-Pacific", 0))
    f["top_eu"] = words(counts.get("Europe", 0))
    f["top_me"] = words(counts.get("Middle East", 0))
    f["top_list"] = ", ".join(
        f"{r['name']} ({millions_text(r['passengers'])})" for _, r in top.iterrows()
    )
    ch.claim("Atlanta is the busiest hub", top.index[0] == "ATL")
    ch.claim("the top ten mixes four regions", counts.size == 4)

    # Since 2019: only hubs with a complete 2019 and a complete year after it.
    since = latest[(latest["year"] > PEAK) & latest.index.isin(wide[PEAK].dropna().index)].copy()
    since["vs_2019"] = since["passengers"] / wide.loc[since.index, PEAK]
    since = since.sort_values("vs_2019", ascending=False)
    ch.tables["since_2019"] = since[
        ["name", "region", "year", "passengers", "vs_2019"]
    ].reset_index()
    above = since[since["vs_2019"] >= 1]
    f["since_n"] = str(len(since))
    f["since_above"] = str(len(above))
    f["since_below"] = str(len(since) - len(above))
    f["since_left_out"] = join([names[x] for x in sorted(set(latest.index) - set(since.index))])
    for i, (_hub, r) in enumerate(since.head(3).iterrows(), start=1):
        f[f"gain{i}"] = f"{r['name']} ({pct(r['vs_2019'] - 1, sign=True)})"
    for i, (_hub, r) in enumerate(since.tail(4).iloc[::-1].iterrows(), start=1):
        f[f"loss{i}"] = f"{r['name']} ({pct(r['vs_2019'] - 1, sign=True)})"
    f["pek_vs_2019"] = pct(1 - since.loc["PEK", "vs_2019"])
    f["hkg_vs_2019"] = pct(1 - since.loc["HKG", "vs_2019"])
    f["lax_vs_2019"] = pct(1 - since.loc["LAX", "vs_2019"])
    f["den_vs_2019"] = pct(since.loc["DEN", "vs_2019"] - 1)
    f["dfw_vs_2019"] = pct(since.loc["DFW", "vs_2019"] - 1)
    f["doh_vs_2019"] = pct(since.loc["DOH", "vs_2019"] - 1)
    f["dxb_vs_2019"] = pct(since.loc["DXB", "vs_2019"] - 1)
    ch.claim("Doha grew most since 2019", since.index[0] == "DOH")
    ch.claim("Beijing Capital fell most since 2019", since.index[-1] == "PEK")
    ch.claim(
        "Hong Kong and Los Angeles are still well below 2019",
        (since.loc[["HKG", "LAX"], "vs_2019"] < 0.9).all(),
    )
    v = since["vs_2019"]
    ch.claim(
        "Denver and Dallas grew while Los Angeles fell", v["DEN"] > 1 < v["DFW"] and v["LAX"] < 1
    )

    # The long view, 2005 to 2019, for the hubs with complete data in both years.
    long = wide[[LONG_FROM, PEAK]].dropna()
    growth = (long[PEAK] / long[LONG_FROM]).sort_values(ascending=False)
    lt = pd.DataFrame(
        {"name": names[growth.index], "region": region[growth.index], "growth": growth}
    )
    ch.tables["growth_2005_2019"] = lt.rename_axis("hub").reset_index()
    f["long_n"] = str(len(long))
    by_region = {
        r: statistics.median(lt[lt["region"] == r]["growth"]) for r in lt["region"].unique()
    }
    f["long_fastest"] = join(
        [f"{names[x]} ({times(growth[x])})" for x in growth.index[:3]], keep_order=True
    )
    f["long_slowest"] = f"{names[growth.index[-1]]} ({pct(growth.iloc[-1] - 1, sign=True)})"
    f["long_europe_median"] = pct(by_region["Europe"] - 1)
    f["long_europe_hubs"] = join(sorted(names[x] for x in lt[lt["region"] == "Europe"].index))
    china = ["PVG", "CAN", "PEK"]
    ch.claim(
        "no 2005 figure for Dubai, Istanbul, Delhi or Atlanta",
        not {"DXB", "IST", "DEL", "ATL"} & set(long.index),
    )
    f["long_china_min"] = times(growth[china].min())
    ch.claim("Shanghai Pudong and Guangzhou more than tripled", (growth[["PVG", "CAN"]] > 3).all())
    ch.claim("Heathrow grew least", growth.index[-1] == "LHR")
    europe_max = lt[lt["region"] == "Europe"]["growth"].max()
    ch.claim(
        "every Chinese hub grew faster than every European hub", growth[china].min() > europe_max
    )
    return ch


def millions_text(n: float) -> str:
    return f"{n / 1e6:.1f} million"


def words(n: int) -> str:
    return ["none", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"][
        n
    ]
