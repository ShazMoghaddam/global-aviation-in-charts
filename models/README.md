# Models

How the forecasts and scenarios in [chapter 10](../findings/10-scenarios.md) are made. The code is in [`aviation/models.py`](../aviation/models.py); every assumption is in [`assumptions.yaml`](assumptions.yaml). Change an assumption and run `python findings/build.py` to see its effect: the chapter, its tables and its checks all update.

## The question

How many passengers will the world's airlines carry, by region, to 2035 (central forecast with a range) and 2045 (low, central and high scenarios), and what does that mean for CO2?

## The data the models learn from

- **Passengers** for the seven World Bank regions, 1995 to 2023, from the chain index of chapter 1. It is anchored to each region's 2019 total, so countries joining the data and one-year breaks in a country's series do not look like growth.
- **Income per person**: GDP per person, adjusted for prices, in constant 2021 dollars (World Bank).
- **Population**: World Bank estimates, then its projections to 2050.

The models are fitted on 1995 to 2019. 2020 to 2022 are left out: COVID was a one-off shock, not part of the long-run link between income and flying.

## Three models

| Model | What it does | Role |
|---|---|---|
| **Income** | For each region, `log(passengers per person) = a + b × log(income)`. `b` is the region's *income effect*: how many % flying grows for each 1% of income. | Main model. The only one that can answer "what if incomes grow faster or slower?", which the scenarios need. |
| **Trend** | A straight line in `log(passengers per person)` for each region, ignoring income. | Cross-check. |
| **Machine learning** | Gradient boosting (scikit-learn) on income and region. | Cross-check. Tree models cannot forecast beyond the incomes they were trained on, a known weakness. |

A single income effect shared by all regions was tried first and rejected: it overstated North America (a mature market) and implied world traffic doubling by 2035.

## From model to forecast

1. **Anchor.** Each region's forecast starts from its actual level in 2019 (the last fitted year). The model supplies the growth, not the level, so a model's fitting error never becomes a jump.
2. **COVID gap.** In 2023 some regions were still below where the model puts them. That gap closes evenly over five years.
3. **Income.** Central: each region keeps its own average income growth from 2010 to 2019. Low and high: one percentage point a year less or more.
4. **Fade.** The income effects were learned while low-cost airlines and open skies were transforming several markets (Europe's is 2.5). That boost is not assumed to repeat: effects above 1 drift evenly down to 1 by 2045. Chapter 10 also shows the results without the fade.
5. **Population.** World Bank projections, the same in every scenario.

## How good is it? The backtest

Each model is refitted on data up to every year from 2004 to 2014, then forecasts every later year to 2019 using the actual income and population. The errors, measured on the world total and grouped by how many years ahead, give:

- the **range** around the central forecast (80% and 95%), from the income model's errors at each horizon. Beyond the longest horizon tested, the error grows with the square root of time;
- the **comparison** between models in chapter 10.6. All three under-forecast the past, and the simple trend did best over 2005 to 2019, a single long boom.

The range covers model error given the right income. It does not cover wrong income assumptions (that is what the scenarios are for) or new shocks.

## CO2

CO2 = 2019 CO2 × (passengers ÷ 2019 passengers) × (1 − yearly efficiency gain) ^ years since 2019, for three traffic scenarios and three efficiency paces (1.0%, 1.7% and 2.6% a year, from chapter 7). Average trip length is held at 2019, although trips have been getting longer, so the CO2 figures lean low. CO2 only: non-CO2 warming is not included.

## What the models leave out

Fares, fuel prices, carbon taxes, high-speed rail, airport capacity limits, conflicts, pandemics, and any change in how people choose to travel. Each of these could move the real outcome outside every scenario here.
