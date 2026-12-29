"""Recipes posted on weekdays compared with recipes posted on weekends."""

from dataclasses import dataclass

import polars as pl
from scipy import stats

from mangetamain_analytics.analysis.statistics import SIGNIFICANCE, presence_p
from mangetamain_analytics.analysis.summary import even_rate_p, recipes_per_day, term_counts

# A term is compared if it appears in 1% of recipes and differs by 0.2 points.
MIN_SHARE, MIN_GAP = 1.0, 0.2


@dataclass(frozen=True)
class DailyVolume:
    """Recipes per calendar day: over the whole period (``mean``), on weekdays and on weekends.

    ``days`` is the table of ``recipes_per_day`` for the seven days of the week (Monday is 1).
    """

    days: pl.DataFrame
    mean: float
    weekday: float
    weekend: float
    p_value: float

    @property
    def gap_pct(self) -> float:
        """Weekday volume relative to weekend volume."""
        return (self.weekday / self.weekend - 1) * 100

    @property
    def inverse_gap_pct(self) -> float:
        """Weekend volume relative to weekday volume."""
        return (self.weekend / self.weekday - 1) * 100


@dataclass(frozen=True)
class Comparison:
    """Mean of a measure on weekdays and weekends, with the p-value of Student's t-test."""

    weekday: float
    weekend: float
    p_value: float

    @property
    def gap_pct(self) -> float:
        """Weekend mean relative to weekday mean."""
        return (self.weekend - self.weekday) / self.weekday * 100

    @property
    def significant(self) -> bool:
        """Whether the difference is significant at the 5% level."""
        return bool(self.p_value < SIGNIFICANCE)


@dataclass(frozen=True)
class TermGaps:
    """Terms whose frequency differs on weekends.

    ``kept`` holds ``term``, ``weekday`` and ``weekend`` (share of recipes in %), ``gap`` and ``p_value``.
    """

    distinct: int
    kept: pl.DataFrame

    def largest(self, n: int = 20) -> pl.DataFrame:
        """The ``n`` largest gaps in absolute value, from most negative to most positive."""
        return self.kept.sort(pl.col("gap").abs(), "term").tail(n).sort("gap")

    def strongest(self, sign: int, n: int = 5) -> pl.DataFrame:
        """The ``n`` largest gaps of one sign: 1 for weekends, -1 for weekdays."""
        return self.kept.filter(pl.col("gap") * sign > 0).sort(pl.col("gap").abs(), descending=True).head(n)


def daily_volume(recipes: pl.DataFrame) -> DailyVolume:
    """Posting rate of each day of the week, and of weekdays against weekends."""
    periods = recipes_per_day(recipes, "is_weekend")
    weekday, weekend = periods["per_day"]
    mean = recipes.height / periods["days"].sum()
    return DailyVolume(recipes_per_day(recipes, "weekday"), mean, weekday, weekend, even_rate_p(periods))


def compare(recipes: pl.DataFrame, measure: str) -> Comparison:
    """Compare the mean of ``measure`` between weekdays and weekends."""
    weekday, weekend = (recipes.filter(pl.col("is_weekend") == w)[measure].to_numpy() for w in (0, 1))
    return Comparison(weekday.mean(), weekend.mean(), stats.ttest_ind(weekday, weekend).pvalue)


def term_gaps(recipes: pl.DataFrame, column: str) -> TermGaps:
    """Terms of a list column that are frequent enough and differ significantly on weekends."""
    counts, totals = term_counts(recipes, column, "is_weekend", [0, 1])
    candidates = (
        counts.with_columns(
            (pl.col("0") / totals[0] * 100).alias("weekday"), (pl.col("1") / totals[1] * 100).alias("weekend")
        )
        .with_columns((pl.col("weekend") - pl.col("weekday")).alias("gap"))
        .filter((pl.col("weekday") + pl.col("weekend")) / 2 >= MIN_SHARE, pl.col("gap").abs() >= MIN_GAP)
        .sort("term")
    )
    p_values = [presence_p(list(row), totals) for row in candidates.select("0", "1").iter_rows()]
    kept = candidates.with_columns(pl.Series("p_value", p_values, dtype=pl.Float64)).filter(
        pl.col("p_value") < SIGNIFICANCE
    )
    return TermGaps(counts.height, kept.drop("0", "1"))
