"""Colours of the application."""


class ColorTheme:
    """Colour palette, taken from the logo, and its conversion to RGBA."""

    PRIMARY: str = "#FF8C00"
    ERROR: str = "#DC3545"

    BACKGROUND_CARD: str = "#333333"

    TEXT_PRIMARY: str = "#F0F0F0"
    TEXT_SECONDARY: str = "#888888"
    TEXT_WHITE: str = "#ffffff"

    CHART_COLORS: list[str] = [
        "#FF8C00",  # orange
        "#FFD700",  # yellow
        "#E24E1B",  # deep orange
        "#1E90FF",  # blue
        "#00CED1",  # cyan
        "#FFA07A",  # salmon
        "#B0E0E6",  # light blue
        "#DAA520",  # golden yellow
    ]

    @staticmethod
    def to_rgba(hex_color: str, alpha: float = 1.0) -> str:
        """Convert ``#RRGGBB`` to ``rgba(r, g, b, alpha)``; raise ``ValueError`` on invalid input."""
        if not isinstance(hex_color, str) or not hex_color.startswith("#"):
            raise ValueError(f"Invalid hex colour: {hex_color}")
        if not 0.0 <= alpha <= 1.0:
            raise ValueError(f"Alpha must be between 0 and 1, got {alpha}")
        digits = hex_color[1:]
        if len(digits) != 6:
            raise ValueError(f"A hex colour must have 6 characters, got {hex_color}")
        try:
            r, g, b = (int(digits[i : i + 2], 16) for i in (0, 2, 4))
        except ValueError as error:
            raise ValueError(f"Invalid hex colour: {hex_color}") from error
        return f"rgba({r}, {g}, {b}, {alpha})"
