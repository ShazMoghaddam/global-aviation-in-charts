# 8. Climate

Aviation's carbon dioxide: how it grew, its share of the world's emissions, and which countries emit the most. Two sources are used and kept apart, because they are built differently: Our World in Data's long-run world series (to 2020), and the OECD's newer country series, modelled from flight tracking (2019 to {{ oecd_last }}).

> **CO2 only.** Both sources count carbon dioxide. Aviation also warms the planet through contrails and nitrogen oxides, which the main study behind the world series finds add substantially to its total effect ([Lee et al., 2021](https://doi.org/10.1016/j.atmosenv.2020.117834)). They are not measured here, so every figure in this chapter understates aviation's full climate impact.

## 8.1 Emissions grew despite efficiency

**What the data shows.** World aviation emitted {{ co2_1995 }} billion tonnes of CO2 in 1995 and {{ co2_2019 }} billion tonnes in 2019, {{ co2_growth }} more. Over the same years, passenger-kilometres grew {{ pkm_growth }} and CO2 per passenger-kilometre fell {{ per_fall }} (chapter 7). In 2020, emissions fell {{ co2_2020_fall }} to {{ co2_2020 }} billion tonnes. 2019 is the highest year in the series.

**What it doesn't tell us.** Where emissions have gone since 2020 in this series, as later years are provisional (the OECD series in 8.3 covers them).

**Why it matters.** It answers the central question about aviation and climate: efficiency gains have been real, but traffic has grown faster, so total emissions keep rising.

**Possible explanations.** Rising incomes and cheaper flights (chapter 1) drove traffic up faster than technology could cut emissions per passenger.

**What we can conclude.** Efficiency nearly halved emissions per passenger-kilometre, but traffic growth was strong enough that total emissions still rose by about four-fifths between 1995 and 2019.

**Uncertainty.** Both the totals and the efficiency figures are estimates from fuel and traffic data.

*Table: [`08_world_co2.csv`](tables/08_world_co2.csv)*

## 8.2 A small but growing share of the world's CO2

**What the data shows.** Aviation produced {{ share_1970 }}% of the world's CO2 from fossil fuels and industry in 1970, {{ share_1995 }}% in 1995 and {{ share_2019 }}% in 2019, the highest share in the series. In 2020 it fell to {{ share_2020 }}%.

**What it doesn't tell us.** Aviation's share of warming, which is larger once non-CO2 effects are included, or its share of the emissions of the people who fly, which is far larger than its share of everyone's.

**Why it matters.** A small share can hide a hard problem. Other sectors such as power and cars have clearer routes to cutting emissions (renewables, batteries); aviation does not yet (chapter 7.2).

**Possible explanations.** Aviation grew faster than the rest of the economy, while other sectors started to cut emissions.

**What we can conclude.** Aviation's share of world CO2 rose from under 2% to about 2.5% between 1970 and 2019, and is likely to keep rising if the rest of the economy cuts emissions faster.

**Uncertainty.** The share depends on estimates of both aviation's emissions and the world's.

*Table: [`08_share_of_world_co2.csv`](tables/08_share_of_world_co2.csv)*

## 8.3 After COVID: below 2019, led by international flights

**What the data shows.** By the OECD's estimates, flights emitted {{ oecd_world_2019 }} million tonnes of CO2 in 2019 and {{ oecd_world_last }} million tonnes in {{ oecd_last }} ({{ oecd_world_change }}). International flights were {{ intl_change }} on 2019, domestic flights {{ dom_change }}. International flights made up {{ intl_share }} of the total. Of the {{ change_n }} biggest emitters in 2019, the largest falls by {{ oecd_last }} were {{ change_down }}; only {{ change_up }} were above 2019.

**What it doesn't tell us.** How much of the fall is fewer flights and how much is newer planes: the OECD series has emissions, not traffic.

**Why it matters.** Emissions below 2019 while passenger numbers recover (chapters 3 and 4) would mean flying has become more efficient since COVID. This data alone can't confirm that.

**Possible explanations.** Russia's fall follows sanctions and closed airspace after 2022. Hong Kong was slow to recover (chapter 9). Germany's matches its slow traffic recovery (chapter 4), and India's rise its fast-growing market.

**What we can conclude.** World aviation CO2 in {{ oecd_last }} was still slightly below 2019, because international flying had not fully recovered.

**Uncertainty.** These are experimental statistics, and the OECD may revise them.

*Tables: [`08_world_by_scope_oecd.csv`](tables/08_world_by_scope_oecd.csv), [`08_change_biggest_15.csv`](tables/08_change_biggest_15.csv)*

## 8.4 Who emits: the US, and the hubs

**What the data shows.** In {{ oecd_last }}, the biggest emitters were (in million tonnes of CO2) {{ top_list }}. Together these ten produced {{ top_share }} of the total. The United States alone produced {{ usa_share }}, {{ usa_vs_chn }} as much as China ({{ chn_share }}). Per person, the leaders were {{ pp_top }}, against {{ pp_usa }} tonnes in the United States, {{ pp_chn }} in China, {{ pp_ind }} in India and {{ pp_world }} for the world as a whole. Someone in the US accounted for about {{ pp_usa_vs_ind }} times as much aviation CO2 as someone in India.

**What it doesn't tell us.** Who the travellers were. International flights are counted in the country they leave from, following the UN climate rules, so hubs like Doha, Dubai, Singapore and Hong Kong are charged with the emissions of millions of passengers changing planes there.

**Why it matters.** Climate negotiations divide emissions by country. For aviation, that division is especially arbitrary, which is one reason international aviation is handled separately (by ICAO) rather than in national targets.

**Possible explanations.** Large domestic markets (the US, China, India), long-haul hubs (the Gulf, Singapore), and wealth (chapter 1).

**What we can conclude.** Aviation emissions are highly concentrated: ten countries produce about three-fifths, the US a quarter. Per person, the gap between rich and poor countries is enormous, and larger than for flying itself: US airlines carried about {{ pax_usa_vs_ind }} times as many passengers per person as India's in {{ pax_ratio_year }} (chapter 1), against {{ pp_usa_vs_ind }} times the CO2.

**Uncertainty.** Per-person figures for hub states mostly reflect their airports, not their residents.

*Tables: [`08_top_countries.csv`](tables/08_top_countries.csv), [`08_per_person.csv`](tables/08_per_person.csv)*
