# 2. Where the world flies

In 1995, the world's air travel was centred on North America. By 2019 it had moved east. This chapter follows that shift region by region, using World Bank regions, and looks at which countries' airlines carry the most people.

> The same World Bank series as chapter 1 is used (passengers carried by each country's airlines). Shares compare the {{ share_countries }} countries that report in 1995, 2019 and 2023 (at least {{ share_coverage }} of all passengers in each year; the biggest left out is {{ share_biggest_left_out }}, which is missing a year). Growth uses the chain index from chapter 1. The Middle East & North Africa region here follows the World Bank's current definition, which includes Afghanistan and Pakistan.

## 2.1 East Asia overtook North America

**What the data shows.** North American airlines carried {{ na_share_1995 }} of the world's air passengers in 1995, {{ na_share_2019 }} in 2019 and {{ na_share_2023 }} in 2023. East Asia & Pacific rose from {{ eap_share_1995 }} to {{ eap_share_2019 }} in 2019 ({{ eap_share_2023 }} in 2023), becoming the biggest region. Europe & Central Asia held steady at around a quarter ({{ eca_share_1995 }} in 1995, {{ eca_share_2019 }} in 2019).

**What it doesn't tell us.** North America did not shrink: its airlines still carried more passengers in 2019 than in 1995 (2.2). Its *share* fell because everyone else grew faster.

**Why it matters.** Where people fly decides where airports, aircraft and airline profits go next, and where aviation's emissions grow.

**Possible explanations.** China's growth (chapter 1.4), a US market that was already mature in 1995, and the rise of low-cost airlines across Asia.

**What we can conclude.** The centre of world aviation moved from North America to East Asia between 1995 and 2019, and COVID did not reverse that.

**Uncertainty.** Shares depend on airline registration, so they partly reflect where airlines are based. The pattern is large enough that this does not change the conclusion.

*Table: [`02_regional_shares.csv`](tables/02_regional_shares.csv)*

## 2.2 South Asia grew fastest, North America slowest

**What the data shows.** From 1995 to 2019, passengers on South Asian airlines grew {{ fastest_growth }}, the fastest of any region. East Asia & Pacific grew {{ eap_growth }}, Sub-Saharan Africa {{ ssa_growth }}, the Middle East & North Africa {{ mena_growth }} and Europe & Central Asia {{ eca_growth }}. North America grew {{ slowest_growth }}. South Asia's share rose from {{ sa_share_1995 }} to {{ sa_share_2019 }}, and the Middle East & North Africa's from {{ mena_share_1995 }} to {{ mena_share_2019 }}.

**What it doesn't tell us.** Fast growth from a small base is not the same as size. Sub-Saharan Africa grew faster than the world as a whole ({{ ssa_growth }} against {{ world_growth }}), but it still had only {{ ssa_share_2019 }} of passengers in 2019 ({{ ssa_share_1995 }} in 1995).

**Why it matters.** The regions growing fastest are where most future passengers will come from (chapter 10).

**Possible explanations.** In South Asia, mainly India: market opening, low-cost airlines and rising incomes. In the Middle East, the Gulf airlines built hubs connecting Europe, Asia and Africa (chapter 3). For Africa's small size, small national markets with limited access for foreign airlines and high costs are often suggested, but this data cannot test that.

**What we can conclude.** Growth was fastest where flying started from the lowest levels, except in Africa, where it has not yet taken off at scale.

**Uncertainty.** The chain index leaves out one-year breaks in a country's series, which removes a little real growth along with the errors.

*Table: [`02_regional_growth_index.csv`](tables/02_regional_growth_index.csv)*

## 2.3 The new airline nations

**What the data shows.** In 1995 China's airlines were the world's {{ china_rank_1995 }} largest, carrying {{ china_pax_1995 }} passengers. By 2019 they were {{ china_rank_2019 }} with {{ china_pax_2019 }}, behind only the United States ({{ usa_pax_2019 }}). {{ new_in_top_2019 }} joined the top ten, replacing {{ dropped_from_top_2019 }}. Türkiye's airlines carried {{ tur_pax_1995 }} passengers in 1995 and {{ tur_pax_2023 }} in 2023, {{ tur_rank_2023 }} in the world.

**What it doesn't tell us.** This ranks the countries where airlines are registered, not where people fly from. Ireland is here because of Ryanair (chapter 1, box), and Türkiye partly because Turkish Airlines carries many passengers changing planes in Istanbul.

**Why it matters.** Airline nations shape the network: they decide which cities are connected and through which hubs.

**Possible explanations.** Big home markets (China, India, Brazil), hub strategies (Türkiye), and the single European market, which let an Irish airline fly anywhere in the EU.

**What we can conclude.** The list of the world's big airline nations changed a lot between 1995 and 2019, towards big emerging markets and hub carriers.

**Uncertainty.** Rankings near the bottom of the top ten are close and change from year to year.

*Table: [`02_top_airline_countries.csv`](tables/02_top_airline_countries.csv)*
