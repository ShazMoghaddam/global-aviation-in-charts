# 5. The airlines

Twenty airlines and airline groups, covering every region and business model ([`data/manual/airlines.yaml`](../data/manual/airlines.yaml)). Results come from annual reports and SEC filings, each row with its source.

> **How airlines are compared.** Each airline reports in its own currency and financial year, and years are labelled by the calendar year in which the financial year ends (Ryanair's year to March 2026 is 2026). Airlines are compared by **operating margin**, operating profit as a share of revenue, which needs no currency conversion. Operating profit is each airline's statutory figure, which includes one-off charges, not the "adjusted" figures airlines often lead with. Some results cover groups of airlines (Lufthansa Group includes SWISS and Austrian), which are not like for like with single airlines.

## 5.1 The Gulf airlines make the most money

**What the data shows.** Of the 17 airlines with results for 2024 or later, the highest operating margins in their latest year were Qatar Airways (18%), Emirates (17%) and LATAM Airlines Group (16%). The lowest were Southwest Airlines (1.5%), American Airlines (2.7%) and Lufthansa Group (5.1%). Of the 13 airlines with a 2019 figure too, 5 have clearly better margins than before COVID (by more than 2 points): Emirates (2.7% to 17.4%), LATAM Airlines Group (7.5% to 16.4%), Ryanair Group (13.2% to 15.3%), International Airlines Group (10.2% to 15.1%) and Cathay Pacific (3.1% to 12.1%). 3 are clearly worse, all in the US: Southwest Airlines (13.2% to 1.5%), American Airlines (6.7% to 2.7%) and Delta Air Lines (14.1% to 9.2%).

**What it doesn't tell us.** Margins say nothing about size, and some airlines have state owners or support that affect their costs. Qatar Airways has only one recent year here. Years differ: most airlines' latest year is 2025, but for ANA Holdings, Emirates, Qantas Group, Qatar Airways, Ryanair Group and Singapore Airlines Group it is the financial year ending in 2026.

**Why it matters.** Airlines are famous for thin margins. The ones making 15% or more can afford new aircraft and expansion; the ones near zero cannot.

**Possible explanations.** Strong demand for long-haul travel since COVID, with aircraft in short supply because of delivery delays at Boeing and Airbus, has kept fares high, which suits the Gulf hubs. In Europe, International Airlines Group (British Airways, Iberia and others) earned 15.1% in 2025, against 5.1% at Lufthansa Group and 6.1% at Air France-KLM.

**What we can conclude.** Since COVID, the most profitable airlines here are the long-haul hub airlines of the Gulf, LATAM after its restructuring, Ryanair and IAG. The least profitable are Southwest and American in the US and Lufthansa in Europe.

**Uncertainty.** One year's margin can move a lot with fuel prices and one-off charges.

*Table: [`05_latest_margins.csv`](tables/05_latest_margins.csv)*

## 5.2 In the US, the low-cost model lost its edge

**What the data shows.** Southwest Airlines, the original low-cost airline, had a higher operating margin than the average of Delta, United and American in 12 of the 12 years from 2008 to 2019, averaging 10.3% against 4.8%. Since 2022 it has been behind in all 4 years, averaging 2.0% against 6.8%. In 2025 Southwest earned 1.5%, against 9.2% at Delta.

**What it doesn't tell us.** Why. The margins show the switch happened after COVID, not what caused it.

**Why it matters.** For decades, low costs were the safest way to make money in US aviation. If that has changed, it changes how airlines compete and what passengers pay.

**Possible explanations.** Commonly cited reasons include higher labour costs for Southwest, delays to its Boeing 737 MAX deliveries, and the network airlines' growing income from premium cabins and loyalty programmes (credit-card partnerships), which Southwest did not have to the same extent. Southwest has since started changing its model, for example by charging for bags.

**What we can conclude.** From 2008 to 2019, Southwest out-earned the network average every year. Since 2022 the network airlines have out-earned it every year.

**Uncertainty.** Four post-COVID years is a short run, and Southwest's changes may bring its margin back.

*Table: [`05_us_margins.csv`](tables/05_us_margins.csv)*

## 5.3 COVID: the losses, and the recovery

**What the data shows.** All 13 airlines with results for 2019 and the COVID years lost money in their worst year. The deepest operating losses were LATAM Airlines Group (−115% in 2020), International Airlines Group (−95% in 2020) and Delta Air Lines (−73% in 2020), measured against revenue. The mildest worst year was Cathay Pacific (−25%). Revenue, in each airline's own currency, was back above 2019 for 5 airlines by 2022 and 10 by 2023; the last were ANA Holdings and Cathay Pacific in 2025. Ryanair's revenue in 2026 was 102% above 2019.

**What it doesn't tell us.** Revenue here is not adjusted for inflation, so "back above 2019" flatters the recovery: prices rose sharply in 2022 and 2023. The worst-year losses include one-off charges such as writing down aircraft, and government support differed widely between countries.

**Why it matters.** The losses explain the debt and fare rises that followed, and why several airlines restructured.

**Possible explanations.** Border closures (chapter 9). LATAM filed for bankruptcy protection in the US in May 2020, which added restructuring costs. Airlines whose year ends in March, such as Ryanair, took their worst hit in the year to March 2021.

**What we can conclude.** COVID turned every airline here loss-making, but by 2023 most had their revenue back above 2019 in money terms. Asian airlines, whose markets reopened last, came back last.

**Uncertainty.** Revenue comparisons in each airline's own currency, not in real terms.

*Table: [`05_covid.csv`](tables/05_covid.csv)*

## 5.4 Size: the US giants

**What the data shows.** Converted to US dollars at the World Bank's average exchange rate for 2025, the biggest airlines by revenue were Delta Air Lines ($63 billion), United Airlines ($59 billion) and American Airlines ($55 billion). Among the 17 airlines that could be converted, Emirates took $35 billion and Ryanair $16 billion. Ethiopian Airlines Group is left out because the World Bank has no exchange rate for that year yet. The biggest groups by revenue were Air France-KLM, International Airlines Group and Lufthansa Group.

**What it doesn't tell us.** Converted figures move with exchange rates, so they show size at a moment, not growth. Revenue is also not passengers: long-haul airlines earn more per passenger than short-haul ones.

**Why it matters.** Size shapes bargaining power with airports, aircraft makers and governments.

**Possible explanations.** A huge home market, which the US airlines have.

**What we can conclude.** The three big US network airlines are still the world's largest by revenue among the airlines here.

**Uncertainty.** Exchange-rate conversion, and years that end in different months.

*Table: [`05_size_usd_converted.csv`](tables/05_size_usd_converted.csv)*
