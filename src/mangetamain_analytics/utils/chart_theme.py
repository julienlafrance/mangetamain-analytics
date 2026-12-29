"""Plotly theme of the application."""

from typing import Any

from .color_theme import ColorTheme


def apply_chart_theme(fig: Any, title: str | None = None) -> Any:
    """Apply the theme to a Plotly figure, with an optional title."""
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color=ColorTheme.TEXT_PRIMARY, family="Inter, sans-serif", size=12),
        xaxis=dict(
            showgrid=True,
            gridcolor="#444444",
            gridwidth=1,
            tickfont=dict(color=ColorTheme.TEXT_PRIMARY, size=12),
            title=dict(font=dict(color=ColorTheme.TEXT_SECONDARY, size=13)),
        ),
        yaxis=dict(
            separatethousands=True,
            showgrid=True,
            gridcolor="#444444",
            gridwidth=1,
            tickfont=dict(color=ColorTheme.TEXT_PRIMARY, size=12),
            title=dict(font=dict(color=ColorTheme.TEXT_SECONDARY, size=13)),
        ),
        legend=dict(
            bgcolor="rgba(42, 42, 42, 0.8)",
            bordercolor="#666666",
            borderwidth=1,
            font=dict(color=ColorTheme.TEXT_PRIMARY),
        ),
        hoverlabel=dict(
            bgcolor=ColorTheme.BACKGROUND_CARD,
            font_size=12,
            font_family="Inter, sans-serif",
            font_color=ColorTheme.TEXT_WHITE,
            bordercolor=ColorTheme.PRIMARY,
        ),
        margin=dict(l=60, r=40, t=60, b=60),
        modebar=dict(
            bgcolor="rgba(0,0,0,0)",
            color=ColorTheme.TEXT_SECONDARY,
            activecolor=ColorTheme.PRIMARY,
        ),
    )

    # An empty title would be displayed as "undefined" above the chart.
    if title:
        fig.update_layout(
            title=dict(
                text=title,
                font=dict(color=ColorTheme.PRIMARY, size=16, family="Michroma, sans-serif"),
                x=0.5,
                xanchor="center",
            )
        )

    return fig


def apply_subplot_theme(fig: Any, num_rows: int = 1, num_cols: int = 2) -> Any:
    """Apply the theme to a figure made of subplots."""
    apply_chart_theme(fig)

    for row in range(1, num_rows + 1):
        for col in range(1, num_cols + 1):
            fig.update_xaxes(
                showgrid=True,
                gridcolor="#444444",
                gridwidth=1,
                tickfont=dict(color=ColorTheme.TEXT_PRIMARY, size=12),
                title_font=dict(color=ColorTheme.TEXT_SECONDARY, size=13),
                row=row,
                col=col,
            )
            fig.update_yaxes(
                separatethousands=True,
                showgrid=True,
                gridcolor="#444444",
                gridwidth=1,
                tickfont=dict(color=ColorTheme.TEXT_PRIMARY, size=12),
                title_font=dict(color=ColorTheme.TEXT_SECONDARY, size=13),
                row=row,
                col=col,
            )

    fig.update_annotations(font=dict(color=ColorTheme.PRIMARY, size=13, family="Inter, sans-serif"))

    return fig
