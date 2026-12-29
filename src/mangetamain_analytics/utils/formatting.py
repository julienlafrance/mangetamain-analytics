"""Numbers written as text, the same way on the pages, in the charts and in the findings."""


def format_p(p_value: float) -> str:
    """``"= 0.033"``, or ``"< 0.001"`` below that threshold."""
    return "< 0.001" if p_value < 0.001 else f"= {p_value:.3f}"


def format_rate(rate: float) -> str:
    """Recipes per day: one decimal, or two below 10 (``"33.2"``, ``"0.74"``)."""
    return f"{rate:.1f}" if rate >= 10 else f"{rate:.2f}"
