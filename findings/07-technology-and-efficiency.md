# 7. Technology and efficiency

How much cleaner has flying become, and how? This chapter uses the standard long-run world series from Our World in Data (built by researchers from industry and fuel data), World Bank counts of flights and passengers, and airlines' own load factors.

> The world efficiency series is an estimate, not a measurement. Its 2021 figures are provisional and are not used here (see [`data/sources.yaml`](../data/sources.yaml)), so it runs to 2020.

## 7.1 CO2 per passenger nearly halved

**What the data shows.** In 1995, flying one passenger one kilometre emitted about 297 grams of CO2. By 2019 it was 157 grams, 47% less, an average improvement of 2.6% a year. It fell in 22 of the 24 years; the exceptions were 2001, 2015. Energy used per tonne-kilometre (passengers and freight together) fell by the same 47%, from 2.37 to 1.26 megajoules. Improvement slowed over time: 3.2% a year from 1995 to 2010, 1.7% a year from 2010 to 2019.

**What it doesn't tell us.** How much came from new aircraft, from fuller planes and from better flight paths: the series shows the total, not the parts. It also covers CO2 only, not contrails and other warming effects.

**Why it matters.** Efficiency is the main reason aviation's emissions have grown more slowly than its traffic (chapter 8).

**Possible explanations.** More efficient engines and aircraft (such as the Airbus A320neo, Boeing 787 and Airbus A350), fuller planes (7.3), and more seats in each plane. The early gains were easier: retiring the oldest, thirstiest aircraft.

**What we can conclude.** Flying has become much more efficient, at about 2.6% a year over 24 years, but the pace has slowed.

**Uncertainty.** The series is built from estimates of fuel use, so its yearly values are approximate.

*Table: [`07_world_efficiency.csv`](tables/07_world_efficiency.csv)*

## 7.2 Cleaner engines, not cleaner fuel

**What the data shows.** The CO2 released per unit of jet fuel energy was 125.5 grams per megajoule in 1995 and 124.9 in 2019. From 1990 to 2020 it stayed between 124.4 and 125.9, a spread of 1.2%.

**What it doesn't tell us.** What will happen as sustainable aviation fuel is added, which is only beginning and does not show in this data.

**Why it matters.** Every gain so far has come from burning less fuel, not from burning cleaner fuel. To go further than efficiency allows, the fuel itself would have to change.

**Possible explanations.** Almost all aircraft still burn fossil kerosene. Sustainable aviation fuel made up about 0.6% of jet fuel use in 2025, by IATA's estimate ([IATA, December 2025](https://www.iata.org/en/pressroom/2025-releases/2025-12-09-04/)), well after the period this data covers.

**What we can conclude.** Over 30 years, aviation's carbon savings came entirely from using less fuel per passenger.

**Uncertainty.** The series assumes standard fuel chemistry, so small changes in fuel would not show up clearly.

## 7.3 Bigger and fuller planes

**What the data shows.** The world's airlines carried 47 passengers per flight in 1975, 72 in 1995 and 117 in 2019. COVID cut this to 88 in 2020, but by 2023 it reached a record 123. Of the 8 airlines here with load factors (the share of seats filled) for 2019 and recent years, 6 are back to their 2019 level or higher, filling between 78% and 94% of seats. Ryanair fills the most, 94%. ANA filled 74.6% of seats in 2019 and 81.5% in its latest year.

**What it doesn't tell us.** How much of the rise is bigger planes and how much is fuller ones, as the World Bank does not publish seats. Passengers per flight are worked out from two World Bank series that share the reporting gaps of chapter 1.

**Why it matters.** A fuller, bigger plane burns a little more fuel but spreads it over many more passengers, so emissions per passenger fall.

**Possible explanations.** Larger narrow-body aircraft (the A321 replacing smaller jets), airlines filling seats with dynamic pricing, and busy airports pushing airlines to fly bigger planes rather than more flights.

**What we can conclude.** Planes now carry about 2.6 times as many passengers per flight as in 1975, and airlines fill them as fully as before COVID.

**Uncertainty.** Load factors are measured in slightly different ways by different airlines.

*Tables: [`07_passengers_per_flight.csv`](tables/07_passengers_per_flight.csv), [`07_load_factors.csv`](tables/07_load_factors.csv)*

## 7.4 COVID ran efficiency backwards

**What the data shows.** In 2020, CO2 per passenger-km rose to 206 grams, 31% above 2019, back to where it had been about 12 years earlier.

**What it doesn't tell us.** How quickly it recovered afterwards, as the following years are provisional in this series.

**Why it matters.** It shows how much of aviation's efficiency depends on full planes, not only on technology.

**Possible explanations.** Airlines kept flying with few passengers to keep routes open, and freight-only flights continued while passenger numbers collapsed.

**What we can conclude.** Efficiency per passenger depends on demand as much as on aircraft. When planes fly empty, the gains of a decade can disappear in a year.

**Uncertainty.** 2020 estimates are less certain than usual.
