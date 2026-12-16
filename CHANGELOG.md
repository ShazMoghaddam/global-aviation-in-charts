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
