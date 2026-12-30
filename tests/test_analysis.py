"""Computations of the ``analysis`` package, compared with values worked out by hand."""

import ast
import datetime as dt
import math
from pathlib import Path

import polars as pl
import pytest

import mangetamain_analytics
from mangetamain_analytics.analysis import ratings, seasons, statistics, trends, weekend
from mangetamain_analytics.analysis.summary import MEASURES, contributor_concentration, summarise, term_counts
from mangetamain_analytics.data.features import add_calendar_features


def imported_modules(package: str) -> set[str]:
    """Modules imported by the files of one package of the project."""
    folder = Path(mangetamain_analytics.__file__).parent / package
    nodes = [n for f in folder.glob("*.py") for n in ast.walk(ast.parse(f.read_text(encoding="utf-8")))]
    names = {alias.name for node in nodes if isinstance(node, ast.Import) for alias in node.names}
    return names | {node.module for node in nodes if isinstance(node, ast.ImportFrom)}


def recipes(**columns) -> pl.DataFrame:
    """Recipes with the given columns; every measure left out is 1."""
    size = len(next(iter(columns.values())))
    return pl.DataFrame({m: [1.0] * size for m in MEASURES} | columns)


def posted(*days: tuple[str, int]) -> pl.DataFrame:
    """Recipes posted on the given dates, as many as asked, with their calendar columns."""
    dates = [dt.date.fromisoformat(day) for day, count in days for _ in range(count)]
    return add_calendar_features(pl.DataFrame({"submitted": dates}), "submitted")


def test_each_layer_only_knows_the_ones_below():
    ours = "mangetamain_analytics."
    forbidden = {
        "analysis": ("streamlit", "plotly", f"{ours}charts", f"{ours}views"),
        "charts": ("streamlit", f"{ours}views", f"{ours}data"),
        "views": ("plotly.subplots", "numpy", "scipy", "statsmodels"),
    }
    for package, names in forbidden.items():
        assert [m for m in imported_modules(package) if m.startswith(names)] == [], package


# Statistics


def test_regression_goes_through_aligned_points():
    fit = statistics.weighted_regression([1, 2, 3, 4], [5, 7, 9, 11], [1, 10, 2, 5])
    assert (fit.slope, fit.intercept, fit.r2) == pytest.approx((2, 3, 1))
    assert fit.fitted.tolist() == pytest.approx([5, 7, 9, 11])


def test_regression_of_a_constant_explains_nothing():
    fit = statistics.weighted_regression([1, 2, 3], [35, 35, 35], [1, 2, 3])
    assert (fit.slope, fit.intercept, fit.r2, fit.p_value) == (0, 35, 0, 1)


def test_a_weight_of_two_counts_a_point_twice():
    # Points (0, 0), (1, 1), (2, 0), the last one counted twice: xm = 5/4, ym = 1/4,
    # Sxx = 11/4 and Sxy = -1/4, hence a slope of -1/11 and an intercept of 4/11.
    fit = statistics.weighted_regression([0, 1, 2], [0, 1, 0], [1, 1, 2])
    assert (fit.slope, fit.intercept) == pytest.approx((-1 / 11, 4 / 11))


def test_weighted_mean_and_spread():
    # Values 1 and 5, weights 3 and 1: mean 2, variance (3 * 1 + 1 * 9) / 4 = 3.
    assert statistics.weighted_mean_and_spread([1, 5], [3, 1]) == pytest.approx((2, math.sqrt(3)))


def test_spearman_only_uses_ranks():
    assert statistics.weighted_spearman([1, 2, 3], [10, 100, 1000], [1, 5, 2]) == pytest.approx(1)
    # Equal weights and one swap of neighbours: 1 - 6 * 2 / (3 * 8) = 0.5.
    assert statistics.weighted_spearman([1, 2, 3], [2, 1, 3], [1, 1, 1]) == pytest.approx(0.5)


def test_kruskal_of_two_separate_groups():
    # Ranks 1-2-3 against 4-5-6: H = 12 / 42 * (36 / 3 + 225 / 3) - 21 = 27 / 7, one degree of freedom.
    df = pl.DataFrame({"group": ["a"] * 3 + ["b"] * 3, "value": [1, 2, 3, 10, 20, 30]})
    assert statistics.kruskal_p(df, "value", by="group") == pytest.approx(math.erfc(math.sqrt(27 / 14)))


def test_presence_p_with_yates_correction():
    # 10 of 50 against 20 of 50: every |O - E| is 5, 4.5 once corrected,
    # so chi2 = 4.5² * (2 / 15 + 2 / 35) = 27 / 7.
    expected = math.erfc(math.sqrt(27 / 14))
    assert statistics.presence_p([10, 20], [50, 50]) == pytest.approx(expected)


def test_holm_adjustment():
    # Sorted: 0.01 * 5 = 0.05, 0.025 * 4 = 0.10, 0.03 * 3 = 0.09 raised to the 0.10 before it,
    # 0.6 * 2 = 1.2 limited to 1, then 0.7 * 1 raised to 1.
    adjusted = statistics.holm([0.03, 0.01, 0.6, 0.025, 0.7])
    assert adjusted.tolist() == pytest.approx([0.10, 0.05, 1, 0.10, 1])


# Summary and trends


def test_summary_by_year():
    table = summarise(recipes(year=[2001, 2000, 2000, 2000], minutes=[7, 10, 20, 60]), "year")
    assert table["year"].to_list() == [2000, 2001]
    assert table["recipes"].to_list() == [3, 1]
    assert table["minutes"].to_list() == [30, 7]
    assert table["minutes_median"].to_list() == [20, 7]
    assert table["minutes_std"][0] == pytest.approx(math.sqrt(700))


def test_contributor_concentration():
    # Five recipes by three people; the first posts two on 1 January and one on the 2nd.
    days = [dt.date(2007, 1, day) for day in (1, 1, 2, 1, 1)]
    table = pl.DataFrame({"contributor_id": [1, 1, 1, 2, 3], "submitted": days})
    assert contributor_concentration(table) == (3, 60, 40)


def test_yearly_regression_is_weighted_by_the_number_of_recipes():
    # Same points as above: 2000 -> 0, 2001 -> 1, 2002 -> 0 with twice as many recipes.
    years = summarise(recipes(year=[2000, 2001, 2002, 2002], minutes=[0, 1, 0, 0]), "year")
    assert trends.yearly_regressions(years, ["minutes"])["minutes"].slope == pytest.approx(-1 / 11)


def test_description_of_the_yearly_volumes():
    # 1, 2, 3, 4, 10: mean 4, squared gaps 9 + 4 + 1 + 0 + 36 = 50, so a standard deviation of sqrt(10).
    found = trends.describe([1, 2, 3, 4, 10])
    assert [found[k] for k in ("min", "q1", "median", "mean", "q3", "max")] == [1, 2, 3, 4, 4, 10]
    assert found["std"] == pytest.approx(math.sqrt(10))
    assert found["variation"] == pytest.approx(math.sqrt(10) / 4 * 100)


def test_term_trends():
    # "Rice " and "rice" are one term. Shares: rice 1/2 then 1, salt 1 then 1/2, tea too rare to be ranked.
    first = [["Rice ", "salt"], ["salt"]] * 30
    last = [["rice", "salt"], ["rice"]] * 20
    table = pl.DataFrame({"year": [2000] * 60 + [2001] * 40, "ingredients": first + last})
    table = pl.concat([table, pl.DataFrame({"year": [2001], "ingredients": [["tea"]]})])
    result = trends.term_trends(table, "ingredients", top_n=1)
    assert result.top.rows() == [("salt", 80)]
    assert result.increases.rows() == [("rice", pytest.approx(40 / 41 - 1 / 2))]
    assert result.decreases.rows() == [("salt", pytest.approx(20 / 41 - 1))]
    assert result.distinct.rows() == [(2000, 60, 2), (2001, 41, 3)]


# Seasons


def test_seasons_are_compared_per_calendar_day():
    # From 30 November 2006 to 1 June 2007: 1 day of autumn, 31 + 31 + 28 = 90 of winter,
    # 31 + 30 + 31 = 92 of spring, 1 of summer; 184 days in all.
    dates = posted(("2006-11-30", 2), ("2007-01-15", 90), ("2007-04-15", 46), ("2007-06-01", 46))
    table = seasons.by_season(recipes(submitted=dates["submitted"], season=dates["season"]))
    assert table["season"].to_list() == ["Winter", "Spring", "Summer", "Autumn"]
    assert table["days"].to_list() == [90, 92, 1, 1]
    assert table["per_day"].to_list() == pytest.approx([1, 0.5, 46, 2])
    assert table["gap_pct"].to_list() == pytest.approx([0, -50, 4500, 100])


def test_z_scores():
    table = pl.DataFrame({"season": seasons.SEASONS, "calories": [1.0, 1.0, 3.0, 3.0]})
    assert seasons.z_scores(table, ["calories"])["calories"].to_list() == [-1, -1, 1, 1]


def test_seasonal_terms_are_ranked_and_filtered():
    # 1,000 recipes per season. Pumpkin: 10% in autumn, 0 elsewhere. Salt: 50% everywhere, not kept.
    rows = []
    for season in seasons.SEASONS:
        for i in range(1000):
            basket = ["salt"] * (i % 2) + ["pumpkin"] * (season == "Autumn" and i < 100)
            basket += ["ice"] * (i < (60 if season == "Summer" else 40))
            rows.append((season, basket or ["water"]))
    table = pl.DataFrame(rows, schema=["season", "tags"], orient="row")
    result = seasons.seasonal_terms(table, "tags")
    assert result.top["term"][0] == "pumpkin"
    assert "salt" not in result.top["term"]
    ice = result.top.filter(pl.col("term") == "ice").row(0, named=True)
    assert [ice[season] for season in seasons.SEASONS] == pytest.approx([4, 4, 6, 4])
    assert result.by_peak()["Autumn"] == ["pumpkin"]
    assert "ice" in result.by_peak()["Summer"]
    # Largest p-value of the terms kept, that of ice or water, still far above that of pumpkin.
    assert statistics.presence_p([0, 0, 0, 100], [1000] * 4) < 1e-60 < result.largest_p


# Weekend


def test_daily_volume_divides_by_the_calendar():
    """Regression: totals were divided by 5 and 2, whatever the length of the period."""
    # From Friday 5 to Tuesday 16 January 2007: 12 days, of which 8 weekdays and 4 weekend days.
    recipes = posted(("2007-01-05", 10), ("2007-01-06", 4), ("2007-01-08", 20), ("2007-01-16", 10))
    result = weekend.daily_volume(recipes)
    # 40 recipes over 8 weekdays; 4 over 4 weekend days, three of which have none; 44 over 12 days.
    assert (result.weekday, result.weekend, result.mean) == pytest.approx((5, 1, 44 / 12))
    assert result.gap_pct == pytest.approx(-80)
    # Two Mondays (8 and 15) for 20 recipes, two Tuesdays (9 and 16) for 10, one Wednesday without any.
    assert result.days["days"].to_list() == [2, 2, 1, 1, 2, 2, 2]
    assert result.days["per_day"].to_list() == [10, 5, 0, 0, 5, 2, 0]
    assert result.days["gap_pct"][0] == pytest.approx((10 / (44 / 12) - 1) * 100)
    # Expected 44 * 8/12 = 88/3 and 44/3: chi2 = (32/3)² * (3/88 + 3/44), one degree of freedom.
    chi2 = (32 / 3) ** 2 * (3 / 88 + 3 / 44)
    assert result.p_value == pytest.approx(math.erfc(math.sqrt(chi2 / 2)))


def test_comparison_of_means():
    # Means 2 and 4, pooled variance 1: t = -2 / sqrt(2/3) = -sqrt(6), four degrees of freedom.
    table = pl.DataFrame({"is_weekend": [0, 0, 0, 1, 1, 1], "minutes": [1, 2, 3, 3, 4, 5]})
    result = weekend.compare(table, "minutes")
    assert (result.weekday, result.weekend, result.gap_pct) == pytest.approx((2, 4, 100))
    x = 6 / 10  # t² / (t² + 4); closed form of the Student distribution with four degrees of freedom
    assert result.p_value == pytest.approx(1 - math.sqrt(x) * (3 - x) / 2)
    assert not result.significant


def test_comparison_does_not_assume_equal_variances():
    """Regression: Student's t-test pooled the variances of groups that differ in size and spread."""
    # Seven weekday values, mean 10, variance 42/6 = 7; five weekend values, mean 15, variance 80/4 = 20.
    # Squared error of the difference 7/7 + 20/5 = 5, so t² = 5² / 5 = 5, with
    # (1 + 4)² / (1²/6 + 4²/4) = 6 degrees of freedom, for which the Student distribution has a closed form.
    weekday, weekend_values = [6, 8, 9, 10, 11, 12, 14], [9, 13, 15, 17, 21]
    table = pl.DataFrame({"is_weekend": [0] * 7 + [1] * 5, "minutes": weekday + weekend_values})
    result = weekend.compare(table, "minutes")
    x = 5 / 11  # t² / (t² + 6)
    assert result.p_value == pytest.approx(1 - math.sqrt(x) * (1 + (1 - x) / 2 + 3 * (1 - x) ** 2 / 8))
    # With pooled variances, t² = 25 / (12.2 * 12/35) = 5.98 exceeds 4.96, the 5% limit for ten degrees.
    assert not result.significant


def test_term_gaps_keep_frequent_and_significant_terms():
    def baskets(brunch: int, soup: int) -> list[list[str]]:
        return [["brunch"] * (i < brunch) + ["soup"] * (i < soup) + ["salt"] for i in range(1000)]

    table = pl.DataFrame(
        {"is_weekend": [0] * 1000 + [1] * 1000, "tags": baskets(50, 100) + baskets(300, 101)}
    )
    result = weekend.term_gaps(table, "tags")
    assert result.distinct == 3
    assert result.kept.select("term", "weekday", "weekend", "gap").rows() == [("brunch", 5.0, 30.0, 25.0)]


def test_a_term_repeated_in_a_recipe_counts_once():
    table = pl.DataFrame({"is_weekend": [0, 1], "tags": [["easy", "easy"], ["easy"]]})
    counts, totals = term_counts(table, "tags", "is_weekend", [0, 1])
    assert (counts.rows(), totals) == ([("easy", 1, 1)], [1, 1])


def test_largest_gaps_of_both_signs():
    """Regression: ranking by signed value dropped the largest decreases."""
    kept = pl.DataFrame({"term": ["a", "b", "c", "d"], "gap": [-1.1, 0.3, -0.2, 0.7]})
    gaps = weekend.TermGaps(4, kept)
    assert gaps.largest(2)["term"].to_list() == ["a", "d"]
    assert gaps.strongest(1)["term"].to_list() == ["d", "b"]
    assert gaps.strongest(-1, 1)["term"].to_list() == ["a"]


# Ratings


def test_months_with_few_ratings_are_excluded():
    days = [dt.date(2007, 1, 9)] * 100 + [dt.date(2007, 2, 1)] * 99
    table = add_calendar_features(pl.DataFrame({"date": days, "rating": [4.0, 5.0] * 99 + [5.0]}))
    monthly = ratings.monthly_ratings(table)
    assert monthly["ratings"].to_list() == [100, 99]
    usable = ratings.usable_months(monthly)
    assert usable["date"].to_list() == [dt.datetime(2007, 1, 1)]
    assert usable["mean"].to_list() == [4.5]


def months(dates: list[tuple[int, int]], mean: list[float], volume: list[int]) -> pl.DataFrame:
    return pl.DataFrame({"date": [dt.datetime(y, m, 1) for y, m in dates], "mean": mean, "ratings": volume})


def test_monthly_statistics():
    # Volumes 100, 100 and 400 give weights 10, 10 and 20: the regression case above, times 1.
    table = months([(2007, 1), (2007, 2), (2007, 3)], [0.0, 1.0, 0.0], [100, 100, 400])
    result = ratings.monthly_statistics(table)
    assert result.trend.slope == pytest.approx(-1 / 11)
    assert result.slopes["equal"].slope == pytest.approx(0)
    # Weights 1, 1, 4: xm = 3/2, ym = 1/6, Sxx = 7/2, Sxy = -1/2.
    assert result.slopes["volume"].slope == pytest.approx(-1 / 7)
    assert result.volume_variation == pytest.approx(math.sqrt(2) / 2)
    assert (result.mean, result.spread) == pytest.approx((1 / 4, math.sqrt(3) / 4))
    # The errors of the page are those of correlated months, worked out in the next test.
    assert result.ci_half_width == pytest.approx(statistics.mean_half_width([0, 1, 0], [10, 10, 20], lags=12))
    correlated, independent = (
        statistics.weighted_regression([0, 1, 2], [0, 1, 0], [10, 10, 20], lags).p_value for lags in (12, 0)
    )
    assert result.trend.p_value == pytest.approx(correlated) != pytest.approx(independent)


def test_interval_allows_for_the_correlation_between_months():
    # Same values: weighted errors u = 10 * -1/4, 10 * 3/4, 20 * -1/4. Newey-West with 12 lags:
    # S = sum of u² + 2 * (12/13 * (u1 u2 + u2 u3) + 11/13 * u1 u3); standard error sqrt(S) / 40.
    u = (-2.5, 7.5, -5)
    s = 87.5 + 2 * (12 / 13 * (u[0] * u[1] + u[1] * u[2]) + 11 / 13 * u[0] * u[2])
    width = statistics.mean_half_width([0, 1, 0], [10, 10, 20], lags=12)
    assert width == pytest.approx(1.96 * math.sqrt(s) / 40)


def test_correlated_errors_weaken_a_trend():
    # Blocks of ten equal errors: independent errors would make the trend look far more certain.
    y = [0.01 * i + (1 if i // 10 % 2 else -1) for i in range(100)]
    naive, corrected = (statistics.weighted_regression(range(100), y, [1] * 100, lags) for lags in (0, 12))
    assert naive.slope == corrected.slope
    assert naive.p_value < corrected.p_value


def test_a_missing_month_does_not_shorten_the_time_axis():
    # January, February and April on the line 1 + 2t, with t = 0, 1, 3 elapsed months.
    table = months([(2007, 1), (2007, 2), (2007, 4)], [1.0, 3.0, 7.0], [100, 100, 400])
    assert ratings.monthly_statistics(table).trend.slope == pytest.approx(2)


def test_ratings_by_season():
    table = pl.DataFrame(
        {
            "season": ["Winter"] * 4 + ["Spring"],
            "rating": [5.0, 5.0, 2.0, 4.0, 1.0],
            "user_id": [1, 1, 2, 3, 1],
            "recipe_id": [1, 2, 2, 2, 1],
        }
    )
    spring, winter = ratings.ratings_by_season(table).iter_rows(named=True)
    assert (spring["season"], spring["mean"], spring["pct_1_2"]) == ("Spring", 1, 100)
    assert (winter["mean"], winter["pct_5"], winter["pct_1_2"]) == (4, 50, 25)
    assert (winter["ratings"], winter["users"], winter["recipes"]) == (4, 3, 2)


def test_balance_of_the_seasonal_volumes():
    variation, ratio = ratings.volume_balance(pl.DataFrame({"ratings": [100, 300]}))
    assert (variation, ratio) == (0.5, 3)


def test_anova_of_two_seasons():
    # Means 2 and 4, variance within groups 1: F = (3 * 1 + 3 * 1) / 1 = 6, the square of the t above.
    table = pl.DataFrame(
        {"season": ["Winter"] * 3 + ["Summer"] * 3, "rating": [1.0, 2.0, 3.0, 3.0, 4.0, 5.0]}
    )
    assert ratings.season_tests(table).anova_f == pytest.approx(6)
