# Mangetamain Analytics

[![CI](https://github.com/julienlafrance/mangetamain-analytics/actions/workflows/ci.yml/badge.svg)](https://github.com/julienlafrance/mangetamain-analytics/actions/workflows/ci.yml)

A web application that shows how twenty years of Food.com recipes (1999-2018), and their ratings, vary with the
year, the season and the day of the week.

![Weekend page of the application on the full dataset](docs/images/full-weekend.png)

*Weekend page: output of `make full`, real Food.com data, not redistributed here.*

On the real dataset (200,066 recipes after cleaning), people post twice as many recipes on a weekday as on a
weekend day, but the recipes themselves hardly differ. Of the eleven measures compared, protein is the only one
whose difference is significant at the 5% level (Welch's t-test) once the p-values are corrected for eleven tests.
The gaps between these averages are small: the largest relative gap is 5.68% (sugar, not significant). The largest
gap in the use of a tag is 1.12 points (`main-dish`).

| Full dataset | Weekday | Weekend | p-value | Adjusted p-value (Holm) |
|---|---|---|---|---|
| Recipes posted per day | 33.2 | 16.2 | < 0.001 (Chi-squared) | not adjusted |
| Preparation time (min) | 42.43 | 42.46 | 0.869 (Welch) | 1.000 |
| Complexity score | 17.101 | 17.048 | 0.133 (Welch) | 0.797 |
| Calories (kcal) | 456.5 | 445.6 | 0.021 (Welch) | 0.212 |
| Protein (% daily value) | 32.65 | 31.67 | 3.5e-04 (Welch) | 0.004 |

The complexity score is a convention of this project: ln(1 + minutes) + steps + 0.5 × ingredients.

The other pages show that:

- posting peaks in 2007 (29,790 recipes); over the years, recipes take less time (-0.46 min per year) but gain
  steps and ingredients;
- spring has 9.7% more recipes per day than the average, and autumn recipes are the longest and highest in
  calories;
- the rating trend depends on the file used (see [Limitations](#limitations)).

Computed on 30 December 2026 by `make findings`. All results, with their tests and caveats:
[docs/findings.md](docs/findings.md).

## Try it

You need `git`, `make` and [uv](https://docs.astral.sh/uv/), which installs Python if necessary. The demo needs
no account and no download of the real data.

```bash
git clone https://github.com/julienlafrance/mangetamain-analytics.git
cd mangetamain-analytics
make install
make demo
```

Then open http://localhost:8501. You should see four pages, each starting with a "Synthetic data" notice, and on
the weekend page 0.74 recipes per weekday against 0.39 per weekend day. Ctrl+C stops the server.

![Weekend page of the application in demo mode](docs/images/demo-weekend.png)

*Weekend page, scrolled past the notice: output of `make demo`. The bars show effects written into the sample on
purpose.*

`make test` runs the tests and `make lint` the static checks. The CI runs both on every push to `main`.

## How it works

`analysis` computes, `charts` draws and `views` lays out the pages; a test forbids imports in the other
direction. The pages and the [findings](docs/findings.md) call the same functions.

The demo sample is also the test data. Its generator writes effects into the rows, such as more recipes on
Mondays or shorter ones over the years. The tests run the application and read those effects back from its
charts. A second sample holds no effect: there, the gaps must stay within limits chosen for its size (15% between
days of the week, for example), and the posting rate must show no significant difference.

The sentences under the charts are templates: their numbers and their verdicts ("significant difference" or not)
come from the displayed data, and follow the slider on the two charts that have a year range. In the 2025 version they were typed
by hand, and several were wrong: see [what changed](docs/changes-from-original.md).

Start reading at [`main.py`](src/mangetamain_analytics/main.py) (entry point),
then follow one page through its three layers:
[`analysis/weekend.py`](src/mangetamain_analytics/analysis/weekend.py),
[`charts/weekend.py`](src/mangetamain_analytics/charts/weekend.py) and
[`views/weekend.py`](src/mangetamain_analytics/views/weekend.py). For the tests,
[`test_analysis.py`](tests/test_analysis.py) compares the computations with values worked out by hand, and
[`test_effects.py`](tests/test_effects.py) reads known effects back from the running pages. A diagram is in
[docs/architecture.md](docs/architecture.md).

## Run it on the real data

The data is not in this repository. Download
[Food.com Recipes and Interactions](https://www.kaggle.com/datasets/shuyangli94/food-com-recipes-and-user-interactions)
with your Kaggle account, and put `RAW_recipes.csv` and `interactions_train.csv` in one folder. Add
`RAW_interactions.csv` to compare the results on all ratings.

```bash
make full DATA_DIR=/path/to/folder       # prepare the data and serve the application
make findings DATA_DIR=/path/to/folder   # in another terminal: rewrite docs/findings.md
```

Kaggle gives the licence as "Data files © Original Authors" (read on 29 December 2026). This is not an open
licence: check the terms before reusing the data. The dataset comes from the paper
[Generating Personalized Recipes from Historical User Preferences](https://www.aclweb.org/anthology/D19-1613/)
(EMNLP 2019).

## Limitations

- **Ratings.** The default file is a subset, on which the average rating shows no significant trend (p = 0.393).
  On all ratings it goes down by 0.0082 points per year (p = 0.007), but with equal weights for all months the
  p-value is 0.068. The page names the file it used; the
  [preparation guide](docs/data-preparation.md#ratings) explains how to switch.
- **Statistics.** Recipes are treated as independent, although 40% of them come from 1% of the contributors.
  Apart from the adjusted p-values above, p-values are not corrected for the number of tests. Those of the
  yearly regressions treat years as independent, which makes them optimistic. The first and last years are
  incomplete.
- **Streamlit is pinned to 1.50**, because the style sheet depends on its internal structure and breaks with 1.69.
  The pages load their fonts from Google.

## Credits

Student team project (2025). In December 2026 Julien Lafrance, one of its authors, reworked it for publication
with AI coding agents; [docs/changes-from-original.md](docs/changes-from-original.md) lists what changed.
Released under the [MIT licence](LICENSE), which does not cover the Food.com data.
