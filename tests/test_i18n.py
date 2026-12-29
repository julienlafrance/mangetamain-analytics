"""Every key that is called exists, in both languages, with the same fields to fill in."""

import ast
import re
import string
from pathlib import Path

import mangetamain_analytics
from mangetamain_analytics.i18n.translations import TRANSLATIONS


def called_keys() -> set[tuple[str, str]]:
    """Literal keys passed to ``t(...)`` anywhere in the package."""
    files = Path(mangetamain_analytics.__file__).parent.rglob("*.py")
    return set().union(*(called_keys_in(ast.parse(f.read_text(encoding="utf-8"))) for f in files))


def called_keys_in(tree: ast.AST) -> set[tuple[str, str]]:
    """Literal keys passed to ``t(...)`` in a piece of code."""
    keys = set()
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call) and getattr(node.func, "id", None) == "t"):
            continue
        category = next((k.value.value for k in node.keywords if k.arg == "category"), "common")
        key = node.args[0]
        for selection in (key.body, key.orelse) if isinstance(key, ast.IfExp) else (key,):
            if isinstance(selection, ast.Constant):
                keys.add((category, selection.value))
            elif isinstance(selection, ast.JoinedStr):
                # t(f"{column}_title"): the page sections shared by ingredients and tags.
                template = ast.unparse(selection)[2:-1]
                assert template.count("{column}") == 1, template
                keys |= {(category, template.replace("{column}", c)) for c in ("ingredients", "tags")}
    return keys


def test_called_and_defined_keys_match():
    defined = {(c, k) for c, entries in TRANSLATIONS.items() for k in entries if c != "pages"}
    called = called_keys()
    assert len(called) > 100  # guard: the extraction is not empty
    assert called == defined


def test_same_fields_in_english_and_french():
    for category, entries in TRANSLATIONS.items():
        for key, texts in entries.items():
            assert set(texts) == {"en", "fr"}, (category, key)
            fields = {
                language: sorted(f for _, f, *_ in string.Formatter().parse(text) if f)
                for language, text in texts.items()
            }
            assert fields["en"] == fields["fr"], (category, key)


def conclusion_keys() -> set[tuple[str, str]]:
    """Keys of the texts shown through ``conclusion`` or ``conclude_comparison``, whatever their name."""
    keys = set()
    for file in (Path(mangetamain_analytics.__file__).parent / "views").glob("*.py"):
        for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Call) and getattr(node.func, "id", "").startswith("conclu"):
                text = node.args[0]
                filled = isinstance(text, ast.Call) and isinstance(text.func, ast.Attribute)
                keys |= called_keys_in(text.func.value if filled else text)
    return keys


def test_every_conclusion_is_checked():
    marked = {
        (category, key)
        for category, entries in TRANSLATIONS.items()
        for key, texts in entries.items()
        if "**Statistical interpretation**" in texts["en"]
    }
    assert conclusion_keys() == marked
    assert len(marked) == 23  # one per chart


def test_no_hard_coded_result_in_the_conclusions():
    """Regression: "+51%", "492 kcal" and others were typed by hand, and wrong.

    A numeric result must come from a computed field; only thresholds are written out.
    """
    thresholds = {"1%", "0.2", "0.5", "0.05", "0.05)", "5%", "95%", "5"}
    for category, key in conclusion_keys():
        for text in TRANSLATIONS[category][key].values():
            without_fields = re.sub(r"\{[^}]*\}", "", text)
            found = re.findall(r"(?:(?<![A-Za-z])[-+])?\d[\d.,]*%?", without_fields)
            numbers = {number.rstrip(".") for number in found}
            assert numbers <= thresholds, (category, key, numbers - thresholds)


def test_no_hard_coded_verdict_in_the_conclusions():
    """Regression: "rejects", "falls sharply" or "small" were written whatever the data said."""
    verdicts = (
        r"signific|reject|\bfinds?\b|\brises?\b|\bfalls?\b|sharp|\bsmall\b|\bclose\b"
        r"|fragile|uneven|dominat|no season"
    )
    for category, key in conclusion_keys():
        text = re.sub(r"\{[^}]*\}", "", TRANSLATIONS[category][key]["en"])
        assert re.findall(verdicts, text) == [], (category, key)
