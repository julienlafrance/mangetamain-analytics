"""Figures of the ratings page."""

import plotly.graph_objects as go
import polars as pl

from mangetamain_analytics.analysis.ratings import SEASONS, MonthlyStatistics, SeasonTests
from mangetamain_analytics.charts.common import (
    BLUE,
    DEEP_ORANGE,
    NO_LINE,
    ORANGE,
    SEASON_COLORS,
    WHITE,
    YELLOW,
    add,
    bar,
    finish,
    label_axes,
    line,
    panels,
)
from mangetamain_analytics.utils.color_theme import ColorTheme
from mangetamain_analytics.utils.formatting import format_p
from mangetamain_analytics.utils.i18n_helper import t

COLORS = [SEASON_COLORS[season] for season in SEASONS]


def weighting(months: pl.DataFrame, monthly: MonthlyStatistics) -> go.Figure:
    """Monthly volumes, weights, weighted ratings and variance."""
    shares = monthly.shares
    titles = (
        t("monthly_volumes", category="ratings"),
        t("weights_over_time", category="ratings"),
        t("ratings_by_volume", category="ratings"),
        t("rating_variance", category="ratings"),
    )
    # Wider gap: it also holds the colour bar of the third panel.
    fig = panels(2, 2, titles, horizontal_spacing=0.24)
    marker = {"color": ORANGE, "opacity": 0.7, "line": NO_LINE}
    add(fig, 1, 1, go.Histogram(x=months["ratings"], nbinsx=20, marker=marker, showlegend=False))
    weights_label = t("normalized_weights", category="ratings")
    points = {"mode": "lines+markers", "marker": {"size": 4}, "showlegend": True}
    add(fig, 1, 2, line(months["date"], shares, DEEP_ORANGE, name=weights_label, **points))
    colorbar = {
        "title": {"text": "Volume", "font": {"color": WHITE, "size": 12}},
        "tickfont": {"color": WHITE, "size": 10},
        "x": 0.385,
        "thickness": 15,
        "len": 0.35,
        "y": 0.23,
        "yanchor": "middle",
    }
    outline = {"color": WHITE, "width": 0.5}
    add(
        fig,
        2,
        1,
        bubbles(months["date"], months["mean"], shares * 2000, months["ratings"], colorbar, outline),
    )
    variances = [monthly.raw_spread**2, monthly.spread**2]
    names = [t("unweighted", category="ratings"), t("weighted", category="ratings")]
    marker = {"opacity": 0.8, "line": NO_LINE}
    text = [f"{variance:.4f}" for variance in variances]
    add(fig, 2, 2, bar(names, variances, [DEEP_ORANGE, ORANGE], text, marker=marker))
    frequency = t("log_frequency", category="ratings")
    label_axes(fig, 1, 1, t("ratings_count", category="ratings"), frequency)
    fig.update_yaxes(type="log", dtick="D2", row=1, col=1)
    label_axes(fig, 1, 2, "Date", weights_label)
    label_axes(fig, 2, 1, "Date", t("mean_rating_label", category="ratings"))
    label_axes(fig, 2, 2, y="Variance")
    title = t("weighting_impact", category="ratings")
    return finish(fig, 2, 2, height=900, showlegend=True, title_text=title, bargap=0)


def trend(months: pl.DataFrame, monthly: MonthlyStatistics) -> go.Figure:
    """Monthly rating, volume and dispersion, and rating against volume."""
    shares = monthly.shares
    slope = monthly.trend.slope * 12
    titles = (
        t("rating_trend", category="ratings"),
        t("rating_volume", category="ratings"),
        t("rating_stability", category="ratings"),
        t("volume_rating_correlation", category="ratings"),
    )
    fig = panels(2, 2, titles)
    points = {"mode": "lines+markers", "marker": {"size": 4}, "showlegend": True}
    fitted = {"dash": "dash", "showlegend": True}
    rating_label = t("mean_rating_label", category="ratings")
    name = t("legend_trend_per_year", category="ratings").format(value=slope)
    add(
        fig,
        1,
        1,
        line(months["date"], months["mean"], BLUE, name=rating_label, **points),
        line(months["date"], monthly.trend.fitted, DEEP_ORANGE, name=name, **fitted),
    )
    marker = {"size": shares * 1000, "color": ORANGE, "opacity": 0.7, "line": NO_LINE}
    volumes = go.Scatter(
        x=months["date"], y=months["ratings"], mode="markers", marker=marker, showlegend=False
    )
    add(fig, 1, 2, volumes)
    ends = [months["date"].min(), months["date"].max()]
    name = t("legend_weighted_std", category="ratings").format(value=monthly.spread)
    add(
        fig,
        2,
        1,
        line(months["date"], months["std"], YELLOW, name=t("legend_raw_std", category="ratings"), **points),
        line(ends, [monthly.spread] * 2, DEEP_ORANGE, name=name, **fitted),
    )
    colorbar = {"title": {"text": t("weight", category="ratings")}, "x": 1.0, "len": 0.4, "y": 0.25}
    name = t("legend_weighted_regression", category="ratings")
    add(
        fig,
        2,
        2,
        bubbles(months["ratings"], months["mean"], shares * 600, shares, colorbar),
        line(months["ratings"], monthly.volume_effect.fitted, DEEP_ORANGE, name=name, **fitted),
    )
    count = t("ratings_count", category="ratings")
    label_axes(fig, 1, 1, y=rating_label)
    label_axes(fig, 1, 2, y=count)
    label_axes(fig, 2, 1, "Date", t("std_dev", category="ratings"))
    label_axes(fig, 2, 2, count, rating_label)
    title = t("temporal_analysis_title", category="ratings").format(slope=slope)
    return finish(fig, 2, 2, height=900, showlegend=True, title_text=title)


def distribution(months: pl.DataFrame, monthly: MonthlyStatistics) -> go.Figure:
    """Monthly ratings around their mean, whole range then zoom, and rating against volume."""
    titles = (
        t("temporal_evolution_overview", category="ratings"),
        t("temporal_evolution_zoomed", category="ratings"),
        t("volume_rating_correlation_detailed", category="ratings"),
    )
    fig = panels(3, 1, titles, vertical_spacing=0.08)
    dates, mean, half_width = months["date"].to_list(), monthly.mean, monthly.ci_half_width
    rating_label = t("mean_rating_label", category="ratings")
    # The same curves twice: the whole range, then a zoom around the mean.
    for row, point_size, alpha, digits, trend_width in ((1, 4, 0.2, 3, 2), (2, 6, 0.3, 4, 3)):
        legend = {"showlegend": row == 1}
        points = {"mode": "lines+markers", "marker": {"size": point_size}}
        interval = go.Scatter(
            x=dates + dates[::-1],
            y=[mean + half_width] * len(dates) + [mean - half_width] * len(dates),
            fill="toself",
            fillcolor=ColorTheme.to_rgba(DEEP_ORANGE, alpha),
            line={"color": "rgba(255,255,255,0)"},
            name=f"{t('ci_95_label', category='ratings')} (±{half_width:.{digits}f})",
            **legend,
        )
        name = t("monthly_mean_rating", category="ratings")
        trend_name = t("legend_trend_per_year", category="ratings").format(value=monthly.trend.slope * 12)
        mean_name = t("legend_weighted_mean", category="ratings").format(value=mean)
        fitted = monthly.trend.fitted
        add(
            fig,
            row,
            1,
            line(dates, months["mean"], BLUE, name=name, **points, **legend),
            interval,
            line(dates, fitted, DEEP_ORANGE, trend_width, "dash", name=trend_name, **legend),
            line([dates[0], dates[-1]], [mean, mean], ORANGE, name=mean_name, **legend),
        )
        label_axes(fig, row, 1, y=rating_label)
    fig.update_yaxes(range=[mean - monthly.spread, mean + monthly.spread], row=2, col=1)

    shares = monthly.shares
    colorbar = {"title": {"text": "Volume"}, "x": 1.0, "len": 0.25, "y": 0.12}
    name = t("legend_weighted_corr", category="ratings").format(value=monthly.volume_correlation)
    fitted = monthly.volume_effect.fitted
    add(
        fig,
        3,
        1,
        bubbles(months["ratings"], months["mean"], shares * 1600, months["ratings"], colorbar),
        line(months["ratings"], fitted, DEEP_ORANGE, 3, "dash", name=name, showlegend=True),
    )
    label_axes(fig, 3, 1, t("monthly_ratings_count", category="ratings"), rating_label)
    title = t("detailed_analysis_confidence", category="ratings")
    return finish(fig, 3, 1, height=1200, showlegend=True, title_text=title)


def season_volumes(seasons: pl.DataFrame, variation: float, ratio: float) -> go.Figure:
    """Number of ratings and mean rating of each season."""
    titles = (t("ratings_by_season", category="ratings"), t("rating_stats_by_season", category="ratings"))
    fig = panels(1, 2, titles)
    rounded = seasons["mean"].round(4)
    add(fig, 1, 1, season_bars(seasons["ratings"] / 1000, thousands(seasons), 10))
    add(fig, 1, 2, season_bars(rounded, [f"{mean:.4f}" for mean in rounded], 10))
    label_axes(fig, 1, 1, y=t("thousands", category="ratings"))
    label_axes(fig, 1, 2, y=t("mean_rating_label", category="ratings"))
    title = t("seasonal_split_title", category="ratings").format(cv=variation, ratio=ratio)
    return finish(fig, 1, 2, height=500, showlegend=False, title_text=title)


def season_dashboard(seasons: pl.DataFrame, tests: SeasonTests) -> go.Figure:
    """Radar of the means, then mean, extreme ratings, dispersion and volume by season."""
    titles = (
        t("seasonal_radar", category="ratings"),
        t("mean_rating_by_season", category="ratings"),
        t("perfect_ratings", category="ratings"),
        t("negative_ratings", category="ratings"),
        t("rating_std_dev", category="ratings"),
        t("rating_volume", category="ratings"),
    )
    fig = panels(
        2,
        3,
        titles,
        specs=[[{"type": "scatterpolar"}, {}, {}], [{}, {}, {}]],
        horizontal_spacing=0.15,  # the radar labels need room too
        vertical_spacing=0.15,
    )
    means = seasons["mean"].to_list()
    radar = go.Scatterpolar(
        r=[*means, means[0]],
        theta=[*SEASONS, SEASONS[0]],
        mode="lines+markers",
        fill="toself",
        line={"color": DEEP_ORANGE, "width": 3},
        marker={"size": 8},
        fillcolor=ColorTheme.to_rgba(DEEP_ORANGE, 0.25),
        showlegend=False,
    )
    add(fig, 1, 1, radar)
    fig.update_polars(
        bgcolor="rgba(0,0,0,0)", radialaxis={"range": padded_range(seasons["mean"], 2)}, row=1, col=1
    )
    # Row, column, measure, decimals, unit, axis label and axis range.
    measures = [
        (1, 2, "mean", 4, "", t("mean_rating_label", category="ratings"), padded_range(seasons["mean"])),
        (1, 3, "pct_5", 2, "%", t("pct_ratings_5", category="ratings"), padded_range(seasons["pct_5"])),
        (
            2,
            1,
            "pct_1_2",
            2,
            "%",
            t("pct_ratings_2_or_less", category="ratings"),
            [0, seasons["pct_1_2"].max() * 1.3],
        ),
        (2, 2, "std", 3, "", t("std_dev", category="ratings"), [0, seasons["std"].max() * 1.2]),
    ]
    for row, col, measure, decimals, unit, label, axis_range in measures:
        text = [f"{value:.{decimals}f}{unit}" for value in seasons[measure]]
        add(fig, row, col, season_bars(seasons[measure], text, 9))
        label_axes(fig, row, col, y=label)
        fig.update_yaxes(range=axis_range, row=row, col=col)
    add(fig, 2, 3, season_bars(seasons["ratings"] / 1000, thousands(seasons), 9))
    label_axes(fig, 2, 3, y=t("thousands", category="ratings"))
    title = t("seasonal_variations_title", category="ratings").format(
        p_anova=format_p(tests.anova_p), p_kruskal=format_p(tests.kruskal_p)
    )
    return finish(fig, 2, 3, height=900, showlegend=False, title_text=title)


def bubbles(x, y, sizes, colors, colorbar: dict, outline: dict = NO_LINE) -> go.Scatter:
    """Points whose size and colour follow the volume."""
    marker = {
        "size": sizes,
        "color": colors,
        "colorscale": "YlOrRd",
        "opacity": 0.7,
        "line": outline,
        "colorbar": colorbar,
    }
    return go.Scatter(x=x, y=y, mode="markers", marker=marker, showlegend=False)


def season_bars(values: pl.Series, text: list[str], size: int) -> go.Bar:
    """One bar per season, in the season colours."""
    return bar(SEASONS, values, COLORS, text, size, marker={"opacity": 0.8, "line": NO_LINE})


def thousands(seasons: pl.DataFrame) -> list[str]:
    """Rating volumes written in thousands."""
    return [f"{count // 1000}K" for count in seasons["ratings"]]


def padded_range(values: pl.Series, padding: float = 0.5) -> list[float]:
    """Axis range tightened around the values, padded by a share of their spread."""
    low, high = values.min(), values.max()
    return [low - padding * (high - low), high + padding * (high - low)]
