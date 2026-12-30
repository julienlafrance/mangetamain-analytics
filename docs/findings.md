# Findings on the full dataset

*Generated on 2026-12-30 by `make findings DATA_DIR=<folder>`. Do not edit by hand.*

Sources (SHA-256, first 12 characters): `RAW_recipes.csv` `6a8136d1da9e`, `interactions_train.csv` `86f0423d9f7b`.
The cleaning rules are in [data-preparation.md](data-preparation.md).

## Recipes kept

231,637 raw recipes, 200,066 kept, posted between 1999-08-06 and 2018-12-04.

| Reason for removal | Recipes |
| --- | --- |
| Repeated identifier | 0 |
| Preparation time outside 1 to 180 minutes | 18,482 |
| Outside 2 to 24 steps or 3 to 17 ingredients | 13,088 |
| No name, date, calories or ingredients | 1 |

## When recipes are posted

The peak year is **2007** with 29,790 recipes; 2018 has 134.

On average **33.2 recipes per weekday** against **16.2 per weekend day**, that is -51% on weekends.
Chi-squared goodness-of-fit test against the calendar: p < 0.001.
The averages count every calendar day of the period, including days without any recipe.

| Day | Recipes | Days in the period | Recipes per day | Gap to the average day |
| --- | --- | --- | --- | --- |
| Monday | 41,481 | 1,009 | 41.1 | +45.1% |
| Tuesday | 36,881 | 1,009 | 36.6 | +29.0% |
| Wednesday | 32,383 | 1,008 | 32.1 | +13.4% |
| Thursday | 31,008 | 1,008 | 30.8 | +8.6% |
| Friday | 25,609 | 1,009 | 25.4 | -10.4% |
| Saturday | 14,443 | 1,009 | 14.3 | -49.5% |
| Sunday | 18,261 | 1,009 | 18.1 | -36.1% |

| Season | Recipes | Days in the period | Recipes per day | Gap to the average day | Mean duration (min) | Mean calories (kcal) |
| --- | --- | --- | --- | --- | --- | --- |
| Winter | 48,540 | 1,719 | 28.2 | -0.3% | 43.1 | 455 |
| Spring | 54,343 | 1,748 | 31.1 | +9.7% | 41.9 | 447 |
| Summer | 48,952 | 1,774 | 27.6 | -2.6% | 41.0 | 446 |
| Autumn | 48,231 | 1,820 | 26.5 | -6.5% | 43.9 | 472 |

Same test for the four seasons: p < 0.001.

## How recipes change over the years

Regressions on yearly values, each year weighted by its number of recipes.
Years are treated as independent, so these p-values are optimistic.

| Measure | Slope per year | p-value | Weighted R² |
| --- | --- | --- | --- |
| Preparation time (min) | -0.46 | 2.8e-06 | 0.71 |
| Complexity score | +0.100 | 1.6e-04 | 0.56 |
| Steps | +0.095 | 2.6e-05 | 0.63 |
| Ingredients | +0.037 | 2.4e-04 | 0.54 |
| Calories (kcal) | -12.7 | 2.3e-04 | 0.54 |
| Carbs (% daily value) | -0.55 | 1.3e-04 | 0.56 |
| Fat (% daily value) | -0.98 | 6.2e-04 | 0.49 |
| Protein (% daily value) | -0.37 | 0.003 | 0.39 |
| Saturated fat (% daily value) | -1.53 | 9.6e-05 | 0.58 |
| Sugar (% daily value) | -4.64 | 4.0e-05 | 0.62 |
| Sodium (% daily value) | -0.16 | 0.758 | 0.01 |
| Median preparation time (min) | -0.26 | 0.033 | 0.23 |
| Median calories (kcal) | -2.0 | 0.010 | 0.32 |
| Median carbs (% daily value) | -0.12 | 0.001 | 0.45 |

The cleaning keeps extreme values, which weigh on the averages: up to 434,360 kcal,
for a median of 304. Medians are less sensitive to them.

The complexity score is ln(1 + minutes) + steps + 0.5 × ingredients, a convention of this project.

## Weekdays against weekends

| Measure | Weekday | Weekend | Gap | p-value (Welch's t-test) | Adjusted p-value (Holm) |
| --- | --- | --- | --- | --- | --- |
| Preparation time (min) | 42.43 | 42.46 | +0.07% | 0.869 | 1.000 |
| Complexity score | 17.101 | 17.048 | -0.31% | 0.133 | 0.797 |
| Steps | 9.211 | 9.170 | -0.44% | 0.144 | 0.797 |
| Ingredients | 8.785 | 8.757 | -0.32% | 0.153 | 0.797 |
| Calories (kcal) | 456.5 | 445.6 | -2.38% | 0.021 | 0.212 |
| Carbs (% daily value) | 15.15 | 14.63 | -3.42% | 0.059 | 0.527 |
| Fat (% daily value) | 34.79 | 34.17 | -1.77% | 0.109 | 0.764 |
| Protein (% daily value) | 32.65 | 31.67 | -3.01% | 3.5e-04 | 0.004 |
| Saturated fat (% daily value) | 43.93 | 43.40 | -1.21% | 0.306 | 0.919 |
| Sugar (% daily value) | 82.27 | 77.59 | -5.68% | 0.068 | 0.543 |
| Sodium (% daily value) | 27.58 | 27.75 | +0.61% | 0.774 | 1.000 |

The adjusted p-values allow for the 11 tests of this table.

Largest frequency gaps, among terms found in at least 1% of recipes (average of weekdays and weekends)
and with p < 0.05 (Chi-squared): ingredient `ground cinnamon` (+0.35 points on weekends)
and tag `main-dish` (-1.12 points).

## Ratings

| Result | `interactions_train.csv` (default) | `RAW_interactions.csv` |
| --- | --- | --- |
| Ratings from 1 to 5 | 681,944 | 1,071,520 |
| Months with at least 100 ratings | 207 of 224 | 211 of 226 |
| Trend (points per year) | +0.0017 | -0.0082 |
| Trend p-value | 0.393 | 0.007 |
| Trend weighted R² | 0.016 | 0.212 |
| Same trend, equal weights | +0.0019 (p = 0.418) | -0.0071 (p = 0.068) |
| Same trend, weights equal to the volume | +0.0024 (p = 0.363) | -0.0069 (p = 0.028) |
| Correlation between a month and the next, trend removed | 0.70 | 0.88 |
| Weighted mean of the monthly means | 4.690 ± 0.0208 | 4.650 ± 0.0285 |
| Best and worst season | Summer 4.703, Winter 4.678 | Summer 4.676, Winter 4.648 |

**The two files disagree**: at the 5% level, no significant trend in the default file, which is a subset, and
a significant decrease in the complete one.

Each month is weighted by the square root of its number of ratings. This is a convention, so the table also
gives the trend for two other choices. Neighbouring months have similar averages: the p-values and the
interval allow for it up to 12 months apart (Newey-West).

## Figures of the original version, recomputed

| Written in the original application | Recomputed here |
| --- | --- |
| 178,265 recipes analysed | 200,066 |
| 28,351 recipes per weekday, 29,156 per weekend day | 33.2 and 16.2 per calendar day |
| "+51% more on weekdays" | +105% on weekdays |
| Duration 42.5 min on weekdays, 42.4 on weekends | 42.43 and 42.46 |
| Tag gaps below 0.5 points | up to 1.12 points (`main-dish`) |
| Autumn: 492 kcal | 472 kcal |
| Complexity by season: every p < 0.001 | p = 0.010 for ingredients |
| Number of distinct ingredients highest at the start | 1,877 in 1999, highest in 2007 (8,127) |
| Number of distinct tags highest at the start | 325 in 1999, highest in 2010 (467) |
| 95% interval of the mean rating: ±0.0010 | ±0.0208 |

## What these figures do not show

- The first and last years are incomplete: 1,121 recipes in 1999, 134 in 2018.
- The posting date is not the cooking date.
- The tests treat recipes as independent, but 40% of them come from 1% of the 25,664
  contributors, and 49% were posted on the same day as another by the same person.
  The p-values are approximate.
- Only the adjusted p-values of the weekday and weekend averages allow for the number of tests. Elsewhere,
  an isolated p-value close to 0.05 proves little.
