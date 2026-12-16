"""Chapter 9. Shocks: 9/11, SARS, 2008, COVID, and how fast each region recovered."""

from __future__ import annotations

import pandas as pd

from . import data
from .core import Chapter, pct, year_or_not_yet
from .regions import join

LAST = 2023  # last year of the World Bank series

# Each shock is measured against the last normal year before it.
SHOCKS = [
    ("9/11", 2000, 2001),
    ("SARS", 2002, 2003),
    ("Financial crisis", 2007, 2008),
    ("COVID", 2019, 2020),
]


def build() -> Chapter:
    ch = Chapter(9, "shocks", "Shocks")
    f = ch.facts
    pax = data.indicator("air_passengers")
    c = data.countries().set_index("iso3")
    index = data.group_index(pax, c["region"])
    index["World"] = data.chain_index(pax)[0]

    rows = []
    for shock, base, start in SHOCKS:
        for region in index.columns:
            s = index[region]
            window = s.loc[start : min(start + 3, LAST)] / s[base]
            back = data.first_year_back(s, base)
            rows.append(
                {
                    "shock": shock,
                    "base_year": base,
                    "region": region,
                    "first_year_change": s[start] / s[base] - 1,
                    "worst_change": window.min() - 1,
                    "worst_year": int(window.idxmin()),
                    "back_to_base_year": back,
                    "years_to_recover": back - base if back else None,
                }
            )
    table = pd.DataFrame(rows)
    ch.tables["shock_recoveries"] = table
    ch.tables["regional_index"] = index.loc[1995:LAST].rename_axis("year").reset_index()
    t = table.set_index(["shock", "region"])

    def get(shock: str, region: str, col: str):
        value = t.loc[(shock, region), col]
        if col == "back_to_base_year":
            return None if pd.isna(value) else int(value)
        return value

    # 9/11 hit North America for three years.
    na911 = [
        index["North America"][y] / index["North America"][2000] - 1 for y in (2001, 2002, 2003)
    ]
    f["na_2001"], f["na_2002"], f["na_2003"] = (pct(-x) for x in na911)
    f["na_911_back"] = str(get("9/11", "North America", "back_to_base_year"))
    f["world_911_back"] = str(get("9/11", "World", "back_to_base_year"))
    ch.claim(
        "the world took until 2004 to recover from 9/11",
        get("9/11", "World", "back_to_base_year") == 2004,
    )
    grew_2001 = [r for r in index.columns if r != "World" and index[r][2001] > index[r][2000]]
    f["grew_2001"] = join(grew_2001)
    ch.claim("North America fell for three years after 9/11", all(x < 0 for x in na911))
    ch.claim("North America's fall deepened each year to 2003", na911[0] > na911[1] > na911[2])
    ch.claim(
        "North America was back by 2004", get("9/11", "North America", "back_to_base_year") == 2004
    )

    # SARS: barely visible in the yearly data, huge in the monthly data.
    m = data.hub_monthly()
    sars = {}
    for hub in ["HKG", "SIN"]:
        s = m[m["hub"] == hub].set_index("month")["passengers"]
        sars[hub] = pd.Series(
            {mo: s[f"2003-{mo:02d}"] / s[f"2002-{mo:02d}"] - 1 for mo in range(1, 13)}
        )
    sars_table = pd.DataFrame(sars).rename_axis("month_2003").reset_index()
    ch.tables["sars_monthly_vs_2002"] = sars_table
    f["hkg_sars_worst"] = pct(-sars["HKG"].min())
    f["hkg_sars_month"] = month_name(int(sars["HKG"].idxmin()))
    f["sin_sars_worst"] = pct(-sars["SIN"].min())
    f["eap_2003"] = pct(-(get("SARS", "East Asia & Pacific", "first_year_change")))
    back = sars["HKG"][sars["HKG"].index > sars["HKG"].idxmin()]
    f["hkg_sars_normal"] = month_name(int(back[back > -0.01].index[0]))
    for hub in ["HKG", "SIN"]:
        series = m[m["hub"] == hub].set_index("month")["passengers"]
        yoy = {}
        for k in series.index:
            prev = f"{int(k[:4]) - 1}{k[4:]}"
            if prev in series.index and k < "2020-01":
                yoy[k] = series[k] / series[prev] - 1
        ch.claim(
            f"SARS was {hub}'s worst month before COVID", min(yoy, key=yoy.get).startswith("2003")
        )
    ch.claim("SARS cut Hong Kong by over two-thirds in its worst month", sars["HKG"].min() < -2 / 3)
    ch.claim(
        "East Asia & Pacific fell in 2003",
        get("SARS", "East Asia & Pacific", "first_year_change") < 0,
    )
    ch.claim(
        "SARS cost East Asia less than 5% for the year",
        get("SARS", "East Asia & Pacific", "first_year_change") > -0.05,
    )

    # The financial crisis: North America fell, the world as a whole barely moved.
    f["na_2009"] = pct(-(index["North America"][2009] / index["North America"][2007] - 1))
    f["world_2009"] = pct(abs(index["World"][2009] / index["World"][2007] - 1), digits=1)
    f["na_gfc_back"] = year_or_not_yet(
        get("Financial crisis", "North America", "back_to_base_year"), LAST
    )
    ch.claim(
        "World passengers changed less than 1% 2007-2009",
        abs(index["World"][2009] / index["World"][2007] - 1) < 0.01,
    )
    ch.claim(
        "North America fell in the financial crisis",
        index["North America"][2009] < index["North America"][2007],
    )

    # COVID.
    covid = table[table["shock"] == "COVID"].set_index("region")
    f["world_2020"] = pct(-covid.loc["World", "first_year_change"])
    f["world_2023"] = pct(-(index["World"][LAST] / index["World"][2019] - 1))
    recovered = sorted(
        r for r in covid.index if r != "World" and pd.notna(covid.loc[r, "back_to_base_year"])
    )
    not_yet = sorted(
        r for r in covid.index if r != "World" and pd.isna(covid.loc[r, "back_to_base_year"])
    )
    f["covid_recovered"] = join(recovered)
    f["covid_not_yet"] = join(not_yet)
    f["eap_2022"] = pct(
        -(index["East Asia & Pacific"][2022] / index["East Asia & Pacific"][2019] - 1)
    )
    f["na_2022"] = pct(-(index["North America"][2022] / index["North America"][2019] - 1))
    f["ssa_2023"] = pct(
        -(index["Sub-Saharan Africa"][LAST] / index["Sub-Saharan Africa"][2019] - 1)
    )
    ch.claim(
        "COVID cut world passengers by more than half in 2020",
        covid.loc["World", "first_year_change"] < -0.5,
    )
    ch.claim(
        "East Asia was the slowest major region to recover by 2022",
        (index.loc[2022] / index.loc[2019]).drop("World").idxmin() == "East Asia & Pacific",
    )
    w = index["World"]
    like = [y for y in range(2000, 2019) if w[y] <= w[LAST]]
    f["world_2023_like_year"] = str(max(like))
    worst_other = table[(table["shock"] != "COVID") & (table["region"] == "World")]
    ch.claim(
        "COVID is the only shock to cut the world by over half",
        (worst_other["worst_change"] > -0.5).all(),
    )
    ch.claim(
        "every other shock was recovered within four years",
        (worst_other["back_to_base_year"] - worst_other["base_year"] <= 4).all(),
    )
    ch.claim(
        "the world had not recovered from COVID by 2023",
        pd.isna(covid.loc["World", "back_to_base_year"]),
    )

    # Hong Kong, month by month, against 2018 (the second half of 2019 was hit by protests).
    hk = m[m["hub"] == "HKG"].set_index("month")["passengers"]
    months = [k for k in hk.index if k >= "2020-01"]
    hk_rows = [
        {
            "month": k,
            "vs_2018": hk[k] / hk["2018" + k[4:]] - 1,
            "vs_2019": hk[k] / hk["2019" + k[4:]] - 1,
        }
        for k in months
    ]
    hkt = pd.DataFrame(hk_rows)
    ch.tables["hong_kong_monthly_recovery"] = hkt
    low = hkt.loc[hkt["vs_2019"].idxmin()]
    f["hkg_low_month"] = month_label(low["month"])
    f["hkg_low_share"] = pct(1 + low["vs_2019"], digits=1)
    latest_year = int(hk.index.max()[:4])
    ys = [k for k in hk.index if k.startswith(str(latest_year))]
    f["hkg_latest_period"] = f"{month_label(ys[0])} to {month_label(ys[-1])}"
    f["hkg_latest_vs_2018"] = pct(1 - sum(hk[k] for k in ys) / sum(hk["2018" + k[4:]] for k in ys))
    f["hkg_latest_vs_2019"] = pct(1 - sum(hk[k] for k in ys) / sum(hk["2019" + k[4:]] for k in ys))
    h2 = sum(hk[f"2019-{i:02d}"] for i in range(7, 13)) / sum(
        hk[f"2018-{i:02d}"] for i in range(7, 13)
    )
    f["hkg_2019_h2"] = pct(1 - h2)
    first_back = hkt[hkt["vs_2019"] >= 0]["month"]
    f["hkg_first_month_back_2019"] = month_label(first_back.iloc[0])
    ch.claim(
        "Hong Kong still below 2018 in its latest year",
        sum(hk[k] for k in ys) < sum(hk["2018" + k[4:]] for k in ys),
    )
    ch.claim("Hong Kong never matched 2018 in any month since 2020", (hkt["vs_2018"] < 0).all())
    return ch


def month_name(n: int) -> str:
    return [
        "January",
        "February",
        "March",
        "April",
        "May",
        "June",
        "July",
        "August",
        "September",
        "October",
        "November",
        "December",
    ][n - 1]


def month_label(ym: str) -> str:
    return f"{month_name(int(ym[5:7]))} {ym[:4]}"
