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
| `worldbank_indicators.csv` | usd_exchange_rate_lcu | 1970 | 2025 | 214 | 93.7 | – | – |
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
- The United Kingdom stops reporting after it left the EU. Heathrow continues from the UK Civil Aviation Authority (see hub_traffic_official.csv); a UK country total is still to come.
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

### `hub_traffic_official.csv`

Passengers at major hubs from official datasets (Singapore, Hong Kong, Japan, New York, Los Angeles, China, United Kingdom, South Africa, Australia, Canada, Eurostat). Source: [Singapore Department of Statistics, Hong Kong Civil Aviation Department, Japan MLIT, Port Authority of New York and New Jersey, Los Angeles World Airports, Civil Aviation Administration of China, UK Civil Aviation Authority, Airports Company South Africa, BITRE (Australia), Statistics Canada, Eurostat](https://www.cad.gov.hk/english/statistics.html), Each provider's open data terms (free reuse with acknowledgement).

- Singapore's government series counts arrivals plus departures but leaves out passengers who stay on the same plane through a stop, so it is a little lower than Changi's own totals.
- Japan's figures count every passenger boarding or leaving, transit included, by calendar year. They are within about 0.2% of ACI's 2025 figure for Haneda.
- JFK figures come from three editions of the Port Authority's annual report. Later editions sometimes revise a year slightly (2019 by about 0.03%); the newest edition is used.
- Hong Kong's 1998 figure includes Kai Tak for the months before the move in July.
- Eurostat is used for the European hubs from 2001 only. Before 2001 its airport figures are incomplete (Madrid rises from 12.3m to 33.9m between 1998 and 2001, and Paris CDG has no figures for 1996 to 2000), so earlier years come from the airports' own figures.
- Heathrow from 2014 comes from the UK Civil Aviation Authority's annual Table 09 (terminal passengers), which replaces Eurostat from that year. In the years both cover (2014 to 2019) they agree to within 0.001%. CAA tables before 2015 are not online in this form.
- Johannesburg comes from Airports Company South Africa's O.R. Tambo sheet, published by April-to-March financial year with monthly rows. The months are re-added into calendar years (2013 onwards); the reader checks that arrivals plus departures equal the total and that the flight types add up, month by month. The sheet is updated in place, so recent months may be revised.
- Sydney comes from BITRE's monthly airport traffic data on data.gov.au (1985 onwards), summed into calendar years. BITRE counts revenue passengers on board, so domestic passengers on domestic legs of international flights are left out; the airport's own published totals for 2019, 2024 and 2025 are within 0.15% (see hub_crosscheck.csv).
- Toronto comes from Statistics Canada table 23-10-0253 (2008 onwards), which counts passengers on commercial air carriers. It runs 2 to 3% below Toronto Pearson's own published totals, which count everyone through the terminals (see hub_crosscheck.csv). The official series is used so that every year is counted the same way.
- China's figures come from the CAAC yearly airport bulletins (2006 onwards, plus 2005 from the first bulletin's previous-year column). Each bulletin's previous-year column matches the earlier bulletin exactly in every edition. Beijing is Capital airport only; Daxing, which opened in 2019, is not added.

### `hub_traffic_monthly.csv`

Passengers by month at Singapore Changi (1980 to July 2020) and Hong Kong (from 1998). Source: [Singapore Department of Statistics, Hong Kong Civil Aviation Department](https://data.gov.sg/datasets/d_e91c955ca5910869dc57afdb5b7d524d/view), Each provider's open data terms (free reuse with acknowledgement).

- Singapore's monthly series stops in July 2020. Hong Kong's continues to the latest month, and the current year is incomplete.

### `hub_traffic.csv`

Passengers by hub, airport and year, official datasets plus hand-collected figures. Source: [As listed on each row (official statistics, airport operators, aviation authorities)](https://github.com/ShazMoghaddam/global-aviation-in-charts/blob/main/data/manual/hub_traffic.csv), Each source's own terms; figures are facts quoted with their source.

- Where an official dataset and a hand-collected figure cover the same airport and year, the official figure is used and the other is kept in hub_crosscheck.csv with the difference.
- Many hand-collected figures are published rounded (to the nearest 100 thousand or million); the note on each row says so.
- Hubs without an official dataset have checkpoint years rather than every year.

### `hub_crosscheck.csv`

Hand-collected hub figures compared with official datasets for the same airport and year. Source: [Built from the two tables above](https://github.com/ShazMoghaddam/global-aviation-in-charts/blob/main/aviation/hubs.py), CC BY 4.0 (this project).

- Small differences are expected from definitions and rounding. Big ones are investigated.

### `us_hub_departures.csv`

Departing passengers at the six US hubs (Atlanta, Dallas/Fort Worth, Denver, Chicago O'Hare, Los Angeles, New York JFK), domestic and international. Source: [US Bureau of Transportation Statistics, T-100 segment summary by origin airport](https://data.bts.gov/d/r495-tyji), US government work (public domain).

- Departing passengers only. BTS publishes airport-level T-100 data by origin airport, so arrivals are not in this table. At these airports total passengers run 2.0 to 2.07 times departures, but that ratio is never used to fill the hub totals, which stay measured.
- Covers 2014 onwards on this portal; only complete years are kept. Built from airline filings, so it can differ slightly from each airport's own count.

### `hubs.csv`

Passengers per hub and year, adding every airport that counts towards each hub. Source: [Built from hub_traffic.csv and data/manual/hubs.yaml](https://github.com/ShazMoghaddam/global-aviation-in-charts/blob/main/data/manual/hubs.yaml), CC BY 4.0 (this project).

- complete is False when a year is missing an airport that counts towards the hub (for example Seoul's Gimpo, or Atatürk in 2019). Those years are never charted as totals.

### `sec_company_results.csv`

Revenue, operating profit and net profit of SEC-registered airlines and travel companies. Source: [US Securities and Exchange Commission (XBRL company facts from annual reports)](https://www.sec.gov/search-filings/edgar-application-programming-interfaces), US government work (public domain).

- Machine-readable filings start around 2009, so these series cover about 2007 onwards.
- Profit includes one-off items (tax benefits, write-downs), so a single year can swing hard.
- Mergers, spin-offs and restatements are noted in data/companies.yaml, and a test fails if a big revenue move has no note. Hilton's revenue is comparable only from 2015.
- Nominal US dollars, not adjusted for inflation.
- LATAM files a 20-F under IFRS, so its figures use the IFRS tags (revenue, profit from operating activities, profit attributable to owners of the parent). Foreign filers were required to tag IFRS data from 2017 onwards, so LATAM starts later than the US companies.

### `airlines.csv`

Results and traffic of the 20 airlines and airline groups, in each airline's own currency. Source: [Airline annual reports, results releases and fact sheets (hand-collected, see data/manual/airline_results.csv), plus SEC filings for Delta, United, American, Southwest and LATAM](https://github.com/ShazMoghaddam/global-aviation-in-charts/blob/main/data/manual/airline_results.csv), Figures as published by each airline; this table CC BY 4.0 (this project).

- Each airline's own currency and financial year. Years are labelled by the calendar year in which the financial year ends (for example April 2025 to March 2026 is 2026).
- Operating profit is each airline's statutory operating line (named in the note), not the "adjusted" or "underlying" figures airlines often lead with. Groups (marked group) cover several airlines and are not like for like with single airlines.
- Blank means not published as a figure in the source used, never estimated. Rounded figures (Qatar, Turkish 2025, Ethiopian) are flagged in the note.
- Restated years use the newest edition. Every row has its own source.
- SEC airlines have no traffic data in their filings, so passengers and load factor are blank.

### `company_results.csv`

Results and aircraft deliveries of travel-economy companies not filing with the SEC (Airbus). Source: [Company results releases (hand-collected, see data/manual/company_results.csv)](https://github.com/ShazMoghaddam/global-aviation-in-charts/blob/main/data/manual/company_results.csv), Figures as published by each company; this table CC BY 4.0 (this project).

- Checkpoint years only so far (2019, 2020, 2024, 2025). Operating profit is EBIT (reported), not EBIT Adjusted.

## Not yet included

- **US airline traffic (BTS T-100, from 1990):** The BTS TranStats site did not answer automated downloads from the build environment. Next step is to check its official bulk download files, run from a normal machine.
- **UK airports (CAA, from 1990):** 1990 to 2014 are scanned publications. Annual totals for the main airports will be hand-collected with a source on every row.
- **Major airports outside Europe (in progress):** Official datasets where a government publishes one (Singapore, Hong Kong and Türkiye so far), otherwise hand-collected checkpoint years from each airport's own figures, with a source on every row, because the full ACI dataset is not open.
- **Airlines and travel companies (traffic and finances):** Hand-collected from annual reports, plus SEC filings for US-listed companies (stage 2).
