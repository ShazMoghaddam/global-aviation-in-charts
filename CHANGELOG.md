# Changelog

All notable changes to this project are listed here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [semantic versioning](https://semver.org/).

## [Unreleased]

### Added
- A one-minute film about the report, made with Bezel Film, playing near the top of the README. Its film file and scene are in `film/`.

## [1.0.0] - 2026-12-17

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
- The report site (`python report/build.py`, served from `docs/` by GitHub Pages) in the "Departures" style: a departures-board home page with split-flap headline numbers, and one page per chapter built from the findings, so the site and the findings can never disagree.
  - 40+ Bezel Charts in dark and light themes, with each region, airline and model keeping its colour throughout; every chart has alt text and a data snapshot in `charts/`. Needs Bezel Charts 1.18.1 for the board panel themes and for horizontal bars that drop below zero.
  - The World Map embedded in chapter 8, shaded by aviation CO2 per person.
  - Self-hosted fonts (Bebas Neue, IBM Plex Sans and IBM Plex Mono), light and dark themes that follow the reader's device setting, and the two-tone diagonal footer in this project's blue, with links to the website, LinkedIn and GitHub and the credits for Bezel Charts and the World Map.
  - Tests that the site is up to date, complete, accessible and loads nothing from other websites except the map.
- README banner and social preview drawn from the headline numbers (`python report/images.py`).
- Python-Markdown added as a dependency (for the chapter pages).
- Redraw charts workflow: on Dependabot's bezel-charts pull requests it redraws the charts, commits them to the same pull request and runs the checks again. It stops without committing if anything other than the charts changes. It uses the shared workflow from Bezel Charts.

### Fixed
- The download cache gives pages whose address ends in "/" their own file, so a page and the pages beneath it no longer clash.
