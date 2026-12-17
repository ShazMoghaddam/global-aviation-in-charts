<p align="center">
  <a href="https://shazmoghaddam.github.io/global-aviation-in-charts/">
    <img src="assets/banner.png" alt="Global Aviation in Charts, set as a black departures board: 4.5 billion passengers in 2019, aviation CO2 up 81% since 1995, 8.4 billion passengers forecast for 2035." width="100%">
  </a>
</p>

# Global Aviation in Charts

[![Check](https://github.com/ShazMoghaddam/global-aviation-in-charts/actions/workflows/ci.yml/badge.svg)](https://github.com/ShazMoghaddam/global-aviation-in-charts/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
[![Report: live](https://img.shields.io/badge/report-live-4D8BFF)](https://shazmoghaddam.github.io/global-aviation-in-charts/)

Thirty years of global aviation, told through open data: how many people fly and where, the world's major airports and airlines, the travel economy around them, the technology that changed flying, and its impact on the climate. Then scenarios to 2035 and 2045, with honest ranges.

**[Read the report →](https://shazmoghaddam.github.io/global-aviation-in-charts/)** Ten chapters, 40+ charts, light and dark themes, and every number checked against the data.

**Contents:** [See it in a minute](#see-it-in-a-minute) · [Chapters](#chapters) · [Headline findings](#headline-findings) · [Principles](#principles) · [Data](#data) · [Run it](#run-it) · [Layout](#layout) · [Credits](#credits)

## See it in a minute

A one-minute film about the report: who flies, what COVID did, efficiency against emissions, and the forecast to
2035. It was made in code with [Bezel Film](https://github.com/ShazMoghaddam/bezel-film), my open-source toolkit for
short films, and its film file and scene are in [`film/`](film).

https://github.com/user-attachments/assets/7e2f5160-3cca-4426-8f11-1d4f2d028fd2

## Chapters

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

## Headline findings

- **[Flying for everyone?](findings/01-flying-for-everyone.md)** Flying per person more than doubled from 1995 to 2019 and grew faster than income. High-income countries had 18% of the world's people and 61% of its air passengers.
- **[Where the world flies](findings/02-where-the-world-flies.md)** North America's share of passengers fell from 43% to 23%; East Asia & Pacific became the biggest region.
- **[The hubs](findings/03-the-hubs.md)** Since 2019, Doha, Denver and Dallas/Fort Worth grew most; Beijing Capital, Los Angeles and Hong Kong fell most. Shanghai Pudong and Guangzhou more than tripled from 2005 to 2019.
- **[Head to head](findings/04-head-to-head.md)** Europe's south and east are well above 2019, while Germany and Sweden are still below.
- **[The airlines](findings/05-the-airlines.md)** The Gulf airlines earn the highest margins (Qatar 18%, Emirates 17%). Southwest out-earned the big US network airlines every year from 2008 to 2019, and has trailed them every year since 2022.
- **[Beyond the runway](findings/06-beyond-the-runway.md)** Booking earns about twice the margin of the best airline. Boeing lost money every year from 2019 to 2024.
- **[Technology and efficiency](findings/07-technology-and-efficiency.md)** CO2 per passenger-km fell 47% from 1995 to 2019, all from using less fuel, not cleaner fuel.
- **[Climate](findings/08-climate.md)** Aviation's CO2 still rose 81% from 1995 to 2019. The US produces 25% of it.
- **[Shocks](findings/09-shocks.md)** COVID cut world air travel by 60% in 2020. Hong Kong is still about 12% below 2018.
- **[Scenarios to 2035 and 2045](findings/10-scenarios.md)** About 8.4 billion passengers in 2035 in the central case, and between 9.2 and 15.2 billion by 2045. Asia provides 60% of the growth to 2035. None of the scenarios brings aviation's CO2 below its 2019 level.

Every number in the findings is computed from the data, and the build stops if the text says something the data no longer supports.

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
python data/fetch.py      # download, tidy and audit the data (a few minutes the first time)
python findings/build.py  # compute the findings and write the chapters
python report/build.py    # draw the charts and build the report site in docs/
pytest
```

Open `docs/index.html`, or serve it with `python -m http.server -d docs`. The README banner and social preview are drawn by `python report/images.py` (needs Chrome).

GitHub Pages serves the site from the `docs/` folder on `main`.

## Layout

```
aviation/    pipeline code: downloader, sources, official hub readers, SEC reader, data audit, findings, models
data/        fetch script, source register, audit, processed CSVs, hand-collected tables (data/manual)
findings/    the chapters, their templates and the tables behind every chart
models/      every forecasting assumption (assumptions.yaml) and how the models work
report/      the site's look (assets), its build script, and the banner and social preview
charts/      every chart as SVG in both themes, with its data snapshot (.spec.json)
docs/        the built report site, served by GitHub Pages
assets/      the README banner
film/        the Bezel Film file and scene behind the film in the README
tests/       offline checks on the code, the data, the audit, the findings and the site
```

## Credits

- **Charts:** [Bezel Charts](https://github.com/ShazMoghaddam/bezel-charts) by Shaz Moghaddam.
- **Film:** [Bezel Film](https://github.com/ShazMoghaddam/bezel-film) by Shaz Moghaddam, in the Dark keynote style.
- **Map:** [World Map](https://github.com/ShazMoghaddam/world-map) by Shaz Moghaddam, embedded in chapter 8.
- **Type:** Bebas Neue, IBM Plex Sans and IBM Plex Mono, all under the SIL Open Font License, self-hosted with their licences in `report/assets/fonts`.

## Licence

[MIT](LICENSE)

---

Created by **Shaz Moghaddam** · London  
[Website](https://shazmoghaddam.github.io/) · [LinkedIn](https://www.linkedin.com/in/shazmoghaddam/)
