"""End to end: the application is really run on the synthetic sample."""

import json
import os
import re
import shutil
from unittest import mock

import pytest
from streamlit.testing.v1 import AppTest

from conftest import MAIN, PAGES, metrics, open_page
from mangetamain_analytics.charts.common import SEASON_COLORS
from mangetamain_analytics.data import config
from mangetamain_analytics.i18n.translations import TRANSLATIONS

TITLES = {p: TRANSLATIONS[p]["main_title"]["en"] for p in PAGES}


def title(app: AppTest) -> str:
    return next(m.value for m in app.main.markdown if m.value.startswith("<h1"))


@pytest.mark.parametrize("language", ["fr", "en"])
@pytest.mark.parametrize("page", PAGES)
def test_page_without_exception(with_effects, page, language):
    app = open_page(with_effects, page, language)
    assert [e.value for e in app.exception] == []
    assert [e.value for e in app.error] == []
    assert TRANSLATIONS[page]["main_title"][language] in title(app)
    assert len(app.main.get("plotly_chart")) == (5 if page == "ratings" else 6)


@pytest.mark.parametrize("language", ["fr", "en"])
@pytest.mark.parametrize("page", PAGES)
def test_no_translation_key_on_screen(with_effects, page, language):
    """``t`` shows "[category.key]" when a translation is missing."""
    app = open_page(with_effects, page, language)
    texts = [m.value for m in (*app.markdown, *app.info, *app.warning, *app.caption, *app.subheader)]
    texts += [v for m in app.metric for v in (m.label, m.value, m.delta)]
    texts += [g.proto.spec for g in app.main.get("plotly_chart")]
    assert re.findall(r"\[(?:" + "|".join(TRANSLATIONS) + r")\.[\w.]+\]", "\n".join(texts)) == []


@pytest.mark.parametrize("page", PAGES)
def test_synthetic_data_is_flagged_and_conclusions_hidden(with_effects, page):
    app = open_page(with_effects, page)
    assert any("Synthetic data" in a.value for a in app.main.warning)
    assert any("Synthetic data" in block.proto.body for block in app.sidebar.get("html"))
    assert not any("Statistical interpretation" in m.value for m in (*app.main.info, *app.main.markdown))
    assert any("Written conclusion hidden" in c.value for c in app.main.caption)


@pytest.mark.parametrize("page", PAGES)
def test_conclusions_are_visible_on_real_data(with_effects, tmp_path, page):
    """Counter-check: without the "synthetic" flag, no banner, and the conclusions are back."""
    for name in (config.PREPARED_RECIPES, config.PREPARED_RATINGS):
        shutil.copy(with_effects / name, tmp_path)
    (tmp_path / config.MANIFEST).write_text(json.dumps({"synthetic": False}), encoding="utf-8")
    app = open_page(tmp_path, page)
    assert [e.value for e in app.exception] == []
    assert not any("Synthetic data" in a.value for a in app.main.warning)
    assert any("Statistical interpretation" in i.value for i in app.main.info)


def test_conclusion_is_computed_from_the_data(with_effects, tmp_path):
    """The text of the weekend page repeats the values of the metrics shown above it."""
    for name in (config.PREPARED_RECIPES, config.PREPARED_RATINGS):
        shutil.copy(with_effects / name, tmp_path)
    app = open_page(tmp_path, "weekend")
    shown, text = metrics(app), app.main.info[0].value
    assert f"**{shown['Weekday (recipes/day)']} recipes per weekday**" in text
    assert f"**{shown['Weekend (recipes/day)']} per weekend day**" in text
    gap = re.search(r"([+-]\d+)% on weekdays", text)[1]
    assert float(gap) == pytest.approx(float(shown["Difference"].rstrip("%")), abs=0.55)  # both rounded


def test_every_menu_click_counts(with_effects):
    """Regression: every other menu click was ignored."""
    app = AppTest.from_file(str(MAIN), default_timeout=120)
    app.session_state["language"] = "en"
    with mock.patch.dict(os.environ, {"DATA_DIR": str(with_effects)}):
        app.run()
        for page in ("seasonality", "weekend", "ratings", "trends", "weekend"):
            app.sidebar.radio[0].set_value(page).run()
            assert TITLES[page] in title(app)


def test_missing_data_gives_a_clear_message(tmp_path):
    app = open_page(tmp_path, "trends")
    assert [e.value for e in app.exception] == []
    assert any(str(tmp_path) in e.value for e in app.main.error)


@pytest.mark.parametrize("page", PAGES)
def test_no_technical_warning_nor_empty_title(with_effects, page):
    """Streamlit shows its deprecation warnings on the page; an empty title is displayed as "undefined"."""
    app = open_page(with_effects, page)
    assert not any("deprecated" in a.value for a in app.main.warning)
    for chart in app.main.get("plotly_chart"):
        assert json.loads(chart.proto.spec)["layout"].get("title") != {}


@pytest.mark.parametrize("page", PAGES)
def test_no_french_on_the_english_pages(with_effects, page):
    """No accented letter and no French-only text of the translation table on an English page."""
    app = open_page(with_effects, page, "en")
    shown = [m.value for m in (*app.main.markdown, *app.info, *app.warning, *app.caption, *app.subheader)]
    shown += [part for m in app.metric for part in (m.label, m.value, m.delta)]
    shown += [json.dumps(json.loads(c.proto.spec), ensure_ascii=False) for c in app.main.get("plotly_chart")]
    page_text = "\n".join(shown)
    assert re.findall(r"\w*[\u00c0-\u00d6\u00d8-\u017f]\w*", page_text) == []
    french_only = {
        entry["fr"]
        for entries in TRANSLATIONS.values()
        for entry in entries.values()
        if entry["fr"] != entry["en"] and "{" not in entry["fr"] and len(entry["fr"]) > 6
    }
    assert [text for text in french_only if text in page_text] == []


@pytest.mark.parametrize("page", PAGES)
def test_thousands_are_separated(with_effects, page):
    """Every metric writes 1,077 and not 1077; only the years have four digits in a row."""
    values = " ".join(m.value for m in open_page(with_effects, page).metric)
    assert [n for n in re.findall(r"(?<![\d.])\d{4,}", values) if not 1999 <= int(n) <= 2018] == []


def test_each_season_has_its_own_colour():
    assert len(set(SEASON_COLORS.values())) == len(SEASON_COLORS) == 4


def test_no_folder_named_pages_next_to_the_entry_point():
    """Streamlit would turn it into a second menu, above the logo."""
    assert not (MAIN.parent / "pages").exists()
