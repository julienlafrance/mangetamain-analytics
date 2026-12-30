"""The effects written into the sample must show on screen; without them, gaps must stay within limits.

Values are read from the charts and metrics of the running application. Expected values come from
``EFFECTS``, or from a recount of the raw CSV that does not use the project's code.
"""

import csv
import datetime as dt
import json
from collections import Counter

import numpy as np
import pytest

from conftest import bars, charts, metrics, open_page
from mangetamain_analytics.data import config
from mangetamain_analytics.data.sample import EFFECTS

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def number(text: str) -> float:
    """Number at the start of a displayed value such as ``+88.6%`` or ``-0.7777 min/year``."""
    return float(text.split()[0].rstrip("%").replace(",", "").replace("±", ""))


# Weekend


def test_volume_per_day_matches_a_recount_of_the_csv(with_effects):
    manifest = json.loads((with_effects / config.MANIFEST).read_text(encoding="utf-8"))
    thresholds = manifest["recipes"]["thresholds"]
    with (with_effects / config.RAW_RECIPES).open(encoding="utf-8", newline="") as f:
        posted = [
            dt.date.fromisoformat(r["submitted"])
            for r in csv.DictReader(f)
            if 1 <= int(r["minutes"]) <= 180
            and r["name"]
            and all(s["min"] <= int(r[c]) <= s["max"] for c, s in thresholds.items())
        ]
    expected = Counter(DAYS[day.weekday()] for day in posted)
    app = open_page(with_effects, "weekend")
    first, last = min(posted), max(posted)
    calendar = Counter(DAYS[(first + dt.timedelta(i)).weekday()] for i in range((last - first).days + 1))
    assert bars(charts(app)[0][1]) == pytest.approx({day: expected[day] / calendar[day] for day in DAYS})
    weekday, weekend = (
        sum(expected[day] for day in days) / sum(calendar[day] for day in days)
        for days in (DAYS[:5], DAYS[5:])
    )
    shown = metrics(app)
    assert number(shown["Weekday (recipes/day)"]) == pytest.approx(weekday, abs=0.0051)
    assert number(shown["Weekend (recipes/day)"]) == pytest.approx(weekend, abs=0.0051)
    assert number(shown["Weekend against weekday"]) == pytest.approx((weekend / weekday - 1) * 100, abs=0.05)


def test_gap_of_each_day(with_effects, without_effects):
    weights = EFFECTS["weekday_weights"]
    mean = sum(weights) / 7
    gaps = bars(charts(open_page(with_effects, "weekend"))[0][2])
    assert max(gaps, key=gaps.get) == "Mon"
    assert min(gaps, key=gaps.get) == "Sat"
    for day, weight in zip(DAYS, weights, strict=True):
        assert gaps[day] == pytest.approx((weight / mean - 1) * 100, abs=15)
    control = bars(charts(open_page(without_effects, "weekend"))[0][2])
    assert max(abs(gap) for gap in control.values()) < 15


def test_weekend_ingredient_and_tag(with_effects, without_effects):
    traces = charts(open_page(with_effects, "weekend"))
    assert bars(traces[4][0])[EFFECTS["weekend_ingredient"]] == pytest.approx(25, abs=7)
    assert bars(traces[5][0])[EFFECTS["weekend_tag"]] == pytest.approx(26, abs=7)
    for trace in charts(open_page(without_effects, "weekend"))[4:]:
        assert max(abs(gap) for gap in bars(trace[0]).values()) < 8


# Seasons


def test_volume_by_season(with_effects, without_effects):
    """The weights are relative numbers of recipes per calendar day, as in the chart."""
    weights = EFFECTS["season_weights"]
    shown = bars(charts(open_page(with_effects, "seasonality"))[0][0])
    assert max(shown, key=shown.get) == "Spring"
    for season, weight in weights.items():
        assert shown[season] / shown["Winter"] == pytest.approx(weight / weights["Winter"], abs=0.1)
    control = bars(charts(open_page(without_effects, "seasonality"))[0][0])
    assert max(control.values()) / min(control.values()) < 1.15


def test_duration_and_calories_by_season(with_effects, without_effects):
    shown = metrics(open_page(with_effects, "seasonality"))
    assert "Autumn (max)" in shown
    assert "Summer (min)" in shown
    assert number(shown["Max-min range"]) == pytest.approx(12, abs=2.5)
    assert number(shown["Calorie range"]) == pytest.approx(120, abs=20)
    control = metrics(open_page(without_effects, "seasonality"))
    assert number(control["Max-min range"]) < 2.5
    assert number(control["Calorie range"]) < 20


def test_most_seasonal_terms(with_effects, without_effects):
    ingredients, tags = (chart[0] for chart in charts(open_page(with_effects, "seasonality"))[4:6])
    assert ingredients["y"][0] == EFFECTS["autumn_ingredient"]
    assert tags["y"][0] == EFFECTS["summer_tag"]
    for trace, season in ((ingredients, "Autumn"), (tags, "Summer")):
        assert trace["x"][trace["z"][0].index(max(trace["z"][0]))] == season
        assert max(trace["z"][0]) == pytest.approx(30, abs=6)
    for chart in charts(open_page(without_effects, "seasonality"))[4:6]:
        assert all(max(line) - min(line) < 10 for line in chart[0]["z"])


# Trends


def test_peak_year(with_effects, without_effects):
    volumes = bars(charts(open_page(with_effects, "trends"))[0][0])
    assert abs(int(max(volumes, key=volumes.get)) - EFFECTS["peak_year"]) <= 2
    assert max(volumes.values()) > 2.5 * min(volumes.values())
    control = bars(charts(open_page(without_effects, "trends"))[0][0])
    assert max(control.values()) < 1.5 * min(control.values())


def test_duration_slope(with_effects, without_effects):
    slope = number(metrics(open_page(with_effects, "trends"))["Slope of the average"])
    assert slope == pytest.approx(EFFECTS["minutes_slope_per_year"], abs=0.2)
    assert abs(number(metrics(open_page(without_effects, "trends"))["Slope of the average"])) < 0.2


def test_slope_is_weighted_by_volume(with_effects):
    """Slope recomputed by hand (weighted least squares) from the displayed points."""
    app = open_page(with_effects, "trends")
    volume, duration = charts(app)[0][0], charts(app)[1][2]
    w, x, y = (np.array(v, dtype=float) for v in (volume["y"], duration["x"], duration["y"]))
    dx, dy = x - np.average(x, weights=w), y - np.average(y, weights=w)
    slope = np.sum(w * dx * dy) / np.sum(w * dx**2)
    assert number(metrics(app)["Slope of the average"]) == pytest.approx(slope, abs=1e-4)


def test_rising_and_falling_ingredients(with_effects, without_effects):
    _, _, increases, decreases, *_ = charts(open_page(with_effects, "trends"))[4]
    assert increases["y"][0] == EFFECTS["rising_ingredient"]
    assert decreases["y"][0] == EFFECTS["falling_ingredient"]
    assert increases["x"][0] == pytest.approx(0.025 * 19, abs=0.15)
    _, _, increases, decreases, *_ = charts(open_page(without_effects, "trends"))[4]
    assert max(map(abs, increases["x"] + decreases["x"])) < 0.2


# Ratings


def test_summer_ratings_are_higher(with_effects, without_effects):
    shown = metrics(open_page(with_effects, "ratings"))
    assert shown["Highest average"].startswith("Summer")
    # +0.15 probability of a "5" instead of a rating averaging 3.52: a gap of 0.15 * 1.48.
    assert number(shown["Gap between seasons"]) == pytest.approx(0.222, abs=0.05)
    assert float(metrics(open_page(without_effects, "ratings"))["Gap between seasons"]) < 0.05


def test_no_rating_trend_in_either_case(with_effects, without_effects):
    """No trend is written into the data: the slope per year must stay close to zero."""
    for folder in (with_effects, without_effects):
        slope = number(metrics(open_page(folder, "ratings"))["Slope (weighted)"])
        assert abs(slope) < 0.005
