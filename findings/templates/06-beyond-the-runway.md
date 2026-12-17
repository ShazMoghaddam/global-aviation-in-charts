# 6. Beyond the runway

Flying feeds a much bigger travel economy: tourism, the websites people book on, the hotels they stay in, and the companies that build the planes. This chapter follows each of them, using World Bank tourism data and the companies' own results (SEC filings for the US-listed companies, results releases for Airbus).

## 6.1 Tourism doubled, flying more than tripled

**What the data shows.** International tourist arrivals rose from {{ arrivals_1995 }} in 1995 to {{ arrivals_2019 }} in 2019, {{ arrivals_growth }} as many. Over the same years, passengers on the world's airlines grew {{ pax_growth }} (chapter 1). Spending by international tourists rose from {{ receipts_1995 }} to {{ receipts_2019 }} (in dollars of each year, not adjusted for inflation). In 2009, during the financial crisis, arrivals fell {{ arrivals_2009 }} and spending {{ receipts_2009 }}.

**What it doesn't tell us.** What happened after {{ tourism_last }}: the World Bank's world totals stop there, so COVID and the recovery are not covered by this data. Arrivals also count trips, not people, and include trips by land and sea.

**Why it matters.** Tourism is one of the main reasons people fly, and for many countries one of the biggest earners of foreign money.

**Possible explanations.** Air travel grew faster than tourism because it also includes business trips, visits to family, domestic flights and passengers changing planes, all of which grew too.

**What we can conclude.** From 1995 to 2019, flying grew faster than international tourism, and tourism grew faster than the world's population.

**Uncertainty.** Countries count arrivals in different ways, and the receipts are in current US dollars, so exchange rates and inflation affect them.

*Table: [`06_world_tourism.csv`](tables/06_world_tourism.csv)*

## 6.2 Booking: the most profitable business in travel

**What the data shows.** Booking Holdings, owner of Booking.com, earned an operating margin of {{ booking_mlast }} in {{ company_last }}, against {{ best_airline_margin }} for the most profitable airline in chapter 5 that year. From 2010 to 2019 its margin stayed between {{ booking_pre_min }} and {{ booking_pre_max }}, and it lost money only in 2020 ({{ booking_2020 }}). Its revenue was {{ booking_rev_growth }} higher in {{ company_last }} than in 2019, reaching {{ booking_rev_last }}. Expedia's margin was {{ expedia_m2019 }} in 2019 and {{ expedia_mlast }} in {{ company_last }}, and its revenue grew {{ expedia_rev_growth }}. Booking's revenue was {{ booking_vs_expedia_2019 }} Expedia's in 2019 and {{ booking_vs_expedia_last }} in {{ company_last }}.

**What it doesn't tell us.** How much of each company's business is flights, as both sell mainly hotel stays. These are whole-company results.

**Why it matters.** The most profitable part of the travel economy is not flying people but selling them trips. That shapes who has the power to set prices.

**Possible explanations.** Online travel agents carry no planes or hotel buildings, so most of each extra booking's revenue is profit. Booking built a strong position in European hotels early on, which Expedia, stronger in the US, has not matched.

**What we can conclude.** Booking has earned margins about twice those of the best airlines, year after year, and has pulled further ahead of Expedia since COVID.

**Uncertainty.** Margins depend on accounting choices, such as how much marketing is treated as a cost.

*Tables: [`06_travel_company_margins.csv`](tables/06_travel_company_margins.csv), [`06_travel_company_revenue_usd.csv`](tables/06_travel_company_revenue_usd.csv)*

## 6.3 Hotels came back stronger

**What the data shows.** Marriott's operating margin was {{ marriott_m2019 }} in 2019 and {{ marriott_mlast }} in {{ company_last }}. Hilton's was {{ hilton_m2019 }} in 2019 and {{ hilton_mlast }} in {{ company_last }}. Their revenue was {{ marriott_rev_growth }} and {{ hilton_rev_growth }} higher than in 2019.

**What it doesn't tell us.** How full hotels are or what rooms cost, which are not in this data. Both companies' revenue includes costs that hotel owners pay back to them, which makes their margins look lower than the profit on their own fees.

**Why it matters.** Hotels follow flights: when more people fly, more people need beds. The hotel groups' recovery matches the airlines' (chapter 5).

**Possible explanations.** Higher room rates after COVID, and both companies mostly earn fees from hotels that others own, so they carry little of the cost of empty rooms.

**What we can conclude.** Both big hotel groups earn higher margins now than before COVID.

**Uncertainty.** As for 6.2: whole-company results and accounting choices.

## 6.4 Boeing against Airbus

**What the data shows.** Boeing made an operating loss in {{ boeing_loss_n }} years in a row, from {{ boeing_loss_years }}, the worst being {{ boeing_2024 }} in 2024. From 2010 to 2018 it had averaged {{ boeing_pre_avg }}. In {{ company_last }} it made {{ boeing_mlast }} on revenue of {{ boeing_rev_last }}. In the years with Airbus results here ({{ airbus_years }}), Airbus earned more as a share of revenue every year: {{ airbus_m2019 }}, {{ airbus_m2020 }}, {{ airbus_m2024 }} and {{ airbus_m2025 }}. Airbus delivered {{ airbus_del2019 }} commercial aircraft in 2019, {{ airbus_del2020 }} in 2020, {{ airbus_del2024 }} in 2024 and {{ airbus_del2025 }} in {{ company_last }}, still below 2019. Its {{ company_last }} revenue was about {{ airbus_rev_last_usd }} converted to dollars.

**What it doesn't tell us.** Boeing's deliveries, which are not in this data yet, and the split between airliners and defence, as both companies also build military aircraft and space systems. Both companies' reported figures include large one-off charges in some years.

**Why it matters.** Two companies build almost all the world's large airliners. Their problems become every airline's problem: when planes arrive late, airlines cannot grow, and fares rise.

**Possible explanations.** Boeing's losses follow the grounding of the 737 MAX after two crashes in 2018 and 2019, a door panel blowing out on an Alaska Airlines flight in January 2024, which led to limits on production, and a strike in 2024. Airbus has been limited by shortages of engines and parts.

**What we can conclude.** Airbus has out-earned Boeing in every year compared here, and Boeing has only just returned to profit. Airbus is still delivering fewer aircraft than in 2019, and Boeing's losses came with limits on its production. Fewer new planes than airlines expected helps explain the high fares and margins in chapter 5.

**Uncertainty.** Only four Airbus years so far, and the two companies use different accounting rules (US GAAP and IFRS).

*Tables: [`06_boeing_airbus.csv`](tables/06_boeing_airbus.csv), [`06_airbus.csv`](tables/06_airbus.csv)*
