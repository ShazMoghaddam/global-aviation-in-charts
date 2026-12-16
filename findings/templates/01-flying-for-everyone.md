# 1. Flying for everyone?

How much does the world fly, and who does the flying? This chapter compares passengers with population and income from 1995, the first year with good coverage for most countries, to 2023, the latest year in the World Bank data.

> **About the main measure.** The World Bank series (from ICAO) counts passengers carried by the airlines *registered* in each country, on domestic and international flights. It measures where airlines are based, not where travellers live (see the box at the end). It works well for the world, regions, income groups and big home markets, and that is how it is used here. Countries also start and stop reporting, so growth rates use a chain index that compares only countries reporting in both years, and leaves out one-year breaks in a country's series ({{ breaks_left_out }} country-years since 1995). [Method](../aviation/findings/data.py)

## 1.1 The world flies more than twice as much per person as in 1995

**What the data shows.** Airlines carried {{ world_pax_1995 }} passengers in 1995 and {{ world_pax_2019 }} in 2019. Allowing for countries that joined the data along the way, that is {{ world_growth }} as many (the plain totals say {{ world_growth_raw }}, which overstates it). The world's population grew {{ pop_growth }} over the same years, so flying per person grew {{ per_person_growth }}: from {{ world_pp_1995 }} passengers per person to {{ world_pp_2019 }}. Passenger-kilometres grew even faster, {{ pkm_growth }}, so the average trip also got longer.

**What it doesn't tell us.** A passenger here is one flight, not one person. Someone who changes planes in Dubai counts twice, and a frequent flyer counts many times. So {{ world_pp_2019 }} passengers per person does not mean that the same share of people flew. These data cannot say how many people have ever flown.

**Why it matters.** Flying went from something a small minority did to a normal part of life for hundreds of millions of people, which drives everything in the rest of this report: airports, airlines, tourism and emissions.

**Possible explanations.** Rising incomes, cheaper fares after airline markets were opened up (in Europe from the 1990s, in Asia later), low-cost airlines, and much bigger home markets in China and India (1.4 below).

**What we can conclude.** Flying per person has grown strongly and steadily, apart from the shocks in chapter 9. By 2023 the world was back to {{ latest_below_peak }} below 2019 ({{ world_pax_2023 }} passengers, {{ world_pp_2023 }} per person).

**Uncertainty.** The level of the series depends on which countries report in a given year. Growth rates are more reliable than levels.

*Table: [`01_world.csv`](tables/01_world.csv)*

## 1.2 Flying has grown faster than income

**What the data shows.** From 1995 to 2019, world income per person (adjusted for prices, in constant 2021 dollars) rose {{ income_growth }}, while flying per person grew {{ per_person_growth }}. Put another way, each 1% rise in income per person went with about a {{ elasticity }}% rise in flying per person.

**What it doesn't tell us.** This is an association between two world totals, not proof that income caused the extra flying. Many things changed at once.

**Why it matters.** If the link holds, flying will keep growing faster than the world economy, which matters for airports, aircraft orders and emissions. Chapter 10 uses this carefully, with ranges.

**Possible explanations.** Flying is something people buy more of as they get richer (economists call it a luxury good), and fares fell in real terms, so the same income bought more flights.

**What we can conclude.** Over 24 years, flying per person grew about {{ elasticity }} times as fast as income per person, in percentage terms.

**Uncertainty.** The ratio depends on the years chosen and mixes the effects of income, prices and policy. It is a description of the past, not a law.

## 1.3 Rich countries still do most of the flying

**What the data shows.** In 2019, airlines from high-income countries carried {{ high_pp_2019 }} passengers per person, against {{ upper_pp_2019 }} in upper-middle-income countries, {{ lower_pp_2019 }} in lower-middle-income countries and {{ low_pp_2019 }} in low-income countries. High-income countries had {{ high_share_pop_2019 }} of the world's people and {{ high_share_pax_2019 }} of its air passengers. The gap is closing: flying per person grew {{ upper_pp_growth }} in upper-middle-income countries from 1995 to 2019, against {{ high_pp_growth }} in high-income countries and {{ lower_pp_growth }} in lower-middle-income countries.

**What it doesn't tell us.** The groups use today's World Bank classification for every year, so countries that got richer (like China) count as upper-middle income throughout. Airline registration also flatters some rich countries (the box at the end).

**Why it matters.** Most of the world's future air travellers live in middle-income countries, which is where growth is coming from.

**Possible explanations.** Income, as in 1.2, plus the rise of big airlines and airports in China, Türkiye and the Gulf.

**What we can conclude.** In 2019, someone in a high-income country flew about {{ high_vs_lower }} times as often as someone in a lower-middle-income country, and about {{ high_vs_low }} times as often as someone in a low-income country.

**Uncertainty.** Group totals hide large differences inside each group.

*Table: [`01_income_groups.csv`](tables/01_income_groups.csv)*

## 1.4 China's take-off, and India's

**What the data shows.** Chinese airlines carried {{ chn_pp_1995 }} passengers per person in 1995 and {{ chn_pp_2019 }} in 2019, {{ chn_pp_growth }} as many. India went from {{ ind_pp_1995 }} to {{ ind_pp_2019 }} ({{ ind_pp_growth }}), and Brazil from {{ bra_pp_1995 }} to {{ bra_pp_2019 }}. The United States went from {{ usa_pp_1995 }} to {{ usa_pp_2019 }}. Nigeria, Africa's largest country, reached only {{ nga_pp_2019 }}.

**What it doesn't tell us.** These are passengers on each country's own airlines, including foreign visitors who fly them. In big countries with large domestic markets this is close to how much people fly, but it is not exact.

**Why it matters.** China alone added more passengers than most regions, which reshaped the world's busiest airports (chapter 3).

**Possible explanations.** Fast income growth, huge investment in airports, and in India the growth of low-cost airlines.

**What we can conclude.** Even after growing {{ chn_pp_growth }}, flying per person in China in 2019 was {{ chn_vs_usa_2019 }} of the US level. On these numbers, the growth story in China and India has a long way to run.

**Uncertainty.** Population and passenger figures are national averages, and flying is concentrated in big cities.

*Table: [`01_big_markets.csv`](tables/01_big_markets.csv)*

## Box: why Ireland seems to fly {{ irl_airline_pp }} times a year

Ireland's airlines carried {{ irl_airline_pp }} passengers per person in 2019, because Ryanair is registered there and carries passengers all over Europe. Qatar's figure is {{ qat_airline_pp }}, because Qatar Airways carries many passengers changing planes in Doha. Estonia's is {{ est_airline_pp }}: it had almost no airline of its own that year, yet its airports handled {{ est_airport_pp }} passengers per resident. Hungary (home of Wizz Air) shows {{ hun_airline_pp }} by airline, but {{ hun_airport_pp }} by airport.

Airport counts are not a perfect measure of how much people fly either: they count every passenger at both departure and arrival, visitors included. But comparing the two makes the point. **The airline measure tells us where airlines are based. It cannot be used to rank countries by how much their people fly**, so this report never does.

*Table: [`01_airline_base_vs_airports_2019.csv`](tables/01_airline_base_vs_airports_2019.csv)*
