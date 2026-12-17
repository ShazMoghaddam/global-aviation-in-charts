"""Bezel Charts for the report site, in dark and light themes.

Each builder takes a theme and returns {name: Chart}. Charts are drawn from the same tables
the findings use, so a chart can never disagree with the text beside it. Every region, income
group and country keeps its own colour on every chart, so a reader learns the colours once.

`FINDING_CHARTS` says which charts sit under which finding (by its number, such as "1.3").
"""

from __future__ import annotations

from collections.abc import Callable
from functools import cache

import bezel_charts as bc
import pandas as pd

from .findings import airlines as airlines_ch
from .findings import (
    climate,
    economy,
    flying,
    head_to_head,
    hubs,
    regions,
    scenarios,
    shocks,
    technology,
)

THEMES = ("dark", "light")
WIDE = 760
HALF = 372

# Colours. Dark-theme colours are bright enough for the board; light-theme ones are deeper.
COLOURS = {
    "dark": {
        "accent": "#FFCD00",
        "East Asia & Pacific": "#FF8A5B",
        "Europe & Central Asia": "#7CC4FF",
        "North America": "#9FA1FF",
        "Latin America & Caribbean": "#5EE6C8",
        "Middle East & North Africa": "#FFC857",
        "South Asia": "#F675A8",
        "Sub-Saharan Africa": "#C6D365",
        "World": "#F4EFE6",
        "High income": "#7CC4FF",
        "Upper middle income": "#5EE6C8",
        "Lower middle income": "#FFC857",
        "Low income": "#F675A8",
        "CHN": "#FF8A5B",
        "IND": "#F675A8",
        "BRA": "#5EE6C8",
        "IDN": "#FFC857",
        "NGA": "#C6D365",
        "income": "#5EE6C8",
        "airport": "#7CC4FF",
        "Oceania": "#B79CFF",
        "network": "#7CC4FF",
        "connector": "#FFC857",
        "low_cost": "#F675A8",
        "emerging": "#5EE6C8",
        "low": "#7CC4FF",
        "central": "#FFCD00",
        "high": "#F675A8",
        "trend": "#5EE6C8",
        "machine_learning": "#B79CFF",
        "booking": "#7CC4FF",
        "expedia": "#FFC857",
        "marriott": "#F675A8",
        "hilton": "#5EE6C8",
        "boeing": "#7CC4FF",
        "airbus": "#FF8A5B",
        "southwest": "#F675A8",
        "network_average": "#7CC4FF",
        "HKG": "#FF8A5B",
        "SIN": "#5EE6C8",
        "domestic": "#5EE6C8",
        "international": "#7CC4FF",
        "up": "#5EE6C8",
        "down": "#F675A8",
    },
    "light": {
        "accent": "#0047BB",
        "East Asia & Pacific": "#EE6431",
        "Europe & Central Asia": "#2F8FE0",
        "North America": "#6E70F0",
        "Latin America & Caribbean": "#16A884",
        "Middle East & North Africa": "#D99A0E",
        "South Asia": "#E2508C",
        "Sub-Saharan Africa": "#7E8F1C",
        "World": "#17161F",
        "High income": "#2F8FE0",
        "Upper middle income": "#16A884",
        "Lower middle income": "#D99A0E",
        "Low income": "#E2508C",
        "CHN": "#EE6431",
        "IND": "#E2508C",
        "BRA": "#16A884",
        "IDN": "#D99A0E",
        "NGA": "#7E8F1C",
        "income": "#16A884",
        "airport": "#2F8FE0",
        "Oceania": "#8E5BD0",
        "network": "#2F8FE0",
        "connector": "#D99A0E",
        "low_cost": "#E2508C",
        "emerging": "#16A884",
        "low": "#2F8FE0",
        "central": "#0047BB",
        "high": "#E2508C",
        "trend": "#16A884",
        "machine_learning": "#8E5BD0",
        "booking": "#2F8FE0",
        "expedia": "#D99A0E",
        "marriott": "#E2508C",
        "hilton": "#16A884",
        "boeing": "#2F8FE0",
        "airbus": "#EE6431",
        "southwest": "#E2508C",
        "network_average": "#2F8FE0",
        "HKG": "#EE6431",
        "SIN": "#16A884",
        "domestic": "#16A884",
        "international": "#2F8FE0",
        "up": "#12A383",
        "down": "#D63F7C",
    },
}


# Hub regions and continents reuse the colour of the World Bank region they belong to.
ALIASES = {
    "Asia-Pacific": "East Asia & Pacific",
    "Asia": "East Asia & Pacific",
    "Europe": "Europe & Central Asia",
    "Latin America": "Latin America & Caribbean",
    "South America": "Latin America & Caribbean",
    "Middle East": "Middle East & North Africa",
    "Africa": "Sub-Saharan Africa",
}


# The chart panels in the report's own colours (Bezel Charts custom themes, 1.18.0+): a
# near-black panel on the dark board, warm paper on the light page. Everything else keeps
# Bezel's colours for that base theme.
PANELS = {
    "dark": {
        "base": "dark",
        "tile": "#131313",
        "bezel": "#000000",
        "fg": "#f4efe6",
        "muted": "#9a948a",
        "grid": "#2a2722",
    },
    "light": {
        "base": "light",
        "tile": "#fffdf8",
        "bezel": "#000000",
        "fg": "#141414",
        "muted": "#5d5850",
        "grid": "#e6e0d4",
    },
}


def colour(key: str, theme: str) -> str:
    return COLOURS[theme][ALIASES.get(key, key)]


def colours(keys, theme: str) -> list[str]:
    return [colour(k, theme) for k in keys]


def years(data):
    """Years as text labels, so every chart shows them on its x-axis (and notes can find them)."""
    out = data.copy()
    out.index = [str(i) for i in out.index]
    return out


@cache
def chapter(module) -> object:
    return module.build()


# Chapter 1 -------------------------------------------------------------------------------------


def c1_per_person(theme: str) -> dict[str, bc.Chart]:
    w = chapter(flying).tables["world"].set_index("year")
    s = years(w["passengers_per_person"].loc[1975:].round(3))
    return {
        "c1-per-person": bc.area(
            s,
            straight=True,
            heading="Air passengers per person in the world",
            decimals=2,
            color=[colour("accent", theme)],
            notes={"2001": "9/11", "2009": "Financial crisis", "2020": "COVID"},
            theme=PANELS[theme],
            width=WIDE,
            height=300,
        )
    }


def c1_faster_than_income(theme: str) -> dict[str, bc.Chart]:
    w = chapter(flying).tables["world"].set_index("year").loc[1995:2019]
    per_person = w["growth_index"] / w["population"]
    df = pd.DataFrame(
        {
            "Flying per person": per_person / per_person[1995] * 100,
            "Income per person": w["gdp_per_person_ppp_2021"]
            / w["gdp_per_person_ppp_2021"][1995]
            * 100,
        }
    ).round(1)
    df = years(df)
    return {
        "c1-faster-than-income": bc.line(
            df,
            fill="none",
            straight=True,
            heading="Flying and income per person · 1995 = 100",
            decimals=0,
            color=[colour("accent", theme), colour("income", theme)],
            theme=PANELS[theme],
            width=WIDE,
            height=300,
        )
    }


def c1_income_groups(theme: str) -> dict[str, bc.Chart]:
    t = chapter(flying).tables["income_groups"]
    by = t.pivot(index="year", columns="income_group", values="passengers_per_person")
    order = ["High income", "Upper middle income", "Lower middle income", "Low income"]
    latest = by.loc[2019, order].round(2)
    over_time = years(by.loc[1995:2023, order].round(3))
    return {
        "c1-income-groups-2019": bc.bars(
            latest,
            heading="Per person, 2019",
            decimals=2,
            horizontal=True,
            show_values=True,
            color=colours(order, theme),
            theme=PANELS[theme],
            width=HALF,
            height=300,
        ),
        "c1-income-groups-time": bc.line(
            over_time,
            fill="none",
            straight=True,
            heading="Passengers per person by income group",
            decimals=2,
            color=colours(order, theme),
            theme=PANELS[theme],
            width=HALF,
            height=300,
        ),
    }


def c1_big_markets(theme: str) -> dict[str, bc.Chart]:
    t = chapter(flying).tables["big_markets"]
    by = t.pivot(index="year", columns="iso3", values="passengers_per_person").loc[1995:2023]
    # The US flies so much more that it would flatten the others, so it is left off the
    # chart and its figure goes in the heading.
    order = ["CHN", "BRA", "IND", "IDN", "NGA"]
    names = {"CHN": "China", "BRA": "Brazil", "IND": "India", "IDN": "Indonesia", "NGA": "Nigeria"}
    df = years(by[order].rename(columns=names).round(3))
    us = by.loc[2019, "USA"]
    return {
        "c1-big-markets": bc.line(
            df,
            fill="none",
            straight=True,
            heading=f"Passengers per person on each country's airlines · US: {us:.2f} in 2019",
            decimals=2,
            color=colours(order, theme),
            theme=PANELS[theme],
            width=WIDE,
            height=320,
        )
    }


def c1_airline_vs_airport(theme: str) -> dict[str, bc.Chart]:
    t = chapter(flying).tables["airline_base_vs_airports_2019"].set_index("country")
    keep = ["Ireland", "Hungary", "United Kingdom", "Germany", "France", "Estonia"]
    df = t.loc[keep, ["airline_passengers_per_person", "airport_passengers_per_person"]]
    df.columns = ["By airline registration", "By airport"]
    return {
        "c1-airline-vs-airport": bc.bars(
            df.round(1),
            heading="Two ways to count passengers per person, 2019",
            decimals=1,
            horizontal=True,
            show_values=True,
            color=[colour("accent", theme), colour("airport", theme)],
            theme=PANELS[theme],
            width=WIDE,
            height=360,
        )
    }


AIRLINE_SHORT = {
    "International Airlines Group": "IAG",
    "Singapore Airlines Group": "Singapore Airlines",
    "China Southern Airlines": "China Southern",
    "LATAM Airlines Group": "LATAM",
    "Delta Air Lines": "Delta",
    "United Airlines": "United",
    "American Airlines": "American",
    "Southwest Airlines": "Southwest",
    "Turkish Airlines": "Turkish",
    "Qatar Airways": "Qatar Airways",
    "Ryanair Group": "Ryanair",
    "Lufthansa Group": "Lufthansa",
    "Qantas Group": "Qantas",
    "ANA Holdings": "ANA",
    "IndiGo (InterGlobe Aviation)": "IndiGo",
    "Ethiopian Airlines Group": "Ethiopian",
}


def airline_names(names) -> list[str]:
    """Short names for charts, such as "IAG" for "International Airlines Group (British ...)"."""
    out = []
    for n in names:
        plain = n.split(" (")[0] if not n.startswith("IndiGo") else n
        out.append(AIRLINE_SHORT.get(plain, AIRLINE_SHORT.get(n, plain)))
    return out


def pct_points(x: pd.Series | pd.DataFrame, digits: int = 1):
    return (x * 100).round(digits)


REGION_ORDER = [
    "East Asia & Pacific",
    "Europe & Central Asia",
    "North America",
    "Latin America & Caribbean",
    "Middle East & North Africa",
    "South Asia",
    "Sub-Saharan Africa",
]
SHORT = {
    "East Asia & Pacific": "East Asia & Pac.",
    "Europe & Central Asia": "Europe & C. Asia",
    "Latin America & Caribbean": "Latin America",
    "Middle East & North Africa": "Middle East & N. Africa",
}


def country_label(country: str) -> str:
    """Country names short enough for chart labels, such as "UAE"."""
    name = regions.short_name(country)
    return {"United Arab Emirates": "UAE"}.get(name, name)


def short(names) -> list[str]:
    return [SHORT.get(n, n) for n in names]


# Chapter 2 -------------------------------------------------------------------------------------


def c2_shares(theme: str) -> dict[str, bc.Chart]:
    t = chapter(regions).tables["regional_shares"]
    wide = t.pivot(index="year", columns="region", values="share")[REGION_ORDER]
    df = pct_points(wide)
    df.index = [str(y) for y in df.index]
    df.columns = short(df.columns)
    return {
        "c2-shares": bc.bars(
            df,
            heading="Share of world air passengers · %",
            suffix="%",
            decimals=0,
            horizontal=True,
            stacked=True,
            color=colours(REGION_ORDER, theme),
            theme=PANELS[theme],
            width=WIDE,
            height=300,
        )
    }


def c2_growth(theme: str) -> dict[str, bc.Chart]:
    t = chapter(regions).tables["regional_growth_index"].set_index("year")
    g = (t.loc[2019] / t.loc[1995]).reindex(REGION_ORDER).sort_values(ascending=False)
    order = list(g.index)
    g.index = short(g.index)
    return {
        "c2-growth-multiple": bc.bars(
            g.round(1),
            heading="Passengers in 2019 vs 1995 · times as many",
            suffix="×",
            decimals=1,
            horizontal=True,
            show_values=True,
            color=colours(order, theme),
            theme=PANELS[theme],
            width=WIDE,
            height=340,
        ),
    }


def c2_airline_nations(theme: str) -> dict[str, bc.Chart]:
    t = chapter(regions).tables["top_airline_countries"]
    s = t[t["year"] == 2019].set_index("country")["passengers"] / 1e6
    s.index = [country_label(c) for c in s.index]
    palette = bc.themes[theme]["palette"]
    return {
        "c2-airline-nations-2019": bc.bars(
            s.round(0),
            heading="Passengers on each country's airlines, 2019 · millions",
            decimals=0,
            horizontal=True,
            show_values=True,
            color=[palette[i % len(palette)] for i in range(len(s))],
            theme=PANELS[theme],
            width=WIDE,
            height=380,
        )
    }


# Chapter 3 -------------------------------------------------------------------------------------


def c3_ranking(theme: str) -> dict[str, bc.Chart]:
    t = chapter(hubs).tables["latest_ranking"].head(15)
    s = pd.Series((t["passengers"] / 1e6).round(1).values, index=t["name"])
    return {
        "c3-ranking": bc.bars(
            s,
            heading="Busiest hubs tracked here, latest full year · million passengers",
            decimals=1,
            horizontal=True,
            show_values=True,
            color=colours(t["region"], theme),
            theme=PANELS[theme],
            width=WIDE,
            height=480,
        )
    }


def c3_since_2019(theme: str) -> dict[str, bc.Chart]:
    t = chapter(hubs).tables["since_2019"].sort_values("vs_2019", ascending=False)
    s = pd.Series(((t["vs_2019"] - 1) * 100).round(0).values, index=t["name"])
    return {
        "c3-since-2019": bc.bars(
            s,
            heading="Passengers in the latest year vs 2019 · %",
            suffix="%",
            decimals=0,
            horizontal=True,
            show_values=True,
            color=colours(t["region"], theme),
            theme=PANELS[theme],
            width=WIDE,
            height=640,
        )
    }


def c3_long_view(theme: str) -> dict[str, bc.Chart]:
    t = chapter(hubs).tables["growth_2005_2019"]
    s = pd.Series(t["growth"].round(1).values, index=t["name"])
    return {
        "c3-growth-2005-2019": bc.bars(
            s,
            heading="Passengers in 2019 vs 2005 · times as many",
            suffix="×",
            decimals=1,
            horizontal=True,
            show_values=True,
            goal=1,
            goal_label="No growth",
            color=colours(t["region"], theme),
            theme=PANELS[theme],
            width=WIDE,
            height=420,
        )
    }


# Chapter 4 -------------------------------------------------------------------------------------

CONTINENTS = ["Asia", "Europe", "North America", "South America", "Africa", "Oceania"]


def c4_continents(theme: str) -> dict[str, bc.Chart]:
    t = chapter(head_to_head).tables["continents_per_person"]
    pp = t[t["year"] == 2019].set_index("continent")["passengers_per_person"]
    pp = pp.reindex(CONTINENTS).sort_values(ascending=False)
    gi = chapter(head_to_head).tables["continents_growth_index"].set_index("year")
    growth = (gi.loc[2019] / gi.loc[1995]).reindex(CONTINENTS).sort_values(ascending=False)
    return {
        "c4-continents-per-person": bc.bars(
            pp.round(2),
            heading="Passengers per person, 2019",
            decimals=2,
            show_values=True,
            color=colours(pp.index, theme),
            theme=PANELS[theme],
            width=HALF,
            height=320,
        ),
        "c4-continents-growth": bc.bars(
            growth.round(1),
            heading="Passengers, 1995 to 2019 · times as many",
            suffix="×",
            decimals=1,
            horizontal=True,
            show_values=True,
            color=colours(growth.index, theme),
            theme=PANELS[theme],
            width=HALF,
            height=320,
        ),
    }


def c4_china_us_india(theme: str) -> dict[str, bc.Chart]:
    t = chapter(head_to_head).tables["china_us_india"].set_index("year")
    df = years((t[["china_vs_us", "india_vs_china"]] * 100).round(1))
    df.columns = ["China as % of the US", "India as % of China"]
    return {
        "c4-china-us-india": bc.line(
            df,
            fill="none",
            straight=True,
            heading="Airline passengers, one country as a % of another",
            suffix="%",
            decimals=0,
            color=[colour("CHN", theme), colour("IND", theme)],
            theme=PANELS[theme],
            width=WIDE,
            height=320,
        )
    }


def c4_europe(theme: str) -> dict[str, bc.Chart]:
    t = chapter(head_to_head).tables["europe_countries_vs_2019"]
    s = pd.Series(((t["vs_2019"] - 1) * 100).round(0).values, index=t["country"])
    cols = [colour("up" if v >= 0 else "down", theme) for v in s]
    return {
        "c4-europe-vs-2019": bc.bars(
            s,
            heading="Passengers, 2025 vs 2019 · %",
            suffix="%",
            decimals=0,
            horizontal=True,
            show_values=True,
            color=cols,
            theme=PANELS[theme],
            width=HALF,
            height=420,
        )
    }


def c4_airport_pairs(theme: str) -> dict[str, bc.Chart]:
    t = chapter(head_to_head).tables["airport_pairs_vs_2019"]
    s = pd.Series(((t["vs_2019"] - 1) * 100).round(0).values, index=t["airport"])
    palette = bc.themes[theme]["palette"]
    places = list(dict.fromkeys(t["place"]))
    cols = [palette[places.index(p) % len(palette)] for p in t["place"]]
    return {
        "c4-airport-pairs": bc.bars(
            s,
            heading="Airport pairs, 2025 vs 2019 · %",
            suffix="%",
            decimals=0,
            horizontal=True,
            show_values=True,
            color=cols,
            theme=PANELS[theme],
            width=HALF,
            height=420,
        )
    }


# Chapter 5 -------------------------------------------------------------------------------------


def c5_margins(theme: str) -> dict[str, bc.Chart]:
    t = chapter(airlines_ch).tables["latest_margins"].sort_values("latest_margin", ascending=False)
    df = pd.DataFrame(
        {
            "2019": (t["margin_2019"] * 100).round(1).values,
            "Latest year": (t["latest_margin"] * 100).round(1).values,
        },
        index=airline_names(t["name"]),
    )
    return {
        "c5-margins": bc.bars(
            df,
            heading="Operating margin, 2019 and latest year · %",
            suffix="%",
            decimals=1,
            horizontal=True,
            color=[colour("airport", theme), colour("accent", theme)],
            patterns=["stripes", "solid"],
            theme=PANELS[theme],
            width=WIDE,
            height=640,
        )
    }


def c5_us(theme: str) -> dict[str, bc.Chart]:
    t = chapter(airlines_ch).tables["us_margins"].set_index("year")
    df = years((t[["southwest", "network_average"]] * 100).round(1))
    df.columns = ["Southwest", "Delta, United and American (average)"]
    return {
        "c5-us-margins": bc.line(
            df,
            fill="none",
            straight=True,
            heading="Operating margin · %",
            suffix="%",
            decimals=0,
            notes={"2020": "COVID"},
            color=[colour("southwest", theme), colour("network_average", theme)],
            theme=PANELS[theme],
            width=WIDE,
            height=320,
        )
    }


def c5_covid(theme: str) -> dict[str, bc.Chart]:
    t = chapter(airlines_ch).tables["covid"].sort_values("worst_margin")
    s = pd.Series((t["worst_margin"] * 100).round(0).values, index=airline_names(t["name"]))
    return {
        "c5-covid-worst": bc.bars(
            s,
            heading="Margin in the worst COVID year · %",
            suffix="%",
            decimals=0,
            horizontal=True,
            show_values=True,
            color=[colour("down", theme)],
            theme=PANELS[theme],
            width=HALF,
            height=460,
        )
    }


def c5_size(theme: str) -> dict[str, bc.Chart]:
    t = chapter(airlines_ch).tables["size_usd_converted"]
    d = airlines_ch.definitions()
    df = pd.DataFrame(
        {
            "airline": airline_names(t["name"]),
            "revenue": t["revenue_usd_bn_converted"].round(1),
            "model": [
                {
                    "network": "Network",
                    "connector": "Connector",
                    "low_cost": "Low-cost",
                    "emerging": "Emerging markets",
                }[d.loc[a, "model"]]
                for a in t["airline"]
            ],
        }
    )
    return {
        "c5-size": bc.treemap(
            df,
            x="airline",
            y="revenue",
            by="model",
            heading="Revenue in US dollars, 2025 · $bn",
            prefix="$",
            suffix="bn",
            decimals=0,
            color=colours(["network", "connector", "low_cost", "emerging"], theme),
            theme=PANELS[theme],
            width=HALF,
            height=460,
        )
    }


# Chapter 6 -------------------------------------------------------------------------------------


def c6_tourism(theme: str) -> dict[str, bc.Chart]:
    t = chapter(economy).tables["world_tourism"].set_index("year").loc[1995:2019]
    df = pd.DataFrame(
        {
            "Air passengers": t["air_passenger_index"] / t["air_passenger_index"][1995] * 100,
            "Tourist arrivals": t["tourist_arrivals"] / t["tourist_arrivals"][1995] * 100,
        }
    ).round(1)
    return {
        "c6-tourism": bc.line(
            years(df),
            fill="none",
            straight=True,
            heading="Air passengers and international tourists · 1995 = 100",
            decimals=0,
            color=[colour("accent", theme), colour("income", theme)],
            theme=PANELS[theme],
            width=WIDE,
            height=320,
        )
    }


def c6_margins(theme: str) -> dict[str, bc.Chart]:
    t = chapter(economy).tables["travel_company_margins"].set_index("year").loc[2010:]
    keys = ["booking", "expedia", "marriott", "hilton"]
    df = years((t[keys] * 100).round(1))
    df.columns = ["Booking", "Expedia", "Marriott", "Hilton"]
    return {
        "c6-travel-margins": bc.line(
            df,
            fill="none",
            straight=True,
            heading="Operating margin · %",
            suffix="%",
            decimals=0,
            notes={"2020": "COVID"},
            color=colours(keys, theme),
            theme=PANELS[theme],
            width=WIDE,
            height=340,
        )
    }


def c6_makers(theme: str) -> dict[str, bc.Chart]:
    m = chapter(economy).tables["travel_company_margins"].set_index("year")
    ba = chapter(economy).tables["boeing_airbus"].set_index("year")
    df = (ba[["boeing_margin", "airbus_margin"]] * 100).round(1)
    df.index = [str(y) for y in df.index]
    df.columns = ["Boeing", "Airbus"]
    boeing = years((m["boeing"].loc[2008:] * 100).round(1))
    return {
        "c6-boeing-airbus": bc.bars(
            df,
            heading="Operating margin · %",
            suffix="%",
            decimals=1,
            show_values=True,
            color=colours(["boeing", "airbus"], theme),
            theme=PANELS[theme],
            width=HALF,
            height=340,
        ),
        "c6-boeing-margin": bc.area(
            boeing,
            straight=True,
            heading="Boeing's operating margin · %",
            suffix="%",
            decimals=0,
            color=[colour("boeing", theme)],
            theme=PANELS[theme],
            width=HALF,
            height=340,
        ),
    }


# Chapter 7 -------------------------------------------------------------------------------------


def c7_efficiency(theme: str) -> dict[str, bc.Chart]:
    e = chapter(technology).tables["world_efficiency"].set_index("year")
    s = years(e["co2_g_per_rpk"].round(0))
    return {
        "c7-co2-per-pkm": bc.area(
            s,
            straight=True,
            heading="CO2 per passenger-km · grams",
            decimals=0,
            notes={"2001": "9/11", "2020": "COVID"},
            color=[colour("accent", theme)],
            theme=PANELS[theme],
            width=WIDE,
            height=320,
        )
    }


def c7_fuel(theme: str) -> dict[str, bc.Chart]:
    e = chapter(technology).tables["world_efficiency"].set_index("year")
    s = years(e["co2_g_per_mj"].round(1))
    return {
        "c7-fuel": bc.line(
            s,
            fill="none",
            straight=True,
            heading="CO2 per unit of fuel energy · grams per megajoule",
            decimals=1,
            min=100,
            max=130,
            color=[colour("income", theme)],
            theme=PANELS[theme],
            width=WIDE,
            height=260,
        )
    }


def c7_planes(theme: str) -> dict[str, bc.Chart]:
    ppf = (
        chapter(technology)
        .tables["passengers_per_flight"]
        .set_index("year")["passengers_per_departure"]
    )
    picked = ppf.loc[[1975, 1985, 1995, 2005, 2015, 2023]].round(0)
    picked.index = [str(y) for y in picked.index]
    lf = chapter(technology).tables["load_factors"]
    wide = lf.pivot(index="name", columns="year", values="load_factor_pct")
    both = wide[[2019]].join(wide.apply(lambda r: r.dropna().iloc[-1], axis=1).rename("Latest"))
    both = both.dropna().sort_values("Latest", ascending=False)
    both.columns = ["2019", "Latest year"]
    both.index = airline_names(both.index)
    return {
        "c7-passengers-per-flight": bc.pictogram(
            picked,
            heading="Passengers per flight",
            per=10,
            icon="person",
            key_label="passengers",
            color=[colour("accent", theme)],
            theme=PANELS[theme],
            width=HALF,
            height=360,
        ),
        "c7-load-factors": bc.bars(
            both.round(0),
            heading="Seats filled · %",
            suffix="%",
            decimals=0,
            horizontal=True,
            min=50,
            color=[colour("airport", theme), colour("accent", theme)],
            patterns=["stripes", "solid"],
            theme=PANELS[theme],
            width=HALF,
            height=360,
        ),
    }


# Chapter 8 -------------------------------------------------------------------------------------


def c8_growth(theme: str) -> dict[str, bc.Chart]:
    e = chapter(climate).tables["world_co2"].set_index("year").loc[1995:2019]
    df = pd.DataFrame(
        {
            "Passenger-km": e["passenger_km_bn"] / e["passenger_km_bn"][1995] * 100,
            "CO2": e["co2_gt"] / e["co2_gt"][1995] * 100,
            "CO2 per passenger-km": e["co2_g_per_rpk"] / e["co2_g_per_rpk"][1995] * 100,
        }
    ).round(1)
    return {
        "c8-traffic-vs-co2": bc.line(
            years(df),
            fill="none",
            straight=True,
            heading="Traffic, CO2 and CO2 per passenger-km · 1995 = 100",
            decimals=0,
            color=[colour("airport", theme), colour("down", theme), colour("income", theme)],
            theme=PANELS[theme],
            width=WIDE,
            height=340,
        )
    }


def c8_share(theme: str) -> dict[str, bc.Chart]:
    s = chapter(climate).tables["share_of_world_co2"].set_index("year")["share_pct"].loc[1950:2020]
    return {
        "c8-share": bc.area(
            years(s.round(2)),
            straight=True,
            heading="Aviation's share of world CO2 · %",
            suffix="%",
            decimals=1,
            color=[colour("down", theme)],
            theme=PANELS[theme],
            width=WIDE,
            height=300,
        )
    }


def c8_since_2019(theme: str) -> dict[str, bc.Chart]:
    t = chapter(climate).tables["change_biggest_15"]
    s = pd.Series(
        (t["change_vs_2019"] * 100).round(0).values,
        index=[country_label(c) for c in t["country"]],
    )
    s = s.rename(index={"China (People’s Republic of)": "China"})
    w = chapter(climate).tables["world_by_scope_oecd"].set_index("year")
    df = (w[["domestic", "international_departing"]] / 1e6).round(0)
    df.index = [str(y) for y in df.index]
    df.columns = ["Domestic", "International"]
    return {
        "c8-countries-vs-2019": bc.bars(
            s,
            heading="Aviation CO2, 2024 vs 2019 · %",
            suffix="%",
            decimals=0,
            horizontal=True,
            show_values=True,
            color=[colour("up" if v < 0 else "down", theme) for v in s],
            theme=PANELS[theme],
            width=HALF,
            height=480,
        ),
        "c8-domestic-international": bc.bars(
            df,
            heading="World aviation CO2 · million tonnes",
            decimals=0,
            stacked=True,
            color=colours(["domestic", "international"], theme),
            theme=PANELS[theme],
            width=HALF,
            height=480,
        ),
    }


def c8_who(theme: str) -> dict[str, bc.Chart]:
    t = chapter(climate).tables["top_countries"]
    names = t["country"].replace({"China (People’s Republic of)": "China"})
    s = pd.Series(t["co2_mt_latest"].round(0).values, index=[country_label(n) for n in names])
    world = chapter(climate).tables["world_by_scope_oecd"].set_index("year").iloc[-1].sum() / 1e6
    s["Rest of the world"] = round(world - s.sum())
    pp = chapter(climate).tables["per_person"].head(10)
    p = pd.Series(
        pp["tonnes_per_person"].round(2).values,
        index=[country_label(n) for n in pp["country"]],
    )
    palette = bc.themes[theme]["palette"]
    return {
        "c8-top-emitters": bc.treemap(
            s,
            heading="Aviation CO2, 2024 · million tonnes",
            decimals=0,
            color=[
                *[palette[i % len(palette)] for i in range(len(s) - 1)],
                PANELS[theme]["grid"],
            ],
            theme=PANELS[theme],
            width=HALF,
            height=380,
        ),
        "c8-per-person": bc.bars(
            p,
            heading="Aviation CO2 per person, 2024 · tonnes",
            decimals=2,
            horizontal=True,
            show_values=True,
            color=[palette[i % len(palette)] for i in range(len(p))],
            theme=PANELS[theme],
            width=HALF,
            height=380,
        ),
    }


# Chapter 9 -------------------------------------------------------------------------------------


def c9_911(theme: str) -> dict[str, bc.Chart]:
    t = chapter(shocks).tables["regional_index"].set_index("year").loc[1998:2006]
    df = t[["North America", "World"]].div(t.loc[2000, ["North America", "World"]]) * 100
    return {
        "c9-911": bc.line(
            years(df.round(1)),
            fill="none",
            straight=True,
            heading="Passengers · 2000 = 100",
            decimals=0,
            notes={"2001": "9/11"},
            color=colours(["North America", "World"], theme),
            theme=PANELS[theme],
            width=WIDE,
            height=300,
        )
    }


def c9_sars(theme: str) -> dict[str, bc.Chart]:
    t = chapter(shocks).tables["sars_monthly_vs_2002"].set_index("month_2003")
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    df = (t[["HKG", "SIN"]] * 100).round(0)
    df.index = months
    df.columns = ["Hong Kong", "Singapore"]
    return {
        "c9-sars": bc.bars(
            df,
            heading="Airport passengers in 2003 vs the same month of 2002 · %",
            suffix="%",
            decimals=0,
            color=colours(["HKG", "SIN"], theme),
            theme=PANELS[theme],
            width=WIDE,
            height=320,
        )
    }


def c9_matrix(theme: str) -> dict[str, bc.Chart]:
    t = chapter(shocks).tables["shock_recoveries"]
    m = t.pivot(index="region", columns="shock", values="worst_change") * 100
    m = m.reindex([*REGION_ORDER, "World"])[["9/11", "SARS", "Financial crisis", "COVID"]]
    m.index = short(m.index)
    return {
        "c9-shock-matrix": bc.matrix(
            m.round(0),
            heading="Worst fall within three years of each shock · %",
            suffix="%",
            decimals=0,
            show_values=True,
            theme=PANELS[theme],
            width=WIDE,
            height=380,
        )
    }


def c9_hong_kong(theme: str) -> dict[str, bc.Chart]:
    t = chapter(shocks).tables["hong_kong_monthly_recovery"]
    s = pd.Series((t["vs_2018"] * 100).round(1).values, index=pd.to_datetime(t["month"]))
    return {
        "c9-hong-kong": bc.area(
            s,
            straight=True,
            heading="Hong Kong airport passengers vs the same month of 2018 · %",
            suffix="%",
            decimals=0,
            x_format="%b %Y",
            color=[colour("HKG", theme)],
            theme=PANELS[theme],
            width=WIDE,
            height=300,
        )
    }


# Chapter 10 ------------------------------------------------------------------------------------


def c10_effects(theme: str) -> dict[str, bc.Chart]:
    t = chapter(scenarios).tables["income_effects"].set_index("region")["income_effect"]
    order = list(t.index)
    t.index = short(t.index)
    return {
        "c10-income-effects": bc.bars(
            t.round(2),
            heading="% more flying per 1% more income, 1995 to 2019",
            decimals=2,
            horizontal=True,
            show_values=True,
            goal=1,
            goal_label="In step with income",
            color=colours(order, theme),
            theme=PANELS[theme],
            width=WIDE,
            height=340,
        )
    }


def c10_fan(theme: str) -> dict[str, bc.Chart]:
    t = chapter(scenarios).tables["fan_to_2035"].set_index("year").loc[2005:]
    df = (t / 1e9).round(2)
    df.index = [str(y) for y in df.index]
    c = colour("central", theme)
    return {
        "c10-fan": bc.line(
            df,
            fill="none",
            y=["actual", "central"],
            bands=[
                {
                    "name": "95% range",
                    "low": "low_95",
                    "high": "high_95",
                    "color": colour("low", theme),
                },
                {"name": "80% range", "low": "low_80", "high": "high_80", "color": c},
            ],
            straight=True,
            heading="World air passengers · billions",
            decimals=1,
            series=["Actual", "Central forecast"],
            dash=["solid", "dashed"],
            color=[colour("World", theme), c],
            notes={"2023": "Forecast starts"},
            theme=PANELS[theme],
            width=WIDE,
            height=380,
        )
    }


def c10_regions(theme: str) -> dict[str, bc.Chart]:
    f = chapter(scenarios).tables["regional_forecast"]
    f = f[f["scenario"] == "central"].pivot(index="year", columns="region", values="passengers")
    df = years((f[REGION_ORDER] / 1e9).round(2))
    df.columns = short(df.columns)
    return {
        "c10-regions": bc.area(
            df,
            straight=True,
            stacked=True,
            heading="Passengers by region, central case · billions",
            decimals=1,
            color=colours(REGION_ORDER, theme),
            theme=PANELS[theme],
            width=WIDE,
            height=380,
        )
    }


def c10_scenarios(theme: str) -> dict[str, bc.Chart]:
    t = chapter(scenarios).tables["world_scenarios"].set_index("year")
    df = years((t[["low", "central", "high", "central_no_fade"]] / 1e9).round(2))
    df.columns = ["Low", "Central", "High", "Central without the fade"]
    return {
        "c10-scenarios": bc.line(
            df,
            fill="none",
            straight=True,
            heading="World air passengers by scenario · billions",
            decimals=1,
            dash=["solid", "solid", "solid", "dashed"],
            color=[*colours(["low", "central", "high"], theme), colour("World", theme)],
            theme=PANELS[theme],
            width=WIDE,
            height=360,
        )
    }


def c10_co2(theme: str) -> dict[str, bc.Chart]:
    t = chapter(scenarios).tables["co2_scenarios"]
    far = int(t["year"].max())
    m = t[t["year"] == far].pivot(index="traffic", columns="efficiency", values="co2_gt")
    m = m.reindex(["high", "central", "low"])[["slow", "central", "fast"]]
    m.index = ["High traffic", "Central traffic", "Low traffic"]
    m.columns = ["Slow efficiency", "Central efficiency", "Fast efficiency"]
    return {
        "c10-co2-matrix": bc.matrix(
            m.round(2),
            heading=f"Aviation CO2 in {far} · billion tonnes (2019: 1.03)",
            decimals=2,
            show_values=True,
            theme=PANELS[theme],
            width=WIDE,
            height=300,
        )
    }


def c10_backtest(theme: str) -> dict[str, bc.Chart]:
    t = chapter(scenarios).tables["backtest"].set_index("model")
    df = (t[["error_1_year", "error_5_years", "error_10_years"]] * 100).round(0).T
    df.index = ["1 year ahead", "5 years ahead", "10 years ahead"]
    df.columns = ["Income model", "Trend model", "Machine learning"]
    return {
        "c10-backtest": bc.bars(
            df,
            heading="Typical forecast error in the backtest · %",
            suffix="%",
            decimals=0,
            show_values=True,
            color=colours(["central", "trend", "machine_learning"], theme),
            theme=PANELS[theme],
            width=WIDE,
            height=320,
        )
    }


BUILDERS: list[Callable[[str], dict[str, bc.Chart]]] = [
    c1_per_person,
    c1_faster_than_income,
    c1_income_groups,
    c1_big_markets,
    c1_airline_vs_airport,
    c2_shares,
    c2_growth,
    c2_airline_nations,
    c3_ranking,
    c3_since_2019,
    c3_long_view,
    c4_continents,
    c4_china_us_india,
    c4_europe,
    c4_airport_pairs,
    c5_margins,
    c5_us,
    c5_covid,
    c5_size,
    c6_tourism,
    c6_margins,
    c6_makers,
    c7_efficiency,
    c7_fuel,
    c7_planes,
    c8_growth,
    c8_share,
    c8_since_2019,
    c8_who,
    c9_911,
    c9_sars,
    c9_matrix,
    c9_hong_kong,
    c10_effects,
    c10_fan,
    c10_regions,
    c10_scenarios,
    c10_co2,
    c10_backtest,
]

# Which charts go under which finding. "box-1" is the chapter 1 box.
FINDING_CHARTS = {
    "1.1": ["c1-per-person"],
    "1.2": ["c1-faster-than-income"],
    "1.3": ["c1-income-groups-2019", "c1-income-groups-time"],
    "1.4": ["c1-big-markets"],
    "box-1": ["c1-airline-vs-airport"],
    "2.1": ["c2-shares"],
    "2.2": ["c2-growth-multiple"],
    "2.3": ["c2-airline-nations-2019"],
    "3.1": ["c3-ranking"],
    "3.2": ["c3-since-2019"],
    "3.3": ["c3-growth-2005-2019"],
    "4.1": ["c4-continents-per-person", "c4-continents-growth"],
    "4.2": ["c4-china-us-india"],
    "4.3": ["c4-europe-vs-2019", "c4-airport-pairs"],
    "5.1": ["c5-margins"],
    "5.2": ["c5-us-margins"],
    "5.3": ["c5-covid-worst", "c5-size"],
    "6.1": ["c6-tourism"],
    "6.2": ["c6-travel-margins"],
    "6.4": ["c6-boeing-airbus", "c6-boeing-margin"],
    "7.1": ["c7-co2-per-pkm"],
    "7.2": ["c7-fuel"],
    "7.3": ["c7-passengers-per-flight", "c7-load-factors"],
    "8.1": ["c8-traffic-vs-co2"],
    "8.2": ["c8-share"],
    "8.3": ["c8-countries-vs-2019", "c8-domestic-international"],
    "8.4": ["c8-top-emitters", "c8-per-person"],
    "9.1": ["c9-911"],
    "9.2": ["c9-sars"],
    "9.4": ["c9-shock-matrix"],
    "9.5": ["c9-hong-kong"],
    "10.1": ["c10-income-effects"],
    "10.2": ["c10-fan"],
    "10.3": ["c10-regions"],
    "10.4": ["c10-scenarios"],
    "10.5": ["c10-co2-matrix"],
    "10.6": ["c10-backtest"],
}


def build_all() -> dict[str, dict[str, bc.Chart]]:
    """{name: {theme: Chart}} for every chart."""
    out: dict[str, dict[str, bc.Chart]] = {}
    for builder in BUILDERS:
        for theme in THEMES:
            for name, chart in builder(theme).items():
                out.setdefault(name, {})[theme] = chart
    return out
