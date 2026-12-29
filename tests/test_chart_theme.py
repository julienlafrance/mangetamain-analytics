"""The theme reaches every panel of a figure, and leaves no empty title."""

import pytest

from mangetamain_analytics.charts.common import panels
from mangetamain_analytics.utils import chart_theme
from mangetamain_analytics.utils.color_theme import ColorTheme


@pytest.fixture
def grid():
    """Two rows of three panels."""
    return panels(2, 3, [f"Panel {i}" for i in range(6)])


def test_every_panel_gets_the_same_axes(grid):
    """Regression: only the first two panels of a large figure were styled."""
    chart_theme.apply_subplot_theme(grid, num_rows=2, num_cols=3)
    axes = [*grid.select_xaxes(), *grid.select_yaxes()]
    assert len(axes) == 12
    assert {axis.gridcolor for axis in axes} == {axes[0].gridcolor} != {None}
    assert {axis.tickfont.color for axis in axes} == {ColorTheme.TEXT_PRIMARY}
    # Thousands are separated on the values, never on the years of the horizontal axis.
    assert all(axis.separatethousands for axis in grid.select_yaxes())
    assert not any(axis.separatethousands for axis in grid.select_xaxes())


def test_no_title_unless_asked(grid):
    """Regression: an empty title was displayed as "undefined" above the chart."""
    chart_theme.apply_chart_theme(grid)
    assert "title" not in grid.layout.to_plotly_json()
    chart_theme.apply_chart_theme(grid, title="Recipes")
    assert grid.layout.title.text == "Recipes"


def test_panels_are_far_enough_apart_for_axis_titles(grid):
    """Regression: the title of a vertical axis covered the panel on its left."""
    ends = sorted({axis.domain for axis in grid.select_xaxes()})
    assert all(right[0] - left[1] >= 0.1 for left, right in zip(ends, ends[1:], strict=False))
