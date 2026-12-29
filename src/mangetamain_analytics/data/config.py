"""Location and names of the data files."""

import os
from pathlib import Path

# Raw files, as distributed on Kaggle (or written by the synthetic sample generator).
RAW_RECIPES = "RAW_recipes.csv"
RAW_RATINGS = "interactions_train.csv"

# Files written by the preparation and read by the application.
PREPARED_RECIPES = "final_recipes.parquet"
PREPARED_RATINGS = "final_interactions.parquet"
MANIFEST = "manifest.json"

# Marker written by the sample generator: its presence means the data is synthetic.
SYNTHETIC_MARKER = "SYNTHETIC.json"


def data_dir() -> Path:
    """Data folder: ``DATA_DIR``, or ``data/`` in the current folder."""
    return Path(os.environ.get("DATA_DIR") or "data").expanduser()
