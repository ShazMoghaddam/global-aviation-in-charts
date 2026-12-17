"""Builds the report site in docs/ from the findings and the charts.

    python report/build.py

The words come from findings/*.md (so the site and the findings can never disagree), the
charts from aviation/charts.py, and the look from report/assets. Everything the site needs is
in docs/: fonts are self-hosted and nothing is loaded from another website.
"""

from __future__ import annotations

import html
import json
import re
import shutil
from dataclasses import dataclass
from functools import cache

import markdown

from . import charts as C
from .config import ROOT
from .findings import report

DOCS = ROOT / "docs"
ASSETS = ROOT / "report" / "assets"
CHART_SNAPSHOTS = ROOT / "charts"
GITHUB = "https://github.com/ShazMoghaddam/global-aviation-in-charts"
WEBSITE = "https://shazmoghaddam.github.io/"
LINKEDIN = "https://www.linkedin.com/in/shazmoghaddam/"
BEZEL_CHARTS = "https://github.com/ShazMoghaddam/bezel-charts"
WORLD_MAP_REPO = "https://github.com/ShazMoghaddam/world-map"
SITE = "https://shazmoghaddam.github.io/global-aviation-in-charts/"
TITLE = "Global Aviation in Charts"
YEAR = 2026

# Status shown on the departures board; chapters not listed are "ON TIME".
STATUS = {10: "FORECAST"}


@dataclass
class Page:
    number: int
    slug: str
    title: str
    markdown: str

    @property
    def file(self) -> str:
        return f"{self.number:02d}-{self.slug}.html"


@cache
def chapters() -> list:
    return report.build_all()


@cache
def pages() -> list[Page]:
    out = []
    for ch in chapters():
        text = (report.FINDINGS / f"{ch.stem}.md").read_text(encoding="utf-8")
        out.append(Page(ch.number, ch.slug, ch.title, text))
    return out


@cache
def all_charts() -> dict:
    return C.build_all()


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def flaps(text: str, cls: str = "", delay: int | None = None) -> str:
    """Split-flap cells. The final letters are in the HTML; site.js only animates them.

    Each word's cells are kept together, so a narrow screen wraps between words, never inside.
    """
    words = []
    for word in text.upper().split(" "):
        cells = "".join(f'<span class="cell">{esc(ch)}</span>' for ch in word)
        words.append(f'<span class="word">{cells}</span>')
    flip = f' data-flip="{delay}"' if delay is not None else ""
    return (
        f'<span class="flaps {cls}" role="img" aria-label="{esc(text)}"{flip}>'
        f'<span aria-hidden="true" class="words">{"".join(words)}</span></span>'
    )


# ── Page frame ─────────────────────────────────────────────────────────────────────────────────


# The chapters menu arrow: a chevron that points down, and up while the menu is open.
CHEVRON = (
    '<svg class="chevron" viewBox="0 0 12 8" width="12" height="8" aria-hidden="true" '
    'focusable="false"><path d="M1.5 1.5 6 6l4.5-4.5"/></svg>'
)


def topbar(current: int | None) -> str:
    items = []
    for p in pages():
        here = ' aria-current="page"' if p.number == current else ""
        items.append(
            f'<li><a href="{p.file}"{here}><span>{p.number:02d}</span>{esc(p.title)}</a></li>'
        )
    return f"""<header class="topbar">
  <div class="topbar-inner">
    <a class="brand" href="./">Global Aviation <span>in Charts</span></a>
    <nav aria-label="Chapters">
      <details class="chapters-menu">
        <summary>Chapters{CHEVRON}</summary>
        <ol>{"".join(items)}</ol>
      </details>
    </nav>
  </div>
</header>"""


def footer() -> str:
    """The two-tone diagonal footer. It is drawn twice, once per tone, and the copy over the
    triangle is clipped to it; that copy's links stay clickable there but out of the tab order."""

    def legal(copy: bool) -> str:
        skip = ' tabindex="-1"' if copy else ""

        def link(url: str, text: str) -> str:
            return f'<a href="{url}"{skip}>{text}</a>'

        return f"""<div class="footer-inner">
      <p class="footer-links">{link(WEBSITE, "Website")}<span aria-hidden="true"> · </span>\
{link(LINKEDIN, "LinkedIn")}<span aria-hidden="true"> · </span>{link(GITHUB, "GitHub")}</p>
      <div class="footer-legal">
        <p>© {YEAR} Shaz Moghaddam · London</p>
        <p><span>Charts: {link(BEZEL_CHARTS, "Bezel Charts")}</span><span class="sep"> · </span>\
<span>Map: {link(WORLD_MAP_REPO, "World Map")}</span></p>
        <p><span>Code: MIT licence</span><span class="sep"> · </span>\
<span>Data: each source's own licence</span></p>
      </div>
    </div>"""

    return f"""<footer>
  <div class="ft-layer ft-layer--base">{legal(False)}</div>
  <div class="ft-layer ft-layer--tri" aria-hidden="true">{legal(True)}</div>
  <p class="footer-tag">Designed and developed by Shaz Moghaddam · London</p>
</footer>"""


# Follows the reader's device setting (light or dark). It runs before the page draws, so a reader
# on a light device never sees a dark flash; with scripts off the page stays dark.
THEME_SCRIPT = (
    'try{if(matchMedia("(prefers-color-scheme: light)").matches)'
    'document.documentElement.setAttribute("data-theme","light")}catch(e){}'
)


def frame(title: str, description: str, body: str, current: int | None, path: str) -> str:
    full = TITLE if title == TITLE else f"{title} · {TITLE}"
    return f"""<!doctype html>
<html lang="en-GB" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full)}</title>
<meta name="description" content="{esc(description)}">
<meta name="author" content="Shaz Moghaddam">
<meta property="og:title" content="{esc(full)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:type" content="article">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}social-preview.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#070707">
<link rel="preload" href="assets/fonts/BebasNeue-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/style.css">
<script>{THEME_SCRIPT}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{topbar(current)}
<main id="main">
{body}
</main>
{footer()}
<script src="assets/site.js" defer></script>
</body>
</html>
"""


# ── Chapter pages ──────────────────────────────────────────────────────────────────────────────


def figure(name: str) -> str:
    by_theme = all_charts()[name]
    width = by_theme["dark"].options.get("width", C.WIDE)
    height = by_theme["dark"].options.get("height", 300)
    cls = "chart wide" if width >= C.WIDE else "chart"
    alt = esc(by_theme["dark"].alt)
    imgs = "".join(
        f'<img class="th-{theme}" src="charts/{name}-{theme}.svg" alt="{alt}" '
        f'width="{width}" height="{height}" loading="lazy" decoding="async">'
        for theme in C.THEMES
    )
    return f'<figure class="{cls}" style="max-width:{width}px">{imgs}</figure>'


WORLD_MAP = "https://shazmoghaddam.github.io/world-map/?embed=compact"

# World Map views: finding -> (title, low label, high label, function giving {iso3: value}).
MAPS = {
    "8.4": (
        "Aviation CO2 per person, 2024 (tonnes)",
        "Less",
        "More",
        lambda: (
            next(ch for ch in chapters() if ch.number == 8)
            .tables["per_person"]
            .set_index("iso3")["tonnes_per_person"]
        ),
    ),
}


def world_map(key: str) -> str:
    """Shazmoghaddam's World Map, shaded with this report's data through its message API.

    Values are scaled 0 to 1 by their square root, as the map's README suggests, so one very
    high country does not wash out the rest. Hovering shows the real value.
    """
    if key not in MAPS:
        return ""
    title, low, high, values = MAPS[key]
    v = values().dropna()
    top = v.max() ** 0.5
    payload = {
        "type": "choropleth",
        "values": {iso: round(x**0.5 / top, 4) for iso, x in v.items()},
        "tips": {iso: f"{x:.2f}" for iso, x in v.items()},
        "title": title,
        "low": low,
        "high": high,
        # Shades for each theme; site.js picks the one that matches the page.
        "themes": {
            "dark": {"lo": "#1f2a3d", "hi": "#4d8bff"},
            "light": {"lo": "#dde5f4", "hi": "#0047bb"},
        },
    }
    data = esc(json.dumps(payload, separators=(",", ":")))
    return (
        f'<figure class="map" data-choropleth="{data}">'
        f'<iframe src="{WORLD_MAP}" title="World map: {esc(title)}" loading="lazy"></iframe>'
        f"<figcaption>{esc(title)}. Countries with over a million people. Map: "
        '<a href="https://github.com/ShazMoghaddam/world-map">World Map</a> by Shaz Moghaddam.'
        "</figcaption></figure>"
    )


def chart_block(key: str) -> str:
    names = C.FINDING_CHARTS.get(key, [])
    if not names:
        return world_map(key)
    return '<div class="charts">' + "".join(figure(n) for n in names) + "</div>" + world_map(key)


LINK = re.compile(r"\]\((\.\./)([^)]+)\)")


def fix_links(md: str) -> str:
    """Links that point outside findings/ go to the file on GitHub."""
    return LINK.sub(lambda m: f"]({GITHUB}/blob/main/{m.group(2)})", md)


def to_html(md: str) -> str:
    return markdown.markdown(fix_links(md), extensions=["tables"], output_format="html")


def split_sections(text: str) -> tuple[str, str, list[tuple[str, str]]]:
    """(title, intro, [(heading, body)]) from a chapter's markdown."""
    head, *rest = re.split(r"^## ", text, flags=re.M)
    lines = head.strip().splitlines()
    title = lines[0].lstrip("# ").strip()
    intro = "\n".join(lines[1:]).strip()
    sections = []
    for block in rest:
        heading, _, body = block.partition("\n")
        sections.append((heading.strip(), body.strip()))
    return title, intro, sections


def section_key(number: int, heading: str) -> tuple[str, str, str]:
    """(chart key, html id, number label) for a finding heading like '1.3 Rich countries ...'."""
    m = re.match(r"(\d+\.\d+)\s+(.*)", heading)
    if m:
        return m.group(1), "f" + m.group(1).replace(".", "-"), m.group(1)
    slug = re.sub(r"[^a-z0-9]+", "-", heading.lower()).strip("-")
    return f"box-{number}" if heading.lower().startswith("box") else slug, slug, ""


def data_links(body: str) -> tuple[str, str]:
    """Pull the '*Table: ...*' line out of a section and return (body, links html)."""
    m = re.search(r"^\*Tables?: (.*)\*$", body, flags=re.M)
    if not m:
        return body, ""
    links = re.findall(r"\[`([^`]+)`\]\((tables/[^)]+)\)", m.group(1))
    body = body[: m.start()].rstrip() + body[m.end() :]
    html_links = " · ".join(f'<a href="{href}" download>{esc(name)}</a>' for name, href in links)
    return body, f'<p class="data-links">Data: {html_links}</p>' if links else ""


def chapter_page(page: Page, prev: Page | None, nxt: Page | None) -> str:
    title, intro, sections = split_sections(page.markdown)
    title_text = re.sub(r"^\d+\.\s*", "", title)
    intro_parts = re.split(r"\n\s*\n", intro)
    lede = [p for p in intro_parts if not p.startswith(">")]
    notes = [p for p in intro_parts if p.startswith(">")]
    lede_html = to_html("\n\n".join(lede)).replace("<p>", '<p class="intro">', 1)
    notes_html = "".join(
        f'<div class="notice">{to_html(re.sub(r"^> ?", "", n, flags=re.M))}</div>' for n in notes
    )

    body = []
    for heading, text in sections:
        key, anchor, num = section_key(page.number, heading)
        text, links = data_links(text)
        paras = re.split(r"\n\s*\n", text.strip())
        charts = chart_block(key)
        first, rest = paras[0], paras[1:]
        label = re.sub(r"^\d+\.\d+\s+", "", heading)
        rest_html = to_html("\n\n".join(rest))
        num_html = f'<span class="num">{num}</span>' if num else ""
        body.append(
            f'<section class="finding" id="{anchor}" aria-labelledby="{anchor}-h">'
            f'<h2 id="{anchor}-h">{num_html}{esc(label)}</h2>'
            f"{to_html(first)}{charts}{rest_html}{links}"
            "</section>"
        )

    def link(target: Page | None, label: str, cls: str = "") -> str:
        attr = f' class="{cls}"' if cls else ""
        if target is None:
            return f'<a{attr} href="./"><small>Back to</small><span>The departures board</span></a>'
        name = f"{target.number:02d} · {esc(target.title)}"
        return f'<a{attr} href="{target.file}"><small>{label}</small><span>{name}</span></a>'

    nav = [link(prev, "Previous"), link(nxt, "Next departure", "later")]

    content = f"""<div class="chapter-head"><div class="inner">
  <div class="gate">{flaps(f"Chapter {page.number:02d}", "yellow", 0)}</div>
  <h1>{esc(title_text)}</h1>
  {lede_html}
</div></div>
<article class="chapter">
{notes_html}
{"".join(body)}
</article>
<nav class="next-departure" aria-label="Chapters">{"".join(nav)}</nav>"""
    first_para = re.sub(r"<[^>]+>", "", to_html(lede[0]) if lede else "").strip()
    return frame(title_text, first_para[:300], content, page.number, page.file)


# ── Home: the departures board ─────────────────────────────────────────────────────────────────


def fact(number: int, name: str) -> str:
    return next(ch for ch in chapters() if ch.number == number).facts[name]


def remark(page: Page) -> str:
    """The first sentence of the chapter's first finding."""
    _, _, sections = split_sections(page.markdown)
    heading = sections[0][0]
    return re.sub(r"^\d+\.\d+\s+", "", heading)


def home() -> str:
    stats = [
        (
            fact(1, "world_pax_2019").replace(" billion", " BN"),
            "passengers on the world's airlines in 2019, up from "
            f"{fact(1, 'world_pax_1995')} in 1995.",
            1,
        ),
        (
            f"{fact(1, 'high_share_pax_2019')}",
            f"of air passengers flew with airlines from high-income countries, home to "
            f"{fact(1, 'high_share_pop_2019')} of the world's people.",
            1,
        ),
        (
            f"+{fact(8, 'co2_growth')}",
            "more CO2 from aviation in 2019 than in 1995, although each passenger-km got "
            f"{fact(8, 'per_fall')} cleaner.",
            8,
        ),
        (
            fact(10, "central_to").replace(" billion", " BN"),
            f"passengers forecast for {fact(10, 'to')} in the central case "
            f"({fact(10, 'low80_to')} to {fact(10, 'high80_to')}, 80% range).",
            10,
        ),
    ]
    files = {p.number: p.file for p in pages()}
    stat_html = "".join(
        f'<div class="stat">{flaps(v, "yellow", 300 + i * 250)}'
        f'<p>{esc(label)} <a href="{files[n]}">Chapter {n}</a></p></div>'
        for i, (v, label, n) in enumerate(stats)
    )
    rows = []
    for p in pages():
        status = STATUS.get(p.number, "ON TIME")
        cls = ' class="forecast"' if p.number in STATUS else ""
        rows.append(
            f'<tr><td class="no">{p.number:02d}</td>'
            f'<td class="dest"><a href="{p.file}">{esc(p.title)}</a></td>'
            f'<td class="remark">{esc(remark(p))}</td>'
            f'<td class="status"><span{cls}>{status}</span></td></tr>'
        )
    body = f"""<div class="board-wrap"><div class="board">
  <p class="board-kicker">Departures · 1995 to 2045</p>
  <h1>
    <span class="line">{flaps("Global aviation", "", 0)}</span>
    <span class="line">{flaps("in charts", "yellow", 400)}</span>
  </h1>
  <p class="board-lede">Thirty years of air travel in data: who flies and where, the hubs and
  airlines,
  the travel economy, efficiency and climate, the shocks, and scenarios to 2045. Every number is
  computed from public sources, and every claim is checked against the data.</p>
  <div class="stats">{stat_html}</div>
  <section class="departures" aria-labelledby="departures-h">
    <h2 id="departures-h">Departures</h2>
    <table>
      <thead><tr>
        <th scope="col">No.</th><th scope="col">Chapter</th>
        <th scope="col" class="remark">First finding</th><th scope="col" class="status">Status</th>
      </tr></thead>
      <tbody>{"".join(rows)}</tbody>
    </table>
  </section>
</div></div>
<section class="section" aria-labelledby="how-h">
  <h2 id="how-h">How this report works</h2>
  <div class="cards">
    <div class="card"><h3>Public data</h3><p>World Bank and ICAO, Eurostat, national aviation
    statistics, the SEC, airline annual reports and Our World in Data. Every source is listed in
    <a href="{GITHUB}/blob/main/data/sources.yaml">the source register</a>, with its gaps in
    <a href="{GITHUB}/blob/main/data/COVERAGE.md">the data audit</a>.</p></div>
    <div class="card"><h3>Checked claims</h3><p>Each finding sets out what the data shows, what it
    doesn't, why it matters, possible explanations, conclusions and uncertainty. The build stops if
    a sentence says something the data no longer supports.</p></div>
    <div class="card"><h3>Honest forecasts</h3><p>The forecasts show ranges, not single numbers,
    and how well the models did on the past. Every assumption is in
    <a href="{GITHUB}/blob/main/models/assumptions.yaml">one file</a>.</p></div>
  </div>
</section>"""
    return frame(
        TITLE, "Thirty years of global air travel in data, and scenarios to 2045.", body, None, ""
    )


# ── Output ─────────────────────────────────────────────────────────────────────────────────────


def outputs() -> dict:
    """Every text file the site build writes, as {path: text}."""
    files = {DOCS / "index.html": home()}
    ps = pages()
    for i, p in enumerate(ps):
        prev = ps[i - 1] if i > 0 else None
        nxt = ps[i + 1] if i + 1 < len(ps) else None
        files[DOCS / p.file] = chapter_page(p, prev, nxt)
    for name, by_theme in all_charts().items():
        for theme, chart in by_theme.items():
            files[DOCS / "charts" / f"{name}-{theme}.svg"] = chart.svg
            files[CHART_SNAPSHOTS / f"{name}-{theme}.svg"] = chart.svg
            files[CHART_SNAPSHOTS / f"{name}-{theme}.spec.json"] = chart.spec
    for path in report.TABLES.glob("*.csv"):
        files[DOCS / "tables" / path.name] = path.read_text(encoding="utf-8")
    for path in ASSETS.rglob("*"):
        if path.is_file() and path.suffix in (".css", ".js", ".txt"):
            files[DOCS / "assets" / path.relative_to(ASSETS)] = path.read_text(encoding="utf-8")
    files[DOCS / ".nojekyll"] = ""
    return files


def binary_assets() -> dict:
    """Fonts and images, copied as they are."""
    return {
        DOCS / "assets" / p.relative_to(ASSETS): p
        for p in ASSETS.rglob("*")
        if p.is_file() and p.suffix in (".woff2", ".png")
    }


def write() -> list:
    for folder in (DOCS / "charts", DOCS / "tables", CHART_SNAPSHOTS):
        if folder.exists():
            shutil.rmtree(folder)
    files = outputs()
    for path, text in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    for target, source in binary_assets().items():
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    return sorted([*files, *binary_assets()])
