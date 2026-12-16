"""Bring the hub sources together into one table, and check them against each other.

Priority when the same airport and year comes from more than one place: an official dataset
(government statistics or Eurostat) wins over a hand-collected figure. The hand-collected figure is
kept in hub_crosscheck.csv with the difference, so any disagreement is visible, never hidden.
"""

from __future__ import annotations

import pandas as pd

from . import manual

KEY = ["hub", "iata", "year"]


def combine(official: pd.DataFrame, hand: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    hand = hand.rename(columns={"source_title": "source"}).assign(definition="as published")
    hand["note"] = hand["note"].fillna("")
    cols = ["hub", "iata", "year", "passengers", "source", "source_url", "definition", "note"]
    both = official.merge(hand[KEY + ["passengers", "source_url"]], on=KEY, suffixes=("", "_hand"))
    crosscheck = pd.DataFrame(
        {
            "hub": both["hub"],
            "iata": both["iata"],
            "year": both["year"],
            "official": both["passengers"],
            "hand_collected": both["passengers_hand"],
            "difference_pct": ((both["passengers_hand"] / both["passengers"] - 1) * 100).round(2),
            "hand_source_url": both["source_url_hand"],
        }
    )
    keep_hand = hand.merge(official[KEY], on=KEY, how="left", indicator=True)
    keep_hand = keep_hand[keep_hand["_merge"] == "left_only"][cols]
    out = pd.concat([official[cols], keep_hand], ignore_index=True)
    return out.sort_values(KEY).reset_index(drop=True), crosscheck


def series(traffic: pd.DataFrame) -> pd.DataFrame:
    """Passengers per hub and year, adding the airports that count towards each hub."""
    defs = manual.hubs()
    rows = []
    for (hub, year), sub in traffic.groupby(["hub", "year"]):
        expected = {
            a["iata"]
            for a in defs[hub]["airports"]
            if a.get("from_year", 0) <= year <= a.get("to_year", 9999)
        }
        have = set(sub["iata"])
        rows.append(
            {
                "hub": hub,
                "name": defs[hub]["name"],
                "region": defs[hub]["region"],
                "kind": defs[hub]["kind"],
                "year": int(year),
                "passengers": int(sub["passengers"].sum()),
                "airports": "+".join(sorted(have)),
                "complete": expected <= have,
            }
        )
    return pd.DataFrame(rows)
