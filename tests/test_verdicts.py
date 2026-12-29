"""The verdicts of the conclusions follow the data: tests recomputed here, and the year range."""

import json
import os
import shutil
from pathlib import Path
from unittest import mock

import polars as pl
import pytest
from scipy import stats
from streamlit.testing.v1 import AppTest

from conftest import MAIN, open_page
from mangetamain_analytics.data import config

DIFFERENCE, NO_DIFFERENCE = "significant difference", "no significant difference"


def as_real(folder: Path, target: Path) -> Path:
    """Copy of a prepared sample without its "synthetic" flag, so that the conclusions are shown."""
    target.mkdir()
    for name in (config.PREPARED_RECIPES, config.PREPARED_RATINGS):
        shutil.copy(folder / name, target)
    (target / config.MANIFEST).write_text(json.dumps({"synthetic": False}), encoding="utf-8")
    return target


@pytest.fixture(scope="module")
def shown_as_real(with_effects, without_effects, tmp_path_factory) -> list[Path]:
    root = tmp_path_factory.mktemp("real")
    return [as_real(with_effects, root / "effects"), as_real(without_effects, root / "control")]


def conclusions(folder: Path, page: str) -> list[str]:
    return [i.value for i in open_page(folder, page).main.info if "Statistical interpretation" in i.value]


def p_values(folder: Path) -> dict[tuple[str, int], float]:
    """p-values recomputed with scipy, by page and rank of the conclusion."""
    recipes = pl.read_parquet(folder / config.PREPARED_RECIPES)
    ratings = pl.read_parquet(folder / config.PREPARED_RATINGS)
    by_season = [[*g["minutes"]] for g in recipes.partition_by("season")]
    weekday, weekend = (recipes.filter(pl.col("weekday").is_in(d)) for d in ([1, 2, 3, 4, 5], [6, 7]))
    return {
        ("seasonality", 1): stats.kruskal(*by_season).pvalue,
        ("weekend", 1): stats.ttest_ind(weekday["minutes"], weekend["minutes"]).pvalue,
        ("weekend", 2): stats.ttest_ind(weekday["complexity_score"], weekend["complexity_score"]).pvalue,
        ("ratings", 4): stats.kruskal(*([*g["rating"]] for g in ratings.partition_by("season"))).pvalue,
    }


def test_verdict_follows_the_p_value(shown_as_real):
    seen = set()
    for folder in shown_as_real:
        for (page, rank), p_value in p_values(folder).items():
            text = conclusions(folder, page)[rank]
            assert (NO_DIFFERENCE in text) == (p_value >= 0.05), (page, rank, p_value)
            assert DIFFERENCE in text
            seen.add(p_value < 0.05)
    assert seen == {True, False}  # guard: both verdicts were tested


def test_posting_rate_verdict(shown_as_real):
    """Weekday and season effects are written into the first sample, and absent from the second."""
    effects, control = shown_as_real
    for page in ("weekend", "seasonality"):
        assert NO_DIFFERENCE not in conclusions(effects, page)[0]
        assert NO_DIFFERENCE in conclusions(control, page)[0]


def move_sliders(folder: Path, years: tuple[int, int]) -> AppTest:
    """Trends page with both year ranges set to ``years``; a new session, since it is modified."""
    app = AppTest.from_file(str(MAIN), default_timeout=120)
    app.session_state["language"] = "en"
    with mock.patch.dict(os.environ, {"DATA_DIR": str(folder)}):
        app.run()
        for slider in app.main.slider:
            slider.set_value(years)
        return app.run()


def test_conclusion_follows_the_year_range(shown_as_real):
    """Regression: with a range ending at the peak, the text still said "then falls sharply"."""
    recipes = pl.read_parquet(shown_as_real[0] / config.PREPARED_RECIPES)
    counts = dict(recipes["year"].value_counts().iter_rows())
    app = move_sliders(shown_as_real[0], (2003, 2009))
    peak = max(range(2003, 2010), key=counts.get)
    text = next(i.value for i in app.main.info if "posted recipes goes" in i.value)
    assert f"From 2003 to 2009, the number of posted recipes goes from {counts[2003]:,} to" in text
    assert f"**{counts[peak]:,} in {peak}**" in text


@pytest.mark.parametrize("years", [(2007, 2007), (2006, 2007), (2005, 2007)])
def test_short_year_range_is_refused(shown_as_real, years):
    """Regression: one year raised an exception, and two gave a perfect fit with no p-value."""
    app = move_sliders(shown_as_real[0], years)
    assert [e.value for e in app.exception] == []
    assert sum("at least 5 years" in w.value for w in app.main.warning) == 2
    assert not any("nan " in i.value or "posted recipes goes" in i.value for i in app.main.info)
