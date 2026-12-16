# Data coverage

Built by `python data/fetch.py` from the processed files. Do not edit by hand.

**Complete** is the share of country-years with a value, from 1990 (or the series' first year, if later) to its last year, counting real countries only (not regions or income groups). **Flags** are year-on-year moves of more than 35% in the world total. Each one is checked and explained in the report, whether it is a real shock (2020) or a problem in the source.

| File | Series | From | To | Countries or airports | Complete (%) | World data to | Flags |
|---|---|---|---|---|---|---|---|
| `worldbank_indicators.csv` | air_departures | 1970 | 2023 | 185 | 70.9 | 2023 | 2020: -47% |
| `worldbank_indicators.csv` | air_freight_mtkm | 1970 | 2023 | 184 | 68 | 2023 | – |
| `worldbank_indicators.csv` | air_passengers | 1970 | 2023 | 185 | 70.9 | 2023 | 2020: -60%; 2022: +42% |
| `worldbank_indicators.csv` | co2_total_mt | 1970 | 2024 | 203 | 93.5 | 2024 | – |
| `worldbank_indicators.csv` | gdp_per_person_ppp_2021 | 1990 | 2025 | 199 | 89.3 | 2025 | – |
| `worldbank_indicators.csv` | gdp_per_person_usd_2015 | 1970 | 2025 | 213 | 93.3 | 2025 | – |
| `worldbank_indicators.csv` | gdp_usd_2015 | 1970 | 2025 | 213 | 93.3 | 2025 | – |
| `worldbank_indicators.csv` | population | 1970 | 2025 | 217 | 100 | 2025 | – |
| `worldbank_indicators.csv` | tourism_receipts_usd | 1995 | 2020 | 203 | 73.7 | 2019 | – |
| `worldbank_indicators.csv` | tourism_spending_usd | 1995 | 2020 | 199 | 71.2 | 2019 | – |
| `worldbank_indicators.csv` | tourism_transport_receipts_usd | 1995 | 2020 | 172 | 60.9 | 2019 | – |
| `worldbank_indicators.csv` | tourist_arrivals | 1995 | 2020 | 203 | 83 | 2019 | – |
| `worldbank_indicators.csv` | tourist_departures | 1995 | 2020 | 133 | 41.6 | 2019 | – |
| `worldbank_indicators.csv` | trade_share_of_gdp_pct | 1970 | 2025 | 193 | 78.5 | 2025 | – |
| `worldbank_indicators.csv` | urban_share_pct | 1970 | 2025 | 217 | 100 | 2025 | – |
| `eurostat_country_passengers.csv` | passengers_domestic | 1993 | 2025 | 37 | 68.2 | – | – |
| `eurostat_country_passengers.csv` | passengers_international | 1993 | 2025 | 37 | 71.1 | – | – |
| `eurostat_country_passengers.csv` | passengers_total | 1993 | 2025 | 37 | 71.2 | – | – |
| `eurostat_airport_traffic.csv` | passengers | 1993 | 2025 | 856 | – | – | – |
| `eurostat_airport_traffic.csv` | flights | 1993 | 2025 | 810 | – | – | – |
| `climate_world_efficiency.csv` | passenger_km_bn | 1990 | 2021 | 1 | – | 2021 | 2020: -65%; 2021: +103% |
| `climate_world_efficiency.csv` | freight_tonne_km_mn | 1990 | 2021 | 1 | – | 2021 | – |
| `climate_world_efficiency.csv` | energy_mj_per_rtk | 1990 | 2021 | 1 | – | 2021 | – |
| `climate_world_efficiency.csv` | co2_g_per_mj | 1990 | 2021 | 1 | – | 2021 | – |
| `climate_world_efficiency.csv` | co2_g_per_rpk | 1990 | 2021 | 1 | – | 2021 | – |
| `climate_world_efficiency.csv` | co2_gt | 1990 | 2021 | 1 | – | 2021 | 2020: -41% |
| `climate_world_co2_share.csv` | share_pct | 1940 | 2021 | 1 | – | 2021 | 2020: -37% |
| `climate_country_co2.csv` | co2_all_domestic | 2013 | 2025 | 174 | – | 2024 | – |
| `climate_country_co2.csv` | co2_all_international_departing | 2013 | 2025 | 191 | – | 2024 | 2020: -57%; 2022: +45% |
| `climate_country_co2.csv` | co2_passenger_domestic | 2013 | 2024 | 174 | – | 2024 | 2020: -36% |
| `climate_country_co2.csv` | co2_passenger_international_departing | 2013 | 2024 | 191 | – | 2024 | 2020: -61%; 2022: +55% |
| `population_projections.csv` | population (estimates and projections) | 2000 | 2050 | 217 | – | 2050 | – |

## Known gaps and caveats

### `countries.csv`

Countries and aggregates, with World Bank region, income group and capital coordinates. Source: [World Bank API](https://api.worldbank.org/v2/country), CC BY 4.0.

- Regions and income groups are the World Bank's current ones, applied to every year.
- Aggregates (World, regions, income groups) are marked with is_aggregate and are never mixed with countries in country comparisons.

### `worldbank_indicators.csv`

Air traffic, economy, population, tourism and CO2 by country and year (long format). Source: [World Bank, World Development Indicators](https://data.worldbank.org/indicator/IS.AIR.PSGR), CC BY 4.0.

- Air passengers, departures and freight come from ICAO via the World Bank. They are counted by the country where the airline is registered, not where people fly, so a country with a big hub airline (the UAE, Qatar, Singapore) carries far more passengers than it has people.
- ICAO fills in some non-reporting airlines with its own estimates, so recent years for some countries are estimates rather than reported figures.
- For a country with one or two airlines, a single airline starting or closing can change the total sharply. Big jumps for small countries are not read as trends.
- A passenger on a multi-stop flight with one flight number is counted once.
- GDP is in constant 2015 US dollars (and constant 2021 international dollars at purchasing power parity), so years can be compared without inflation.
- Tourism figures come from UN Tourism. Their world totals stop earlier than the air data; see the table above for the last year of each.

### `population_projections.csv`

Population estimates and projections to 2050. Source: [World Bank, Population estimates and projections](https://api.worldbank.org/v2/sources/40), CC BY 4.0.

- Years after the latest estimate are projections, not observations. They are used only as an input to the scenarios, and the report labels them that way.

### `eurostat_country_passengers.csv`

Air passengers carried by reporting country in Europe (total, domestic, international). Source: [Eurostat (avia_paoc)](https://ec.europa.eu/eurostat/databrowser/view/avia_paoc/default/table), Eurostat reuse policy (free reuse with acknowledgement).

- Countries started reporting in different years, from 1993 onwards, so early totals for Europe as a whole are incomplete. Comparisons over time use countries with a full record.
- The United Kingdom stops reporting after it left the EU. UK history continues from the CAA (see the hand-collected data in a later stage).
- Counted at airports in the reporting country, whatever the airline's nationality, a different view from the World Bank air series, which counts by airline.

### `eurostat_airport_traffic.csv`

Passengers carried and commercial passenger flights at Europe's main airports. Source: [Eurostat (avia_paoa)](https://ec.europa.eu/eurostat/databrowser/view/avia_paoa/default/table), Eurostat reuse policy (free reuse with acknowledgement).

- Passengers carried at an airport count arrivals and departures; a transfer passenger is counted at every airport they pass through.
- Airports enter the data when they report, so the number of airports grows over time.
- Passengers per flight (passengers divided by flights) is a measure of how full and how big planes are on average. It cannot tell those two things apart.

### `climate_world_efficiency.csv`

World aviation passenger-km, freight, energy and carbon intensity, and CO2. Source: [Our World in Data, based on Lee et al. (2021), Bergero et al. (2023) and the Global Carbon Project](https://ourworldindata.org/grapher/aviation-demand-efficiency), CC BY 4.0.

- Built by researchers from industry and fuel data, not measured directly. It is the standard long-run series, but it is an estimate.
- 2021 is treated as provisional. The audit flags passenger-km doubling in 2021, a far bigger rise than ICAO's passenger count shows for that year, so 2021 is checked against other sources before it is used.
- CO2 only. Aviation's other warming effects (contrails, nitrogen oxides) are not included.

### `climate_world_co2_share.csv`

Aviation's share of all CO2 emissions worldwide. Source: [Our World in Data, based on Lee et al. (2021), Bergero et al. (2023) and the Global Carbon Project](https://ourworldindata.org/grapher/aviation-share-co2), CC BY 4.0.

- A share of CO2, not of total warming. Including non-CO2 effects would make aviation's share of warming larger.

### `climate_country_co2.csv`

Aviation CO2 by country, domestic flights and international departures, from 2013. Source: [OECD, Air transport CO2 emissions (experimental)](https://sdmx.oecd.org/public/rest/dataflow/OECD.SDD.NAD.SEEA/DSD_AIR_TRANSPORT@DF_AIR_TRANSPORT/1.1), OECD terms and conditions (free reuse with acknowledgement).

- Experimental statistics, modelled from flight-tracking data. The OECD may revise them.
- Uses the territorial view of UN climate inventories, international flights counted where they depart. A country's airlines flying abroad are not added to it.
- Starts in 2013, so it covers the recent decade only. The long view uses the world series.

## Not yet included

- **US airline traffic (BTS T-100, from 1990):** The BTS TranStats site did not answer automated downloads from the build environment. Next step is to check its official bulk download files, run from a normal machine.
- **UK airports (CAA, from 1990):** 1990 to 2014 are scanned publications. Annual totals for the main airports will be hand-collected with a source on every row.
- **Major airports outside Europe:** Hand-collected from each airport's own annual traffic figures (stage 2), with a source URL on every row, because the full ACI dataset is not open.
- **Airlines and travel companies (traffic and finances):** Hand-collected from annual reports, plus SEC filings for US-listed companies (stage 2).
