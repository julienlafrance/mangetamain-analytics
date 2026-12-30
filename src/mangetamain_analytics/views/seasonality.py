"""Seasonality page: volume, duration, complexity, nutrition, ingredients and tags by season."""

from functools import partial

import polars as pl
import streamlit as st

from mangetamain_analytics.analysis import seasons as analysis
from mangetamain_analytics.analysis.statistics import kruskal_p
from mangetamain_analytics.analysis.summary import even_rate_p, values_by
from mangetamain_analytics.charts import seasonality as charts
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
    """Render the seasonality page."""
    recipes = get_recipes_clean()
    seasons = analysis.by_season(recipes)
    page_header(t("main_title", category="seasonality"), t("main_description", category="seasonality"))
    render_sections(
        [
            (t("volume_title", category="seasonality"), partial(volume, seasons)),
            (t("duration_title", category="seasonality"), partial(duration, recipes, seasons)),
            (t("complexity_title", category="seasonality"), partial(complexity, recipes, seasons)),
            (t("nutrition_title", category="seasonality"), partial(nutrition, recipes, seasons)),
            (t("ingredients_title", category="seasonality"), partial(terms, recipes, "ingredients")),
            (t("tags_title", category="seasonality"), partial(terms, recipes, "tags")),
        ]
    )


def extremes(seasons: pl.DataFrame, measure: str) -> tuple[dict, dict]:
    """Rows of the seasons with the highest and the lowest value of ``measure``."""
    ranked = seasons.sort(measure)
    return ranked.row(-1, named=True), ranked.row(0, named=True)


def volume(seasons: pl.DataFrame) -> None:
    """Recipes per calendar day in each season."""
    most, least = extremes(seasons, "per_day")
    total = seasons["recipes"].sum()
    metric_row(
        (t("total_recipes"), f"{total:,}"),
        (t("average_per_day"), format_rate(total / seasons["days"].sum())),
        (f"{most['season']} (max)", format_rate(most["per_day"]), f"{most['gap_pct']:+.1f}%"),
        (f"{least['season']} (min)", format_rate(least["per_day"]), f"{least['gap_pct']:+.1f}%"),
    )
    st.markdown("---")

    show(charts.volume(seasons))

    p_value = even_rate_p(seasons)
    outlier = seasons.sort(pl.col("gap_pct").abs()).row(-1, named=True)
    others = seasons.filter(pl.col("season") != outlier["season"])["gap_pct"]
    conclusion(
        t("volume_interpretation", category="seasonality").format(
            verdict=verdict(p_value),
            p=format_p(p_value),
            season=outlier["season"],
            gap=outlier["gap_pct"],
            others_min=others.min(),
            others_max=others.max(),
        )
    )


def duration(recipes: pl.DataFrame, seasons: pl.DataFrame) -> None:
    """Preparation time by season."""
    longest, shortest = extremes(seasons, "minutes")
    metric_row(
        (f"{longest['season']} (max)", f"{longest['minutes']:.1f} min"),
        (f"{shortest['season']} (min)", f"{shortest['minutes']:.1f} min"),
        (t("max_min_range"), f"{longest['minutes'] - shortest['minutes']:.1f} min"),
        (t("global_average"), f"{seasons['minutes'].mean():.1f} min"),
    )
    st.markdown("---")

    show(charts.duration(seasons, values_by(recipes, "minutes", "season")))
    p_value = kruskal_p(recipes, "minutes", by="season")

    conclusion(
        t("duration_interpretation", category="seasonality").format(
            verdict=verdict(p_value),
            p=format_p(p_value),
            max_season=longest["season"],
            max=longest["minutes"],
            min_season=shortest["season"],
            min=shortest["minutes"],
        )
    )


def complexity(recipes: pl.DataFrame, seasons: pl.DataFrame) -> None:
    """Complexity score, steps and ingredients by season."""
    complexity_definition()
    highest, lowest = extremes(seasons, "complexity_score")
    steps, _ = extremes(seasons, "n_steps")
    ingredients, _ = extremes(seasons, "n_ingredients")
    metric_row(
        (
            f"{t('season_most_complex', category='seasonality').format(season=highest['season'])}",
            f"{highest['complexity_score']:.2f}",
        ),
        (
            t("season_most_steps", category="seasonality").format(season=steps["season"]),
            t("steps_count", category="seasonality").format(count=steps["n_steps"]),
        ),
        (
            t("season_most_ingredients", category="seasonality").format(season=ingredients["season"]),
            f"{ingredients['n_ingredients']:.1f} ingr.",
        ),
    )
    st.markdown("---")

    show(charts.complexity(seasons))
    p_value = kruskal_p(recipes, "complexity_score", by="season")

    conclusion(
        t("complexity_interpretation", category="seasonality").format(
            verdict=verdict(p_value),
            p_score=format_p(p_value),
            gap=(highest["complexity_score"] / lowest["complexity_score"] - 1) * 100,
            p_steps=format_p(kruskal_p(recipes, "n_steps", by="season")),
            p_ingredients=format_p(kruskal_p(recipes, "n_ingredients", by="season")),
            max_season=highest["season"],
            max=highest["complexity_score"],
            min_season=lowest["season"],
            min=lowest["complexity_score"],
        )
    )


def nutrition(recipes: pl.DataFrame, seasons: pl.DataFrame) -> None:
    """Nutritional profile by season, as z-scores."""
    richest, lightest = extremes(seasons, "calories")
    metric_row(
        (
            f"{t('season_most_caloric', category='seasonality').format(season=richest['season'])}",
            f"{richest['calories']:.0f} kcal",
        ),
        (
            t("season_lightest", category="seasonality").format(season=lightest["season"]),
            t("calories_count", category="seasonality").format(calories=lightest["calories"]),
        ),
        (t("calorie_range"), f"{richest['calories'] - lightest['calories']:.0f} kcal"),
    )
    st.markdown("---")

    nutrients = {
        "calories": "Calories",
        "total_fat_pct": t("fat_pct_label"),
        "sugar_pct": t("sugar_pct"),
        "sodium_pct": t("sodium_pct_label"),
        "protein_pct": t("protein_pct_label"),
        "sat_fat_pct": t("sat_fat_pct_label"),
    }
    show(charts.nutrition(seasons, nutrients))

    with st.expander(t("view_raw_values")):
        rows = [
            {t("axis_season"): row["season"]}
            | {label: f"{row[m]:.{0 if m == 'calories' else 1}f}" for m, label in nutrients.items()}
            for row in seasons.iter_rows(named=True)
        ]
        st.dataframe(rows, width="stretch", hide_index=True)

    conclusion(
        t("nutrition_interpretation", category="seasonality").format(
            p_max=max(kruskal_p(recipes, measure, by="season") for measure in nutrients),
            max_season=richest["season"],
            max=richest["calories"],
            min_season=lightest["season"],
            min=lightest["calories"],
        )
    )


def terms(recipes: pl.DataFrame, column: str) -> None:
    """Ingredients or tags whose frequency varies most between seasons."""
    result = analysis.seasonal_terms(recipes, column)
    metric_row(
        (t(f"{column}_analyzed", category="seasonality"), f"{result.distinct:,}"),
        (t("variables_kept"), f"{result.kept:,}"),
        (t("top_displayed"), f"{result.top.height}"),
    )
    st.markdown("---")

    show(charts.seasonal_terms(result, column))

    peaks = [
        f"- **{season}**: {', '.join(f'*{term}*' for term in found)}"
        for season, found in result.by_peak().items()
        if found
    ]
    conclusion(
        t(f"{column}_interpretation", category="seasonality").format(
            total=result.distinct,
            n=result.kept,
            n_top=result.top.height,
            p_max=result.largest_p,
            by_season="\n".join(peaks),
        )
    )
