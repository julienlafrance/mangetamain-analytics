"""Unit tests of the ColorTheme class."""

import pytest

from mangetamain_analytics.utils.color_theme import ColorTheme


class TestColorThemeToRgba:
    def test_to_rgba_basic(self):
        result = ColorTheme.to_rgba("#FF8C00")
        assert result == "rgba(255, 140, 0, 1.0)"

    def test_to_rgba_with_alpha(self):
        result = ColorTheme.to_rgba("#FF8C00", 0.5)
        assert result == "rgba(255, 140, 0, 0.5)"

    def test_to_rgba_alpha_zero(self):
        result = ColorTheme.to_rgba("#FF8C00", 0.0)
        assert result == "rgba(255, 140, 0, 0.0)"

    def test_to_rgba_white(self):
        result = ColorTheme.to_rgba("#FFFFFF", 1.0)
        assert result == "rgba(255, 255, 255, 1.0)"

    def test_to_rgba_black(self):
        result = ColorTheme.to_rgba("#000000", 1.0)
        assert result == "rgba(0, 0, 0, 1.0)"

    def test_to_rgba_invalid_format_no_hash(self):
        with pytest.raises(ValueError, match="Invalid hex colour"):
            ColorTheme.to_rgba("FF8C00")

    def test_to_rgba_invalid_format_not_string(self):
        with pytest.raises(ValueError, match="Invalid hex colour"):
            ColorTheme.to_rgba(123456)

    def test_to_rgba_invalid_length(self):
        with pytest.raises(ValueError, match="must have 6 characters"):
            ColorTheme.to_rgba("#FF8C")

    def test_to_rgba_invalid_hex_chars(self):
        with pytest.raises(ValueError, match="Invalid hex colour"):
            ColorTheme.to_rgba("#GGGGGG")

    def test_to_rgba_alpha_negative(self):
        with pytest.raises(ValueError, match="between 0 and 1"):
            ColorTheme.to_rgba("#FF8C00", -0.1)

    def test_to_rgba_alpha_too_high(self):
        with pytest.raises(ValueError, match="between 0 and 1"):
            ColorTheme.to_rgba("#FF8C00", 1.5)
