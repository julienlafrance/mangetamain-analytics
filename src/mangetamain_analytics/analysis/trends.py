"""Evolution of the recipes from year to year."""

from dataclasses import dataclass

import numpy as np
import polars as pl
from scipy import stats

from mangetamain_analytics.analysis.statistics import Regression, weighted_regression

# Terms seen fewer times than this over the whole period are left out of the rankings.
MIN_OCCURRENCES = 50
# A regression or a Q-Q plot on fewer years is not shown.
MIN_YEARS = 5


@dataclass(frozen=True)
class NormalityCheck:
    """Quantiles of the yearly volumes against those of a normal distribution (Q-Q plot)."""

    theoretical: np.ndarray
    observed: np.ndarray
    slope: float
    intercept: float
    r2: float

    @property
    def level(self) -> str:
        """``"close"``, ``"slightly_off"`` or ``"far"``, from the R² of the plot."""
        return "close" if self.r2 > 0.95 else "slightly_off" if self.r2 > 0.90 else "far"


@dataclass(frozen=True)
class TermTrends:
    """Popularity of the terms of a list column (ingredients or tags) over the years.

    ``top``: ``term``, ``occurrences``. ``increases`` and ``decreases``: ``term``, ``change`` (share of
    recipes in the last year minus share in the first). ``shares``: ``year``, ``term``, ``share``.
    ``distinct``: ``year``, ``recipes``, ``terms``.
    """

    top: pl.DataFrame
    increases: pl.DataFrame
    decreases: pl.DataFrame
    shares: pl.DataFrame
    distinct: pl.DataFrame


def yearly_volume(recipes: pl.DataFrame) -> pl.DataFrame:
    """Number of recipes posted each year: ``year``, ``recipes``."""
    return recipes.group_by("year").agg(pl.len().alias("recipes")).sort("year")


def describe(volumes) -> dict[str, float]:
    """Minimum, quartiles, mean, maximum, standard deviation and coefficient of variation (%)."""
    q1, median, q3 = np.percentile(volumes, [25, 50, 75])
    mean, std = np.mean(volumes), np.std(volumes)
    return {
        "min": np.min(volumes),
        "q1": q1,
        "median": median,
        "mean": mean,
        "q3": q3,
        "max": np.max(volumes),
        "std": std,
        "variation": std / mean * 100,
    }


def check_normality(volumes) -> NormalityCheck:
    """Compare the volumes with a normal distribution."""
    (theoretical, observed), (slope, intercept, r) = stats.probplot(volumes, dist="norm")
    return NormalityCheck(theoretical, observed, slope, intercept, r**2)


def yearly_regressions(years: pl.DataFrame, measures: list[str]) -> dict[str, Regression]:
    """Regression of each measure on the year, each year weighted by its number of recipes."""
    return {m: weighted_regression(years["year"], years[m], years["recipes"]) for m in measures}


def term_trends(recipes: pl.DataFrame, column: str, top_n: int = 10) -> TermTrends:
    """Most frequent terms, largest changes between the first and last year, and diversity."""
    terms = (
        recipes.select("year", pl.col(column).alias("term"))
        .explode("term")
        .with_columns(pl.col("term").str.to_lowercase().str.strip_chars())
    )
    volume = yearly_volume(recipes)
    frequent = (
        terms.group_by("term")
        .agg(pl.len().alias("occurrences"))
        .filter(pl.col("occurrences") >= MIN_OCCURRENCES)
        .sort("occurrences", "term", descending=[True, False])
    )
    shares = (
        terms.group_by("year", "term")
        .agg(pl.len().alias("count"))
        .join(volume, on="year")
        .select("year", "term", (pl.col("count") / pl.col("recipes")).alias("share"))
        .sort("year", "term")
    )

    first, last = (
        shares.filter(pl.col("year") == year).select("term", "share")
        for year in (volume["year"][0], volume["year"][-1])
    )
    changes = (
        first.join(last, on="term", how="full", coalesce=True, suffix="_last")
        .join(frequent, on="term", how="semi")
        .select("term", (pl.col("share_last").fill_null(0) - pl.col("share").fill_null(0)).alias("change"))
    )
    return TermTrends(
        top=frequent.head(top_n),
        increases=changes.sort("change", "term", descending=[True, False]).head(top_n),
        decreases=changes.sort("change", "term").head(top_n),
        shares=shares,
        distinct=volume.join(
            terms.group_by("year").agg(pl.col("term").n_unique().alias("terms")), on="year"
        ).sort("year"),
    )
