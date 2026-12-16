"""Hand-collected tables: the hubs, airlines and companies, and the rules every row must follow.

The rules, checked by `validate()` and by the tests:
- Every row has a source: an https link to the page or report the number came from, and its title.
- Every hub, airport and airline is one defined in the YAML files, and every year is one in which
  that airport counts towards its hub.
- No duplicate rows, no negative numbers.
- A jump of more than JUMP_NEEDS_NOTE from one year to the next needs a note saying why (a move, a
  strike, a pandemic year, a change in what is counted), so no surprising number goes unexplained.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd
import yaml

from .config import DATA, MANUAL

JUMP_NEEDS_NOTE = 0.5
# Years where a jump is expected everywhere, so it needs no note of its own.
SHOCK_YEARS = {2020, 2021, 2022}


@dataclass(frozen=True)
class Problem:
    table: str
    row: int | None
    message: str

    def __str__(self) -> str:
        where = f"{self.table} row {self.row}" if self.row is not None else self.table
        return f"{where}: {self.message}"


def hubs() -> dict:
    return yaml.safe_load((MANUAL / "hubs.yaml").read_text())["hubs"]


def airlines() -> dict:
    return yaml.safe_load((MANUAL / "airlines.yaml").read_text())["airlines"]


def read(name: str) -> pd.DataFrame:
    return pd.read_csv(MANUAL / name, dtype={"note": "string"}, keep_default_na=True)


def airport_years(hub: dict, iata: str) -> tuple[int, int]:
    """First and last year an airport counts towards its hub (wide bounds if open-ended)."""
    spans = [a for a in hub["airports"] if a["iata"] == iata]
    if not spans:
        return (0, -1)
    return (
        min(a.get("from_year", 1900) for a in spans),
        max(a.get("to_year", 2100) for a in spans),
    )


def _sources(df: pd.DataFrame, table: str) -> list[Problem]:
    problems = []
    for i, r in df.iterrows():
        url = str(r.get("source_url") or "")
        if not url.startswith("https://"):
            problems.append(Problem(table, i + 2, "source_url must be an https link"))
        if not str(r.get("source_title") or "").strip() or pd.isna(r.get("source_title")):
            problems.append(Problem(table, i + 2, "source_title is missing"))
    return problems


def _jumps(df: pd.DataFrame, keys: list[str], value: str, table: str) -> list[Problem]:
    problems = []
    for _, sub in df.dropna(subset=[value]).sort_values("year").groupby(keys):
        prev = None
        for i, r in sub.iterrows():
            if prev is not None and r["year"] == prev["year"] + 1 and prev[value] > 0:
                change = r[value] / prev[value] - 1
                needs = abs(change) > JUMP_NEEDS_NOTE and r["year"] not in SHOCK_YEARS
                if needs and (pd.isna(r["note"]) or not str(r["note"]).strip()):
                    label = ", ".join(str(r[k]) for k in keys)
                    problems.append(
                        Problem(
                            table,
                            i + 2,
                            f"{label} {r['year']}: {value} moved {change:+.0%} "
                            "from the year before. Add a note saying why.",
                        )
                    )
            prev = r
    return problems


def validate() -> list[Problem]:
    problems: list[Problem] = []
    hub_defs = hubs()

    t = read("hub_traffic.csv")
    problems += _sources(t, "hub_traffic.csv")
    for i, r in t.iterrows():
        if r["hub"] not in hub_defs:
            problems.append(Problem("hub_traffic.csv", i + 2, f"unknown hub {r['hub']}"))
            continue
        first, last = airport_years(hub_defs[r["hub"]], r["iata"])
        if not first <= r["year"] <= last:
            problems.append(
                Problem(
                    "hub_traffic.csv",
                    i + 2,
                    f"{r['iata']} does not count towards {r['hub']} in {r['year']}",
                )
            )
    if t.duplicated(["hub", "iata", "year"]).any():
        problems.append(Problem("hub_traffic.csv", None, "duplicate hub, iata and year rows"))
    if (t["passengers"] < 0).any():
        problems.append(Problem("hub_traffic.csv", None, "negative passengers"))
    problems += _jumps(t, ["hub", "iata"], "passengers", "hub_traffic.csv")

    a = read("airline_results.csv")
    airline_defs = airlines()
    problems += _sources(a, "airline_results.csv")
    for i, r in a.iterrows():
        if r["airline"] not in airline_defs:
            problems.append(
                Problem("airline_results.csv", i + 2, f"unknown airline {r['airline']}")
            )
        elif r["year"] > airline_defs[r["airline"]].get("last_year", 9999):
            problems.append(
                Problem(
                    "airline_results.csv",
                    i + 2,
                    f"{r['airline']} has no results after "
                    f"{airline_defs[r['airline']]['last_year']} (see airlines.yaml)",
                )
            )
        elif airline_defs[r["airline"]]["source"] != "manual":
            problems.append(
                Problem(
                    "airline_results.csv",
                    i + 2,
                    f"{r['airline']} comes from SEC filings, not by hand",
                )
            )
    if a.duplicated(["airline", "year"]).any():
        problems.append(Problem("airline_results.csv", None, "duplicate airline and year rows"))
    if (a["passengers"] < 0).any():
        problems.append(Problem("airline_results.csv", None, "negative passengers"))
    if not a["load_factor_pct"].dropna().between(0, 100).all():
        problems.append(Problem("airline_results.csv", None, "load factor outside 0 to 100"))
    problems += _jumps(a, ["airline"], "passengers", "airline_results.csv")

    c = read("company_results.csv")
    problems += _sources(c, "company_results.csv")
    if c.duplicated(["company", "year"]).any():
        problems.append(Problem("company_results.csv", None, "duplicate company and year rows"))
    return problems


def hub_series() -> pd.DataFrame:
    """Yearly passengers per hub: the airports that count towards it, added together."""
    t = read("hub_traffic.csv")
    defs = hubs()
    out = t.groupby(["hub", "year"], as_index=False).agg(
        passengers=("passengers", "sum"), airports=("iata", lambda s: "+".join(sorted(set(s))))
    )
    out["name"] = out["hub"].map(lambda h: defs[h]["name"])
    out["region"] = out["hub"].map(lambda h: defs[h]["region"])
    out["kind"] = out["hub"].map(lambda h: defs[h]["kind"])
    return out[["hub", "name", "region", "kind", "year", "passengers", "airports"]]


AIRLINE_COLUMNS = [
    "airline",
    "name",
    "region",
    "model",
    "group",
    "currency",
    "year",
    "passengers",
    "revenue_local_mn",
    "operating_profit_local_mn",
    "net_profit_local_mn",
    "load_factor_pct",
    "source",
    "source_url",
    "note",
]


def airline_table(sec_results: pd.DataFrame | None) -> pd.DataFrame:
    """Every airline in one table: hand-collected rows plus SEC rows for the SEC airlines.

    SEC figures are full US dollars, converted here to millions. SEC filings carry no traffic
    data, so passengers and load factor are blank for those airlines.
    """
    defs = airlines()
    hand = read("airline_results.csv").rename(columns={"source_title": "source"})
    frames = [hand]
    if sec_results is not None and not sec_results.empty:
        sec_keys = [k for k, d in defs.items() if d["source"] == "sec"]
        sub = sec_results[sec_results["company"].isin(sec_keys)]
        wide = sub.pivot_table(index=["company", "year"], columns="metric", values="value")
        wide = (wide / 1e6).round(1).reset_index().rename(columns={"company": "airline"})
        wide = wide.rename(
            columns={
                "revenue_usd": "revenue_local_mn",
                "operating_profit_usd": "operating_profit_local_mn",
                "net_profit_usd": "net_profit_local_mn",
            }
        )
        wide["source"] = "SEC XBRL company facts (annual reports)"
        wide["source_url"] = [
            f"https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json"
            for c in (int(_sec_cik(a)) for a in wide["airline"])
        ]
        frames.append(wide)
    out = pd.concat(frames, ignore_index=True)
    for field in ("name", "region", "model", "group", "currency"):
        out[field] = out["airline"].map(lambda a, f=field: defs[a][f])
    return out[AIRLINE_COLUMNS].sort_values(["airline", "year"]).reset_index(drop=True)


def _sec_cik(airline: str) -> int:
    return yaml.safe_load((DATA / "companies.yaml").read_text())["companies"][airline]["cik"]
