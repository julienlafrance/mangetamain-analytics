"""Derived columns shared by recipes and ratings."""

import polars as pl

# polars (ISO) convention: Monday = 1 ... Saturday = 6, Sunday = 7.
SATURDAY = 6


def add_calendar_features(df: pl.DataFrame, date_col: str = "date") -> pl.DataFrame:
    """Add year, month, weekday, weekend flag (Saturday and Sunday) and season."""
    date = pl.col(date_col).dt
    return df.with_columns(
        date.year().alias("year"),
        date.month().alias("month"),
        date.weekday().alias("weekday"),
        (date.weekday() >= SATURDAY).cast(pl.Int8).alias("is_weekend"),
        pl.when(date.month().is_in([12, 1, 2]))
        .then(pl.lit("Winter"))
        .when(date.month().is_in([3, 4, 5]))
        .then(pl.lit("Spring"))
        .when(date.month().is_in([6, 7, 8]))
        .then(pl.lit("Summer"))
        .otherwise(pl.lit("Autumn"))
        .alias("season"),
    )
