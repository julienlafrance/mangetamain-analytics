"""Data preparation: raw files -> Parquet files read by the application.

Usage:
    uv run prepare_data --data-dir <folder>

The preparation is repeatable (same inputs, byte-identical Parquet files) and dated: a manifest
records the date, the hashes of the sources, the thresholds applied and the row counts.
"""

import argparse
import ast
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

import polars as pl

from mangetamain_analytics.data import config
from mangetamain_analytics.data.features import add_calendar_features

RECIPE_SCHEMA = {
    "name": pl.String,
    "id": pl.Int64,
    "minutes": pl.Int64,
    "contributor_id": pl.Int64,
    "submitted": pl.String,
    "tags": pl.String,
    "nutrition": pl.String,
    "n_steps": pl.Int64,
    "steps": pl.String,
    "description": pl.String,
    "ingredients": pl.String,
    "n_ingredients": pl.Int64,
}
NUTRITION = [
    "calories",
    "total_fat_pct",
    "sugar_pct",
    "sodium_pct",
    "protein_pct",
    "sat_fat_pct",
    "carb_pct",
]
MINUTES_MIN, MINUTES_MAX = 1, 180
# Keep recipes between the 2.5% and 97.5% quantiles, that is 95% of the distribution.
LOW_QUANTILE = 0.025


def _parse_list_column(col: str) -> pl.Expr:
    """Read a column holding a Python list as text, such as ``['salt', "baker's yeast"]``.

    Splitting on commas would cut "lemon, juice of" into two ingredients.
    """
    return pl.col(col).map_elements(ast.literal_eval, return_dtype=pl.List(pl.String))


def _extract_nutrition_fields(df: pl.DataFrame) -> pl.DataFrame:
    """Split ``[calories, fat, ...]`` into seven columns; a negative calorie value becomes null."""
    values = pl.col("nutrition").str.strip_chars("[]").str.split(", ")
    df = df.with_columns(
        values.list.get(i, null_on_oob=True).cast(pl.Float64, strict=False).alias(name)
        for i, name in enumerate(NUTRITION)
    )
    return df.with_columns(pl.when(pl.col("calories") >= 0).then(pl.col("calories")).alias("calories"))


def compute_thresholds(df: pl.DataFrame) -> dict[str, dict[str, int]]:
    """Bounds of ``n_steps`` and ``n_ingredients`` at the 2.5% and 97.5% quantiles."""
    return {
        col: {
            "min": int(df[col].quantile(LOW_QUANTILE)),
            "max": int(df[col].quantile(1 - LOW_QUANTILE)),
        }
        for col in ("n_steps", "n_ingredients")
    }


def clean_recipes(df: pl.DataFrame) -> tuple[pl.DataFrame, dict]:
    """Clean the raw recipes. Returns the table and a summary of what was removed."""
    summary: dict = {"raw_rows": df.height}
    df = df.unique(subset=["id"], keep="first", maintain_order=True)
    summary["duplicates_removed"] = summary["raw_rows"] - df.height

    before = df.height
    df = df.filter(pl.col("minutes").is_between(MINUTES_MIN, MINUTES_MAX))
    summary["minutes_out_of_bounds_removed"] = before - df.height

    thresholds = compute_thresholds(df)
    summary["thresholds"] = thresholds
    before = df.height
    df = df.filter(pl.col(col).is_between(bounds["min"], bounds["max"]) for col, bounds in thresholds.items())
    summary["steps_or_ingredients_out_of_bounds_removed"] = before - df.height

    df = df.with_columns(pl.col("submitted").str.to_date("%Y-%m-%d", strict=False))
    df = df.drop_nulls(subset=["submitted", "name"])
    df = df.with_columns(_parse_list_column(c) for c in ("tags", "ingredients", "steps"))
    df = _extract_nutrition_fields(df)
    df = df.filter(pl.col("calories").is_not_null() & (pl.col("n_ingredients") > 0))
    summary["rows_kept"] = df.height
    return df, summary


def enrich_recipes(df: pl.DataFrame) -> pl.DataFrame:
    """Add the calendar columns and the complexity score.

    Complexity score: ln(1 + minutes) + n_steps + 0.5 * n_ingredients.
    """
    return add_calendar_features(df, date_col="submitted").with_columns(
        (pl.col("minutes").log1p() + pl.col("n_steps") + pl.col("n_ingredients") * 0.5).alias(
            "complexity_score"
        ),
    )


def clean_and_enrich_interactions(df: pl.DataFrame) -> pl.DataFrame:
    """Keep dated ratings from 1 to 5 (0 means a comment without a rating), without exact duplicates."""
    df = df.filter(pl.col("rating").is_between(1, 5) & pl.col("date").is_not_null())
    return add_calendar_features(df.unique(maintain_order=True))


def read_raw_recipes(path: Path) -> pl.DataFrame:
    """Read ``RAW_recipes.csv`` with a fixed schema."""
    return pl.read_csv(path, schema=RECIPE_SCHEMA)


def read_raw_interactions(path: Path) -> pl.DataFrame:
    """Read a ratings file; only the columns needed by the analysis are kept."""
    df = pl.read_csv(path, columns=["user_id", "recipe_id", "date", "rating"], infer_schema=False)
    return df.with_columns(
        pl.col("user_id", "recipe_id").cast(pl.Int64),
        pl.col("date").str.to_date("%Y-%m-%d", strict=False),
        pl.col("rating").cast(pl.Float64),
    )


def _sha256(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def _is_synthetic(sources: tuple[Path, ...], marker: Path) -> bool:
    """True if the sources come from the generator; error if the marker describes other files."""
    if not marker.is_file():
        return False
    expected = json.loads(marker.read_text(encoding="utf-8"))["sha256"]
    if any(expected.get(s.name) != _sha256(s) for s in sources):
        raise ValueError(f"{marker} does not match the files in the folder: remove one or the other")
    return True


def prepare(folder: Path, ratings: str = config.RAW_RATINGS) -> dict:
    """Write both Parquet files and the manifest into ``folder``. Returns the manifest."""
    recipe_source, rating_source = folder / config.RAW_RECIPES, folder / ratings
    for source in (recipe_source, rating_source):
        if not source.is_file():
            raise FileNotFoundError(f"Raw file not found: {source}")

    synthetic = _is_synthetic((recipe_source, rating_source), folder / config.SYNTHETIC_MARKER)

    recipes, summary = clean_recipes(read_raw_recipes(recipe_source))
    recipes = enrich_recipes(recipes).sort("id")
    raw_ratings = read_raw_interactions(rating_source)
    interactions = clean_and_enrich_interactions(raw_ratings).sort("date", "user_id", "recipe_id", "rating")
    recipes.write_parquet(folder / config.PREPARED_RECIPES)
    interactions.write_parquet(folder / config.PREPARED_RATINGS)

    manifest = {
        "prepared_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "synthetic": synthetic,
        "weekend_definition": "Saturday and Sunday",
        "sources": {s.name: _sha256(s) for s in (recipe_source, rating_source)},
        "rating_source": ratings,
        "recipes": summary,
        "ratings": {"raw_rows": raw_ratings.height, "rows_kept": interactions.height},
        "outputs": {
            name: _sha256(folder / name) for name in (config.PREPARED_RECIPES, config.PREPARED_RATINGS)
        },
    }
    text = json.dumps(manifest, ensure_ascii=False, indent=2)
    (folder / config.MANIFEST).write_text(text + "\n", encoding="utf-8")
    return manifest


def main() -> None:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(description="Prepare the Food.com data for the application.")
    parser.add_argument(
        "--data-dir", type=Path, default=None, help="data folder (default: $DATA_DIR, or data/)"
    )
    parser.add_argument(
        "--interactions",
        default=config.RAW_RATINGS,
        help="ratings file to use (default: %(default)s; full set: RAW_interactions.csv)",
    )
    args = parser.parse_args()
    folder = args.data_dir or config.data_dir()
    try:
        manifest = prepare(folder, args.interactions)
    except (FileNotFoundError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
