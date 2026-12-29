"""Ratings over time and between seasons."""

from dataclasses import dataclass

import numpy as np
import polars as pl
from scipy import stats

from mangetamain_analytics.analysis.statistics import (
    Regression,
    mean_half_width,
    weighted_mean_and_spread,
    weighted_regression,
    weighted_spearman,
)

# Months with fewer ratings than this have too noisy a mean to be used.
MIN_RATINGS = 100
# Neighbouring months have similar means: errors are taken as correlated up to a year apart.
MAX_LAG = 12
# Order of the seasons on the ratings page.
SEASONS = ["Spring", "Summer", "Autumn", "Winter"]


@dataclass(frozen=True)
class MonthlyStatistics:
    """Statistics of the monthly mean ratings, each month weighted by the square root of its volume.

    This weight is a convention, between equal weights and weights equal to the volume. ``slopes`` holds
    the monthly trend for the three choices, under the names ``"equal"``, ``"root"`` and ``"volume"``.
    ``volume_effect`` is the regression of the mean on the volume.
    """

    weights: np.ndarray
    slopes: dict[str, Regression]
    neighbour_correlation: float
    volume_effect: Regression
    volume_correlation: float
    volume_variation: float
    mean: float
    ci_half_width: float
    spread: float
    raw_spread: float

    @property
    def trend(self) -> Regression:
        """Trend with the weights of the page."""
        return self.slopes["root"]

    @property
    def shares(self) -> np.ndarray:
        """Weights divided by their sum."""
        return self.weights / self.weights.sum()


@dataclass(frozen=True)
class SeasonTests:
    """Tests of equal ratings in the four seasons."""

    anova_f: float
    anova_p: float
    kruskal_h: float
    kruskal_p: float


def monthly_ratings(ratings: pl.DataFrame) -> pl.DataFrame:
    """One row per month: ``date`` (first day), ``mean``, ``std`` and ``ratings`` (volume)."""
    return (
        ratings.group_by("year", "month")
        .agg(
            pl.col("rating").mean().alias("mean"),
            pl.col("rating").std().alias("std"),
            pl.len().alias("ratings"),
        )
        .select(pl.datetime("year", "month", 1).alias("date"), "mean", "std", "ratings")
        .sort("date")
    )


def usable_months(months: pl.DataFrame) -> pl.DataFrame:
    """Months with enough ratings for their mean to be meaningful."""
    return months.filter(pl.col("ratings") >= MIN_RATINGS)


def monthly_statistics(months: pl.DataFrame) -> MonthlyStatistics:
    """Trend, link with volume and dispersion of the monthly mean ratings."""
    mean, volume = months["mean"].to_numpy(), months["ratings"].to_numpy().astype(float)
    weights = np.sqrt(volume)
    # Elapsed months, so that a month left out does not shorten the time axis.
    elapsed = (months["date"].dt.year() * 12 + months["date"].dt.month()).to_numpy()
    elapsed = elapsed - elapsed[0]
    choices = {"equal": np.ones(len(mean)), "root": weights, "volume": volume}
    slopes = {name: weighted_regression(elapsed, mean, w, MAX_LAG) for name, w in choices.items()}
    residuals = mean - slopes["root"].fitted
    average, spread = weighted_mean_and_spread(mean, weights)
    return MonthlyStatistics(
        weights=weights,
        slopes=slopes,
        neighbour_correlation=np.corrcoef(residuals[:-1], residuals[1:])[0, 1],
        volume_effect=weighted_regression(volume, mean, weights),
        volume_correlation=weighted_spearman(volume, mean, weights),
        volume_variation=volume.std() / volume.mean(),
        mean=average,
        ci_half_width=mean_half_width(mean, weights, MAX_LAG),
        spread=spread,
        raw_spread=mean.std(),
    )


def ratings_by_season(ratings: pl.DataFrame) -> pl.DataFrame:
    """Per season: ``mean``, ``std``, ``ratings``, ``users``, ``recipes``, ``pct_5`` and ``pct_1_2``."""
    rating = pl.col("rating")
    return (
        ratings.group_by("season")
        .agg(
            rating.mean().alias("mean"),
            rating.std().alias("std"),
            pl.len().alias("ratings"),
            pl.col("user_id").n_unique().alias("users"),
            pl.col("recipe_id").n_unique().alias("recipes"),
            ((rating == 5).mean() * 100).alias("pct_5"),
            ((rating <= 2).mean() * 100).alias("pct_1_2"),
        )
        .sort(pl.col("season").cast(pl.Enum(SEASONS)))
    )


def volume_balance(seasons: pl.DataFrame) -> tuple[float, float]:
    """Coefficient of variation of the seasonal volumes, and largest volume over the smallest."""
    counts = seasons["ratings"].to_numpy()
    return counts.std() / counts.mean(), counts.max() / counts.min()


def season_tests(ratings: pl.DataFrame) -> SeasonTests:
    """ANOVA and Kruskal-Wallis tests of the ratings between seasons."""
    groups = [group["rating"].to_numpy() for group in ratings.partition_by("season")]
    anova, kruskal = stats.f_oneway(*groups), stats.kruskal(*groups)
    return SeasonTests(anova.statistic, anova.pvalue, kruskal.statistic, kruskal.pvalue)
