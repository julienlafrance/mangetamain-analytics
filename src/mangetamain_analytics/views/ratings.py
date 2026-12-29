"""Ratings page: weighting, trend, distribution and seasonality of the ratings."""

from functools import partial

import polars as pl
import streamlit as st

from mangetamain_analytics.analysis import ratings as analysis
from mangetamain_analytics.analysis.ratings import MonthlyStatistics
from mangetamain_analytics.analysis.statistics import SIGNIFICANCE
from mangetamain_analytics.charts import ratings as charts
from mangetamain_analytics.data.cached_loaders import get_interactions, get_manifest
from mangetamain_analytics.utils.formatting import format_p
from mangetamain_analytics.utils.i18n_helper import t
from mangetamain_analytics.views.layout import (
    conclusion,
    metric_row,
    page_header,
    render_sections,
    show,
    verdict,
)


def render() -> None:
    """Render the ratings page."""
    ratings = get_interactions()
    months = analysis.usable_months(analysis.monthly_ratings(ratings))
    period = f"({ratings['year'].min()}-{ratings['year'].max()})"
    title = f"{t('main_title', category='ratings')} {period}"
    page_header(title, t("main_description", category="ratings"))
    if months.is_empty():
        st.error(t("no_data_available"))
        return

    monthly = analysis.monthly_statistics(months)
    seasons = analysis.ratings_by_season(ratings)
    render_sections(
        [
            (t("weighting_title", category="ratings"), partial(weighting, months, monthly)),
            (t("trend_title", category="ratings"), partial(trend, months, monthly)),
            (t("distribution_title", category="ratings"), partial(distribution, months, monthly)),
            (t("seasonal_stats_title", category="ratings"), partial(season_volumes, seasons)),
            (t("seasonal_title", category="ratings"), partial(season_dashboard, ratings, seasons)),
        ]
    )
    st.markdown("---")


def weighting(months: pl.DataFrame, monthly: MonthlyStatistics) -> None:
    """Weighted against unweighted monthly statistics."""
    st.markdown(t("ratings_methodology_desc", category="ratings"))
    show(charts.weighting(months, monthly))

    names = {
        "equal": t("weight_equal", category="ratings"),
        "root": t("weight_root", category="ratings"),
        "volume": t("weight_volume", category="ratings"),
    }
    label = t("slopes_by_weight", category="ratings")
    metric_row(
        *(
            (label.format(weight=names[name]), f"{fit.slope * 12:+.4f}")
            for name, fit in monthly.slopes.items()
        )
    )
    conclusion(
        t("ratings_info_methodology", category="ratings").format(
            n_min=months["ratings"].min(),
            n_max=months["ratings"].max(),
            cv_volumes=monthly.volume_variation,
            **{name: fit.slope * 12 for name, fit in monthly.slopes.items()},
            **{f"p_{name}": format_p(fit.p_value) for name, fit in monthly.slopes.items()},
        )
    )


def trend(months: pl.DataFrame, monthly: MonthlyStatistics) -> None:
    """Trend of the monthly mean rating, and its link with volume."""
    st.markdown(t("trend_desc", category="ratings"))
    slope, p_value = monthly.trend.slope, monthly.trend.p_value
    show(charts.trend(months, monthly))

    metric_row(
        (
            t("slope_weighted", category="ratings"),
            t("points_per_year", category="ratings").format(value=slope * 12),
        ),
        (t("r2_weighted_metric", category="ratings"), f"{monthly.trend.r2:.4f}"),
        ("p-value", f"{p_value:.3f}"),
        (t("volume_rating_corr_metric", category="ratings"), f"{monthly.volume_correlation:.3f}"),
        widths=(3, 2, 2, 3),
    )
    trend_verdict = t(
        "trend_significant" if p_value < SIGNIFICANCE else "trend_not_significant", category="ratings"
    )
    conclusion(
        t("ratings_info_temporal", category="ratings").format(
            slope_year=slope * 12,
            p_value=format_p(p_value),
            r2_weighted=monthly.trend.r2,
            neighbours=monthly.neighbour_correlation,
            vol_qual_weighted=monthly.volume_correlation,
            verdict=trend_verdict,
            source=get_manifest().get("rating_source", "?"),
        )
    )


def distribution(months: pl.DataFrame, monthly: MonthlyStatistics) -> None:
    """Monthly ratings in detail, with a 95% interval around the weighted mean."""
    st.markdown(t("ratings_detailed_overview", category="ratings"))
    mean, half_width = monthly.mean, monthly.ci_half_width
    show(charts.distribution(months, monthly))

    metric_row(
        (t("weighted_mean_metric"), f"{mean:.3f}"),
        (t("ci_95_label", category="ratings"), f"±{half_width:.4f}"),
        (t("volume_rating_corr_metric", category="ratings"), f"{monthly.volume_correlation:.3f}"),
    )
    conclusion(
        t("ratings_info_detailed_full", category="ratings").format(
            mean_rating_weighted=mean, ci_95=half_width, std_dev=monthly.spread
        )
    )


def season_volumes(seasons: pl.DataFrame) -> None:
    """Rating volume and mean by season."""
    st.markdown(t("ratings_distribution_desc", category="ratings"))
    variation, ratio = analysis.volume_balance(seasons)
    show(charts.season_volumes(seasons, variation, ratio))

    with st.expander(t("view_detailed_statistics", category="ratings")):
        table = seasons.select("season", pl.col("mean", "std").round(4), "ratings", "users", "recipes")
        st.dataframe(table, hide_index=True)
    metric_row(
        (t("volume_variation", category="ratings"), f"{variation:.3f}"),
        (t("max_min_ratio", category="ratings"), f"{ratio:.2f}:1"),
        (t("total_volume", category="ratings"), f"{seasons['ratings'].sum():,}"),
        (t("seasons", category="ratings"), f"{seasons.height}"),
    )
    conclusion(
        t("ratings_seasonal_stats_desc", category="ratings").format(cv_volumes=variation, ratio_max_min=ratio)
    )


def season_dashboard(ratings: pl.DataFrame, seasons: pl.DataFrame) -> None:
    """Seasonal dashboard with ANOVA and Kruskal-Wallis tests."""
    st.markdown(t("ratings_seasonal_dashboard_desc", category="ratings"))
    tests = analysis.season_tests(ratings)
    show(charts.season_dashboard(seasons, tests))

    ranked = seasons.sort("mean")
    worst, best = ranked.row(0, named=True), ranked.row(-1, named=True)
    metric_row(
        ("ANOVA F", f"{tests.anova_f:.3f}"),
        (t("p_value_anova", category="ratings"), format_p(tests.anova_p).removeprefix("= ")),
        (t("best_season", category="ratings"), f"{best['season']} ({best['mean']:.4f})"),
        (t("max_gap", category="ratings"), f"{best['mean'] - worst['mean']:.4f}"),
        widths=(2, 2, 3, 2),
    )
    conclusion(
        t("ratings_seasonal_interpretation", category="ratings").format(
            f_stat=tests.anova_f,
            p_anova=format_p(tests.anova_p),
            h_stat=tests.kruskal_h,
            p_kruskal=format_p(tests.kruskal_p),
            verdict=verdict(tests.kruskal_p),
            best=best["season"],
            best_rating=best["mean"],
            worst=worst["season"],
            worst_rating=worst["mean"],
            gap=best["mean"] - worst["mean"],
        )
    )
