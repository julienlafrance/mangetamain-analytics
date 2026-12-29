"""Figures of the trends page."""

import numpy as np
import plotly.graph_objects as go
import polars as pl

from mangetamain_analytics.analysis.statistics import Regression
from mangetamain_analytics.analysis.trends import NormalityCheck, TermTrends
from mangetamain_analytics.charts.common import (
    BLUE,
    CYAN,
    DEEP_ORANGE,
    NO_LINE,
    ORANGE,
    SALMON,
    WHITE,
    YELLOW,
    add,
    band,
    bar,
    finish,
    label_axes,
    line,
    panels,
)
from mangetamain_analytics.utils import chart_theme
from mangetamain_analytics.utils.color_theme import ColorTheme
from mangetamain_analytics.utils.i18n_helper import t

# One colour per curve: the legend is the only way to tell them apart.
CURVE_COLORS = [ORANGE, YELLOW, BLUE, CYAN, SALMON]


def volume(years: pl.DataFrame, normality: NormalityCheck, show_values: bool) -> go.Figure:
    """Recipes per year, and Q-Q plot of the yearly volumes."""
    titles = (t("recipes_per_year", category="trends"), t("qq_plot_title", category="trends"))
    fig = panels(1, 2, titles)
    bars = bar(
        [str(year) for year in years["year"]],
        years["recipes"],
        ORANGE,
        [f"{count:,}" if show_values else "" for count in years["recipes"]],
        marker={"opacity": 0.85, "line": NO_LINE},
        hovertemplate=f"<b>{t('axis_year')} %{{x}}</b><br>{t('recipes')}: %{{y:,}}<extra></extra>",
    )
    points = go.Scatter(
        x=normality.theoretical,
        y=normality.observed,
        mode="markers",
        marker={"color": YELLOW, "size": 8, "opacity": 0.7, "line": {"width": 1, "color": WHITE}},
        name="Observations",
        hovertemplate=t("hover_qq", category="trends"),
    )
    ends = np.array([normality.theoretical.min(), normality.theoretical.max()])
    reference = line(
        ends,
        normality.slope * ends + normality.intercept,
        ColorTheme.ERROR,
        dash="dash",
        name=t("theoretical_line"),
        hoverinfo="skip",
    )
    add(fig, 1, 1, bars)
    add(fig, 1, 2, points, reference)
    label_axes(fig, 1, 1, t("axis_year"), t("number_of_recipes"))
    label_axes(
        fig,
        1,
        2,
        t("axis_theoretical_quantiles", category="trends"),
        t("axis_observed_quantiles", category="trends"),
    )
    return finish(fig, 1, 2, height=600, showlegend=False)


def terms(result: TermTrends, column: str, top_n: int, detailed: int) -> go.Figure:
    """Ranking, diversity and largest changes of the ingredients or tags."""
    years = {"n": top_n, "min_year": result.distinct["year"][0], "max_year": result.distinct["year"][-1]}
    titles = (
        t(f"{column}_most_frequent", category="trends").format(n=top_n),
        t(f"{column}_diversity_evolution", category="trends"),
        t(f"{column}_top_increases_short", category="trends").format(**years),
        t(f"{column}_top_decreases_short", category="trends").format(**years),
        t(f"{column}_top_increases", category="trends").format(n=detailed),
        t(f"{column}_top_decreases", category="trends").format(n=detailed),
    )
    # Wider gap: the legend on the right narrows the panels.
    fig = panels(3, 2, titles, horizontal_spacing=0.15)

    def ranking(values: pl.Series, names: pl.Series, color: str) -> go.Bar:
        marker = {"color": color, "opacity": 0.8}
        return go.Bar(x=values, y=names, orientation="h", marker=marker, showlegend=False)

    volumes = result.distinct["recipes"]
    marker = {"size": volumes / volumes.max() * 15, "color": YELLOW, "opacity": 0.6}
    points = {"mode": "lines+markers", "marker": marker, "showlegend": False}
    add(fig, 1, 1, ranking(result.top["occurrences"], result.top["term"], ORANGE))
    add(fig, 1, 2, line(result.distinct["year"], result.distinct["terms"], YELLOW, **points))
    changes = [
        (1, result.increases, ORANGE, CURVE_COLORS, "increases"),
        (2, result.decreases, DEEP_ORANGE, CURVE_COLORS, "decreases"),
    ]
    for col, ranked, color, _, _ in changes:
        add(fig, 2, col, ranking(ranked["change"], ranked["term"], color))
    for col, ranked, _, curve_colors, group in changes:
        for term, curve_color in zip(ranked["term"].head(detailed), curve_colors, strict=False):
            curve = result.shares.filter(pl.col("term") == term)
            options = {"mode": "lines+markers", "marker": {"size": 6}, "name": term, "legendgroup": group}
            add(fig, 3, col, line(curve["year"], curve["share"], curve_color, showlegend=True, **options))
        label_axes(fig, 2, col, t("change_in_frequency", category="trends"))
        label_axes(fig, 3, col, t("axis_year"), t("axis_frequency", category="trends"))
    label_axes(fig, 1, 1, t("axis_total_occurrences", category="trends"))
    fig.update_xaxes(separatethousands=True, row=1, col=1)
    label_axes(fig, 1, 2, t("axis_year"), t(f"axis_unique_{column}", category="trends"))
    return finish(fig, 3, 2, height=1200, showlegend=True)


def duration(
    years: pl.DataFrame, mean_fit: Regression, median_fit: Regression, interval_name: str, show_bubbles: bool
) -> go.Figure:
    """Mean and median durations with their regressions, over the dispersion band."""
    x, count = years["year"], years["recipes"]
    hover_year = f"<b>{t('axis_year')} %{{x}}</b><br>"
    curves = [
        (
            "minutes",
            t("label_average"),
            ORANGE,
            t("average_observed"),
            t("volume_average"),
            mean_fit,
            t("regression_mean", category="trends"),
            DEEP_ORANGE,
        ),
        (
            "minutes_median",
            t("label_median"),
            YELLOW,
            t("median_observed"),
            t("volume_median"),
            median_fit,
            t("regression_median", category="trends"),
            BLUE,
        ),
    ]
    fig = go.Figure(
        band(
            x,
            years["minutes_high"],
            years["minutes_low"],
            ORANGE,
            name=interval_name,
            hovertemplate=f"{hover_year}{interval_name}<extra></extra>",
        )
    )
    for measure, label, color, curve_name, bubble_name, fit, fit_name, fit_color in curves:
        hover = f"{hover_year}{label}: %{{y:.1f}} min<br>{t('recipes')}: %{{customdata:,}}<extra></extra>"
        shared = {"hovertemplate": hover, "customdata": count}
        fig.add_trace(line(x, years[measure], color, name=curve_name, opacity=0.8, **shared))
        if show_bubbles:
            sizes = count / count.max() * 35
            outline = {"color": WHITE, "width": 0.5}
            marker = {"color": color, "size": sizes, "opacity": 0.6, "line": outline}
            points = {"mode": "markers", "marker": marker, "name": bubble_name, "showlegend": False}
            fig.add_trace(go.Scatter(x=x, y=years[measure], **points, **shared))
        name = f"{fit_name} (R²={fit.r2:.3f})"
        hover = t("hover_year_regression", category="trends")
        fig.add_trace(
            line(x, fit.fitted, fit_color, 2.5, "dash", name=name, opacity=0.8, hovertemplate=hover)
        )

    unit = t("min_per_year", category="trends")
    title = (
        f"{t('duration_evolution_title', category='trends')}<br>"
        f"<sub>{t('label_average')}: {mean_fit.slope:+.4f} {unit} | "
        f"{t('label_median')}: {median_fit.slope:+.4f} {unit}</sub>"
    )
    chart_theme.apply_chart_theme(fig)
    return fig.update_layout(
        title={"text": title, "font": {"size": 16}, "x": 0.5, "xanchor": "center"},
        xaxis_title=t("axis_year"),
        yaxis_title=t("axis_minutes"),
        height=650,
        hovermode="closest",
    )


def regression_grid(
    years: pl.DataFrame,
    measures: list[tuple],
    fits: dict[str, Regression],
    shape: tuple[int, int],
    fit_color: str,
    height: int,
) -> go.Figure:
    """One panel per measure: observed values and weighted regression, slope in the title.

    ``measures`` holds ``(measure, title, axis label, colour)``.
    """
    rows, cols = shape
    slope, per_year = t("slope", category="trends"), t("per_year", category="trends")
    titles = [
        f"{title}<br>{slope}: {fits[m].slope:+.4f}{per_year} (p={fits[m].p_value:.2e})"
        for m, title, _, _ in measures
    ]
    fig = panels(rows, cols, titles)
    for i, (measure, _, label, color) in enumerate(measures):
        row, col, fit = i // cols + 1, i % cols + 1, fits[measure]
        legend = {"showlegend": i == 0}
        if measure == "complexity_score":
            spread = years[f"{measure}_std"]
            edges = years[measure] - spread, years[measure] + spread
            add(fig, row, col, *band(years["year"], *edges, color, name="±1 std", **legend))
        marker = {"size": years["recipes"] / years["recipes"].max() * 20, "color": color, "opacity": 0.6}
        observed = {"mode": "lines+markers", "marker": marker, "name": t("observed_trend")}
        name = f"{t('regression_wls', category='trends')} (R²={fit.r2:.3f})"
        add(
            fig,
            row,
            col,
            line(years["year"], years[measure], color, **observed, **legend),
            line(years["year"], fit.fitted, fit_color, dash="dash", name=name, **legend),
        )
        label_axes(fig, row, col, t("axis_year") if row == rows else None, label)
    return finish(fig, rows, cols, height, hovermode="x unified")
