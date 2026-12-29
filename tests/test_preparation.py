"""Data preparation: expected values written by hand, or recounted without the project's code."""

import csv
import datetime as dt
import json
import math
import shutil

import polars as pl
import pytest

from mangetamain_analytics.data import config, loaders
from mangetamain_analytics.data.features import add_calendar_features
from mangetamain_analytics.data.preparation import (
    RECIPE_SCHEMA,
    clean_and_enrich_interactions,
    clean_recipes,
    enrich_recipes,
    prepare,
)
from mangetamain_analytics.exceptions import DataLoadError


def recipes(*changes: dict) -> pl.DataFrame:
    """Raw table: one ordinary recipe per dictionary of changes."""
    base = {
        "name": "soup",
        "minutes": 30,
        "contributor_id": 1,
        "submitted": "2007-01-01",
        "tags": "['easy']",
        "nutrition": "[100.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0]",
        "n_steps": 5,
        "steps": "['mix', 'serve']",
        "description": "abc",
        "ingredients": "['salt', 'water', 'rice', 'oil']",
        "n_ingredients": 4,
    }
    rows = [{"id": i, **base, **m} for i, m in enumerate(changes)]
    return pl.DataFrame(rows, schema=RECIPE_SCHEMA)


def test_weekend_is_saturday_and_sunday():
    """Regression: Friday was counted as weekend for a long time."""
    weekday = [dt.date(2007, 1, 1) + dt.timedelta(days=i) for i in range(7)]  # Monday to Sunday
    df = add_calendar_features(pl.DataFrame({"date": weekday}))
    assert df["weekday"].to_list() == [1, 2, 3, 4, 5, 6, 7]
    assert df["is_weekend"].to_list() == [0, 0, 0, 0, 0, 1, 1]


def test_season_of_each_month():
    df = add_calendar_features(pl.DataFrame({"date": [dt.date(2007, m, 1) for m in range(1, 13)]}))
    assert df["season"].to_list() == (
        ["Winter"] * 2 + ["Spring"] * 3 + ["Summer"] * 3 + ["Autumn"] * 3 + ["Winter"]
    )


def test_cleaning_removes_exactly_the_invalid_rows():
    raw = recipes(
        *[{}] * 60,
        {"minutes": 0},
        {"minutes": 1},
        {"minutes": 180},
        {"minutes": 181},
        {"name": None},
        {"submitted": "not a date"},
        {"nutrition": "[-1.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0]"},
        {"n_steps": 90},
        {"n_ingredients": 40},
    )
    raw = pl.concat([raw, raw.head(1)])  # duplicate identifier
    clean, summary = clean_recipes(raw)
    assert sorted(clean["id"]) == [*range(60), 61, 62]
    assert summary["duplicates_removed"] == 1
    assert summary["minutes_out_of_bounds_removed"] == 2
    assert summary["steps_or_ingredients_out_of_bounds_removed"] == 2


def test_lists_with_comma_and_apostrophe():
    clean, _ = clean_recipes(
        recipes({"ingredients": """["baker's yeast", 'lemon, juice of', 'salt']""", "n_ingredients": 3})
    )
    assert clean["ingredients"].to_list() == [["baker's yeast", "lemon, juice of", "salt"]]


def test_derived_columns():
    clean, _ = clean_recipes(recipes({}))
    line = enrich_recipes(clean).row(0, named=True)
    assert [line[c] for c in ("calories", "total_fat_pct", "sugar_pct", "sodium_pct")] == [100, 1, 2, 3]
    assert [line[c] for c in ("protein_pct", "sat_fat_pct", "carb_pct")] == [4, 5, 6]
    assert line["complexity_score"] == pytest.approx(math.log(31) + 5 + 2)


def test_zero_undated_and_duplicate_ratings_are_dropped():
    day = dt.date(2007, 1, 6)
    raw = pl.DataFrame(
        {
            "user_id": [1, 1, 2, 3, 4],
            "recipe_id": [9] * 5,
            "date": [day, day, day, None, day],
            "rating": [5.0, 5.0, 0.0, 4.0, 3.0],
        }
    )
    clean = clean_and_enrich_interactions(raw)
    assert clean.select("user_id", "rating", "is_weekend").rows() == [(1, 5.0, 1), (4, 3.0, 1)]


def test_weekend_flag_of_the_whole_sample(with_effects):
    """The day is recomputed with ``datetime`` (Monday = 0), not with polars."""
    for file, column in ((config.PREPARED_RECIPES, "submitted"), (config.PREPARED_RATINGS, "date")):
        df = pl.read_parquet(with_effects / file)
        days = {d.weekday() for d in df.filter(pl.col("is_weekend") == 1)[column]}
        assert days == {5, 6}
        days = {d.weekday() for d in df.filter(pl.col("is_weekend") == 0)[column]}
        assert days == {0, 1, 2, 3, 4}


def test_row_counts_match_a_recount_of_the_csv(with_effects):
    """Recount with the ``csv`` module only: same row counts as the prepared files."""
    manifest = json.loads((with_effects / config.MANIFEST).read_text(encoding="utf-8"))
    thresholds = manifest["recipes"]["thresholds"]
    with (with_effects / config.RAW_RECIPES).open(encoding="utf-8", newline="") as f:
        expected = sum(
            1 <= int(r["minutes"]) <= 180
            and r["name"] != ""
            and all(s["min"] <= int(r[c]) <= s["max"] for c, s in thresholds.items())
            for r in csv.DictReader(f)
        )
    with (with_effects / config.RAW_RATINGS).open(encoding="utf-8", newline="") as f:
        ratings = {tuple(r.values()) for r in csv.DictReader(f) if r["rating"] != "0"}
    assert loaders.load_recipes_clean(with_effects).height == expected
    assert loaders.load_clean_interactions(with_effects).height == len(ratings)


def test_preparation_is_repeatable_and_dated(with_effects, tmp_path):
    for name in (config.RAW_RECIPES, config.RAW_RATINGS, config.SYNTHETIC_MARKER):
        shutil.copy(with_effects / name, tmp_path)
    replayed = prepare(tmp_path)
    first = json.loads((with_effects / config.MANIFEST).read_text(encoding="utf-8"))
    assert replayed["outputs"] == first["outputs"]
    assert dt.datetime.fromisoformat(replayed["prepared_at"]).tzinfo is not None


def test_stale_prepared_file_is_rejected(with_effects, tmp_path):
    """A Parquet file that counts Friday as weekend must be rejected when loaded."""
    path = tmp_path / config.PREPARED_RECIPES
    df = pl.read_parquet(with_effects / config.PREPARED_RECIPES)
    df.with_columns((pl.col("weekday") >= 5).cast(pl.Int8).alias("is_weekend")).write_parquet(path)
    with pytest.raises(DataLoadError, match="wrong weekend flag"):
        loaders.load_recipes_clean(tmp_path)


def test_missing_file(tmp_path):
    with pytest.raises(DataLoadError, match="file not found"):
        loaders.load_recipes_clean(tmp_path)


def test_synthetic_marker_on_other_data(with_effects, tmp_path):
    """Files replaced afterwards must not keep the "synthetic" label."""
    for name in (config.RAW_RECIPES, config.RAW_RATINGS, config.SYNTHETIC_MARKER):
        shutil.copy(with_effects / name, tmp_path)
    with (tmp_path / config.RAW_RATINGS).open("a", encoding="utf-8") as f:
        f.write("1,1,2007-01-01,5\n")
    with pytest.raises(ValueError, match="does not match"):
        prepare(tmp_path)
