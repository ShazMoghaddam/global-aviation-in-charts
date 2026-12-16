# Global Aviation in Charts

[![Check](https://github.com/ShazMoghaddam/global-aviation-in-charts/actions/workflows/ci.yml/badge.svg)](https://github.com/ShazMoghaddam/global-aviation-in-charts/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)

Thirty years of global aviation, told through open data: how many people fly and where, the world's major airports and airlines, the travel economy around them, the technology that changed flying, and its impact on the climate. Then scenarios to 2035 and 2045, with honest ranges.

> 🚧 **Work in progress.** Stages 1 and 2 of 6 are done: the data pipeline, the data audit, and the hub, airline and travel-company data. Findings, models, charts and the report site follow in later stages.

**Contents:** [What it will cover](#what-it-will-cover) · [Principles](#principles) · [Data](#data) · [Run it](#run-it) · [Layout](#layout)

## What it will cover

1. **Flying for everyone?** Passengers against population and income.
2. **Where the world flies:** the shift towards Asia, the Gulf and Türkiye.
3. **The hubs:** 33 major airports and city airport systems in every region.
4. **Head to head:** continents, countries and airports in the same country compared.
5. **The airlines:** business models and the rise of low-cost carriers.
6. **Beyond the runway:** tourism, hotels, booking sites and plane makers.
7. **Technology and efficiency:** fuller, bigger and more efficient planes.
8. **Climate:** emissions growth against efficiency gains.
9. **Shocks:** 9/11, 2008, the 2010 ash cloud and COVID, and how fast each region recovered.
10. **Scenarios to 2035 and 2045.**

Every chart will be drawn with [Bezel Charts](https://github.com/ShazMoghaddam/bezel-charts), an open-source charting library by the author of this project.

## Principles

- **Let the data tell the story.** Every key finding says what the data shows, what it doesn't, why it matters, what might explain it, what we can reasonably conclude, and what is uncertain.
- **Never present an estimate as a fact.** Observations, estimates, correlations, interpretations and forecasts are labelled as what they are.
- **Correlation is not causation.** Links between flying, income and emissions are reported as associations unless the evidence supports more.
- **Numbers come from code.** Nothing is typed in by hand except the hand-collected tables, and every row of those has a source.
- **Gaps are shown, not filled.** Missing years stay missing, and [`data/COVERAGE.md`](data/COVERAGE.md) lists every gap.

## Data

All open, with no API keys:

| Source | What | From |
|---|---|---|
| [World Bank](https://data.worldbank.org/indicator/IS.AIR.PSGR) (with ICAO and UN Tourism) | Air passengers, departures and freight by country; GDP, population, tourism, total CO2 | 1970 |
| [World Bank population projections](https://api.worldbank.org/v2/sources/40) | Population to 2050 | 2000 |
| [Eurostat](https://ec.europa.eu/eurostat/web/transport/database) | Passengers by European country, and passengers and flights at 850+ airports | 1993 |
| [Our World in Data](https://ourworldindata.org/co2-emissions-from-aviation) (Lee et al., Bergero et al., Global Carbon Project) | World passenger-km, efficiency and aviation CO2 | 1990 (share of CO2 from 1940) |
| [OECD](https://sdmx.oecd.org/public/rest/dataflow/OECD.SDD.NAD.SEEA/DSD_AIR_TRANSPORT@DF_AIR_TRANSPORT/1.1) | Aviation CO2 by country, from flight tracking | 2013 |

| National airport statistics: [Singapore](https://data.gov.sg), [Hong Kong CAD](https://www.cad.gov.hk/english/statistics.html), [Japan MLIT](https://www.mlit.go.jp), [China CAAC](https://www.caac.gov.cn), [UK CAA](https://www.caa.co.uk), [Statistics Canada](https://www150.statcan.gc.ca), [Australia BITRE](https://data.gov.au/data/dataset/airport-traffic-data), [ACSA](https://www.airports.co.za), [PANYNJ](https://www.panynj.gov), [LAWA](https://www.lawa.org) | Passengers at the major hubs | 1984 (Singapore), 2005 (China) |
| [US BTS T-100](https://data.bts.gov/d/r495-tyji) | Departing passengers at the six US hubs | 2014 |
| [SEC company facts](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) | Results of US airlines, LATAM, Boeing and travel companies | 2007 |
| Annual reports and results releases (hand-collected, every row sourced) | Hub checkpoint years, results of 15 airlines and Airbus | varies |

See [`data/README.md`](data/README.md) for every file and column, [`data/sources.yaml`](data/sources.yaml) for licences and caveats, and [`data/COVERAGE.md`](data/COVERAGE.md) for the audit.

## Run it

```bash
git clone https://github.com/ShazMoghaddam/global-aviation-in-charts.git
cd global-aviation-in-charts
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
python data/fetch.py   # download, tidy and audit the data (a few minutes the first time)
pytest
```

## Layout

```
aviation/    pipeline code: downloader, sources, official hub readers, SEC reader, data audit
data/        fetch script, source register, audit, processed CSVs, hand-collected tables (data/manual)
tests/       offline checks on the code, the processed data and the audit
```

## Licence

[MIT](LICENSE)

---

Created by **Shaz Moghaddam** · London  
[Website](https://shazmoghaddam.github.io/) · [LinkedIn](https://www.linkedin.com/in/shazmoghaddam/)
