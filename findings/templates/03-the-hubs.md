# 3. The hubs

This chapter follows {{ hubs_total }} of the world's major airports and city airport systems, chosen to cover every region (see [`data/manual/hubs.yaml`](../data/manual/hubs.yaml)). Passengers are those arriving and departing, counted once at the hub, from official statistics where they exist and from airport annual reports otherwise. Every figure has a source in [`data/processed/hub_traffic.csv`](../data/processed/hub_traffic.csv).

> **This is not a world ranking.** It ranks the hubs this report tracks. Some busy airports (Las Vegas, Orlando, Kunming and others) are not on the list. Hubs are compared only in years where every airport that counts towards them has data. {{ never_complete }} has no complete year yet, so {{ hubs_ranked }} hubs are ranked.

## 3.1 The busiest hubs today

**What the data shows.** In {{ top_years }}, {{ top1_name }} was the busiest hub tracked here with {{ top1_pax }} passengers, ahead of {{ top2_name }} with {{ top2_pax }}. The top ten were {{ top_list }}. That is {{ top_na }} hubs in North America, {{ top_ap }} in Asia-Pacific, {{ top_eu }} in Europe and {{ top_me }} in the Middle East.

**What it doesn't tell us.** Size is not the same as connectivity. Dubai's and Istanbul's passengers are mostly international and many are changing planes; Atlanta's and Dallas's are mostly domestic. Passenger counts also don't show how full the airport is compared with its capacity.

**Why it matters.** The busiest hubs are where airlines concentrate their networks, and where delays and expansion fights have the widest effects.

**Possible explanations.** Big home markets (the US, China, Japan), and geography plus airline strategy (Dubai and Istanbul sit between Europe, Asia and Africa, and their home airlines built networks around that).

**What we can conclude.** No single region dominates the top of the list any more: the ten busiest hubs tracked here are spread across four regions.

**Uncertainty.** Several hubs are within a few hundred thousand passengers of each other, so the order in the middle of the list can change from year to year.

*Table: [`03_latest_ranking.csv`](tables/03_latest_ranking.csv)*

## 3.2 Winners and losers since 2019

**What the data shows.** Of the {{ since_n }} hubs with a complete figure for 2019 and for a later year, {{ since_above }} were above their 2019 level in their latest year and {{ since_below }} were still below. The biggest gains were {{ gain1 }}, {{ gain2 }} and {{ gain3 }}. The biggest falls were {{ loss1 }}, {{ loss2 }}, {{ loss3 }} and {{ loss4 }}.

**What it doesn't tell us.** {{ since_left_out }} are left out because one of the two years is missing or incomplete. Istanbul's new airport replaced Atatürk during 2019, so there is no clean 2019 figure to compare with.

**Why it matters.** Several years after COVID began, its effects have not been the same at every hub. Some have moved on to new records; others may have lost traffic for good.

**Possible explanations.** Beijing Capital's fall of {{ pek_vs_2019 }} is mostly a move, not a loss: Beijing Daxing opened in September 2019 and took over many flights, but Daxing is not in this data, so Beijing's total is not known here. Hong Kong ({{ hkg_vs_2019 }} below 2019) had some of the world's longest COVID travel restrictions. Doha grew {{ doh_vs_2019 }} and Dubai {{ dxb_vs_2019 }} as Gulf airlines grew their networks. In the US, Denver grew {{ den_vs_2019 }} and Dallas/Fort Worth {{ dfw_vs_2019 }} while Los Angeles fell {{ lax_vs_2019 }}, which fits a shift in domestic travel towards the middle of the country, though this data alone cannot show why.

**What we can conclude.** The recovery from COVID has reshuffled the hubs. The Gulf and the US interior gained; Hong Kong and Los Angeles have not recovered.

**Uncertainty.** The latest year is 2025 for most hubs but earlier for a few (see the table), so they are not all measured at the same moment.

*Table: [`03_since_2019.csv`](tables/03_since_2019.csv)*

## 3.3 The long view: Shanghai and Guangzhou tripled

**What the data shows.** {{ long_n }} hubs have complete figures for both 2005 and 2019. The fastest growers over those 14 years were {{ long_fastest }}. The slowest was {{ long_slowest }}. The European hubs here ({{ long_europe_hubs }}) grew by a median of {{ long_europe_median }}. Every Chinese hub grew faster than every European hub.

**What it doesn't tell us.** Only {{ long_n }} hubs have the long series, so this is a sample, not the whole picture. In particular there is no complete 2005 figure here for Dubai, Istanbul, Delhi or Atlanta.

**Why it matters.** Hubs that grow slowly while their region grows are losing share of the network to competitors, which affects jobs, connections and national airlines.

**Possible explanations.** China's growth (chapter 1.4). Heathrow had little room to grow because its two runways were already almost full for most of this period, which is widely reported but not measured in this data.

**What we can conclude.** Between 2005 and 2019, growth among these hubs moved decisively to Asia, matching the regional shift in chapter 2.

**Uncertainty.** A hub's figure depends on which airports count towards it (for example Beijing is Capital airport only).

*Table: [`03_growth_2005_2019.csv`](tables/03_growth_2005_2019.csv)*
