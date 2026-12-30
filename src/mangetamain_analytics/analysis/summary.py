"""Summary of the recipes by year, season or period: the table most charts are drawn from."""

import polars as pl
from scipy import stats

from mangetamain_analytics.data.features import add_calendar_features

MEASURES = [
    "minutes",
    "complexity_score",
    "n_steps",
    "n_ingredients",
    "calories",
    "carb_pct",
    "total_fat_pct",
    "sat_fat_pct",
    "sugar_pct",
    "sodium_pct",
    "protein_pct",
]


def summarise(recipes: pl.DataFrame, by: str, low: float = 0.25, high: float = 0.75) -> pl.DataFrame:
    """One row per value of ``by``, sorted, with the number of recipes and statistics of each measure.

    Columns: ``recipes``, ``<measure>`` (mean), ``<measure>_median``, ``<measure>_std``, and the two
    quantiles of the preparation time, ``minutes_low`` and ``minutes_high``.
    """
    return (
        recipes.group_by(by)
        .agg(
            pl.len().alias("recipes"),
            pl.mean(*MEASURES),
            pl.median(*MEASURES).name.suffix("_median"),
            pl.col(MEASURES).std().name.suffix("_std"),
            pl.quantile("minutes", low).alias("minutes_low"),
            pl.quantile("minutes", high).alias("minutes_high"),
        )
        .sort(by)
    )


def contributor_concentration(recipes: pl.DataFrame) -> tuple[int, float, float]:
    """Number of contributors, and how far recipes are from independent of each other, in % of the recipes.

    The two shares are that of the most active 1% of contributors, and that of the recipes posted on the
    same day as another one by the same person.
    """
    counts = recipes["contributor_id"].value_counts(sort=True)["count"]
    top = counts.head(max(1, len(counts) // 100)).sum()
    batches = recipes.group_by("contributor_id", "submitted").len()["len"]
    return len(counts), top / recipes.height * 100, batches.filter(batches > 1).sum() / recipes.height * 100


def values_by(recipes: pl.DataFrame, measure: str, by: str) -> dict:
    """Values of ``measure`` for each value of ``by``, as needed by a box plot."""
    return {key: group[measure] for (key,), group in recipes.partition_by(by, as_dict=True).items()}


def recipes_per_day(recipes: pl.DataFrame, by: str) -> pl.DataFrame:
    """Posting rate of each value of ``by``, a calendar column such as ``weekday`` or ``season``.

    The period runs from the first to the last posting date, and days without any recipe count. Columns:
    ``by``, ``recipes``, ``days`` (calendar days), ``per_day``, and ``gap_pct`` against the whole period.
    """
    posted = recipes["submitted"]
    calendar = pl.DataFrame({"date": pl.date_range(posted.min(), posted.max(), "1d", eager=True)})
    days = add_calendar_features(calendar).group_by(by).agg(pl.len().alias("days"))
    mean = recipes.height / calendar.height
    return (
        days.join(recipes.group_by(by).agg(pl.len().alias("recipes")), on=by, how="left")
        .with_columns(pl.col("recipes").fill_null(0))
        .select(by, "recipes", "days", (pl.col("recipes") / pl.col("days")).alias("per_day"))
        .with_columns(((pl.col("per_day") / mean - 1) * 100).alias("gap_pct"))
        .sort(by)
    )


def even_rate_p(rates: pl.DataFrame) -> float:
    """p-value of the Chi-squared test of one posting rate for all rows of ``recipes_per_day``."""
    expected = rates["days"] / rates["days"].sum() * rates["recipes"].sum()
    return stats.chisquare(rates["recipes"].to_numpy(), expected.to_numpy()).pvalue


def term_counts(recipes: pl.DataFrame, column: str, by: str, groups: list) -> tuple[pl.DataFrame, list[int]]:
    """Recipes holding each term of a list column, with one count column per group.

    Returns the counts (``term`` and one column named after each group) and the group sizes.
    """
    counts = (
        recipes.select(by, pl.col(column).list.unique().alias("term"))
        .explode("term")
        .group_by("term")
        .agg((pl.col(by) == group).sum().alias(str(group)) for group in groups)
    )
    return counts, [recipes.filter(pl.col(by) == group).height for group in groups]
