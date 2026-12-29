"""Figures of the seasonality page."""

import numpy as np
import plotly.graph_objects as go
import polars as pl

from mangetamain_analytics.analysis.seasons import SEASONS, SeasonalTerms, z_scores
from mangetamain_analytics.charts.common import (
    AT_THE_FOOT,
    GREY,
    SEASON_COLORS,
    WHITE,
    add,
    bar,
    finish,
    heatmap,
    label_axes,
    line,
    panels,
)
from mangetamain_analytics.utils.formatting import format_rate
from mangetamain_analytics.utils.i18n_helper import t

COLORS = [SEASON_COLORS[season] for season in SEASONS]
FREQUENCY_SCALE = [[0, "#D3D3D3"], [0.3, "#FFEB3B"], [0.6, "#9CCC65"], [1, "#2E7D32"]]


def volume(seasons: pl.DataFrame) -> go.Figure:
    """Recipes per calendar day in each season, and share of the total."""
    fig = panels(
        1,
        2,
        (t("recipes_per_season_title"), t("seasonal_split")),
        specs=[[{"type": "bar"}, {"type": "pie"}]],
        horizontal_spacing=0.15,
    )
    hover = f"<b>%{{x}}</b><br>{t('recipes_per_season_title')}: %{{y:.2f}}<extra></extra>"
    text = [format_rate(rate) for rate in seasons["per_day"]]
    add(fig, 1, 1, season_bars(seasons, "per_day", text, hovertemplate=hover))
    pie = go.Pie(
        labels=seasons["season"],
        values=seasons["recipes"],
        marker={"colors": COLORS},
        textinfo="label+percent",
        textfont={"size": 12},
        hovertemplate=f"<b>%{{label}}</b><br>{t('recipes')}: %{{value:,}} (%{{percent}})<extra></extra>",
    )
    add(fig, 1, 2, pie)
    label_axes(fig, 1, 1, t("axis_season"), t("recipes_per_season_title"))
    return finish(fig, 1, 2, height=600, showlegend=False)


def duration(seasons: pl.DataFrame, minutes: dict[str, pl.Series]) -> go.Figure:
    """Mean, median and quartiles, and distribution of the preparation times."""
    titles = (t("avg_duration_season_iqr"), t("duration_boxplot"))
    fig = panels(1, 2, titles)
    text = [f"{mean:.1f} min" for mean in seasons["minutes"]]
    hover = t("hover_mean_minutes", category="seasonality")
    means = season_bars(
        seasons, "minutes", text, name=t("label_average"), hovertemplate=hover, showlegend=None, **AT_THE_FOOT
    )
    medians = line(
        seasons["season"],
        seasons["minutes_median"],
        WHITE,
        dash="dash",
        mode="lines+markers",
        marker={"size": 8, "color": WHITE},
        name=t("label_median"),
        hovertemplate=t("hover_median_minutes", category="seasonality"),
    )
    add(fig, 1, 1, means, medians)
    for season, low, high in seasons.select("season", "minutes_low", "minutes_high").iter_rows():
        hover = (
            f"<b>{season}</b><br>IQR: {high - low:.1f} min<br>"
            f"Q25: {low:.1f}<br>Q75: {high:.1f}<extra></extra>"
        )
        interval = line([season, season], [low, high], GREY, 3, showlegend=False, hovertemplate=hover)
        add(fig, 1, 1, interval)
    for season in SEASONS:
        box = go.Box(
            y=minutes[season],
            name=season,
            marker={"color": SEASON_COLORS[season]},
            boxmean=False,
            showlegend=False,
            hovertemplate=f"<b>{season}</b><br>%{{y:.1f}} min<extra></extra>",
        )
        add(fig, 1, 2, box)
    for col in (1, 2):
        label_axes(fig, 1, col, t("axis_season"), t("axis_minutes"))
    legend = {"orientation": "h", "yanchor": "bottom", "y": 1.07, "xanchor": "left", "x": 0}
    return finish(fig, 1, 2, height=600, showlegend=True, legend=legend)


def complexity(seasons: pl.DataFrame) -> go.Figure:
    """Complexity score, steps and ingredients of each season."""
    score, n_steps, n_ingredients = (
        t("complexity_score_label"),
        t("number_of_steps"),
        t("number_of_ingredients"),
    )
    measures = [
        ("complexity_score", "Score", 2, t("hover_complexity", category="seasonality")),
        ("n_steps", t("steps_short"), 1, f"<b>%{{x}}</b><br>{n_steps}: %{{y:.1f}}<extra></extra>"),
        ("n_ingredients", t("ingredients_short"), 1, t("hover_ingredients", category="seasonality")),
    ]
    titles = (score, n_steps, n_ingredients)
    fig = panels(1, 3, titles)
    for col, (measure, label, decimals, hover) in enumerate(measures, start=1):
        text = [f"{mean:.{decimals}f}" for mean in seasons[measure]]
        add(fig, 1, col, season_bars(seasons, measure, text, name=t("label_average"), hovertemplate=hover))
        label_axes(fig, 1, col, t("axis_season"), label)
    return finish(fig, 1, 3, height=500, showlegend=False)


def nutrition(seasons: pl.DataFrame, nutrients: dict[str, str]) -> go.Figure:
    """Z-scores of the nutrients; ``nutrients`` maps each measure to its label."""
    scores = z_scores(seasons, list(nutrients)).select(list(nutrients)).to_numpy().T
    fig = heatmap(
        scores,
        SEASONS,
        list(nutrients.values()),
        np.round(scores, 2),
        title=t("nutrition_profile_normalized"),
        scale="RdYlGn_r",
        scale_title=t("zscore_axis"),
        axes=(t("axis_season"), t("nutrients")),
        texttemplate="%{text}",
        textfont={"size": 12},
        hovertemplate=f"<b>%{{y}}</b><br>{t('axis_season')}: %{{x}}<br>Z-score: %{{z:.2f}}<extra></extra>",
    )
    return fig.update_layout(height=500)


def seasonal_terms(result: SeasonalTerms, column: str) -> go.Figure:
    """Frequency of the most variable ingredients or tags in each season."""
    shares = result.top.select(SEASONS).to_numpy()
    fig = heatmap(
        shares,
        SEASONS,
        result.top["term"].to_list(),
        np.round(shares, 1),
        title=t(f"{column}_variability", category="seasonality"),
        scale=FREQUENCY_SCALE,
        scale_title=t("seasonal_usage"),
        axes=(t("axis_season"), t(f"{column}_axis", category="seasonality")),
        texttemplate="%{text}%",
        textfont={"size": 10},
        hovertemplate=t("hover_season_freq", category="seasonality"),
    )
    return fig.update_layout(height=700)


def season_bars(seasons: pl.DataFrame, measure: str, text: list[str], **options) -> go.Bar:
    """One bar per season, in the season colours."""
    marker = {"opacity": 0.85}
    return bar(seasons["season"], seasons[measure], COLORS, text, marker=marker, **options)
