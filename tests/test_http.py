from aviation.http import cache_key


def test_cache_key_keeps_host_and_path():
    assert cache_key("https://api.worldbank.org/v2/country") == "api.worldbank.org/v2/country"


def test_cache_key_keeps_folder_pages_apart_from_pages_beneath_them():
    folder = cache_key("https://example.org/data/airports/")
    page = cache_key("https://example.org/data/airports/2025/")
    assert folder == "example.org/data/airports/index"
    assert page == "example.org/data/airports/2025/index"
    assert cache_key("https://example.org/") == "example.org/index"


def test_cache_key_hashes_query_strings():
    a = cache_key("https://example.org/data?x=1")
    b = cache_key("https://example.org/data?x=2")
    assert a.startswith("example.org/data__") and a != b


def test_japanese_era_years():
    from aviation.official_hubs import _japanese_year

    assert _japanese_year("19") == 2007  # Heisei 19
    assert _japanese_year("30") == 2018  # Heisei 30
    assert _japanese_year("元") == 2019  # Reiwa 1
    assert _japanese_year("7") == 2025  # Reiwa 7
    assert _japanese_year(None) is None


def test_panynj_totals_reads_the_combined_block_only():
    from aviation.official_hubs import _panynj_totals

    text = """2.2.1 JFK Commercial Passenger Traffic
Domestic
2019 25,027,892 582 3,220,648 28,249,122
Domestic and
Year Scheduled Charter Commuter Total
International
2019 58,997,465 1,323 3,572,675 62,571,463
2021 28,671,348 6,860 2,079,305 30,757,513"""
    assert _panynj_totals(text) == {2019: 62571463, 2021: 30757513}


def test_lawa_rows():
    from aviation.official_hubs import _lawa_rows

    page = (
        "<table><tr><th>Year</th></tr><tr><td>2019</td><td>44,290,884</td>"
        "<td>43,777,129</td><td>88,068,013</td></tr></table>"
    )
    assert _lawa_rows(page) == {2019: 88068013}


def test_caac_bulletin_list():
    from aviation.official_hubs import _caac_bulletins

    page = (
        '<a href="./202503/t20250314_226932.html">2024年全国民用运输机场生产统计公报</a>'
        '<a href="./201511/t20151102_8715.html">2006年民航机场生产统计公报</a>'
        '<a href="./202612/t20261208_1.html">宋志勇会见澳门机场董事会主席</a>'
    )
    assert _caac_bulletins(page) == {
        2024: "202503/t20250314_226932.html",
        2006: "201511/t20151102_8715.html",
    }


def test_caac_rows_from_an_excel_web_archive():
    from aviation.official_hubs import _caac_passengers, _table_rows

    html = (
        "<table><tr><td>机场</td><td>排名</td><td>2010年</td><td>2009年</td></tr>"
        "<tr><td>北京/首都</td><td>1</td><td>73,948,114</td><td>65,375,095</td></tr>"
        "<tr><td>北京/南苑</td><td>40</td><td>4,000,000</td><td>3,000,000</td></tr></table>"
    )
    archive = (
        'MIME-Version: 1.0\r\nContent-Type: multipart/related; boundary="B"\r\n\r\n--B\r\n'
        'Content-Type: text/html; charset="utf-8"\r\n\r\n' + html + "\r\n--B--\r\n"
    ).encode()
    assert _caac_passengers(_table_rows(archive)) == {"PEK": (73948114, 65375095)}
    assert _caac_passengers(_table_rows(html.encode())) == {"PEK": (73948114, 65375095)}


def test_caac_skips_tables_without_a_rank():
    from aviation.official_hubs import _caac_passengers

    rows = [
        ["上海/浦东", "84994548", "52127314", "5131141"],
        ["上海浦东", "2", "26788586", "23664967"],
        ["广州", "3", "26222037", "23558274"],
    ]
    assert _caac_passengers(rows) == {"PVG": (26788586, 23664967), "CAN": (26222037, 23558274)}


def test_caa_finds_the_table_09_csv_link():
    from aviation.official_hubs import _caa_table_09

    page = (
        '<a href="/Documents/Download/1/a/17553"><span>Table 09 Terminal and Transit Passengers'
        "</span> (PDF, 82 KB)</a>"
        '<a href="/Documents/Download/1/a/17551"><span>Table 09 Terminal and Transit Passengers'
        "</span> (CSV, 7 KB)</a>"
    )
    assert _caa_table_09(page) == "/Documents/Download/1/a/17551"
    assert _caa_table_09("<p>no tables yet</p>") is None


def test_caa_reads_heathrow_terminal_passengers():
    from aviation.official_hubs import _caa_rows

    text = (
        "﻿rundate,this_period,last_period,rpt_apt_name,total_pax_tp,term_pax_tp,term_pax_lp\n"
        "x,2025,2024,GATWICK,42775241,42769164,43242155\n"
        "x,2025,2024,HEATHROW,84481178,84462273,83857297\n"
    )
    assert _caa_rows(text) == {"LHR": (2025, 84462273, 83857297)}


def _ortia_sheet(break_it: bool = False) -> str:
    """A tiny O.R. Tambo sheet: two financial years (FY23/24, FY24/25), 10 passengers a month
    per flight type and direction, and nothing yet for the months after FY24/25."""
    months = ["Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec", "Jan", "Feb", "Mar"]
    lines = ["Flight Type Month FY FY23/24 FY24/25 FY23/24 FY24/25 FY23/24 FY24/25"]
    for block, per in (
        ("International", 10),
        ("Regional", 10),
        ("Domestic", 10),
        ("Unscheduled", 10),
        ("Total", 40),
    ):
        for i, month in enumerate(months, start=1):
            arr = dep = per
            tot = per * 2 + (1 if break_it and block == "Total" and i == 3 else 0)
            label = block if i == 7 else ""
            lines.append(f"{label}{i}-{month} {arr} {arr} {dep} {dep} {tot:,} {tot:,}")
    return "\n".join(lines)


def test_ortia_months_become_calendar_years():
    from aviation.official_hubs import _acsa_calendar_years

    # Calendar 2024 = Jan-Mar from FY23/24 plus Apr-Dec from FY24/25. 2023 and 2025 lack months.
    assert _acsa_calendar_years(_ortia_sheet()) == {2024: 12 * 80}


def test_ortia_sheet_that_does_not_add_up_is_rejected():
    import pytest

    from aviation.official_hubs import _acsa_calendar_years

    with pytest.raises(ValueError, match="does not add up"):
        _acsa_calendar_years(_ortia_sheet(break_it=True))


def test_bitre_keeps_complete_calendar_years_only():
    import pandas as pd

    from aviation.official_hubs import _bitre_calendar_years

    rows = [("SYDNEY", y, m, 60, 40, 100, 50, 50) for y in (2024,) for m in range(1, 13)]
    rows += [("SYDNEY", 2025, m, 60, 40, 100, 50, 50) for m in range(1, 7)]
    rows += [("MELBOURNE", 2024, 1, 1, 1, 2, 1, 1)]
    monthly = pd.DataFrame(
        rows,
        columns=[
            "AIRPORT",
            "Year",
            "Month",
            "Dom_Pax_Total",
            "Int_Pax_Total",
            "Pax_Total",
            "Pax_In",
            "Pax_Out",
        ],
    )
    out = _bitre_calendar_years(monthly)
    assert out[["hub", "year", "passengers"]].values.tolist() == [["SYD", 2024, 1200]]


def test_bitre_rejects_parts_that_do_not_add_up():
    import pandas as pd
    import pytest

    from aviation.official_hubs import _bitre_calendar_years

    monthly = pd.DataFrame(
        [("SYDNEY", 2024, 1, 60, 40, 101, 50, 51)],
        columns=[
            "AIRPORT",
            "Year",
            "Month",
            "Dom_Pax_Total",
            "Int_Pax_Total",
            "Pax_Total",
            "Pax_In",
            "Pax_Out",
        ],
    )
    with pytest.raises(ValueError, match="domestic plus international"):
        _bitre_calendar_years(monthly)


def test_statcan_reads_totals_and_checks_the_parts():
    import pandas as pd
    import pytest

    from aviation.official_hubs import _statcan_years

    geo = "Toronto/Lester B Pearson International, Ontario"
    rows = [
        ("2024", geo, "Total, passengers enplaned and deplaned", 100, None),
        ("2024", geo, "Passengers enplaned", 49, None),
        ("2024", geo, "Passengers deplaned", 51, None),
        ("2025", geo, "Total, passengers enplaned and deplaned", 0, "x"),
        ("2025", geo, "Passengers enplaned", 0, None),
        ("2025", geo, "Passengers deplaned", 0, None),
    ]
    table = pd.DataFrame(
        rows, columns=["REF_DATE", "GEO", "Air passenger traffic", "VALUE", "STATUS"]
    )
    assert _statcan_years(table)[["hub", "year", "passengers"]].values.tolist() == [
        ["YYZ", 2024, 100]
    ]
    table.loc[1, "VALUE"] = 48
    with pytest.raises(ValueError, match="enplaned plus deplaned"):
        _statcan_years(table)
