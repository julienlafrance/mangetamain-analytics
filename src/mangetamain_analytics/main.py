"""Application entry point: sidebar, page selection and footer.

Run with ``DATA_DIR=folder streamlit run src/mangetamain_analytics/main.py``. Each page is a module
of the ``views`` package; ``PAGES`` maps the menu entries to them.
"""

from importlib.metadata import version
from pathlib import Path

import streamlit as st
from loguru import logger

from mangetamain_analytics.data.cached_loaders import get_manifest
from mangetamain_analytics.exceptions import DataLoadError
from mangetamain_analytics.i18n import init_language, render_language_selector
from mangetamain_analytics.utils.i18n_helper import t
from mangetamain_analytics.views import ratings, seasonality, trends, weekend
from mangetamain_analytics.views.layout import is_synthetic

ASSETS = Path(__file__).parent / "assets"
LOGO = str(ASSETS / "logo.png")  # also the browser tab icon: replace this one file to change both
REPOSITORY = "https://github.com/julienlafrance/mangetamain-analytics"
PAGES = {
    "trends": trends.render,
    "seasonality": seasonality.render,
    "weekend": weekend.render,
    "ratings": ratings.render,
}


def render_sidebar() -> None:
    """Logo, language selector, page menu, refresh button and origin of the data."""
    st.image(LOGO, width="stretch")
    st.divider()
    render_language_selector()
    st.html(f'<h3 class="sidebar-category-title">{t("analyses_section")}</h3>')

    # The widget key holds the selected page. Do not pass index=: an index that changes between
    # reruns recreates the widget, and every other click is lost.
    labels = {page: t(page, category="pages") for page in PAGES}
    st.radio(
        "Navigation",
        list(labels),
        format_func=labels.get,
        label_visibility="collapsed",
        key="current_page",
    )

    st.divider()
    if st.button(t("refresh_button"), width="stretch"):
        st.cache_data.clear()
        st.rerun()

    badge = t("data_badge_synthetic" if is_synthetic() else "data_badge")
    st.html(f'<div class="badge">{badge}</div>')


def render_footer() -> None:
    """Date of the data preparation, version and link to the repository."""
    prepared_on = get_manifest().get("prepared_at", "?")[:10]
    blocks = [
        f"{t('last_update')}: <b>{prepared_on}</b>",
        f"{t('version')}: <b>{version('mangetamain-analytics')}</b>",
        f'<a href="{REPOSITORY}" target="_blank">{t("documentation")}</a>',
    ]
    for column, block in zip(st.columns(3), blocks, strict=True):
        column.html(f'<div class="card footer-card">{block}</div>')


def main() -> None:
    """Render the whole page for the current session."""
    st.set_page_config(page_title="Mangetamain Analytics", page_icon=LOGO, layout="wide")
    init_language()
    css = (ASSETS / "custom.css").read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

    with st.sidebar:
        render_sidebar()
    if is_synthetic():
        st.warning(t("synthetic_banner"))
    try:
        PAGES[st.session_state.current_page]()
    except DataLoadError as error:
        logger.error(str(error))
        st.error(t("data_missing").format(error=error))
    render_footer()


if __name__ == "__main__":
    main()
