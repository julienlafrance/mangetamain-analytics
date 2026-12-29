"""Reading of the prepared files from the local data folder."""

import json
from pathlib import Path

import polars as pl
from loguru import logger

from mangetamain_analytics.data import config
from mangetamain_analytics.data.features import SATURDAY
from mangetamain_analytics.exceptions import DataLoadError


def _read_prepared(path: Path, date_col: str) -> pl.DataFrame:
    """Read a prepared Parquet file and reject a weekend flag that contradicts the date.

    Files prepared with an old version of the code counted Friday as weekend: an explicit error is
    better than a wrong page.
    """
    if not path.is_file():
        raise DataLoadError(source=str(path), detail="file not found, run the data preparation first")
    try:
        df = pl.read_parquet(path)
    except Exception as error:
        raise DataLoadError(source=str(path), detail=str(error)) from error
    wrong = df.filter((pl.col(date_col).dt.weekday() >= SATURDAY) != (pl.col("is_weekend") == 1)).height
    if wrong:
        raise DataLoadError(
            source=str(path),
            detail=f"wrong weekend flag on {wrong} rows, run the data preparation again",
        )
    logger.info(f"{path} : {df.height} rows")
    return df


def load_recipes_clean(folder: Path) -> pl.DataFrame:
    """Cleaned and enriched recipes."""
    return _read_prepared(folder / config.PREPARED_RECIPES, "submitted")


def load_clean_interactions(folder: Path) -> pl.DataFrame:
    """Cleaned and enriched ratings."""
    return _read_prepared(folder / config.PREPARED_RATINGS, "date")


def load_manifest(folder: Path) -> dict:
    """Preparation manifest, or an empty dictionary if there is none."""
    path = folder / config.MANIFEST
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
