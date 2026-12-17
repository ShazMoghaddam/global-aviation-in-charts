"""The findings must match the data: every claim holds and the files on disk are up to date."""

import pandas as pd
import pytest

from aviation.findings import core, data, report


def test_findings_are_up_to_date():
    stale = [
        str(p.relative_to(report.ROOT))
        for p, text in report.outputs().items()
        if not p.exists() or p.read_text(encoding="utf-8") != text
    ]
    assert not stale, "run python findings/build.py: " + ", ".join(stale)


def test_no_file_in_findings_is_left_over():
    expected = set(report.outputs())
    on_disk = {
        p for p in report.FINDINGS.rglob("*") if p.is_file() and "__pycache__" not in p.parts
    }
    extra = (
        {p for p in on_disk if p.parent != report.TEMPLATES}
        - expected
        - {report.FINDINGS / "build.py"}
    )
    assert not extra, sorted(str(p) for p in extra)


def test_render_fails_on_a_fact_that_was_not_computed():
    with pytest.raises(KeyError, match="missing_fact"):
        core.render("a {{ missing_fact }} b", {})
    assert core.render("a {{ x }} b", {"x": "1"}) == "a 1 b"


def test_formats():
    assert core.pct(0.123) == "12%"
    assert core.pct(-0.04, sign=True) == "−4%"
    assert core.times(3.37) == "3.4 times"
    assert core.ratio_text(0.85) == "down 15%"


def test_chain_index_ignores_countries_joining_and_one_year_breaks():
    panel = pd.DataFrame(
        {2000: [100.0, None, 50.0], 2001: [110.0, 500.0, 120.0], 2002: [121.0, 550.0, 60.0]},
        index=["A", "B", "C"],
    )
    index, left_out = data.chain_index(panel)
    # 2001: B is new and C more than doubled (a break), so only A counts: +10%.
    assert index[2001] == pytest.approx(1.1)
    # 2002: A and B grow 10%; C halves (a break the other way) and is left out.
    assert index[2002] == pytest.approx(1.21)
    assert set(zip(left_out["iso3"], left_out["year"], strict=True)) == {("C", 2001), ("C", 2002)}


def test_continents_follow_un_regions():
    assert data.continent("TUR", "Europe & Central Asia") == "Asia"
    assert data.continent("EGY", "Middle East, North Africa, Afghanistan & Pakistan") == "Africa"
    assert data.continent("BRA", "Latin America & Caribbean") == "South America"
    assert data.continent("MEX", "Latin America & Caribbean") == "North America"
    assert data.continent("AUS", "East Asia & Pacific") == "Oceania"
    assert data.continent("MLT", "Middle East, North Africa, Afghanistan & Pakistan") == "Europe"


def test_readme_summary_numbers_come_from_the_chapters():
    """Every number in the README's 'Headline findings' must appear in the chapter it links to."""
    import re

    readme = (report.ROOT / "README.md").read_text(encoding="utf-8")
    section = readme.split("## Headline findings", 1)[1].split("\n## ", 1)[0]
    problems = []
    for line in section.splitlines():
        link = re.search(r"\]\((findings/[^)]+\.md)\)", line)
        if not link:
            continue
        chapter = (report.ROOT / link.group(1)).read_text(encoding="utf-8")
        for n in re.findall(r"\d+(?:\.\d+)?%|\d+(?:\.\d+)? billion", line):
            if n not in chapter:
                problems.append(f"{n} in '{line[:50]}...' is not in {link.group(1)}")
    assert not problems, "\n".join(problems)


def test_tables_round_to_significant_figures():
    df = pd.DataFrame({"big": [8_391_234_567.891, 1.0e9], "small": [0.0123456789, -2.5]})
    out = report.tidy(df)
    assert out["big"].tolist() == [8_391_230_000, 1_000_000_000]
    assert out["small"].tolist() == [0.0123457, -2.5]
    assert report.significant(0.0) == 0.0
