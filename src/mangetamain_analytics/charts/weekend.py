"""Figures of the weekend page."""

import plotly.graph_objects as go
import polars as pl

from mangetamain_analytics.analysis.weekend import Comparison, DailyVolume, TermGaps
from mangetamain_analytics.charts.common import (
    AT_THE_FOOT,
    DEEP_ORANGE,
    ORANGE,
    SALMON,
    WHITE,
    YELLOW,
    add,
    bar,
    finish,
    gap_chart,
    label_axes,
    line,
    panels,
)
from mangetamain_analytics.utils.formatting import format_rate
from mangetamain_analytics.utils.i18n_helper import t

PERIODS = ["Weekday", "Weekend"]
PERIOD_COLORS = [YELLOW, ORANGE]


def daily_volume(volume: DailyVolume, days: pl.DataFrame) -> go.Figure:
    """Recipes per calendar day: weekday and weekend, each day of the week, and gap to the mean."""
    titles = (
        t("mean_volume_per_day", category="weekend"),
        t("seven_days", category="weekend"),
        t("deviation_from_average"),
    )
    fig = panels(1, 3, titles)
    per_day = [volume.weekday, volume.weekend]
    text = [format_rate(rate) for rate in per_day]
    add(fig, 1, 1, bar(PERIODS, per_day, PERIOD_COLORS, text, name=t("recipes_per_day", category="weekend")))
    colors = [ORANGE if day >= 6 else YELLOW for day in days["weekday"]]
    text = [format_rate(rate) for rate in days["per_day"]]
    name = t("recipes_per_day", category="weekend")
    add(fig, 1, 2, bar(days["label"], days["per_day"], colors, text, 11, name=name))
    fig.add_hline(
        y=volume.mean,
        line={"color": WHITE, "dash": "dash", "width": 2},
        annotation_text=t("global_mean", category="weekend").format(value=format_rate(volume.mean)),
        annotation_position="top right",
        annotation_align="right",
        row=1,
        col=2,
    )
    colors = [DEEP_ORANGE if gap > 0 else ORANGE for gap in days["gap_pct"]]
    text = [f"{gap:+.1f}%" for gap in days["gap_pct"]]
    gap_label = t("deviation_pct", category="weekend")
    add(fig, 1, 3, bar(days["label"], days["gap_pct"], colors, text, 11, name=gap_label))
    fig.add_hline(y=0, line={"color": WHITE, "width": 1.5}, row=1, col=3)
    label_axes(fig, 1, 1, t("axis_period"), t("recipes_per_day", category="weekend"))
    label_axes(fig, 1, 2, t("day_of_week", category="weekend"), t("recipes_per_day", category="weekend"))
    label_axes(fig, 1, 3, t("day_of_week", category="weekend"), gap_label)
    return finish(fig, 1, 3, height=500)


def duration(periods: pl.DataFrame, minutes: dict[int, pl.Series]) -> go.Figure:
    """Mean, median and quartiles, and distribution of the preparation times."""
    fig = panels(1, 2, (t("duration_by_period"), t("duration_boxplot")))
    text = [f"{mean:.1f} min" for mean in periods["minutes"]]
    means = bar(
        periods["period"],
        periods["minutes"],
        PERIOD_COLORS,
        text,
        name=t("label_average"),
        showlegend=True,
        **AT_THE_FOOT,
    )
    add(fig, 1, 1, means, medians(periods, "minutes", "circle"))
    for period, low, high in periods.select("period", "minutes_low", "minutes_high").iter_rows():
        point = {
            "mode": "markers",
            "marker": {"size": 6, "color": WHITE, "symbol": "circle"},
            "showlegend": False,
        }
        add(
            fig,
            1,
            1,
            line([period, period], [low, high], WHITE, 3, showlegend=False, hoverinfo="skip"),
            go.Scatter(x=[period], y=[low], hovertemplate=f"Q1: {low:.1f}", **point),
            go.Scatter(x=[period], y=[high], hovertemplate=f"Q3: {high:.1f}", **point),
        )
    for flag, (period, color) in enumerate(zip(PERIODS, PERIOD_COLORS, strict=True)):
        box = go.Box(
            y=minutes[flag],
            name=period,
            marker={"color": color},
            boxmean=False,
            showlegend=False,
            line={"width": 2},
        )
        add(fig, 1, 2, box)
    for col in (1, 2):
        label_axes(fig, 1, col, t("axis_period"), t("axis_minutes"))
    return finish(fig, 1, 2, height=500)


def complexity(periods: pl.DataFrame) -> go.Figure:
    """Complexity score, steps and ingredients of the two periods."""
    measures = [
        ("complexity_score", t("complexity_score_label"), 2),
        ("n_steps", t("number_of_steps"), 1),
        ("n_ingredients", t("number_of_ingredients"), 1),
    ]
    fig = panels(1, 3, [label for _, label, _ in measures])
    for col, (measure, label, decimals) in enumerate(measures, start=1):
        text = [f"{mean:.{decimals}f}" for mean in periods[measure]]
        means = bar(
            periods["period"], periods[measure], PERIOD_COLORS, text, name=t("label_average"), **AT_THE_FOOT
        )
        add(fig, 1, col, means, medians(periods, measure, "square"))
        label_axes(fig, 1, col, t("axis_period"), label)
    return finish(fig, 1, 3, height=500)


def nutrition(results: dict[str, Comparison]) -> go.Figure:
    """Gap of each nutrient, significant ones in stronger colours."""

    def color(result: Comparison) -> str:
        if result.significant:
            return DEEP_ORANGE if result.gap_pct < 0 else ORANGE
        return YELLOW if result.gap_pct < 0 else SALMON

    return gap_chart(
        list(results),
        [result.gap_pct for result in results.values()],
        [color(result) for result in results.values()],
        [f"{r.gap_pct:+.1f}%" + (" *" if r.significant else "") for r in results.values()],
        title=t("nutrition_chart_title", category="weekend"),
        axis=t("weekend_difference", category="weekend"),
        hover=f"<b>%{{y}}</b><br>{t('gap', category='weekend')}: %{{x:+.1f}}%<extra></extra>",
        size=12,
        zero_width=2,
        vertical_axis="",
    )


def term_gaps(result: TermGaps, column: str) -> go.Figure:
    """Largest gaps of the ingredients or tags."""
    gaps = result.largest()
    return gap_chart(
        gaps["term"],
        gaps["gap"],
        [ORANGE if gap < 0 else DEEP_ORANGE for gap in gaps["gap"]],
        [f"{gap:+.2f}" for gap in gaps["gap"]],
        title=t(f"top_{column}_title", category="weekend").format(n=gaps.height),
        axis="Δ Weekend - Weekday (pp)",
        hover=f"<b>%{{y}}</b><br>{t('gap', category='weekend')}: %{{x:+.2f}}pp<extra></extra>",
        size=11,
        zero_width=1.5,
    )


def medians(periods: pl.DataFrame, measure: str, symbol: str) -> go.Scatter:
    """Dashed line joining the medians of the two periods."""
    marker = {"size": 8, "color": WHITE, "symbol": symbol}
    options = {"mode": "lines+markers", "marker": marker, "name": t("label_median")}
    return line(periods["period"], periods[f"{measure}_median"], WHITE, dash="dash", **options)
