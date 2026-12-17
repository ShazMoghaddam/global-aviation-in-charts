# 10. Scenarios to {{ to }} and {{ far }}

How many people will fly, where, and what it means for CO2. This chapter is a forecast, not a finding: every number in it depends on assumptions, and all of them are written down in one file, [`models/assumptions.yaml`](../models/assumptions.yaml). The methods are explained in [`models/README.md`](../models/README.md).

> **How the forecast works.** For each World Bank region, flying per person is linked to income per person, using data from {{ fit_from }} to {{ fit_to }} (COVID is left out as a one-off). Each region's future income follows its own average growth from 2010 to 2019 in the central case, one percentage point a year lower or higher in the low and high cases. Population follows the World Bank's projections. Forecasts start from {{ start }}, the last year of passenger data, and the gap COVID left in some regions closes over five years.

## 10.1 What drives flying: income, but not equally everywhere

**What the data shows.** From {{ fit_from }} to {{ fit_to }}, a 1% rise in income per person went with these rises in flying per person: {{ effects_list }}. Within each region, income accounts for {{ fit_r2 }} of the variation in flying per person over these years. In North America, flying grew more slowly than income ({{ na_effect }}); in Europe & Central Asia it grew {{ eca_effect }} times as fast.

**What it doesn't tell us.** That income causes flying. Over these years fares fell, airline markets opened up and low-cost airlines spread, all at the same time as incomes rose. The model folds all of that into one number per region.

**Why it matters.** It is the basis for every forecast in this chapter, so its main weakness matters: the large effects in Europe, Latin America and the Middle East were learned while those markets were being opened up, which cannot happen twice.

**Possible explanations.** North America was already a mature market in 1995, so extra income added less extra flying. Europe's and Latin America's high numbers reflect the low-cost revolution of the period.

**What we can conclude.** The forecasts assume each region's effect drifts down evenly to {{ fade_to }} (flying grows in step with income) by {{ fade_by }}, rather than repeating the boost of the past. 10.4 shows what happens without that fade.

**Uncertainty.** Each effect is estimated from 25 years of data for one region, so each has a wide margin of error.

*Table: [`10_income_effects.csv`](tables/10_income_effects.csv)*

## 10.2 The central forecast: about {{ central_to }} passengers in {{ to }}

**What the data shows.** World airlines carried {{ pax_2019 }} passengers in {{ fit_to }} and {{ pax_start }} in {{ start }}. The central forecast reaches {{ pax_2025 }} in 2025 and {{ central_to }} in {{ to }}, {{ central_vs_2019 }} the {{ fit_to }} level, an average of {{ central_growth }} a year from {{ start }} (including the recovery from COVID). The range comes from testing the model on the past (10.6): there is an 80% chance, on that basis, of between {{ low80_to }} and {{ high80_to }}, and a 95% chance of between {{ low95_to }} and {{ high95_to }}. As a cross-check, a simple trend model gives {{ trend_to }} and a machine-learning model {{ ml_to }}.

**What it doesn't tell us.** What will actually happen. The range covers how wrong this kind of model has been in the past, given the right income figures. It does not cover wrong income assumptions (10.4 does) or new shocks like COVID.

**Why it matters.** Airports, aircraft orders and airline plans are built on numbers like these, years ahead.

**Possible explanations.** Most of the growth comes from rising incomes in Asia (10.3), plus world population growth.

**What we can conclude.** On these assumptions, world air travel roughly doubles from its {{ fit_to }} level by the mid-2030s. For comparison, Airbus says traffic reached about five billion passengers in 2025 ([Airbus, October 2025](https://www.airbus.com/en/newsroom/press-releases/2025-10-airbus-projects-resilient-growth-of-services-market-in-the-next-20)), the same as this model's figure for that year, which it was not fitted to.

**Uncertainty.** Large: the model's typical error 12 years ahead was about {{ error_h12 }} in the backtest.

*Tables: [`10_fan_to_2035.csv`](tables/10_fan_to_2035.csv), [`10_models_compared.csv`](tables/10_models_compared.csv)*

## 10.3 Where the growth comes from

**What the data shows.** In the central case, {{ growth_top2 }} account for most of the extra passengers between {{ start }} and {{ to }}. East Asia & Pacific's share of world passengers rises from {{ eap_share_start }} to {{ eap_share_to }}. South Asia's airlines carry {{ sa_growth_far }} as many passengers in {{ far }} as in {{ start }}, and its share rises from {{ sa_share_start }} to {{ sa_share_far }}. North America's share falls from {{ na_share_start }} to {{ na_share_far }}. Sub-Saharan Africa is still only {{ ssa_share_far }} in {{ far }}.

**What it doesn't tell us.** Which cities and airports will take the growth, or whether they can build enough capacity.

**Why it matters.** It continues the shift of chapter 2: the centre of world aviation keeps moving towards Asia.

**Possible explanations.** Fast income growth in China, India and South-East Asia, large populations, and starting from low levels of flying per person (chapter 1).

**What we can conclude.** In the central case, East Asia & Pacific and South Asia together provide {{ asia_growth_share }} of the growth to {{ to }}. Africa stays small in every scenario, because its income growth in the 2010s was slow and the model carries that forward.

**Uncertainty.** Regional forecasts are less certain than the world total, and South Asia's depends heavily on India continuing to grow fast.

*Tables: [`10_regional_forecast.csv`](tables/10_regional_forecast.csv), [`10_regional_shares_forecast.csv`](tables/10_regional_shares_forecast.csv)*

## 10.4 Scenarios to {{ far }}

**What the data shows.** By {{ far }}, world passengers reach {{ low_far }} in the low case, {{ central_far }} in the central case and {{ high_far }} in the high case. From 2025 that is growth of {{ low_growth_far }}, {{ central_growth_far }} and {{ high_growth_far }} a year. Without the fade in 10.1, the three cases would be {{ low_far_nofade }}, {{ central_far_nofade }} and {{ high_far_nofade }}.

**What it doesn't tell us.** Anything about shocks, carbon taxes, high-speed rail or limits on airport capacity, none of which are in the model.

**Why it matters.** Planes ordered today will still be flying in {{ far }}, and climate targets for {{ far }} and beyond depend on how much flying there is.

**Possible explanations.** The cases differ only in income growth and in whether the past's boost repeats. The spread shows how much the answer depends on them.

**What we can conclude.** In the central case, world air travel is about {{ central_far_vs_start }} its {{ start }} level by {{ far }}. That is above Airbus's latest forecast of about 10 billion passengers a year by 2045 ([Airbus Global Market Forecast](https://www.airbus.com/en/products-services/commercial-aircraft/global-market-forecast)), which sits between this chapter's low and central cases.

**Uncertainty.** Twenty years ahead, any single number is a guess. The range between the low and high cases is the honest answer.

*Table: [`10_world_scenarios.csv`](tables/10_world_scenarios.csv)*

## 10.5 What it means for CO2

**What the data shows.** Aviation emitted {{ co2_2019 }} billion tonnes of CO2 in 2019. With central traffic and CO2 per passenger falling {{ eff_central }} a year (the 2010 to 2019 pace), emissions reach {{ co2_central }} billion tonnes in {{ far }} ({{ co2_central_change }}). The lowest combination (low traffic, {{ eff_fast }} a year) gives {{ co2_best }} billion tonnes; the highest (high traffic, {{ eff_slow }} a year) gives {{ co2_worst }}. Cases that end below 2019: {{ below_2019_cases }}. To keep CO2 at its 2019 level with central traffic, emissions per passenger would have to fall {{ flat_rate }} a year, faster than in any period of chapter 7.

**What it doesn't tell us.** The effect of sustainable fuels, new aircraft types or carbon removal beyond the efficiency rates assumed. Trip lengths are held at their 2019 level although they have been getting longer, so these figures lean low. CO2 only (chapter 8).

**Why it matters.** It shows the scale of the challenge: on past trends of efficiency, more flying means more emissions in every case.

**Possible explanations.** Traffic growth of {{ low_growth_far }} to {{ high_growth_far }} a year outpaces efficiency gains of {{ eff_slow }} to {{ eff_fast }} a year.

**What we can conclude.** None of the nine combinations of traffic and efficiency brings aviation's CO2 below its 2019 level by {{ far }}. Cutting it would need something the past 30 years have not shown: a change in the fuel itself (chapter 7.2), or much less growth in flying.

**Uncertainty.** Each part (traffic, efficiency, trip length) is uncertain, and the uncertainties multiply.

*Table: [`10_co2_scenarios.csv`](tables/10_co2_scenarios.csv)*

## 10.6 How good are these models?

**What the data shows.** Each model was refitted on data up to every year from {{ bt_from }} to {{ bt_to }}, then asked to forecast the years after, up to 2019, using the actual income and population. Typical errors for the world total:

| Model | 1 year ahead | 5 years ahead | 10 years ahead |
|---|---|---|---|
| Income model (used here) | {{ income_e1 }} | {{ income_e5 }} | {{ income_e10 }} |
| Trend model | {{ trend_e1 }} | {{ trend_e5 }} | {{ trend_e10 }} |
| Machine learning | {{ machine_learning_e1 }} | {{ machine_learning_e5 }} | {{ machine_learning_e10 }} |

On average, the income model's forecasts were {{ income_bias }} too low. All three models under-forecast the past.

**What it doesn't tell us.** How well they will do in future, which may not look like 2005 to 2019.

**Why it matters.** A forecast without its track record is not worth much.

**Possible explanations.** The simple trend did better in the backtest because 2005 to 2019 was one long, steady boom. The income model is used anyway because it is the only one of the three that can answer "what if incomes grow faster or slower?", which the scenarios need. The machine-learning model did worst: it cannot forecast beyond the incomes it was trained on, a known weakness of this kind of model.

**What we can conclude.** These models have tended to under-forecast. If the past is any guide, the central forecast here is more likely to be too low than too high.

**Uncertainty.** The backtest covers one period of history, and its errors overlap from year to year.

*Table: [`10_backtest.csv`](tables/10_backtest.csv)*
