"""Bar + pie helper focused on part-of-whole storytelling."""

from __future__ import annotations

from typing import Any, Callable, Iterable, Sequence

from .compat import patch_numpy_typing

patch_numpy_typing()

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from .themes import THEMES
from .utils import (
    InputData,
    lighten_color,
    px_to_data_offset,
    resolve_data,
    resolve_formatter,
    resolve_palette,
    resolve_theme,
    sort_series,
)


def barpie(
    categories: Sequence[str] | None = None,
    values: Sequence[float] | None = None,
    percents: Sequence[float] | None = None,
    *,
    data: Iterable | None = None,
    category_col: str | None = None,
    value_col: str | None = None,
    percent_col: str | None = None,
    colors: Sequence[str] | str | None = None,
    palette: str | None = None,
    theme: str = "default",
    remainder_color: str | None = None,
    orientation: str = "horizontal",
    sort: str | None = None,
    sort_by: str = "value",
    gap_px: float = 40.0,
    pie_diameter_mode: str = "bar_height",
    pie_diameter_px: float | None = None,
    show_bar_values: bool = True,
    show_percent_labels: bool = True,
    show_value_axis: bool = False,
    show_grid: bool = False,
    value_format: str | Callable[[float], str] = "{:,.0f}",
    percent_format: str | Callable[[float], str] = "{:.0f}%",
    figsize: tuple[int, int] = (8, 4),
    dpi: int | None = None,
    bar_kwargs: dict | None = None,
    pie_kwargs: dict | None = None,
    highlight: str | int | None = None,
    highlight_color: str | None = None,
    inner_radius: float = 0.0,
    legend: bool = False,
    title: str | None = None,
    xlabel: str | None = None,
    ylabel: str | None = None,
    savepath: str | None = None,
) -> tuple[plt.Figure, plt.Axes, list[plt.Axes]]:
    """
    Draw a bar chart with aligned pies showing each bar's share of the whole.

    Parameters
    ----------
    categories, values, percents:
        1D sequences describing the data. Percents are optional and will be
        computed from values if omitted (values / total * 100).
    data, category_col, value_col, percent_col:
        Alternative input source. Accepts an iterable of rows or a pandas
        DataFrame when column names are provided.
    colors, palette, theme:
        Color controls. `colors` can be a single color, list of colors, or a
        palette name (e.g., "colorblind"). `palette` overrides theme palette.
    remainder_color:
        Color for the unfilled portion of each pie. Defaults to the theme's
        remainder color.
    orientation:
        "horizontal" (default) or "vertical".
    sort / sort_by:
        Sort bars by "value" or "percent" in ascending/descending order.
    gap_px:
        Pixel gap between the end of the bar and the start of each pie.
    pie_diameter_mode:
        "bar_height" to match the bar thickness, or "fixed_px" to force a size
        via `pie_diameter_px`.
    show_bar_values / show_percent_labels / show_value_axis / show_grid:
        Toggle value labels on bars, percent labels beside pies, numeric ticks on
        the value axis, and axis gridlines.
    value_format / percent_format:
        Either format strings or callables accepting a float.
    highlight:
        Category name or index to emphasize; non-highlight bars/pies are
        de-emphasized.
    inner_radius:
        Fractional inner radius for donut pies (0 = full pie).
    legend:
        If True, adds a legend explaining colored vs remainder slices.
    title, xlabel, ylabel:
        Optional text labels for the chart.
    savepath:
        If provided, saves the figure to disk (respects `dpi`).

    Returns
    -------
    fig, ax, pie_axes
        Matplotlib figure, main axis, and the list of pie axes.
    """

    theme_cfg = resolve_theme(theme)
    rc_context = theme_cfg["rc"]

    # Data resolution + sorting
    data_resolved = resolve_data(
        categories=categories,
        values=values,
        percents=percents,
        data=data,
        category_col=category_col,
        value_col=value_col,
        percent_col=percent_col,
    )
    data_resolved = sort_series(data_resolved.categories, data_resolved.values, data_resolved.percents, sort, by=sort_by)

    cats = data_resolved.categories
    vals = data_resolved.values
    pcts = data_resolved.percents

    bar_kwargs = bar_kwargs or {}
    pie_kwargs = pie_kwargs or {}
    orientation = orientation.lower()
    pie_diameter_mode = pie_diameter_mode.lower()
    remainder_color = remainder_color or theme_cfg["remainder"]

    if orientation not in {"horizontal", "vertical"}:
        raise ValueError("orientation must be 'horizontal' or 'vertical'")
    if pie_diameter_mode not in {"bar_height", "fixed_px"}:
        raise ValueError("pie_diameter_mode must be 'bar_height' or 'fixed_px'")

    percent_fmt = resolve_formatter(percent_format)
    value_fmt = resolve_formatter(value_format)

    bar_colors = resolve_palette(colors, palette, len(cats), theme)

    highlight_idx = _resolve_highlight(highlight, cats)
    if highlight_idx is not None:
        faded = [lighten_color(c, amount=0.55) for c in bar_colors]
        bar_colors = [
            highlight_color or bar_colors[highlight_idx]
            if i == highlight_idx
            else faded[i]
            for i in range(len(bar_colors))
        ]

    with plt.rc_context(rc_context):
        fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
        pie_axes: list[plt.Axes] = []

        if orientation == "horizontal":
            ax.set_xlabel(xlabel or "Value")
            ax.set_ylabel(ylabel or "")
        else:
            ax.set_ylabel(ylabel or "Value")
            ax.set_xlabel(xlabel or "")

        if title:
            _set_title(ax, title, orientation)

        if orientation == "horizontal":
            pie_axes = _draw_horizontal(
                fig,
                ax,
                cats,
                vals,
                pcts,
                bar_colors,
                remainder_color,
                gap_px,
                pie_diameter_mode,
                pie_diameter_px,
                show_bar_values,
                show_percent_labels,
                show_value_axis,
                show_grid,
                value_fmt,
                percent_fmt,
                pie_kwargs,
                bar_kwargs,
                inner_radius,
            )
        else:
            pie_axes = _draw_vertical(
                fig,
                ax,
                cats,
                vals,
                pcts,
                bar_colors,
                remainder_color,
                gap_px,
                pie_diameter_mode,
                pie_diameter_px,
                show_bar_values,
                show_percent_labels,
                show_value_axis,
                show_grid,
                value_fmt,
                percent_fmt,
                pie_kwargs,
                bar_kwargs,
                inner_radius,
            )

        if legend:
            _add_legend(ax, bar_colors, remainder_color)

        if savepath:
            fig.savefig(savepath, dpi=dpi, bbox_inches="tight")

    return fig, ax, pie_axes


def _draw_horizontal(
    fig: plt.Figure,
    ax: plt.Axes,
    categories: list[str],
    values: np.ndarray,
    percents: np.ndarray,
    bar_colors: list[str],
    remainder_color: str,
    gap_px: float,
    pie_diameter_mode: str,
    pie_diameter_px: float | None,
    show_bar_values: bool,
    show_percent_labels: bool,
    show_value_axis: bool,
    show_grid: bool,
    value_fmt: Callable[[float], str],
    percent_fmt: Callable[[float], str],
    pie_kwargs: dict,
    bar_kwargs: dict,
    inner_radius: float,
) -> list[plt.Axes]:
    y_pos = np.arange(len(categories))
    default_height = 0.8
    bar_kwargs = {**{"color": bar_colors, "height": default_height}, **bar_kwargs}
    bars = ax.barh(y_pos, values, **bar_kwargs)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(categories)
    ax.invert_yaxis()
    ax.grid(show_grid)
    if not show_value_axis:
        ax.set_xticks([])
    else:
        ax.xaxis.set_ticks_position("bottom")
        ax.tick_params(axis="x", which="both", length=3)

    _clean_axes(ax, keep_value_axis=show_value_axis, orientation="horizontal")

    if show_bar_values:
        dx = px_to_data_offset(ax, 6, axis="x")
        for bar, val in zip(bars, values):
            ax.text(
                bar.get_width() + dx,
                bar.get_y() + bar.get_height() / 2,
                value_fmt(float(val)),
                va="center",
                ha="left",
            )

    fig.tight_layout()
    fig.canvas.draw()

    pie_axes: list[plt.Axes] = []
    trans = ax.transData
    inv_fig = fig.transFigure.inverted()

    # Compute bar thickness in pixels
    first_bar = bars[0]
    _, y0_px = trans.transform((0, first_bar.get_y()))
    _, y1_px = trans.transform((0, first_bar.get_y() + first_bar.get_height()))
    bar_thickness_px = abs(y1_px - y0_px)

    pie_diam_px = _resolve_pie_diameter_px(bar_thickness_px, pie_diameter_mode, pie_diameter_px)

    max_width = float(np.max(values)) if len(values) else 0.0
    x_end_px, _ = trans.transform((max_width, 0))
    pie_center_x_px = x_end_px + gap_px + pie_diam_px / 2.0

    startangle = pie_kwargs.get("startangle", 90)
    counterclock = pie_kwargs.get("counterclock", False)
    wedge_defaults = {
        "linewidth": pie_kwargs.get("linewidth", 0),
        "edgecolor": pie_kwargs.get("edgecolor", "white"),
    }
    width = 1 - max(0.0, min(inner_radius, 0.95))
    if inner_radius > 0:
        wedge_defaults["width"] = width

    for idx, bar in enumerate(bars):
        y_center_data = bar.get_y() + bar.get_height() / 2.0
        _, y_center_px = trans.transform((0, y_center_data))

        left_px = pie_center_x_px - pie_diam_px / 2.0
        bottom_px = y_center_px - pie_diam_px / 2.0
        right_px = left_px + pie_diam_px
        top_px = bottom_px + pie_diam_px

        left_fig, bottom_fig = inv_fig.transform((left_px, bottom_px))
        right_fig, top_fig = inv_fig.transform((right_px, top_px))
        width_fig = right_fig - left_fig
        height_fig = top_fig - bottom_fig

        pie_ax = fig.add_axes([left_fig, bottom_fig, width_fig, height_fig])
        pie_ax.pie(
            [percents[idx], max(0.0, 100.0 - percents[idx])],
            colors=[bar_colors[idx], remainder_color],
            startangle=startangle,
            counterclock=counterclock,
            wedgeprops=wedge_defaults,
        )
        pie_ax.set_aspect("equal")
        pie_ax.axis("off")

        if show_percent_labels:
            cx_fig, cy_fig = inv_fig.transform((pie_center_x_px, y_center_px))
            fig.text(
                cx_fig + width_fig * 1.05,
                cy_fig,
                percent_fmt(float(percents[idx])),
                va="center",
                ha="left",
            )

        pie_axes.append(pie_ax)

    return pie_axes


def _draw_vertical(
    fig: plt.Figure,
    ax: plt.Axes,
    categories: list[str],
    values: np.ndarray,
    percents: np.ndarray,
    bar_colors: list[str],
    remainder_color: str,
    gap_px: float,
    pie_diameter_mode: str,
    pie_diameter_px: float | None,
    show_bar_values: bool,
    show_percent_labels: bool,
    show_value_axis: bool,
    show_grid: bool,
    value_fmt: Callable[[float], str],
    percent_fmt: Callable[[float], str],
    pie_kwargs: dict,
    bar_kwargs: dict,
    inner_radius: float,
) -> list[plt.Axes]:
    x_pos = np.arange(len(categories))
    default_width = 0.8
    bar_kwargs = {**{"color": bar_colors, "width": default_width}, **bar_kwargs}
    bars = ax.bar(x_pos, values, **bar_kwargs)

    max_height = float(np.max(values)) if len(values) else 0.0
    # Add headroom so pies and title do not collide with bars
    if max_height > 0:
        ax.set_ylim(0, max_height * 1.2)

    ax.set_xticks(x_pos)
    ax.set_xticklabels(categories)
    ax.grid(show_grid)
    if not show_value_axis:
        ax.set_yticks([])
    else:
        ax.yaxis.set_ticks_position("left")
        ax.tick_params(axis="y", which="both", length=3)

    _clean_axes(ax, keep_value_axis=show_value_axis, orientation="vertical")

    if show_bar_values:
        dy = px_to_data_offset(ax, 6, axis="y")
        for bar, val in zip(bars, values):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + dy,
                value_fmt(float(val)),
                va="bottom",
                ha="center",
            )

    fig.tight_layout()
    fig.canvas.draw()

    pie_axes: list[plt.Axes] = []
    trans = ax.transData
    inv_fig = fig.transFigure.inverted()
    renderer = fig.canvas.get_renderer()
    title_bottom_px = None
    if ax.get_title():
        try:
            title_bbox = ax.title.get_window_extent(renderer=renderer)
            title_bottom_px = title_bbox.y0
        except Exception:
            title_bottom_px = None

    first_bar = bars[0]
    x0_px, _ = trans.transform((first_bar.get_x(), 0))
    x1_px, _ = trans.transform((first_bar.get_x() + first_bar.get_width(), 0))
    bar_thickness_px = abs(x1_px - x0_px)
    pie_diam_px = _resolve_pie_diameter_px(bar_thickness_px, pie_diameter_mode, pie_diameter_px)

    _, y_end_px = trans.transform((0, max_height))
    base_center_y_px = y_end_px + gap_px + pie_diam_px / 2.0

    pie_center_y_px = base_center_y_px
    top_limit_px = None
    if title_bottom_px is not None:
        pad_px = 6.0
        top_limit_px = title_bottom_px - pie_diam_px / 2.0 - pad_px
        pie_center_y_px = min(pie_center_y_px, top_limit_px)

    # Keep pies clear of the bar tops, respecting the configured gap
    min_center_px = y_end_px + gap_px + pie_diam_px / 2.0
    if top_limit_px is not None and min_center_px > top_limit_px:
        pie_center_y_px = top_limit_px
    elif pie_center_y_px < min_center_px:
        pie_center_y_px = min_center_px

    # If the gap collapsed, nudge pies up while staying under the title if possible
    current_gap_px = (pie_center_y_px - pie_diam_px / 2.0) - y_end_px
    min_gap_px = 6.0
    if current_gap_px < min_gap_px:
        pie_center_y_px += min_gap_px - current_gap_px
        if top_limit_px is not None:
            pie_center_y_px = min(pie_center_y_px, top_limit_px)

    startangle = pie_kwargs.get("startangle", 90)
    counterclock = pie_kwargs.get("counterclock", False)
    wedge_defaults = {
        "linewidth": pie_kwargs.get("linewidth", 0),
        "edgecolor": pie_kwargs.get("edgecolor", "white"),
    }
    width = 1 - max(0.0, min(inner_radius, 0.95))
    if inner_radius > 0:
        wedge_defaults["width"] = width

    for idx, bar in enumerate(bars):
        x_center_data = bar.get_x() + bar.get_width() / 2.0
        x_center_px, _ = trans.transform((x_center_data, 0))

        left_px = x_center_px - pie_diam_px / 2.0
        bottom_px = pie_center_y_px - pie_diam_px / 2.0
        right_px = left_px + pie_diam_px
        top_px = bottom_px + pie_diam_px

        left_fig, bottom_fig = inv_fig.transform((left_px, bottom_px))
        right_fig, top_fig = inv_fig.transform((right_px, top_px))
        width_fig = right_fig - left_fig
        height_fig = top_fig - bottom_fig

        pie_ax = fig.add_axes([left_fig, bottom_fig, width_fig, height_fig])
        pie_ax.pie(
            [percents[idx], max(0.0, 100.0 - percents[idx])],
            colors=[bar_colors[idx], remainder_color],
            startangle=startangle,
            counterclock=counterclock,
            wedgeprops=wedge_defaults,
        )
        pie_ax.set_aspect("equal")
        pie_ax.axis("off")

        if show_percent_labels:
            cx_fig, cy_fig = inv_fig.transform((x_center_px, pie_center_y_px))
            fig.text(
                cx_fig + width_fig * 1.05,
                cy_fig,
                percent_fmt(float(percents[idx])),
                va="center",
                ha="left",
            )

        pie_axes.append(pie_ax)

    return pie_axes


def _resolve_pie_diameter_px(bar_thickness_px: float, mode: str, override_px: float | None) -> float:
    if mode == "bar_height":
        return bar_thickness_px
    if override_px is None:
        raise ValueError("pie_diameter_px is required when pie_diameter_mode='fixed_px'")
    return override_px


def _resolve_highlight(highlight: str | int | None, categories: list[str]) -> int | None:
    if highlight is None:
        return None
    if isinstance(highlight, int):
        if highlight < 0 or highlight >= len(categories):
            raise ValueError("highlight index out of range")
        return highlight
    if highlight not in categories:
        raise ValueError(f"highlight '{highlight}' not found in categories")
    return categories.index(highlight)


def _add_legend(ax: plt.Axes, bar_colors: list[str], remainder_color: str) -> None:
    from matplotlib.patches import Patch

    handles = [
        Patch(facecolor=bar_colors[0], label="Bar share"),
        Patch(facecolor=remainder_color, label="Remainder"),
    ]
    ax.legend(handles=handles, title="Pie slices", loc="upper right")


def _set_title(ax: plt.Axes, title: str, orientation: str) -> None:
    pad = 14
    if orientation == "horizontal":
        ax.set_title(title, loc="left", pad=pad)
        return
    ax.set_title(title, pad=pad)


def _clean_axes(ax: plt.Axes, *, keep_value_axis: bool, orientation: str) -> None:
    value_spine = "bottom" if orientation == "horizontal" else "left"
    for name, spine in ax.spines.items():
        if keep_value_axis and name == value_spine:
            spine.set_visible(True)
            continue
        spine.set_visible(False)


def barpie_simple(
    values: Sequence[float],
    percents: Sequence[float] | None = None,
    *,
    color: str = "#4a5568",
    theme: str = "default",
    gap_px: float = 30.0,
    inner_radius: float = 0.0,
    dpi: int | None = None,
) -> tuple[plt.Figure, plt.Axes, list[plt.Axes]]:
    """
    Quick helper: horizontal bars, auto categories, minimal styling.

    Produces a horizontal BarPie with:
    - Auto-labeled categories: Category 1, Category 2, ...
    - No title, axis labels, or numeric ticks
    - Single-color bars/pies
    """

    categories = [f"Category {idx + 1}" for idx in range(len(values))]
    return barpie(
        categories=categories,
        values=values,
        percents=percents,
        colors=color,
        theme=theme,
        gap_px=gap_px,
        inner_radius=inner_radius,
        orientation="horizontal",
        show_bar_values=False,
        show_percent_labels=False,
        show_value_axis=False,
        show_grid=False,
        title=None,
        xlabel="",
        ylabel="",
        dpi=dpi,
    )


def bar_pies(*args, **kwargs):
    """Backward compatible alias for existing users."""
    return barpie(*args, **kwargs)


__all__ = ["barpie", "barpie_simple", "bar_pies"]
