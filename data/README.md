# Data

Every number in this project comes from the files in `data/processed/`. They are built by one command, from open sources that need no API key:

```bash
python data/fetch.py
```

Raw downloads are cached in `data/raw/` (git-ignored), so re-runs are quick. Pass `--refresh` to download everything again, or `--only worldbank eurostat climate audit` to run some steps.

- **[`sources.yaml`](sources.yaml)** lists the provider, licence and caveats for each file.
- **[`COVERAGE.md`](COVERAGE.md)** is the data audit: what each series covers, how complete it is, and any big year-on-year jumps that need a human to check them. It is rebuilt by the fetch, and a test fails if it goes out of date.
- **[`manual/`](manual)** holds the hand-collected tables and definitions (hubs, airlines, hub traffic, airline and company results). Every row has a source, and `python data/fetch.py --only manual` checks the rules.

## Files

### `countries.csv`
One row per country or aggregate (World, regions, income groups).

| Column | Meaning |
|---|---|
| `iso3` | ISO 3166 alpha-3 code (World Bank codes for aggregates, such as `WLD`) |
| `country` | Name |
| `region` | World Bank region (`Aggregates` for aggregates) |
| `income_group` | World Bank income group |
| `is_aggregate` | `True` for World, regions and income groups. Never mixed with countries in comparisons |
| `capital_lat`, `capital_lon` | Capital city coordinates, for maps |

### `worldbank_indicators.csv`
Long format: one row per country, indicator and year. Missing values are left out, not filled.

| Column | Meaning |
|---|---|
| `iso3` | Country or aggregate code |
| `year` | Calendar year |
| `indicator` | Short name (below) |
| `value` | The value, in the unit below |

| Indicator | World Bank code | Unit |
|---|---|---|
| `air_passengers` | IS.AIR.PSGR | Passengers carried by airlines registered in the country |
| `air_departures` | IS.AIR.DPRT | Take-offs by airlines registered in the country |
| `air_freight_mtkm` | IS.AIR.GOOD.MT.K1 | Million tonne-km |
| `gdp_usd_2015` | NY.GDP.MKTP.KD | GDP, constant 2015 US$ |
| `gdp_per_person_usd_2015` | NY.GDP.PCAP.KD | GDP per person, constant 2015 US$ |
| `gdp_per_person_ppp_2021` | NY.GDP.PCAP.PP.KD | GDP per person at purchasing power parity, constant 2021 international $ |
| `population` | SP.POP.TOTL | People |
| `urban_share_pct` | SP.URB.TOTL.IN.ZS | % of people living in towns and cities |
| `trade_share_of_gdp_pct` | NE.TRD.GNFS.ZS | Exports plus imports, % of GDP |
| `tourist_arrivals` | ST.INT.ARVL | International tourist arrivals |
| `tourist_departures` | ST.INT.DPRT | International tourist departures |
| `tourism_receipts_usd` | ST.INT.RCPT.CD | Spending by visitors, current US$ |
| `tourism_spending_usd` | ST.INT.XPND.CD | Spending abroad by residents, current US$ |
| `tourism_transport_receipts_usd` | ST.INT.TRNR.CD | Receipts for passenger transport, current US$ |
| `co2_total_mt` | EN.GHG.CO2.MT.CE.AR5 | All CO2 excluding land use, million tonnes |

### `population_projections.csv`
`iso3`, `year`, `population`: World Bank population estimates and projections, 2000 to 2050. Years after the latest estimate are projections.

### `eurostat_country_passengers.csv`
`geo_code`, `geo`, `coverage` (`total`, `domestic` or `international`), `year`, `passengers`: passengers carried, counted at the airports of each reporting country. Includes EU totals, marked with `EU` codes.

### `eurostat_airport_traffic.csv`
`airport_code` (Eurostat code: country and ICAO code), `icao`, `country_code`, `airport`, `year`, `passengers` (arrivals plus departures), `flights` (commercial passenger flights).

### `climate_world_efficiency.csv`
World totals, one row per year:

| Column | Meaning |
|---|---|
| `passenger_km_bn` | Billion revenue passenger-km |
| `freight_tonne_km_mn` | Million freight tonne-km |
| `energy_mj_per_rtk` | Energy used per revenue tonne-km, MJ |
| `co2_g_per_mj` | CO2 per unit of energy, grams per MJ |
| `co2_g_per_rpk` | CO2 per revenue passenger-km, grams |
| `co2_gt` | Aviation CO2, billion tonnes |

### `climate_world_co2_share.csv`
`year`, `share_pct`: aviation's share of all CO2 emissions worldwide, %.

### `climate_country_co2.csv`
`iso3`, `country`, `year`, `flights` (`all` or `passenger`), `scope` (`domestic` or `international_departing`), `co2_tonnes`. OECD experimental estimates from flight tracking. The world total is coded `WLD`.

### `coverage.csv`
The audit table behind `COVERAGE.md`.

### `hub_traffic_official.csv`, `hub_traffic.csv`, `hubs.csv`
Passengers at the 33 hubs. `hub_traffic_official.csv` holds the official datasets; `hub_traffic.csv` adds hand-collected years where no official figure exists; `hubs.csv` has one row per hub and year (`hub`, `year`, `passengers`, `airports`, `complete`), adding up every airport that counts towards a hub. `complete` is `False` when an airport that should count is missing.

### `hub_traffic_monthly.csv`
Monthly passengers where official monthly data exists (Singapore, Hong Kong).

### `hub_crosscheck.csv`
Hand-collected figures next to the official figure for the same airport and year, with the difference in %.

### `us_hub_departures.csv`
`hub`, `year`, `departing_passengers`, `domestic_departing`, `international_departing`: departing passengers only, from BTS T-100. Never added to the hub totals.

### `sec_company_results.csv`
`company`, `sector`, `year`, `metric` (`revenue_usd`, `operating_profit_usd`, `net_profit_usd`), `value`, with the XBRL tag and filing used.

### `airlines.csv`
One row per airline and year: `passengers`, `revenue_local_mn`, `operating_profit_local_mn`, `net_profit_local_mn` (each airline's own currency, in millions), `load_factor_pct`, with `source`, `source_url` and a `note` naming the profit measure and anything unusual. Blank means not published, never estimated.

### `company_results.csv`
Hand-collected results and commercial aircraft `deliveries` for companies that do not file with the SEC (Airbus).
