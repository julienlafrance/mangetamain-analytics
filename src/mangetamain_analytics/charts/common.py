"""Chart elements shared by the pages."""

import plotly.graph_objects as go
from plotly.subplots import make_subplots

from mangetamain_analytics.utils import chart_theme
from mangetamain_analytics.utils.color_theme import ColorTheme

ORANGE, YELLOW, DEEP_ORANGE, BLUE, CYAN, SALMON, _, GOLD = ColorTheme.CHART_COLORS
WHITE, GREY = ColorTheme.TEXT_PRIMARY, ColorTheme.TEXT_SECONDARY
SEASON_COLORS = {"Winter": BLUE, "Spring": YELLOW, "Summer": ORANGE, "Autumn": DEEP_ORANGE}
NO_LINE = {"width": 0}
# Value at the foot of the bar, for charts that draw a median or an interval over its top.
AT_THE_FOOT = {
    "textposition": "inside",
    "insidetextanchor": "start",
    "textfont": {"size": 12, "color": "#1E1E1E"},
}


def bar(x, y, color, text=None, size: int = 12, **options) -> go.Bar:
    """Bars with a thin grey outline and their value written outside."""
    marker = {"color": color, "line": {"color": GREY, "width": 1}} | options.pop("marker", {})
    label = {"text": text, "textposition": "outside", "textfont": {"size": size, "color": WHITE}}
    return go.Bar(x=x, y=y, marker=marker, **({"showlegend": False} | (label if text else {}) | options))


def line(x, y, color, width: float = 2, dash: str | None = None, **options) -> go.Scatter:
    """Plain line; pass ``mode`` and ``marker`` to add points."""
    options = {"mode": "lines"} | options
    return go.Scatter(x=x, y=y, line={"color": color, "width": width, "dash": dash}, **options)


def band(x, edge_1, edge_2, color, alpha: float = 0.15, **options) -> list[go.Scatter]:
    """Shaded area between two curves, as the two traces Plotly needs."""
    edge = {"x": x, "mode": "lines", "line": NO_LINE}
    return [
        go.Scatter(y=edge_1, showlegend=False, hoverinfo="skip", **edge),
        go.Scatter(y=edge_2, fill="tonexty", fillcolor=ColorTheme.to_rgba(color, alpha), **edge, **options),
    ]


def panels(rows: int, cols: int, titles, **options) -> go.Figure:
    """Empty panels, far enough apart for the title of each vertical axis."""
    spacing = {"horizontal_spacing": 0.11 if cols == 3 else 0.13}
    return make_subplots(rows=rows, cols=cols, subplot_titles=titles, **(spacing | options))


def add(fig: go.Figure, row: int, col: int, *traces) -> None:
    """Add traces to one panel of a figure."""
    for trace in traces:
        fig.add_trace(trace, row=row, col=col)


def label_axes(fig: go.Figure, row: int, col: int, x: str | None = None, y: str | None = None) -> None:
    """Titles of the axes of one panel."""
    fig.update_xaxes(title_text=x, row=row, col=col)
    fig.update_yaxes(title_text=y, row=row, col=col)


def finish(fig: go.Figure, rows: int, cols: int, height: int, **layout) -> go.Figure:
    """Apply the theme to a figure made of panels, then the given layout."""
    chart_theme.apply_subplot_theme(fig, num_rows=rows, num_cols=cols)
    return fig.update_layout(height=height, **layout)


def gap_chart(
    names,
    gaps,
    colors,
    text,
    *,
    title: str,
    axis: str,
    hover: str,
    size: int,
    zero_width: float,
    vertical_axis: str | None = None,
) -> go.Figure:
    """Horizontal bars on both sides of zero, first name at the top."""
    fig = go.Figure(bar(gaps, names, colors, text, size, orientation="h", hovertemplate=hover))
    fig.add_vline(x=0, line={"color": WHITE, "width": zero_width})
    fig.update_xaxes(title_text=axis)
    fig.update_yaxes(autorange="reversed", title_text=vertical_axis)
    chart_theme.apply_chart_theme(fig)
    return fig.update_layout(
        title={"text": title, "x": 0.5, "xanchor": "center", "font": {"size": 16, "color": WHITE}},
        height=max(500, len(names) * 25),
    )


def heatmap(z, x, y, text, *, title: str, scale, scale_title: str, axes: tuple[str, str], **options):
    """Heatmap with its values written in the cells."""
    fig = go.Figure(
        go.Heatmap(
            z=z,
            x=x,
            y=y,
            text=text,
            colorscale=scale,
            colorbar={
                "title": {"text": scale_title, "side": "right", "font": {"color": WHITE}},
                "tickfont": {"color": WHITE},
            },
            **options,
        )
    )
    chart_theme.apply_chart_theme(fig, title=title)
    fig.update_xaxes(title_text=axes[0])
    fig.update_yaxes(title_text=axes[1])
    return fig
