# 10. Scenarios to 2035 and 2045

How many people will fly, where, and what it means for CO2. This chapter is a forecast, not a finding: every number in it depends on assumptions, and all of them are written down in one file, [`models/assumptions.yaml`](../models/assumptions.yaml). The methods are explained in [`models/README.md`](../models/README.md).

> **How the forecast works.** For each World Bank region, flying per person is linked to income per person, using data from 1995 to 2019 (COVID is left out as a one-off). Each region's future income follows its own average growth from 2010 to 2019 in the central case, one percentage point a year lower or higher in the low and high cases. Population follows the World Bank's projections. Forecasts start from 2023, the last year of passenger data, and the gap COVID left in some regions closes over five years.

## 10.1 What drives flying: income, but not equally everywhere

**What the data shows.** From 1995 to 2019, a 1% rise in income per person went with these rises in flying per person: Latin America & Caribbean 2.7, Europe & Central Asia 2.5, Middle East & North Africa 2.1, South Asia 2.0, Sub-Saharan Africa 1.7, East Asia & Pacific 1.3 and North America 0.9. Within each region, income accounts for 96% of the variation in flying per person over these years. In North America, flying grew more slowly than income (0.86); in Europe & Central Asia it grew 2.5 times as fast.

**What it doesn't tell us.** That income causes flying. Over these years fares fell, airline markets opened up and low-cost airlines spread, all at the same time as incomes rose. The model folds all of that into one number per region.

**Why it matters.** It is the basis for every forecast in this chapter, so its main weakness matters: the large effects in Europe, Latin America and the Middle East were learned while those markets were being opened up, which cannot happen twice.

**Possible explanations.** North America was already a mature market in 1995, so extra income added less extra flying. Europe's and Latin America's high numbers reflect the low-cost revolution of the period.

**What we can conclude.** The forecasts assume each region's effect drifts down evenly to 1 (flying grows in step with income) by 2045, rather than repeating the boost of the past. 10.4 shows what happens without that fade.

**Uncertainty.** Each effect is estimated from 25 years of data for one region, so each has a wide margin of error.

*Table: [`10_income_effects.csv`](tables/10_income_effects.csv)*

## 10.2 The central forecast: about 8.4 billion passengers in 2035

**What the data shows.** World airlines carried 4.46 billion passengers in 2019 and 4.27 billion in 2023. The central forecast reaches 5.0 billion in 2025 and 8.4 billion in 2035, 1.9 times the 2019 level, an average of 5.8% a year from 2023 (including the recovery from COVID). The range comes from testing the model on the past (10.6): there is an 80% chance, on that basis, of between 6.0 billion and 11.6 billion, and a 95% chance of between 5.1 billion and 13.9 billion. As a cross-check, a simple trend model gives 10.2 billion and a machine-learning model 7.5 billion.

**What it doesn't tell us.** What will actually happen. The range covers how wrong this kind of model has been in the past, given the right income figures. It does not cover wrong income assumptions (10.4 does) or new shocks like COVID.

**Why it matters.** Airports, aircraft orders and airline plans are built on numbers like these, years ahead.

**Possible explanations.** Most of the growth comes from rising incomes in Asia (10.3), plus world population growth.

**What we can conclude.** On these assumptions, world air travel roughly doubles from its 2019 level by the mid-2030s. For comparison, Airbus says traffic reached about five billion passengers in 2025 ([Airbus, October 2025](https://www.airbus.com/en/newsroom/press-releases/2025-10-airbus-projects-resilient-growth-of-services-market-in-the-next-20)), the same as this model's figure for that year, which it was not fitted to.

**Uncertainty.** Large: the model's typical error 12 years ahead was about 26% in the backtest.

*Tables: [`10_fan_to_2035.csv`](tables/10_fan_to_2035.csv), [`10_models_compared.csv`](tables/10_models_compared.csv)*

## 10.3 Where the growth comes from

**What the data shows.** In the central case, East Asia & Pacific (46%) and Europe & Central Asia (22%) account for most of the extra passengers between 2023 and 2035. East Asia & Pacific's share of world passengers rises from 30% to 38%. South Asia's airlines carry 7.5 times as many passengers in 2045 as in 2023, and its share rises from 4.6% to 12%. North America's share falls from 24% to 14%. Sub-Saharan Africa is still only 1.2% in 2045.

**What it doesn't tell us.** Which cities and airports will take the growth, or whether they can build enough capacity.

**Why it matters.** It continues the shift of chapter 2: the centre of world aviation keeps moving towards Asia.

**Possible explanations.** Fast income growth in China, India and South-East Asia, large populations, and starting from low levels of flying per person (chapter 1).

**What we can conclude.** In the central case, East Asia & Pacific and South Asia together provide 60% of the growth to 2035. Africa stays small in every scenario, because its income growth in the 2010s was slow and the model carries that forward.

**Uncertainty.** Regional forecasts are less certain than the world total, and South Asia's depends heavily on India continuing to grow fast.

*Tables: [`10_regional_forecast.csv`](tables/10_regional_forecast.csv), [`10_regional_shares_forecast.csv`](tables/10_regional_shares_forecast.csv)*

## 10.4 Scenarios to 2045

**What the data shows.** By 2045, world passengers reach 9.2 billion in the low case, 11.8 billion in the central case and 15.2 billion in the high case. From 2025 that is growth of 3.1%, 4.4% and 5.7% a year. Without the fade in 10.1, the three cases would be 10.5 billion, 14.6 billion and 20.6 billion.

**What it doesn't tell us.** Anything about shocks, carbon taxes, high-speed rail or limits on airport capacity, none of which are in the model.

**Why it matters.** Planes ordered today will still be flying in 2045, and climate targets for 2045 and beyond depend on how much flying there is.

**Possible explanations.** The cases differ only in income growth and in whether the past's boost repeats. The spread shows how much the answer depends on them.

**What we can conclude.** In the central case, world air travel is about 2.8 times its 2023 level by 2045. That is above Airbus's latest forecast of about 10 billion passengers a year by 2045 ([Airbus Global Market Forecast](https://www.airbus.com/en/products-services/commercial-aircraft/global-market-forecast)), which sits between this chapter's low and central cases.

**Uncertainty.** Twenty years ahead, any single number is a guess. The range between the low and high cases is the honest answer.

*Table: [`10_world_scenarios.csv`](tables/10_world_scenarios.csv)*

## 10.5 What it means for CO2

**What the data shows.** Aviation emitted 1.03 billion tonnes of CO2 in 2019. With central traffic and CO2 per passenger falling 1.7% a year (the 2010 to 2019 pace), emissions reach 1.75 billion tonnes in 2045 (+70%). The lowest combination (low traffic, 2.6% a year) gives 1.07 billion tonnes; the highest (high traffic, 1.0% a year) gives 2.70. Cases that end below 2019: none. To keep CO2 at its 2019 level with central traffic, emissions per passenger would have to fall 3.7% a year, faster than in any period of chapter 7.

**What it doesn't tell us.** The effect of sustainable fuels, new aircraft types or carbon removal beyond the efficiency rates assumed. Trip lengths are held at their 2019 level although they have been getting longer, so these figures lean low. CO2 only (chapter 8).

**Why it matters.** It shows the scale of the challenge: on past trends of efficiency, more flying means more emissions in every case.

**Possible explanations.** Traffic growth of 3.1% to 5.7% a year outpaces efficiency gains of 1.0% to 2.6% a year.

**What we can conclude.** None of the nine combinations of traffic and efficiency brings aviation's CO2 below its 2019 level by 2045. Cutting it would need something the past 30 years have not shown: a change in the fuel itself (chapter 7.2), or much less growth in flying.

**Uncertainty.** Each part (traffic, efficiency, trip length) is uncertain, and the uncertainties multiply.

*Table: [`10_co2_scenarios.csv`](tables/10_co2_scenarios.csv)*

## 10.6 How good are these models?

**What the data shows.** Each model was refitted on data up to every year from 2004 to 2014, then asked to forecast the years after, up to 2019, using the actual income and population. Typical errors for the world total:

| Model | 1 year ahead | 5 years ahead | 10 years ahead |
|---|---|---|---|
| Income model (used here) | 3% | 10% | 22% |
| Trend model | 3% | 6% | 15% |
| Machine learning | 6% | 16% | 34% |

On average, the income model's forecasts were 12% too low. All three models under-forecast the past.

**What it doesn't tell us.** How well they will do in future, which may not look like 2005 to 2019.

**Why it matters.** A forecast without its track record is not worth much.

**Possible explanations.** The simple trend did better in the backtest because 2005 to 2019 was one long, steady boom. The income model is used anyway because it is the only one of the three that can answer "what if incomes grow faster or slower?", which the scenarios need. The machine-learning model did worst: it cannot forecast beyond the incomes it was trained on, a known weakness of this kind of model.

**What we can conclude.** These models have tended to under-forecast. If the past is any guide, the central forecast here is more likely to be too low than too high.

**Uncertainty.** The backtest covers one period of history, and its errors overlap from year to year.

*Table: [`10_backtest.csv`](tables/10_backtest.csv)*
