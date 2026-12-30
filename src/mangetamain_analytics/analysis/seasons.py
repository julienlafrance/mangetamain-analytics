"""Recipes compared between seasons."""

from dataclasses import dataclass

import polars as pl

from mangetamain_analytics.analysis.statistics import presence_p
from mangetamain_analytics.analysis.summary import recipes_per_day, summarise, term_counts

SEASONS = ["Winter", "Spring", "Summer", "Autumn"]
# A term is compared if its share, averaged over the four seasons, reaches 1% and varies by half a point.
MIN_SHARE, MIN_RANGE = 1.0, 0.5


@dataclass(frozen=True)
class SeasonalTerms:
    """Terms whose frequency depends on the season.

    ``top`` holds ``term`` and its share of recipes (in %) in each season, most variable first.
    """

    distinct: int
    kept: int
    top: pl.DataFrame
    largest_p: float

    def by_peak(self) -> dict[str, list[str]]:
        """Terms of ``top`` grouped by the season in which they are most frequent."""
        peaks: dict[str, list[str]] = {season: [] for season in SEASONS}
        for row in self.top.iter_rows(named=True):
            peaks[max(SEASONS, key=row.get)].append(row["term"])
        return peaks


def by_season(recipes: pl.DataFrame) -> pl.DataFrame:
    """Summary of the recipes in calendar order, with the columns of ``recipes_per_day``."""
    rates = recipes_per_day(recipes, "season").drop("recipes")
    table = summarise(recipes, "season").join(rates, on="season")
    return table.sort(pl.col("season").cast(pl.Enum(SEASONS)))


def z_scores(seasons: pl.DataFrame, measures: list[str]) -> pl.DataFrame:
    """Each measure standardised over the four seasons: mean 0 and standard deviation 1."""
    return seasons.select(
        "season", *((pl.col(m) - pl.col(m).mean()) / pl.col(m).std(ddof=0) for m in measures)
    )


def seasonal_terms(recipes: pl.DataFrame, column: str, top_n: int = 20) -> SeasonalTerms:
    """Rank the terms of a list column by coefficient of variation between seasons."""
    counts, totals = term_counts(recipes, column, "season", SEASONS)
    values = pl.concat_list(SEASONS)
    shares = (
        counts.with_columns(pl.col(s) / total * 100 for s, total in zip(SEASONS, totals, strict=True))
        .filter(values.list.mean() >= MIN_SHARE, values.list.max() - values.list.min() >= MIN_RANGE)
        .with_columns((values.list.std() / values.list.mean()).alias("variation"))
        .sort("variation", "term", descending=[True, False])
    )
    top = shares.head(top_n)
    present = top.select("term").join(counts, on="term", maintain_order="left").select(SEASONS)
    return SeasonalTerms(
        distinct=counts.height,
        kept=shares.height,
        top=top.select("term", *SEASONS),
        largest_p=max((presence_p(list(row), totals) for row in present.iter_rows()), default=1.0),
    )
