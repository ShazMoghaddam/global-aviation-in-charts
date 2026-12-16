# 4. Head to head

Comparisons people ask about: continents against each other, the biggest countries against each other, and airports that compete inside the same country. Continents follow the [UN geographic regions](https://unstats.un.org/unsd/methodology/m49/), with Central America and the Caribbean counted as North America.

## 4.1 Continents: Asia grew fastest, Africa is furthest behind

**What the data shows.** From 1995 to 2019, passengers on Asian airlines grew {{ as_growth }}, the fastest of any continent, followed by South America ({{ sa_growth }}), Europe ({{ eu_growth }}), Africa ({{ af_growth }}), Oceania ({{ oc_growth }}) and North America ({{ na_growth }}). Per person in 2019, Oceania's airlines carried {{ oc_pp_2019 }} passengers, North America's {{ na_pp_2019 }}, Europe's {{ eu_pp_2019 }}, South America's {{ sa_pp_2019 }}, Asia's {{ as_pp_2019 }} and Africa's {{ af_pp_2019 }}.

**What it doesn't tell us.** These are airline passengers (chapter 1), so a continent with big hub airlines, like Asia with the Gulf carriers, gains passengers who live elsewhere. Per-person figures use the population of countries that report each year.

**Why it matters.** The gaps show where growth could still come from: if Asia's and Africa's airlines carried as many passengers per person as Europe's, world air travel in 2019 would have been about {{ like_europe_multiple }} as large.

**Possible explanations.** Income (chapter 1.2), distance and geography (Oceania and North America are large, spread-out places where flying replaces long journeys by land), and the openness of air markets.

**What we can conclude.** Per person, North America's airlines carried about {{ na_vs_af }} times as many passengers as Africa's in 2019. The gap between Europe and Asia narrowed from {{ eu_vs_as_1995 }} times in 1995 to {{ eu_vs_as }} times in 2019.

**Uncertainty.** Continent totals hide huge differences inside them (Japan and Afghanistan are both in Asia).

*Tables: [`04_continents_per_person.csv`](tables/04_continents_per_person.csv), [`04_continents_growth_index.csv`](tables/04_continents_growth_index.csv)*

## 4.2 China against the US, and India against China

**What the data shows.** In 1995, Chinese airlines carried {{ chn_us_1995 }} as many passengers as US airlines. By 2005 it was {{ chn_us_2005 }}, by 2019 {{ chn_us_2019 }}, and in 2023 {{ chn_us_2023 }}. India's airlines carried {{ ind_chn_1995 }} as many passengers as China's in 1995, {{ ind_chn_2005 }} in 2005, {{ ind_chn_2019 }} in 2019 and {{ ind_chn_2023 }} in 2023, although India's population is about the same as China's ({{ ind_pop_vs_chn }} of it in 2019).

**What it doesn't tell us.** Whether China will overtake the US. 2023 was still affected by China's late reopening after COVID, so the fall since 2019 may not last.

**Why it matters.** The US and China are the two biggest air travel markets by far, and India has the most people. Their paths shape aircraft orders and emissions for decades.

**Possible explanations.** China's airport building and fast income growth after 2000. In India, low-cost airlines grew quickly from the mid-2000s.

**What we can conclude.** China closed most of the gap with the US between 1995 and 2019. India has not yet closed the gap with China: it fell further behind until 2005 and has been catching up only slowly since.

**Uncertainty.** These are airline passengers, which in both countries are mostly domestic and so close to how much people fly, but not exactly.

*Table: [`04_china_us_india.csv`](tables/04_china_us_india.csv)*

## 4.3 Europe after COVID: the south and east pulled ahead

**What the data shows.** Comparing passengers at each country's airports in {{ eu_latest_year }} with 2019, for Europe's {{ eu_n }} biggest markets (Eurostat): {{ eu_up }} were all well above 2019, while {{ eu_down }} were below. Germany and Spain handled {{ deu_esp_2019 }} number of passengers in 2019; in {{ eu_latest_year }} Spain handled {{ esp_more_than_deu }} more.

**What it doesn't tell us.** These are airport passengers (people arriving and departing), so they include visitors. Eurostat stopped covering the United Kingdom after {{ uk_last }}, so it is not in this comparison. The latest year's figures may still be revised.

**Why it matters.** Germany, Sweden and the Netherlands are home to big network airlines and hubs; Spain, Italy, Greece and Portugal are holiday destinations. The split suggests that leisure travel recovered faster than business and hub traffic.

**Possible explanations.** More leisure travel and remote work after COVID, fewer business trips, and low-cost airlines growing in southern and eastern Europe. Germany's high aviation taxes and charges are often blamed for its slow recovery, but this data cannot test that.

**What we can conclude.** Europe's air travel recovered unevenly: the south and east are well above 2019, while several northern countries are still below.

**Uncertainty.** One year's figures against one other year. Chapter 9 looks at the whole recovery path.

*Table: [`04_europe_countries_vs_2019.csv`](tables/04_europe_countries_vs_2019.csv)*

## 4.4 Airports in the same country

**What the data shows.** In Paris, Orly was {{ orly_vs }} on 2019 in {{ eu_latest_year }}, while Charles de Gaulle was {{ charles_de_gaulle_vs }}. In Germany, Frankfurt ({{ frankfurt_vs }}) and Munich ({{ munich_vs }}) were both still below 2019. In Spain, Madrid ({{ madrid_vs }}) grew faster than Barcelona ({{ barcelona_vs }}), and in Italy, Rome Fiumicino ({{ rome_fiumicino_vs }}) faster than Milan Malpensa ({{ milan_malpensa_vs }}).

**What it doesn't tell us.** Why each airport grew as it did. Changes in airline bases, new routes and building work can all move traffic between airports in the same city or country.

**Why it matters.** Countries and cities often argue about which airport to expand. Recent growth shows where demand has gone since COVID.

**Possible explanations.** Charles de Gaulle, Frankfurt and Munich are the long-haul hubs of Air France and Lufthansa. Orly mostly handles short-haul flights, many of them low-cost. Chapter 5 looks at how those airlines themselves recovered.

**What we can conclude.** There is no single rule. In Paris the short-haul airport led; in Spain and Italy the capital hubs led; Germany's two hubs moved together, both still below 2019.

**Uncertainty.** Two airports per country, one year against another.

*Table: [`04_airport_pairs_vs_2019.csv`](tables/04_airport_pairs_vs_2019.csv)*
