"""Page elements shared by the four pages."""

from collections.abc import Callable

import plotly.graph_objects as go
import streamlit as st

from mangetamain_analytics.analysis.statistics import SIGNIFICANCE
from mangetamain_analytics.data.cached_loaders import get_manifest
from mangetamain_analytics.utils.i18n_helper import t


def is_synthetic() -> bool:
    """True if the displayed data comes from the synthetic sample."""
    return bool(get_manifest().get("synthetic"))


def page_header(title: str, description: str) -> None:
    """Title and introduction of a page."""
    st.markdown(
        f'<h1 style="margin-top: 0; padding-top: 0;">{title}</h1>',
        unsafe_allow_html=True,
    )
    st.markdown(description)


def render_sections(sections: list[tuple[str, Callable[[], None]]]) -> None:
    """Draw titled sections separated by rules."""
    for i, (title, render) in enumerate(sections):
        if i:
            st.markdown("---")
        st.subheader(title)
        render()


def metric_row(*metrics: tuple, widths: tuple[int, ...] | None = None) -> None:
    """One column per metric, given as ``(label, value, delta, delta colour, help)``, the last three optional.

    ``widths`` sets the proportions of the columns.
    """
    for column, metric in zip(st.columns(widths or len(metrics)), metrics, strict=True):
        column.metric(*metric[:4], help=metric[4] if len(metric) > 4 else None)


def show(fig: go.Figure) -> None:
    """Draw a chart over the full width."""
    st.plotly_chart(fig, use_container_width=True)


def complexity_definition() -> None:
    """Formula of the complexity score."""
    st.caption(t("complexity_definition"))


def verdict(p_value: float) -> str:
    """Whether a test finds a difference at the 5% level, in words."""
    return t("test_significant" if p_value < SIGNIFICANCE else "test_not_significant")


def conclusion(text: str) -> None:
    """Show a conclusion: a template filled from the displayed data, real or synthetic."""
    st.info(text)
