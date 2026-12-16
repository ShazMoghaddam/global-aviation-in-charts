"""Hub traffic from official government datasets, downloaded automatically.

These replace hand-collection wherever a government publishes a machine-readable series:
- Singapore (data.gov.sg, Singapore Department of Statistics): passenger arrivals and departures at
  Changi, yearly from 1984, and total passengers monthly from 1980 to July 2020.
- Hong Kong (Civil Aviation Department, from Airport Authority Hong Kong figures): passengers
  yearly and monthly from 1998.
- Japan (Ministry of Land, Infrastructure, Transport and Tourism, airport management survey):
  passengers at Tokyo Haneda by calendar year from 2007, from the ministry's ten-year tables.
- New York JFK (Port Authority of New York and New Jersey, annual airport traffic reports): yearly
  commercial passengers from 2002, from three editions that each cover 14 years.
- Los Angeles (Los Angeles World Airports, ten-year summary): departing plus arriving passengers.
- United Kingdom (Civil Aviation Authority, annual airport data, Table 09): terminal passengers at
  Heathrow from 2014. It replaces Eurostat from 2014, because the UK stopped reporting to Eurostat
  after 2019; where both exist (2014 to 2019) they agree to within 0.001%.
- South Africa (Airports Company South Africa, O.R. Tambo passenger statistics): monthly arrivals
  and departures by April-to-March financial year, re-added into calendar years so Johannesburg
  matches every other hub. A calendar year is kept only when all twelve months are published.
- Australia (BITRE airport traffic data, published on data.gov.au): monthly passenger movements
  at Sydney from 1985, summed into calendar years (complete years only).
- Canada (Statistics Canada, table 23-10-0253): passengers enplaned and deplaned at Toronto
  Pearson from 2008, counted for commercial air carriers.
- China (Civil Aviation Administration of China, yearly airport production bulletins): passenger
  throughput at Beijing Capital, Shanghai Pudong and Guangzhou Baiyun from 2005, read from the
  spreadsheet attached to each year's bulletin (each one also gives the previous year).
- Europe (Eurostat, already in the pipeline): passengers carried at the main European hubs.

Definitions differ a little between sources (for example Singapore's government series leaves out
passengers who stay on the same plane through a stop). Each row records its source and definition,
and the report notes the difference wherever two sources are compared.
"""

from __future__ import annotations

import csv
import email
import html as html_lib
import io
import re
import zipfile
from datetime import date
from email import policy

import pandas as pd

from .config import PROCESSED
from .http import Fetcher

SG_API = "https://data.gov.sg/api/action/datastore_search?resource_id={id}&limit=1000"
SG_ARRIVALS = "d_7108df0b6844857ae8ebe664652ab99c"
SG_DEPARTURES = "d_ba460709b5b56388bf8a5bcba84e0bfb"
SG_MONTHLY = "d_e91c955ca5910869dc57afdb5b7d524d"
SG_PAGE = "https://data.gov.sg/datasets/{id}/view"

MONTHS = {"Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"}

HK_XLSX = "https://www.cad.gov.hk/english/pdf/Stat%20Webpage.xlsx"
HK_PAGE = "https://www.cad.gov.hk/english/statistics.html"

JP_PAGE = "https://www.mlit.go.jp/koku/15_bf_000185.html"
# Ten-year tables by airport ("calendar and fiscal year airport management survey"), newest last,
# so a newer table's figure wins where two overlap.
JP_TABLES = (
    "https://www.mlit.go.jp/common/001475245.xls",  # 2007 to 2016 (H19 to H28)
    "https://www.mlit.go.jp/koku/content/002018023.xlsx",  # 2016 to 2025 (H28 to R7)
)
JP_HUBS = {"HND": "東京国際"}

PANYNJ_PAGE = "https://www.panynj.gov/airports/en/statistics-general-info.html"
# Each annual report covers the 14 years before it; newest last, so revised figures win.
PANYNJ_REPORTS = tuple(
    "https://www.panynj.gov/content/dam/airports/statistics/statistics-general-info/annual-atr/"
    f"ATR_{year}.pdf"
    for year in (2015, 2020, 2025)
)

LAWA_PAGE = (
    "https://www.lawa.org/lawa-investor-relations/statistics-for-lax/10-year-summary/passengers"
)

# Eurostat airport codes for the European hubs (country prefix and ICAO code).
CAAC_LIST = "https://www.caac.gov.cn/XXGK/XXGK/TJSJ/index_1216.html"
CAAC_BASE = "https://www.caac.gov.cn/XXGK/XXGK/TJSJ/"
# Names as printed in the bulletins, with spaces and slashes removed. They change over the years
# (for example 北京, then 北京首都, then 北京/首都), so each airport lists every form it has used.
CAAC_HUBS = {
    "PEK": {"北京", "北京首都"},
    "PVG": {"上海浦东"},
    "CAN": {"广州", "广州白云"},
}

BITRE_MONTHLY = (
    "https://data.gov.au/data/dataset/cc5d888f-5850-47f3-815d-08289b22f5a8/resource/"
    "38bdc971-cb22-4894-b19a-814afc4e8164/download/mon_pax_web.csv"
)
BITRE_HUBS = {"SYD": "SYDNEY"}

STATCAN_TABLE = "https://www150.statcan.gc.ca/n1/tbl/csv/23100253-eng.zip"
STATCAN_PAGE = "https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=2310025301"
STATCAN_HUBS = {"YYZ": "Toronto/Lester B Pearson International"}
STATCAN_MEASURE = "Total, passengers enplaned and deplaned"

BTS_ORIGIN = "https://data.bts.gov/resource/r495-tyji.json"
BTS_PAGE = "https://data.bts.gov/d/r495-tyji"
BTS_HUBS = ("ATL", "DFW", "DEN", "ORD", "LAX", "JFK")

ACSA_PASSENGERS = "https://www.airports.co.za/ORTIA/Statistics/OR%20TAMBO%20PASSENGER.pdf"
ACSA_PAGE = (
    "https://www.airports.co.za/airports/or-tambo-international-airport/statistics/passenger"
)
ACSA_MONTHS = ("Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec", "Jan", "Feb", "Mar")
ACSA_PARTS = ("International", "Regional", "Domestic", "Unscheduled")

CAA_SITE = "https://www.caa.co.uk"
CAA_INDEX = CAA_SITE + "/data-and-analysis/uk-aviation-market/airports/uk-airport-data/"
CAA_HUBS = {"LHR": "HEATHROW"}
CAA_FIRST_YEAR = 2015  # earliest annual page listed; its previous-year column adds 2014

EUROSTAT_HUBS = {
    "LHR": ("LHR", "UK_EGLL"),
    "CDG": ("CDG", "FR_LFPG"),
    "AMS": ("AMS", "NL_EHAM"),
    "FRA": ("FRA", "DE_EDDF"),
    "MAD": ("MAD", "ES_LEMD"),
}
# Before 2001 Eurostat's airport figures are incomplete for these hubs: Madrid rises from 12.3m
# to 33.9m between 1998 and 2001, and Paris CDG has no figures for 1996 to 2000. Earlier years
# come from the airports' own figures instead (hand-collected, with sources).
EUROSTAT_FROM = 2001
EUROSTAT_PAGE = "https://ec.europa.eu/eurostat/databrowser/view/avia_paoa/default/table"

COLUMNS = ["hub", "iata", "year", "passengers", "source", "source_url", "definition", "note"]


def _sg_records(fetcher: Fetcher, dataset: str, refresh: bool) -> list[dict]:
    return fetcher.get_json(SG_API.format(id=dataset), refresh)["result"]["records"]


def _sg_total(records: list[dict], series: str) -> dict[int, int]:
    row = next(r for r in records if r["DataSeries"].strip() == series)
    return {int(k): int(v) for k, v in row.items() if k.isdigit() and str(v).isdigit()}


def singapore(fetcher: Fetcher, refresh: bool = False) -> pd.DataFrame:
    """Changi: arrivals plus departures, yearly."""
    arrivals = _sg_total(
        _sg_records(fetcher, SG_ARRIVALS, refresh), "Number Of Air Passenger Arrivals"
    )
    departures = _sg_total(
        _sg_records(fetcher, SG_DEPARTURES, refresh), "Number Of Air Passenger Departures"
    )
    years = sorted(set(arrivals) & set(departures))
    return pd.DataFrame(
        {
            "hub": "SIN",
            "iata": "SIN",
            "year": years,
            "passengers": [arrivals[y] + departures[y] for y in years],
            "source": "Singapore Department of Statistics (data.gov.sg)",
            "source_url": SG_PAGE.format(id=SG_ARRIVALS),
            "definition": (
                "arrivals plus departures, excluding transit passengers on the same plane"
            ),
            "note": "",
        }
    )


def singapore_monthly(fetcher: Fetcher, refresh: bool = False) -> pd.DataFrame:
    """Changi: total passengers by month, 1980 to July 2020 (for the COVID chapter)."""
    rows = _sg_records(fetcher, SG_MONTHLY, refresh)
    out = pd.DataFrame(
        [
            {"hub": "SIN", "month": r["month"], "passengers": int(float(r["value"]))}
            for r in rows
            if r["level_1"] == "Total Passengers"
        ]
    )
    return out.sort_values("month").reset_index(drop=True)


def _hk_rows(fetcher: Fetcher, refresh: bool) -> list[tuple]:
    from openpyxl import load_workbook

    wb = load_workbook(
        io.BytesIO(fetcher.get_bytes(HK_XLSX, refresh)), read_only=True, data_only=True
    )
    return list(wb.worksheets[0].iter_rows(values_only=True, max_col=10))


def hong_kong(fetcher: Fetcher, refresh: bool = False) -> pd.DataFrame:
    """Hong Kong International Airport: arrivals plus departures, yearly from 1998.

    The current year is a running total, so it is left out until it is complete.
    """
    rows = []
    for r in _hk_rows(fetcher, refresh):
        year = str(r[0]).strip() if r[0] is not None else ""
        if not year.isdigit() or int(year) >= date.today().year:
            continue
        if str(r[1] or "").strip()[:3] in MONTHS:
            continue  # the first month of each year in the monthly table also starts with the year
        flag = str(r[1] or "").strip()
        rows.append(
            {
                "hub": "HKG",
                "iata": "HKG",
                "year": int(year),
                "passengers": int(r[9]),
                "source": "Hong Kong Civil Aviation Department (Airport Authority Hong Kong data)",
                "source_url": HK_PAGE,
                "definition": "arrivals plus departures",
                "note": "1998 includes Kai Tak before the move in July." if year == "1998" else "",
                "_flag": flag,
            }
        )
    return pd.DataFrame(rows).drop(columns="_flag")


def hong_kong_monthly(fetcher: Fetcher, refresh: bool = False) -> pd.DataFrame:
    """Hong Kong passengers by month from 1998 (for the COVID chapter)."""
    months = {
        m: i
        for i, m in enumerate(
            ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1
        )
    }
    out, year = [], None
    for r in _hk_rows(fetcher, refresh):
        first = str(r[0]).strip() if r[0] is not None else ""
        month = str(r[1] or "").strip()[:3]
        if first.isdigit():
            year = int(first)
            if month not in months:
                continue  # a yearly total row
        if year and month in months and isinstance(r[9], (int, float)):
            out.append(
                {"hub": "HKG", "month": f"{year}-{months[month]:02d}", "passengers": int(r[9])}
            )
    return pd.DataFrame(out)


def _japanese_year(label: str) -> int | None:
    """Era years: 19 to 30 are Heisei (1988 + n); 元 and 2 to 7 are Reiwa (2018 + n)."""
    label = str(label).strip()
    if label == "元":
        return 2019
    if not label.isdigit():
        return None
    n = int(label)
    return 1988 + n if n >= 8 else 2018 + n


def japan(fetcher: Fetcher, refresh: bool = False) -> pd.DataFrame:
    """Tokyo Haneda: total passengers (international and domestic, transit included), calendar year.

    Each airport has a block with calendar years first, then fiscal years; only the first is used.
    """
    found: dict[tuple[str, int], int] = {}
    for url in JP_TABLES:
        sheets = pd.read_excel(
            io.BytesIO(fetcher.get_bytes(url, refresh)), sheet_name=None, header=None
        )
        df = list(sheets.values())[-1]
        for hub, name in JP_HUBS.items():
            start = df.index[df[2].astype(str).str.startswith(name)][0]
            for _, r in df.iloc[start + 5 :].iterrows():
                year = _japanese_year(r[1])
                if year is None:
                    break  # the end of the calendar-year block
                found[(hub, year)] = int(r[12])
    return pd.DataFrame(
        [
            {
                "hub": hub,
                "iata": hub,
                "year": year,
                "passengers": value,
                "source": "Japan Ministry of Land, Infrastructure, Transport and Tourism",
                "source_url": JP_PAGE,
                "definition": "passengers boarding and leaving, international and domestic, "
                "transit included",
                "note": "",
            }
            for (hub, year), value in sorted(found.items())
        ]
    )


def _panynj_totals(text: str) -> dict[int, int]:
    """Yearly totals from the 'Domestic and International' block of a 2.2.1 JFK page."""
    lines = text.splitlines()
    start = next(i for i, line in enumerate(lines) if line.strip().lower() == "domestic and")
    out = {}
    for line in lines[start + 1 :]:
        m = re.match(r"^(\d{4})\s+[\d,–-]+\s+[\d,–-]+\s+[\d,–-]+\s+([\d,]+)$", line.strip())
        if m:
            out[int(m.group(1))] = int(m.group(2).replace(",", ""))
    return out


def new_york(fetcher: Fetcher, refresh: bool = False) -> pd.DataFrame:
    """JFK: commercial passengers (domestic and international, scheduled, charter and commuter)."""
    import pdfplumber

    found: dict[int, int] = {}
    for url in PANYNJ_REPORTS:
        with pdfplumber.open(io.BytesIO(fetcher.get_bytes(url, refresh))) as pdf:
            for page in pdf.pages:
                text = page.extract_text() or ""
                if text.lower().startswith("2.2.1 jfk commercial passenger traffic"):
                    found.update(_panynj_totals(text))
                    break
            else:
                raise RuntimeError(f"No JFK passenger table found in {url}")
    return pd.DataFrame(
        {
            "hub": "JFK",
            "iata": "JFK",
            "year": sorted(found),
            "passengers": [found[y] for y in sorted(found)],
            "source": "Port Authority of New York and New Jersey, Annual Airport Traffic Report",
            "source_url": PANYNJ_PAGE,
            "definition": "commercial passengers, domestic and international",
            "note": "",
        }
    )


def _lawa_rows(page: str) -> dict[int, int]:
    """Year and total from LAWA's passenger summary table (Year, Departing, Arrival, Total)."""
    table = re.search(r"<table.*?</table>", page, re.S)
    if not table:
        raise RuntimeError("No passenger table on the LAWA summary page")
    text = re.sub(r"\s+", " ", html_lib.unescape(re.sub(r"<[^>]+>", " ", table.group(0))))
    return {
        int(y): int(total.replace(",", ""))
        for y, _dep, _arr, total in re.findall(r"\b(\d{4}) ([\d,]+) ([\d,]+) ([\d,]+)", text)
    }


def los_angeles(fetcher: Fetcher, refresh: bool = False) -> pd.DataFrame:
    found = _lawa_rows(fetcher.get_text(LAWA_PAGE, refresh))
    return pd.DataFrame(
        {
            "hub": "LAX",
            "iata": "LAX",
            "year": sorted(found),
            "passengers": [found[y] for y in sorted(found)],
            "source": "Los Angeles World Airports, LAX ten-year passenger summary",
            "source_url": LAWA_PAGE,
            "definition": "departing plus arriving passengers",
            "note": "",
        }
    )


def _caac_bulletins(page: str) -> dict[int, str]:
    """Year and page path of each yearly airport bulletin listed on the CAAC statistics page."""
    found = re.findall(
        r'href="\./(20\d{4}/t[^"]+\.html)"[^>]*>\s*(\d{4})年[^<]*机场生产统计公报', page
    )
    return {int(year): path for path, year in found}


def _table_rows(data: bytes) -> list[list[str]]:
    """Every row of a bulletin spreadsheet as text cells.

    The files come in three formats over the years: real Excel files, and (2008 to 2010) Excel
    "web page" exports, either plain HTML or a MIME archive with the HTML inside.
    """
    head = data.lstrip()[:200].upper()
    if head.startswith(b"MIME-VERSION"):
        message = email.message_from_bytes(data, policy=policy.default)
        docs = [p.get_content() for p in message.walk() if p.get_content_type() == "text/html"]
    elif b"<HTML" in head or b"<TABLE" in head or b"<!DOCTYPE" in head:
        docs = [data.decode("utf-8", "ignore")]
    else:
        rows = []
        for df in pd.read_excel(io.BytesIO(data), sheet_name=None, header=None).values():
            rows += [["" if pd.isna(x) else str(x) for x in r] for r in df.values.tolist()]
        return rows
    rows = []
    for doc in docs:
        for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", doc, re.S | re.I):
            cells = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S | re.I)
            rows.append(
                [re.sub(r"\s+", "", html_lib.unescape(re.sub(r"<[^>]+>", "", c))) for c in cells]
            )
    return rows


def _number(text: str) -> float | None:
    try:
        return float(str(text).replace(",", ""))
    except ValueError:
        return None


def _caac_passengers(rows: list[list[str]]) -> dict[str, tuple[int, int]]:
    """This year's and last year's passengers for each hub, from the airport ranking table.

    The ranking table's columns are airport, rank, this year, last year. Other tables in the same
    bulletin (such as the domestic and international split) have no rank, so they are skipped.
    """
    found: dict[str, tuple[int, int]] = {}
    for r in rows:
        if len(r) < 4:
            continue
        name = re.sub(r"[\s/／]", "", r[0])
        rank, this_year, last_year = _number(r[1]), _number(r[2]), _number(r[3])
        if rank is None or rank >= 1000 or not this_year or not last_year:
            continue
        for hub, names in CAAC_HUBS.items():
            if name in names:
                found[hub] = (int(this_year), int(last_year))
    return found


def china(fetcher: Fetcher, refresh: bool = False) -> pd.DataFrame:
    """Beijing Capital, Shanghai Pudong and Guangzhou Baiyun from the CAAC yearly bulletins.

    Each year's own bulletin gives its figure; the earliest bulletin's previous-year column adds
    one more year. Where both exist they agree in every edition so far, and the year's own bulletin
    is used.
    """
    bulletins = _caac_bulletins(fetcher.get_text(CAAC_LIST, refresh))
    own: dict[tuple[str, int], tuple[int, str]] = {}
    previous: dict[tuple[str, int], tuple[int, str]] = {}
    for year, path in sorted(bulletins.items()):
        page_url = CAAC_BASE + path
        page = fetcher.get_text(page_url, refresh)
        folder = page_url.rsplit("/", 1)[0] + "/"
        for name in sorted(set(re.findall(r'href="\./([^"]+\.xlsx?)"', page))):
            found = _caac_passengers(_table_rows(fetcher.get_bytes(folder + name, refresh)))
            for hub, (this_year, last_year) in found.items():
                own[(hub, year)] = (this_year, page_url)
                previous[(hub, year - 1)] = (last_year, page_url)
    for key, value in previous.items():
        own.setdefault(key, value)
    return pd.DataFrame(
        [
            {
                "hub": hub,
                "iata": hub,
                "year": year,
                "passengers": value,
                "source": "Civil Aviation Administration of China, airport production bulletin",
                "source_url": url,
                "definition": "passenger throughput, arriving plus departing",
                "note": "",
            }
            for (hub, year), (value, url) in sorted(own.items())
        ],
        columns=COLUMNS,
    )


def _link_text(fragment: str) -> str:
    return re.sub(r"\s+", " ", html_lib.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


def _caa_table_09(page: str) -> str | None:
    """Download path of the Table 09 CSV on a CAA annual data page."""
    for href, text in re.findall(
        r'<a[^>]+href="(/Documents/Download/[^"]+)"[^>]*>(.*?)</a>', page, re.S
    ):
        if re.search(r"Table 0?9 .*CSV", _link_text(text)):
            return href
    return None


def _caa_rows(text: str) -> dict[str, tuple[int, int, int]]:
    """Year, this year's and last year's terminal passengers for each hub in a Table 09 CSV."""
    found = {}
    for row in csv.DictReader(io.StringIO(text.lstrip("\ufeff"))):
        for hub, name in CAA_HUBS.items():
            if row.get("rpt_apt_name", "").strip() == name:
                found[hub] = (
                    int(row["this_period"]),
                    int(row["term_pax_tp"]),
                    int(row["term_pax_lp"]),
                )
    return found


def united_kingdom(fetcher: Fetcher, refresh: bool = False) -> pd.DataFrame:
    """Heathrow from the CAA's annual airport data (Table 09, terminal passengers)."""
    index = fetcher.get_text(CAA_INDEX, refresh)
    years = sorted({int(y) for y in re.findall(r"uk-airport-data-(\d{4})/", index)})
    own: dict[tuple[str, int], tuple[int, str]] = {}
    previous: dict[tuple[str, int], tuple[int, str]] = {}
    for year in years:
        if year < CAA_FIRST_YEAR:
            continue
        year_page = fetcher.get_text(f"{CAA_INDEX}uk-airport-data-{year}/", refresh)
        annual = re.search(rf'href="([^"]*/annual-{year}/?)"', year_page)
        if not annual:  # the current year has monthly data only
            continue
        table = _caa_table_09(fetcher.get_text(CAA_SITE + annual.group(1), refresh))
        if not table:
            continue
        url = CAA_SITE + table
        for hub, (this_year, value, last_value) in _caa_rows(
            fetcher.get_text(url, refresh)
        ).items():
            own[(hub, this_year)] = (value, url)
            previous[(hub, this_year - 1)] = (last_value, url)
    for key, value in previous.items():
        own.setdefault(key, value)
    return pd.DataFrame(
        [
            {
                "hub": hub,
                "iata": hub,
                "year": year,
                "passengers": value,
                "source": "UK Civil Aviation Authority, annual airport data (Table 09)",
                "source_url": url,
                "definition": "terminal passengers, arriving plus departing",
                "note": "",
            }
            for (hub, year), (value, url) in sorted(own.items())
        ],
        columns=COLUMNS,
    )


def _acsa_calendar_years(text: str) -> dict[int, int]:
    """Calendar-year passengers from the O.R. Tambo statistics sheet.

    The sheet has one block per flight type plus a "Total" block. Each month row (1-Apr to 12-Mar)
    holds arrivals, departures and totals for every financial year shown. Before using it, this
    checks that arrivals plus departures equal the total and that the flight types add up to the
    Total block, month by month. Months not yet reached are shown as 0, so a calendar year counts
    only when all twelve of its months are above zero.
    """
    header = next(line for line in text.splitlines() if "FY" in line and "Month" in line)
    # The header repeats the financial years once each for arrivals, departures and totals.
    starts = list(dict.fromkeys(2000 + int(y) for y in re.findall(r"FY(\d{2})/\d{2}", header)))
    n = len(starts)
    months = "|".join(ACSA_MONTHS)
    pattern = re.compile(rf"^([A-Za-z]*)(\d{{1,2}})-({months})\s+(.*)$")
    blocks: dict[str, dict[int, list[int]]] = {}
    current: dict[int, list[int]] = {}
    for line in text.splitlines():
        m = pattern.match(line)
        if not m:
            continue
        label, index, _, rest = m.groups()
        if index == "1":
            current = {}
        if label:
            blocks[label] = current
        current[int(index)] = [int(x.replace(",", "")) for x in rest.split()]
    total = blocks["Total"]
    for row in range(1, 13):
        if len(total[row]) != 3 * n:
            raise ValueError(f"O.R. Tambo sheet: month row {row} has {len(total[row])} values")
        for k in range(n):
            arr, dep, both = total[row][k], total[row][n + k], total[row][2 * n + k]
            parts = sum(blocks[p][row][2 * n + k] for p in ACSA_PARTS)
            if arr + dep != both or parts != both:
                raise ValueError(f"O.R. Tambo sheet does not add up (month {row}, FY {starts[k]})")

    def month(year: int, calendar_month: int) -> int:
        fy_start = year if calendar_month >= 4 else year - 1
        k = fy_start - starts[0]
        if not 0 <= k < n:
            return 0
        row = calendar_month - 3 if calendar_month >= 4 else calendar_month + 9
        return total[row][2 * n + k]

    years = {}
    for year in range(starts[0], starts[-1] + 2):
        values = [month(year, m) for m in range(1, 13)]
        if all(values):
            years[year] = sum(values)
    return years


def south_africa(fetcher: Fetcher, refresh: bool = False) -> pd.DataFrame:
    """Johannesburg O.R. Tambo as calendar years, from ACSA's monthly passenger statistics."""
    import pdfplumber

    with pdfplumber.open(io.BytesIO(fetcher.get_bytes(ACSA_PASSENGERS, refresh))) as pdf:
        text = "\n".join(page.extract_text() or "" for page in pdf.pages)
    return pd.DataFrame(
        [
            {
                "hub": "JNB",
                "iata": "JNB",
                "year": year,
                "passengers": value,
                "source": "Airports Company South Africa, O.R. Tambo passenger statistics",
                "source_url": ACSA_PASSENGERS,
                "definition": "arriving plus departing passengers, months summed to calendar years",
                "note": "Published by April-to-March financial year; re-added into calendar years.",
            }
            for year, value in sorted(_acsa_calendar_years(text).items())
        ],
        columns=COLUMNS,
    )


def _bitre_calendar_years(monthly: pd.DataFrame) -> pd.DataFrame:
    """Calendar-year passengers for each hub from BITRE's monthly table, complete years only.

    Checks that domestic plus international equals the total, and in plus out equals the total.
    """
    frames = []
    for hub, name in BITRE_HUBS.items():
        sub = monthly[monthly["AIRPORT"].str.strip() == name]
        if not (sub["Dom_Pax_Total"] + sub["Int_Pax_Total"] == sub["Pax_Total"]).all():
            raise ValueError(f"BITRE monthly data for {name}: domestic plus international != total")
        if not (sub["Pax_In"] + sub["Pax_Out"] == sub["Pax_Total"]).all():
            raise ValueError(f"BITRE monthly data for {name}: in plus out != total")
        years = sub.groupby("Year").agg(
            months=("Month", "nunique"), passengers=("Pax_Total", "sum")
        )
        years = years[years["months"] == 12]
        frames.append(
            pd.DataFrame(
                {"hub": hub, "year": years.index.astype(int), "passengers": years["passengers"]}
            )
        )
    return pd.concat(frames, ignore_index=True)


def australia(fetcher: Fetcher, refresh: bool = False) -> pd.DataFrame:
    """Sydney from BITRE's monthly airport traffic data, as calendar years."""
    monthly = pd.read_csv(io.StringIO(fetcher.get_text(BITRE_MONTHLY, refresh).lstrip("\ufeff")))
    years = _bitre_calendar_years(monthly)
    return years.assign(
        iata=years["hub"],
        source="BITRE airport traffic data (data.gov.au)",
        source_url=BITRE_MONTHLY,
        definition="revenue passengers on board, arriving plus departing, months summed",
        note="",
    )[COLUMNS]


def _statcan_years(table: pd.DataFrame) -> pd.DataFrame:
    """Yearly enplaned-plus-deplaned passengers for each hub from table 23-10-0253.

    Checks that enplaned plus deplaned equals the total, and skips any value Statistics Canada
    flags (for example as confidential or unavailable).
    """
    frames = []
    for hub, name in STATCAN_HUBS.items():
        sub = table[table["GEO"].str.startswith(name)]
        wide = sub.pivot_table(
            index="REF_DATE", columns="Air passenger traffic", values="VALUE", aggfunc="first"
        )
        flagged = sub[(sub["Air passenger traffic"] == STATCAN_MEASURE) & sub["STATUS"].notna()]
        wide = wide.drop(index=flagged["REF_DATE"], errors="ignore").dropna(
            subset=[STATCAN_MEASURE]
        )
        parts = wide["Passengers enplaned"] + wide["Passengers deplaned"]
        if not (parts == wide[STATCAN_MEASURE]).all():
            raise ValueError(f"Statistics Canada table for {name}: enplaned plus deplaned != total")
        frames.append(
            pd.DataFrame(
                {
                    "hub": hub,
                    "year": wide.index.astype(int),
                    "passengers": wide[STATCAN_MEASURE].astype("int64").to_numpy(),
                }
            )
        )
    return pd.concat(frames, ignore_index=True)


def canada(fetcher: Fetcher, refresh: bool = False) -> pd.DataFrame:
    """Toronto Pearson from Statistics Canada table 23-10-0253 (annual)."""
    with zipfile.ZipFile(io.BytesIO(fetcher.get_bytes(STATCAN_TABLE, refresh))) as archive:
        with archive.open("23100253.csv") as handle:
            table = pd.read_csv(handle, encoding="utf-8-sig")
    table["VALUE"] = pd.to_numeric(table["VALUE"], errors="coerce")
    years = _statcan_years(table)
    return years.assign(
        iata=years["hub"],
        source="Statistics Canada, table 23-10-0253",
        source_url=STATCAN_PAGE,
        definition="passengers enplaned plus deplaned on commercial air carriers",
        note="",
    )[COLUMNS]


def europe() -> pd.DataFrame:
    """The European hubs from Eurostat's airport data (already downloaded by the pipeline)."""
    airports = pd.read_csv(PROCESSED / "eurostat_airport_traffic.csv")
    frames = []
    for hub, (iata, code) in EUROSTAT_HUBS.items():
        sub = airports[
            (airports["airport_code"] == code)
            & airports["passengers"].notna()
            & (airports["year"] >= EUROSTAT_FROM)
        ]
        frames.append(
            pd.DataFrame(
                {
                    "hub": hub,
                    "iata": iata,
                    "year": sub["year"].astype(int),
                    "passengers": sub["passengers"].astype(int),
                    "source": "Eurostat (avia_paoa)",
                    "source_url": EUROSTAT_PAGE,
                    "definition": "passengers carried, arrivals plus departures",
                    "note": "",
                }
            )
        )
    return pd.concat(frames, ignore_index=True)


def traffic(fetcher: Fetcher, refresh: bool = False) -> pd.DataFrame:
    out = pd.concat(
        [
            singapore(fetcher, refresh),
            hong_kong(fetcher, refresh),
            japan(fetcher, refresh),
            new_york(fetcher, refresh),
            los_angeles(fetcher, refresh),
            china(fetcher, refresh),
            united_kingdom(fetcher, refresh),
            south_africa(fetcher, refresh),
            australia(fetcher, refresh),
            canada(fetcher, refresh),
        ]
    )
    # Eurostat fills the European hubs; a national source replaces it wherever both cover a year.
    eu = europe()
    covered = eu.merge(out[["hub", "year"]], on=["hub", "year"], how="left", indicator=True)
    eu = eu[(covered["_merge"] == "left_only").to_numpy()]
    out = pd.concat([out, eu])
    return out[COLUMNS].sort_values(["hub", "iata", "year"]).reset_index(drop=True)


def us_departures(fetcher: Fetcher, refresh: bool = False) -> pd.DataFrame:
    """Departing passengers at the US hubs from BTS T-100 segment data, complete years only.

    BTS publishes this by origin airport, so it counts passengers leaving each airport, not
    arriving ones. It is kept as its own measure and never added into the hub totals.
    """
    hubs = ",".join(f"'{h}'" for h in BTS_HUBS)
    query = (
        "?$select=origin_airport_code,year,count(*) as months,sum(total_passengers) as departing,"
        "sum(domestic_passengers) as domestic,sum(outbound_international_1) as international"
        f"&$where=origin_airport_code in({hubs})"
        "&$group=origin_airport_code,year&$order=origin_airport_code,year&$limit=5000"
    )
    rows = pd.DataFrame(fetcher.get_json(BTS_ORIGIN + query.replace(" ", "%20"), refresh))
    for column in ("year", "months", "departing", "domestic", "international"):
        rows[column] = pd.to_numeric(rows[column]).astype("int64")
    if not (rows["domestic"] + rows["international"] == rows["departing"]).all():
        raise ValueError("BTS departures: domestic plus international != total")
    rows = rows[rows["months"] == 12]
    return (
        rows.rename(columns={"origin_airport_code": "hub"})
        .assign(source_url=BTS_PAGE)[
            ["hub", "year", "departing", "domestic", "international", "source_url"]
        ]
        .rename(
            columns={
                "departing": "departing_passengers",
                "domestic": "domestic_departing",
                "international": "international_departing",
            }
        )
        .reset_index(drop=True)
    )


def monthly(fetcher: Fetcher, refresh: bool = False) -> pd.DataFrame:
    out = pd.concat([singapore_monthly(fetcher, refresh), hong_kong_monthly(fetcher, refresh)])
    return out.sort_values(["hub", "month"]).reset_index(drop=True)
