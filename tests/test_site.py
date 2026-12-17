"""The report site: up to date, complete, accessible and self-contained."""

import re

from aviation import charts as C
from aviation import site


def test_site_is_up_to_date():
    stale = [
        str(p.relative_to(site.ROOT))
        for p, text in site.outputs().items()
        if not p.exists() or p.read_text(encoding="utf-8") != text
    ]
    assert not stale, "run python report/build.py: " + ", ".join(stale[:10])


def test_no_file_in_docs_or_charts_is_left_over():
    expected = set(site.outputs()) | set(site.binary_assets())
    on_disk = {
        p for folder in (site.DOCS, site.CHART_SNAPSHOTS) for p in folder.rglob("*") if p.is_file()
    }
    expected |= {site.DOCS / "social-preview.png"}
    assert not (on_disk - expected), sorted(str(p) for p in on_disk - expected)[:10]


def pages() -> dict:
    return {p: t for p, t in site.outputs().items() if p.suffix == ".html"}


def test_every_chart_is_placed_once_and_every_placement_exists():
    placed = [n for names in C.FINDING_CHARTS.values() for n in names]
    assert len(placed) == len(set(placed)), "a chart is placed twice"
    assert set(placed) == set(site.all_charts()), "a chart is built but not placed, or the reverse"


def test_every_finding_key_matches_a_section():
    keys = set()
    for page in site.pages():
        _, _, sections = site.split_sections(page.markdown)
        keys |= {site.section_key(page.number, h)[0] for h, _ in sections}
    assert set(C.FINDING_CHARTS) <= keys, set(C.FINDING_CHARTS) - keys
    assert set(site.MAPS) <= keys


def test_every_image_has_alt_text_and_every_page_a_language():
    for path, html in pages().items():
        assert '<html lang="en-GB"' in html, path
        for img in re.findall(r"<img [^>]*>", html):
            alt = re.search(r'alt="([^"]*)"', img)
            assert alt and len(alt.group(1)) > 10, (path, img[:80])


def test_nothing_is_loaded_from_another_website_except_the_world_map():
    for path, html in pages().items():
        for match in re.finditer(r'(?:src|href)="(https?://[^"]+)"', html):
            url = match.group(1)
            tag = html[: match.start()].rsplit("<", 1)[-1]
            if tag.startswith("a "):
                continue  # ordinary links are fine
            assert url.startswith(site.WORLD_MAP), (path, url)


def test_no_unfilled_placeholders_or_missing_values():
    for path, html in pages().items():
        text = re.sub(r"<[^>]+>", " ", html)
        assert "{{" not in text, path
        assert not re.search(r"\bnan\b|\bNone\b(?! of)", text), path  # "None of the ..." is English


def test_internal_links_point_to_files_that_exist():
    files = {p.name for p in site.outputs()} | {"./"}
    for path, html in pages().items():
        for href in re.findall(r'href="([^"#:]+)(?:#[^"]*)?"', html):
            if href.startswith("assets/") or href.startswith("tables/"):
                assert (site.DOCS / href).exists() or href in {
                    str(p.relative_to(site.DOCS)) for p in site.outputs() if site.DOCS in p.parents
                }, (path, href)
            elif not href.startswith("http"):
                assert href in files, (path, href)


def test_split_flap_text_is_readable_without_javascript():
    html = site.flaps("In charts", "yellow", 0)
    assert 'aria-label="In charts"' in html
    assert re.sub(r"<[^>]+>", "", html) == "INCHARTS"
