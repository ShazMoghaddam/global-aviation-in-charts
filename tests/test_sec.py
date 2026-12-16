import pytest

from aviation import sec


def fact(start, end, val, filed, form="10-K"):
    return {"start": start, "end": end, "val": val, "filed": filed, "form": form, "accn": "x"}


FACTS = {
    "entityName": "EXAMPLE AIR LINES, INC.",
    "facts": {
        "us-gaap": {
            "Revenues": {
                "units": {
                    "USD": [
                        fact("2016-01-01", "2016-12-31", 100, "2017-02-01"),
                        fact("2016-01-01", "2016-12-31", 101, "2018-02-01"),  # restated: wins
                        fact(
                            "2017-01-01", "2017-03-31", 30, "2017-05-01", "10-Q"
                        ),  # a quarter: ignored
                    ]
                }
            },
            "RevenueFromContractWithCustomerExcludingAssessedTax": {
                "units": {
                    "USD": [
                        fact(
                            "2016-01-01", "2016-12-31", 999, "2019-02-01"
                        ),  # lower priority: loses
                        fact("2018-01-01", "2018-12-31", 120, "2019-02-01"),
                    ]
                }
            },
            "OperatingIncomeLoss": {
                "units": {
                    "USD": [
                        fact("2018-01-01", "2018-12-31", 12, "2019-02-01"),
                    ]
                }
            },
        }
    },
}
INFO = {
    "cik": 1,
    "expect": "EXAMPLE",
    "sector": "airline",
    "revenue_tags": ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax"],
}


def test_latest_filing_wins_and_quarters_are_ignored():
    values = sec.annual_values(FACTS, "Revenues")
    assert values[2016]["value"] == 101 and 2017 not in values


def test_revenue_tags_in_priority_order():
    df = sec.company_results("example", INFO, FACTS)
    revenue = df[df.metric == "revenue_usd"].set_index("year")
    assert revenue.loc[2016, "value"] == 101 and revenue.loc[2018, "value"] == 120
    assert revenue.loc[2018, "tag"] == "RevenueFromContractWithCustomerExcludingAssessedTax"


def test_53_week_years_belong_to_the_year_before():
    facts = {
        "facts": {
            "us-gaap": {
                "Revenues": {"units": {"USD": [fact("2019-12-30", "2021-01-02", 5, "2021-02-01")]}}
            }
        }
    }
    # 370 days: still one financial year, labelled 2020
    assert set(sec.annual_values(facts, "Revenues")) == {2020}


def test_wrong_company_id_fails_loudly():
    with pytest.raises(RuntimeError, match="expected"):
        sec.company_results("example", dict(INFO, expect="BOEING"), FACTS)


def test_every_big_revenue_jump_is_explained():
    import pandas as pd

    from aviation.config import PROCESSED

    df = pd.read_csv(PROCESSED / "sec_company_results.csv")
    problems = sec.unexplained_revenue_jumps(df, sec.companies())
    assert not problems, "\n".join(problems)


def test_ifrs_filers_use_ifrs_tags_and_20f_forms():
    facts = {
        "entityName": "LATAM AIRLINES GROUP S.A.",
        "facts": {
            "ifrs-full": {
                "Revenue": {
                    "units": {"USD": [fact("2024-01-01", "2024-12-31", 500, "2025-04-01", "20-F")]}
                },
                "ProfitLossFromOperatingActivities": {
                    "units": {"USD": [fact("2024-01-01", "2024-12-31", 60, "2025-04-01", "20-F")]}
                },
                "ProfitLossAttributableToOwnersOfParent": {
                    "units": {"USD": [fact("2024-01-01", "2024-12-31", 40, "2025-04-01", "20-F")]}
                },
            },
            "us-gaap": {
                "Revenues": {"units": {"USD": [fact("2024-01-01", "2024-12-31", 9, "2025-04-01")]}}
            },
        },
    }
    info = {
        "expect": "LATAM",
        "sector": "airline",
        "taxonomy": "ifrs-full",
        "revenue_tags": ["Revenue"],
    }
    out = sec.company_results("latam", info, facts).set_index("metric")["value"]
    assert out.to_dict() == {"revenue_usd": 500, "operating_profit_usd": 60, "net_profit_usd": 40}
