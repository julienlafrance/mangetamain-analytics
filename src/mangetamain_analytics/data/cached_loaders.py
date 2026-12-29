"""Data loading behind the Streamlit cache.

The cache key holds the folder and the file timestamp: preparing the data again, or changing
``DATA_DIR``, invalidates the cache without any user action.
"""

from pathlib import Path

import polars as pl
import streamlit as st

from mangetamain_analytics.data import config, loaders


def _version(path: Path) -> int:
    return path.stat().st_mtime_ns if path.is_file() else 0


@st.cache_data(show_spinner=False)
def _recipes(folder: str, version: int) -> pl.DataFrame:
    return loaders.load_recipes_clean(Path(folder))


@st.cache_data(show_spinner=False)
def _interactions(folder: str, version: int) -> pl.DataFrame:
    return loaders.load_clean_interactions(Path(folder))


def get_recipes_clean() -> pl.DataFrame:
    """Prepared recipes."""
    folder = config.data_dir()
    return _recipes(str(folder), _version(folder / config.PREPARED_RECIPES))


def get_interactions() -> pl.DataFrame:
    """Prepared ratings."""
    folder = config.data_dir()
    return _interactions(str(folder), _version(folder / config.PREPARED_RATINGS))


def get_manifest() -> dict:
    """Preparation manifest."""
    return loaders.load_manifest(config.data_dir())
