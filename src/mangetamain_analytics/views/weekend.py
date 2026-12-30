"""Weekend page: recipes posted on weekdays against recipes posted on weekends."""

from functools import partial

import polars as pl
import streamlit as st

from mangetamain_analytics.analysis import weekend as analysis
from mangetamain_analytics.analysis.summary import summarise, values_by
from mangetamain_analytics.charts import weekend as charts
from mangetamain_analytics.data.cached_loaders import get_recipes_clean
from mangetamain_analytics.utils.formatting import format_p, format_rate
from mangetamain_analytics.utils.i18n_helper import t
from mangetamain_analytics.views.layout import (
    complexity_definition,
    conclusion,
    metric_row,
    page_header,
    render_sections,
    show,
    verdict,
)


def render() -> None:
    """Render the weekend page."""
    recipes = get_recipes_clean()
    periods = summarise(recipes, "is_weekend").with_columns(pl.Series("period", charts.PERIODS))
    page_header(t("main_title", category="weekend"), t("main_description", category="weekend"))
    render_sections(
        [
            (t("volume_title", category="weekend"), partial(volume, recipes)),
            (t("duration_title", category="weekend"), partial(duration, recipes, periods)),
            (t("complexity_title", category="weekend"), partial(complexity, recipes, periods)),
            (t("nutrition_title", category="weekend"), partial(nutrition, recipes)),
            (t("ingredients_title", category="weekend"), partial(terms, recipes, "ingredients")),
            (t("tags_title", category="weekend"), partial(terms, recipes, "tags")),
        ]
    )


def volume(recipes: pl.DataFrame) -> None:
    """Recipes per calendar day."""
    result = analysis.daily_volume(recipes)
    labels = t("weekdays_short", category="weekend").split()
    days = result.days.with_columns(pl.col("weekday").replace_strict(range(1, 8), labels).alias("label"))
    ranked = days.sort("per_day")
    quietest, busiest = ranked.row(0, named=True), ranked.row(-1, named=True)
    metric_row(
        (t("weekday_per_day", category="weekend"), format_rate(result.weekday)),
        (t("weekend_per_day", category="weekend"), format_rate(result.weekend)),
        (t("difference"), f"{result.gap_pct:+.1f}%"),
        (t("busiest_day", category="weekend").format(day=busiest["label"]), format_rate(busiest["per_day"])),
    )

    show(charts.daily_volume(result, days))

    conclusion(
        t("volume_interpretation", category="weekend").format(
            verdict=verdict(result.p_value),
            p=format_p(result.p_value),
            weekday=format_rate(result.weekday),
            weekend=format_rate(result.weekend),
            gap=result.gap_pct,
            busiest_day=busiest["label"],
            max_gap=busiest["gap_pct"],
            quietest_day=quietest["label"],
            min_gap=quietest["gap_pct"],
        )
    )


def duration(recipes: pl.DataFrame, periods: pl.DataFrame) -> None:
    """Preparation time."""
    result = analysis.compare(recipes, "minutes")
    spread = periods["minutes_high"][0] - periods["minutes_low"][0]
    metric_row(
        (t("weekday_average"), f"{result.weekday:.1f} min"),
        (t("weekend_average"), f"{result.weekend:.1f} min"),
        (t("difference"), f"{result.weekend - result.weekday:+.1f} min", f"{result.gap_pct:+.2f}%"),
        (t("weekday_iqr", category="weekend"), f"{spread:.0f} min"),
    )

    show(charts.duration(periods, values_by(recipes, "minutes", "is_weekend")))
    conclude_comparison(t("duration_interpretation", category="weekend"), result)


def complexity(recipes: pl.DataFrame, periods: pl.DataFrame) -> None:
    """Complexity score, steps and ingredients."""
    complexity_definition()
    result = analysis.compare(recipes, "complexity_score")
    metric_row(
        (t("complexity_weekday", category="weekend"), f"{result.weekday:.2f}"),
        (t("complexity_weekend", category="weekend"), f"{result.weekend:.2f}"),
        (t("difference"), f"{result.gap_pct:+.2f}%"),
    )

    show(charts.complexity(periods))
    conclude_comparison(t("complexity_interpretation", category="weekend"), result)


def nutrition(recipes: pl.DataFrame) -> None:
    """Nutritional profile, with one Welch's t-test per nutrient."""
    nutrients = {
        "Calories": "calories",
        t("protein_pct_label"): "protein_pct",
        t("fat_pct_label"): "total_fat_pct",
        t("sat_fat_pct_label"): "sat_fat_pct",
        t("sugar_pct"): "sugar_pct",
        t("sodium_pct_label"): "sodium_pct",
    }
    results = {label: analysis.compare(recipes, measure) for label, measure in nutrients.items()}
    significant = {label: result for label, result in results.items() if result.significant}
    widest = max(results, key=lambda label: abs(results[label].gap_pct))
    metric_row(
        (t("nutrients_analyzed"), f"{len(results)}"),
        (t("significant_differences"), f"{len(significant)}"),
        (
            t("max_gap", category="weekend").format(nutrient=widest),
            f"{results[widest].gap_pct:+.1f}%",
        ),
    )

    show(charts.nutrition(results))
    items = [f"{label} ({r.gap_pct:+.1f}%, p {format_p(r.p_value)})" for label, r in significant.items()]
    conclusion(
        t("nutrition_interpretation", category="weekend").format(
            items=", ".join(items) or t("none", category="weekend")
        )
    )


def terms(recipes: pl.DataFrame, column: str) -> None:
    """Ingredients or tags whose frequency differs most."""
    result = analysis.term_gaps(recipes, column)
    kept = result.kept.height
    metric_row(
        (t(f"total_{column}", category="weekend"), f"{result.distinct:,}"),
        (t(f"variable_{column}", category="weekend"), f"{kept}"),
        (t("share_kept", category="weekend"), f"{kept / result.distinct * 100:.1f}%"),
    )
    if not kept:
        st.warning(t(f"no_{column}_pass", category="weekend"))
        return

    show(charts.term_gaps(result, column))

    def strongest(sign: int) -> str:
        rows = result.strongest(sign).select("term", "gap").iter_rows()
        return ", ".join(f"`{term}` ({gap:+.2f}pp)" for term, gap in rows) or t("none", category="weekend")

    conclusion(
        t(f"{column}_interpretation", category="weekend").format(
            n=kept,
            total=result.distinct,
            weekend=strongest(1),
            weekday=strongest(-1),
            max=result.kept["gap"].abs().max(),
        )
    )


def conclude_comparison(template: str, result: analysis.Comparison) -> None:
    """Conclusion on the difference between the two periods."""
    conclusion(
        template.format(
            verdict=verdict(result.p_value),
            p=format_p(result.p_value),
            weekday=result.weekday,
            weekend=result.weekend,
            gap=result.gap_pct,
        )
    )
