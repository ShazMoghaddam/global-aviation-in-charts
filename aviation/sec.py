"""Annual results from SEC filings (XBRL company facts): revenue, operating profit and net profit.

Same approach as Wall Street in Charts, simplified to whole years:
- Only full-year figures from annual reports (10-K) are used, so no quarters are derived.
- When a later filing restates a year, the latest figure wins.
- A company's revenue can sit under different tags over time (they changed in 2018). Each company
  lists its tags in priority order in data/companies.yaml; for each year the first tag with a value
  wins, and the tag used is saved next to the number.

The SEC asks every automated request to name the tool and give a contact email. The email is read
from the SEC_CONTACT_EMAIL environment variable (or a git-ignored .env file), never from the code.
"""

from __future__ import annotations

import os
from datetime import date

import pandas as pd
import yaml

from .config import DATA, ROOT
from .http import Fetcher

FACTS_URL = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"
ANNUAL_FORMS = {"10-K", "10-K/A", "20-F", "20-F/A"}  # 20-F: foreign filers such as LATAM
YEAR_DAYS = (350, 380)

# Tried after a company's own tags, for years they leave empty (older filings used these).
FALLBACK_REVENUE_TAGS = (
    "SalesRevenueNet",
    "SalesRevenueServicesNet",
    "RevenuesNetOfInterestExpense",
)
FALLBACK_NET_TAGS = ("ProfitLoss", "NetIncomeLossAvailableToCommonStockholdersBasic")

OTHER_METRICS = {
    "operating_profit_usd": ("OperatingIncomeLoss",),
    "net_profit_usd": ("NetIncomeLoss", *FALLBACK_NET_TAGS),
}
# Companies reporting under IFRS (taxonomy: ifrs-full in companies.yaml) use the IFRS tags.
IFRS_FALLBACK_REVENUE_TAGS = ("RevenueFromContractsWithCustomers",)
IFRS_OTHER_METRICS = {
    "operating_profit_usd": ("ProfitLossFromOperatingActivities",),
    "net_profit_usd": ("ProfitLossAttributableToOwnersOfParent", "ProfitLoss"),
}
REVENUE_JUMP_NEEDS_EVENT = 0.25
SHOCK_YEARS = {2020, 2021, 2022}


class MissingContactError(RuntimeError):
    """Raised when SEC_CONTACT_EMAIL is not set."""


def contact_email() -> str:
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip().strip("'\""))
    email = os.environ.get("SEC_CONTACT_EMAIL", "").strip()
    if not email:
        raise MissingContactError(
            "SEC_CONTACT_EMAIL is not set. The SEC needs a contact email on every request: "
            "add SEC_CONTACT_EMAIL=you@example.com to a .env file at the repo root."
        )
    return email


def sec_fetcher() -> Fetcher:
    fetcher = Fetcher(min_interval=0.15)
    fetcher.session.headers["User-Agent"] = f"global-aviation-in-charts {contact_email()}"
    return fetcher


def companies() -> dict:
    return yaml.safe_load((DATA / "companies.yaml").read_text())["companies"]


def annual_values(facts: dict, tag: str, taxonomy: str = "us-gaap") -> dict[int, dict]:
    """Full-year USD values for a tag from annual reports, keyed by the year the period ends."""
    rows = facts.get("facts", {}).get(taxonomy, {}).get(tag, {}).get("units", {}).get("USD", [])
    best: dict[int, dict] = {}
    for r in rows:
        if r.get("form") not in ANNUAL_FORMS or not r.get("start"):
            continue
        start, end = date.fromisoformat(r["start"]), date.fromisoformat(r["end"])
        if not YEAR_DAYS[0] <= (end - start).days + 1 <= YEAR_DAYS[1]:
            continue
        # A December year end that falls in the first days of January (52/53-week years)
        # still belongs to the year before.
        year = end.year - 1 if (end.month, end.day) <= (1, 7) else end.year
        filed = date.fromisoformat(r["filed"])
        if year not in best or filed > best[year]["filed"]:
            best[year] = {"value": float(r["val"]), "filed": filed, "accn": r["accn"], "tag": tag}
    return best


def company_results(key: str, info: dict, facts: dict) -> pd.DataFrame:
    name = facts.get("entityName", "")
    if info["expect"].upper() not in name.upper():
        raise RuntimeError(f"CIK {info['cik']} is {name!r}, expected {info['expect']!r} ({key})")
    taxonomy = info.get("taxonomy", "us-gaap")
    ifrs = taxonomy == "ifrs-full"
    fallback = IFRS_FALLBACK_REVENUE_TAGS if ifrs else FALLBACK_REVENUE_TAGS
    series = {"revenue_usd": {}}
    for tag in (*info["revenue_tags"], *fallback):
        for year, v in annual_values(facts, tag, taxonomy).items():
            series["revenue_usd"].setdefault(year, v)
    for metric, tags in (IFRS_OTHER_METRICS if ifrs else OTHER_METRICS).items():
        series[metric] = {}
        for tag in tags:
            for year, v in annual_values(facts, tag, taxonomy).items():
                series[metric].setdefault(year, v)
    rows = []
    for metric, by_year in series.items():
        for year, v in by_year.items():
            rows.append(
                {
                    "company": key,
                    "sector": info["sector"],
                    "year": year,
                    "metric": metric,
                    "value": v["value"],
                    "tag": v["tag"],
                    "accn": v["accn"],
                    "filed": v["filed"].isoformat(),
                }
            )
    return pd.DataFrame(rows)


def unexplained_revenue_jumps(df: pd.DataFrame, defs: dict) -> list[str]:
    """Revenue moves of more than 25% in a year with no event in data/companies.yaml."""
    problems = []
    revenue = df[df["metric"] == "revenue_usd"]
    for company, sub in revenue.groupby("company"):
        info = defs.get(company, {})
        events = {int(y) for y in (info.get("events") or {})}
        s = sub.set_index("year")["value"].sort_index()
        for year, change in s.pct_change().items():
            if year - 1 not in s.index or year in SHOCK_YEARS or year in events:
                continue
            if abs(change) > REVENUE_JUMP_NEEDS_EVENT:
                problems.append(
                    f"{company} {year}: revenue moved {change:+.0%} with no event noted"
                )
    return problems


def results(fetcher: Fetcher, refresh: bool = False) -> pd.DataFrame:
    frames = []
    for key, info in companies().items():
        facts = fetcher.get_json(FACTS_URL.format(cik=info["cik"]), refresh=refresh)
        frames.append(company_results(key, info, facts))
    out = pd.concat(frames, ignore_index=True)
    return out.sort_values(["company", "metric", "year"]).reset_index(drop=True)
