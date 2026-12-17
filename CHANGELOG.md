# Changelog

All notable changes to this project are listed here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [semantic versioning](https://semver.org/).

## [Unreleased]

### Added
- Data pipeline (`python data/fetch.py`): a polite, cached downloader and tidy CSVs from open sources, with no API keys.
  - World Bank: air passengers, departures and freight (from ICAO), GDP, population, urban share, trade, tourism and total CO2, by country from 1970.
  - World Bank population estimates and projections to 2050, for the scenarios.
  - Eurostat: air passengers by European country from 1993 (total, domestic and international), and passengers and flights at 850+ airports.
  - Our World in Data: world aviation passenger-km, efficiency and CO2 from 1990, and aviation's share of all CO2 from 1940.
  - OECD: aviation CO2 by country from 2013.
- Source register (`data/sources.yaml`) with the provider, licence and caveats for every processed file.
- Data audit (`data/COVERAGE.md`): first and last year, completeness and flagged jumps for every series, plus known gaps and sources not yet included.
- Offline tests on the processed data and the audit, and a Check workflow (lint and tests).
- Repo standards: MIT licence, security policy, contribution guide, Dependabot.
- Hubs: 33 major airports and city airport systems (`data/manual/hubs.yaml`), with moved airports joined into one city hub line and a `complete` flag when an airport is missing.
  - Official readers for Singapore, Hong Kong, Japan, New York JFK, Los Angeles, China (CAAC bulletins, 2005 onwards), the UK CAA (Heathrow), Statistics Canada (Toronto), Australia BITRE (Sydney, 1985 onwards), ACSA (Johannesburg, monthly figures added up into calendar years) and Eurostat.
  - Hand-collected checkpoint years for the other hubs, every row with a source; official data wins and differences are listed in `hub_crosscheck.csv`.
  - US hub departing passengers from BTS T-100, kept separate from the totals.
- Airlines: 20 airlines and groups (`data/manual/airlines.yaml`) in one table (`airlines.csv`), from annual reports, multi-year summaries and results releases, plus SEC filings for the US airlines and LATAM.
- Travel economy: SEC results for Boeing, Booking, Expedia, Marriott and Hilton, and hand-collected Airbus results and deliveries.
- The SEC reader handles IFRS filers (20-F), with company events noted so big revenue moves are explained.
- Rules for hand-collected tables (sources, jumps, duplicates, an airline's last year) checked by `python data/fetch.py --only manual` and the tests.

- Findings for chapters 1 to 4 and 9 (`python findings/build.py`): flying against population and income, the regional shift, the hubs, head-to-head comparisons and shocks. Each key finding covers what the data shows, what it doesn't, why it matters, explanations, conclusions and uncertainty.
  - Every number in the text is filled in from the data, and every statement the text makes in words is checked against the data; the build stops if one fails.
  - Growth uses a chain index that ignores countries joining the data and one-year breaks in a country's series.
  - The tables behind every chart are in `findings/tables/`.
- Findings for chapters 5 to 8: airline margins and recovery (compared by margin, so no currency conversion; dollars only for size, labelled as converted), tourism and the travel companies, Boeing against Airbus, efficiency, and aviation's CO2 by world, country and person.
- Forecasts and scenarios (chapter 10): an income model for each region, checked against a trend model and a machine-learning model on a backtest from 2004 to 2019; a central forecast to 2035 with 80% and 95% ranges, low, central and high scenarios to 2045, and CO2 under three efficiency paces. Every assumption is in `models/assumptions.yaml`, and `models/README.md` explains the methods.
- scikit-learn added as a dependency (for the machine-learning cross-check).

### Fixed
- The download cache gives pages whose address ends in "/" their own file, so a page and the pages beneath it no longer clash.
