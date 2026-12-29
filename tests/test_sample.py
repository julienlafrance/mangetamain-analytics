"""Sample generator: seed, schema and protection of real data."""

import csv
import json
import subprocess
import sys

import pytest

from mangetamain_analytics.data import config
from mangetamain_analytics.data.preparation import RECIPE_SCHEMA
from mangetamain_analytics.data.sample import FIRST_ID, N_RATINGS, N_RECIPES, make_sample


def read_rows(folder, name):
    with (folder / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_schema_sizes_and_identifiers(with_effects):
    recipes, ratings = (read_rows(with_effects, n) for n in (config.RAW_RECIPES, config.RAW_RATINGS))
    assert list(recipes[0]) == list(RECIPE_SCHEMA)
    assert (len(recipes), len(ratings)) == (N_RECIPES, N_RATINGS)
    # Kaggle identifiers stop at 537,716: none can coincide.
    assert min(int(r["id"]) for r in recipes) == FIRST_ID


def test_same_seed_same_files(tmp_path):
    digests = [make_sample(tmp_path / n, seed=s)["sha256"] for n, s in (("a", 1), ("b", 1), ("c", 2))]
    assert digests[0] == digests[1] != digests[2]


def test_does_not_overwrite_real_data(tmp_path):
    file = tmp_path / config.RAW_RECIPES
    file.write_text("visitor data", encoding="utf-8")
    with pytest.raises(FileExistsError):
        make_sample(tmp_path)
    assert file.read_text(encoding="utf-8") == "visitor data"


def test_commands_run_from_the_shell(tmp_path):
    """Both commands behind ``make demo``, and the negative control option."""
    for module, options in (("sample", ["--no-effects"]), ("sample", []), ("preparation", [])):
        command = [sys.executable, "-m", f"mangetamain_analytics.data.{module}", *options]
        subprocess.run([*command, "--data-dir", str(tmp_path)], check=True, capture_output=True)
        if options:
            marker = json.loads((tmp_path / config.SYNTHETIC_MARKER).read_text(encoding="utf-8"))
            assert marker["effects"]["peak_year"] is None
    manifest = json.loads((tmp_path / config.MANIFEST).read_text(encoding="utf-8"))
    assert manifest["synthetic"] is True
