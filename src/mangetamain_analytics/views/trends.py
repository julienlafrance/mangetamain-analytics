"""Trends page: yearly evolution of the recipes, with regressions weighted by volume."""

from functools import partial

import polars as pl
import streamlit as st

from mangetamain_analytics.analysis import trends as analysis
from mangetamain_analytics.analysis.summary import summarise
from mangetamain_analytics.charts import trends as charts
from mangetamain_analytics.charts.common import BLUE, CYAN, DEEP_ORANGE, ORANGE, YELLOW
from mangetamain_analytics.data.cached_loaders import get_recipes_clean
from mangetamain_analytics.utils.formatting import format_p
from mangetamain_analytics.utils.i18n_helper import t
from mangetamain_analytics.views.layout import (
    complexity_definition,
    conclusion,
    metric_row,
    page_header,
    render_sections,
    show,
)


def render() -> None:
    """Render the trends page."""
    recipes = get_recipes_clean()
    years = summarise(recipes, "year")
    page_header(t("main_title", category="trends"), t("main_description", category="trends"))
    render_sections(
        [
            (t("volume_title", category="trends"), partial(volume, recipes)),
            (t("duration_title", category="trends"), partial(duration, recipes)),
            (t("complexity_title", category="trends"), partial(complexity, years)),
            (t("nutrition_title", category="trends"), partial(nutrition, years)),
            (t("ingredients_title", category="trends"), partial(terms, recipes, "ingredients")),
            (t("tags_title", category="trends"), partial(terms, recipes, "tags")),
        ]
    )


def year_slider(recipes: pl.DataFrame, key: str) -> pl.DataFrame | None:
    """Slider on the years; returns the recipes of the selected range, or None if it is too short."""
    first, last = recipes["year"].min(), recipes["year"].max()
    low, high = st.slider(t("year_range"), first, last, (first, last), key=key)
    selected = recipes.filter(pl.col("year").is_between(low, high))
    if selected["year"].n_unique() < analysis.MIN_YEARS:
        st.warning(t("too_few_years", category="trends").format(n=analysis.MIN_YEARS))
        return None
    return selected


def normality_text(normality: analysis.NormalityCheck) -> str:
    """How far the yearly volumes are from a normal distribution, in words."""
    texts = {
        "close": t("normality_close", category="trends"),
        "slightly_off": t("normality_slightly_off", category="trends"),
        "far": t("normality_far", category="trends"),
    }
    return texts[normality.level]


def volume(recipes: pl.DataFrame) -> None:
    """Number of recipes per year, with a normality check."""
    slider, _, options = st.columns(3)
    with slider:
        selected = year_slider(recipes, "volume_years")
    show_values = options.checkbox(t("show_values"), value=True)
    if selected is None:
        return

    years = analysis.yearly_volume(selected)
    counts = years["recipes"].to_numpy()
    normality = analysis.check_normality(counts)
    metric_row(
        (t("years"), years.height),
        (t("total_recipes"), f"{counts.sum():,}"),
        (t("average_per_year"), f"{counts.mean():,.0f}"),
    )

    show(charts.volume(years, normality, show_values))

    volume_details(analysis.describe(counts), normality)
    peak = years.sort("recipes").row(-1, named=True)
    first, last = years.row(0, named=True), years.row(-1, named=True)
    conclusion(
        t("volume_interpretation", category="trends").format(
            first_year=first["year"],
            n_first=first["recipes"],
            normality=normality_text(normality),
            peak_year=peak["year"],
            n_peak=peak["recipes"],
            last_year=last["year"],
            n_last=last["recipes"],
            r2=normality.r2,
        )
    )


def volume_details(found: dict[str, float], normality: analysis.NormalityCheck) -> None:
    """Folded statistics of the yearly volumes."""
    with st.expander(t("detailed_statistics")):
        pairs = [
            (("Min", f"{found['min']:,}"), ("Q1", f"{found['q1']:,.0f}")),
            ((t("label_median"), f"{found['median']:,.0f}"), (t("label_average"), f"{found['mean']:,.0f}")),
            (("Q3", f"{found['q3']:,.0f}"), ("Max", f"{found['max']:,}")),
            (
                (t("std_dev"), f"{found['std']:,.0f}"),
                (t("coef_variation", category="trends"), f"{found['variation']:.1f}%"),
            ),
        ]
        for column, pair in zip(st.columns(4), pairs, strict=True):
            for label, value in pair:
                column.metric(label, value)
        st.divider()
        r2 = t("stats_label_r2_normality", category="trends").format(value=normality.r2)
        st.markdown(f"{r2} ({normality_text(normality)})")


def duration(recipes: pl.DataFrame) -> None:
    """Preparation time per year: mean, median and dispersion."""
    slider, bubbles, interval = st.columns(3)
    with slider:
        selected = year_slider(recipes, "duration_years")
    show_bubbles = bubbles.checkbox(t("show_proportional_bubbles"), value=True)
    intervals = {
        t("interval_iqr", category="trends"): (0.25, 0.75),
        t("interval_wide", category="trends"): (0.10, 0.90),
        t("interval_very_wide", category="trends"): (0.05, 0.95),
        t("interval_narrow", category="trends"): (0.33, 0.66),
    }
    low, high = intervals[interval.selectbox(t("dispersion_interval"), list(intervals))]
    if selected is None:
        return
    percents = {"low": int(low * 100), "high": int(high * 100)}

    years = summarise(selected, "year", low, high)
    fits = analysis.yearly_regressions(years, ["minutes", "minutes_median"])
    mean_fit, median_fit = fits["minutes"], fits["minutes_median"]
    last = years.row(-1, named=True)
    dispersion = last["minutes_high"] - last["minutes_low"]
    unit = t("min_per_year", category="trends")
    explanation = t("gap_between_quantiles", category="trends").format(**percents)
    metric_row(
        (t("current_average").format(year=last["year"]), f"{last['minutes']:.1f} min"),
        (t("current_median").format(year=last["year"]), f"{last['minutes_median']:.1f} min"),
        (
            t("current_dispersion").format(year=last["year"]),
            f"{dispersion:.1f} min",
            None,
            "normal",
            explanation,
        ),
    )
    metric_row(
        (t("average_slope"), f"{mean_fit.slope:+.4f} {unit}"),
        (t("median_slope"), f"{median_fit.slope:+.4f} {unit}"),
        widths=(1, 2),
    )
    st.markdown("---")

    interval_name = t("interval", category="trends").format(**percents)
    show(charts.duration(years, mean_fit, median_fit, interval_name, show_bubbles))
    st.info(
        t("info_shaded_area", category="trends").format(
            quantile=interval_name, dispersion=dispersion, year=last["year"]
        )
    )

    with st.expander(t("detailed_regression_stats")):
        titles = (t("stats_section_mean", category="trends"), t("stats_section_median", category="trends"))
        for column, title, fit in zip(st.columns(2), titles, (mean_fit, median_fit), strict=True):
            column.markdown(title)
            column.markdown(t("stats_label_slope", category="trends").format(value=fit.slope))
            column.markdown(t("stats_label_intercept", category="trends").format(value=fit.intercept))
            column.markdown(t("stats_label_r2_weighted", category="trends").format(value=fit.r2))
            column.markdown(t("stats_label_pvalue", category="trends").format(value=fit.p_value))
    conclusion(
        t("duration_interpretation", category="trends").format(
            slope_mean=mean_fit.slope,
            p_mean=format_p(mean_fit.p_value),
            slope_median=median_fit.slope,
            p_median=format_p(median_fit.p_value),
        )
    )


def complexity(years: pl.DataFrame) -> None:
    """Complexity score, steps and ingredients per year."""
    complexity_definition()
    count = t("number_of_ingredients")
    panels = [
        ("complexity_score", t("complexity_score_label"), t("complexity_score_label"), ORANGE),
        ("n_steps", t("number_of_steps"), t("number_of_steps"), YELLOW),
        ("n_ingredients", count, count, DEEP_ORANGE),
    ]
    fits = analysis.yearly_regressions(years, [measure for measure, *_ in panels])
    show(charts.regression_grid(years, panels, fits, (1, 3), BLUE, height=500))

    score = fits["complexity_score"]
    conclusion(
        t("complexity_interpretation", category="trends").format(
            slope=score.slope,
            r2=score.r2,
            pvalue=format_p(score.p_value),
            slope_steps=fits["n_steps"].slope,
            slope_ingredients=fits["n_ingredients"].slope,
        )
    )


def nutrition(years: pl.DataFrame) -> None:
    """Calories and macronutrients per year."""
    panels = [
        ("calories", t("mean_calories"), "Calories", ORANGE),
        ("carb_pct", t("carbs_pct"), t("carbs_pct"), YELLOW),
        ("total_fat_pct", t("fat_pct_label"), t("fat_pct_label"), DEEP_ORANGE),
        ("protein_pct", t("protein_pct_label"), t("protein_pct_label"), BLUE),
    ]
    fits = analysis.yearly_regressions(years, [measure for measure, *_ in panels])
    median = analysis.yearly_regressions(years, ["calories_median"])["calories_median"]
    show(charts.regression_grid(years, panels, fits, (2, 2), CYAN, height=800))

    conclusion(
        t("nutrition_interpretation", category="trends").format(
            calories=fits["calories"].slope,
            calories_median=median.slope,
            carbs=fits["carb_pct"].slope,
            fat=fits["total_fat_pct"].slope,
            protein=fits["protein_pct"].slope,
            r2_min=min(fit.r2 for fit in fits.values()),
            r2_max=max(fit.r2 for fit in fits.values()),
            p_max=max(fit.p_value for fit in fits.values()),
        )
    )


def terms(recipes: pl.DataFrame, column: str, top_n: int = 10, detailed: int = 5) -> None:
    """Most frequent ingredients or tags, and largest changes between the first and last year."""
    result = analysis.term_trends(recipes, column, top_n)
    first, last = result.distinct.row(0, named=True), result.distinct.row(-1, named=True)
    show(charts.terms(result, column, top_n, detailed))

    peak = result.distinct.sort("terms").row(-1, named=True)
    conclusion(
        t(f"{column}_interpretation", category="trends").format(
            min_year=first["year"],
            max_year=last["year"],
            increases=", ".join(f"*{term}*" for term in result.increases["term"].head(4)),
            decreases=", ".join(f"*{term}*" for term in result.decreases["term"].head(4)),
            n_min=first["recipes"],
            n_max=last["recipes"],
            u_min=first["terms"],
            u_max=last["terms"],
            u_peak=peak["terms"],
            peak_year=peak["year"],
        )
    )
