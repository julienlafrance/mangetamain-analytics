"""i18n helper functions for translations."""

from typing import Any

from mangetamain_analytics.i18n.language_selector import get_current_language
from mangetamain_analytics.i18n.translations import TRANSLATIONS


def t(key: str, category: str = "common", **kwargs: Any) -> str:
    """Text of ``key`` in the current language, or "[category.key]" if it is missing."""
    lang = get_current_language()

    try:
        translation = TRANSLATIONS[category][key][lang]
        if kwargs:
            return translation.format(**kwargs)
        return translation
    except KeyError:
        # Fallback: return key if translation missing (helps detect missing translations)
        return f"[{category}.{key}]"
