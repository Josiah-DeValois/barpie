"""Utility helpers for data handling, validation, and styling."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Iterable, List, Sequence, Tuple

from .compat import patch_numpy_typing

patch_numpy_typing()

import matplotlib.colors as mcolors  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from .themes import COLORBLIND_PALETTE, THEMES


@dataclass
class InputData:
    categories: List[str]
    values: np.ndarray
    percents: np.ndarray


def _as_1d_array(values: Sequence[float] | np.ndarray, name: str) -> np.ndarray:
    try:
        arr = np.asarray(values, dtype=float).reshape(-1)
    except Exception as exc:  # pragma: no cover - defensive
        raise ValueError(f"{name} must be a 1D numeric sequence") from exc
    if arr.size == 0:
        raise ValueError(f"{name} must not be empty")
    if not np.isfinite(arr).all():
        raise ValueError(f"{name} contains non-finite values")
    return arr


def _format_value(val: float, formatter: str | Callable[[float], str]) -> str:
    if callable(formatter):
        return formatter(val)
    return formatter.format(val)


def resolve_theme(name: str) -> dict:
    name = name.lower()
    if name not in THEMES:
        raise ValueError(f"theme must be one of {sorted(THEMES)}, got '{name}'")
    return THEMES[name]


def resolve_palette(
    colors: Sequence[str] | str | None,
    palette: str | None,
    n: int,
    theme_name: str,
) -> List[str]:
    """
    Pick a palette for bars/pies.

    colors:
        - None: use theme palette
        - str:
            - if matches palette name -> use that palette
            - otherwise treat as a single color for all bars
        - list: must match number of bars
    palette:
        Overrides palette name when colors is None.
    """

    theme = resolve_theme(theme_name)
    available_palettes = {theme_name, "default", "colorblind", "minimal", "dark", "presentation"}

    # Palette override
    palette_name = palette or theme_name
    palette_name = palette_name.lower()
    if palette_name not in available_palettes:
        palette_name = theme_name

    def palette_from_name(name: str) -> List[str]:
        if name == "colorblind":
            return COLORBLIND_PALETTE
        if name in THEMES:
            return THEMES[name]["palette"]
        return theme["palette"]

    if colors is None:
        base = palette_from_name(palette_name)
        return _cycle_palette(base, n)

    if isinstance(colors, str):
        if colors.lower() in available_palettes:
            base = palette_from_name(colors.lower())
            return _cycle_palette(base, n)
        _validate_color(colors)
        return [colors] * n

    try:
        colors_list = list(colors)
    except TypeError as exc:  # pragma: no cover - defensive
        raise ValueError("colors must be a string, list of strings, or palette name") from exc

    if len(colors_list) != n:
        raise ValueError(f"expected {n} colors, received {len(colors_list)}")
    for color in colors_list:
        _validate_color(color)
    return list(colors_list)


def _cycle_palette(palette: List[str], n: int) -> List[str]:
    if not palette:
        raise ValueError("palette is empty")
    return [palette[i % len(palette)] for i in range(n)]


def _validate_color(color: str) -> None:
    try:
        mcolors.to_rgba(color)
    except ValueError as exc:  # pragma: no cover - defensive
        raise ValueError(f"invalid Matplotlib color '{color}'") from exc


def resolve_data(
    categories: Sequence[str] | None,
    values: Sequence[float] | None,
    percents: Sequence[float] | None,
    data: Iterable | None = None,
    category_col: str | None = None,
    value_col: str | None = None,
    percent_col: str | None = None,
) -> InputData:
    """
    Normalize input into categories, values, percents.

    Accepted shapes:
        - Explicit categories + values (+ percents)
        - Iterable of (category, value) or (category, value, percent)
        - pandas DataFrame with columns specified by category_col/value_col/percent_col
    """
    if data is not None:
        categories, values, percents = _from_data_iterable(
            data, category_col, value_col, percent_col
        )

    if categories is None or values is None:
        raise ValueError("categories and values are required")

    cats = [str(c) for c in categories]
    vals = _as_1d_array(values, "values")

    if percents is not None:
        pcts = _as_1d_array(percents, "percents")
        if pcts.size != vals.size:
            raise ValueError(f"expected {vals.size} percents, received {pcts.size}")
    else:
        total = float(np.sum(vals))
        if total <= 0:
            raise ValueError("values must sum to a positive total to compute percents")
        pcts = (vals / total) * 100.0

    if len(cats) != vals.size:
        raise ValueError(f"expected {vals.size} categories, received {len(cats)}")

    if (vals < 0).any():
        raise ValueError("values must be non-negative")
    if (pcts < 0).any():
        raise ValueError("percents must be non-negative")

    # Accept percents provided as 0-1 or 0-100
    if np.max(pcts) <= 1.0:
        pcts = pcts * 100.0

    pct_total = float(np.sum(pcts))
    if abs(pct_total - 100.0) > 1.0:
        raise ValueError(f"percents must sum to ~100 (got {pct_total:.2f})")

    return InputData(categories=cats, values=vals, percents=pcts)


def _from_data_iterable(
    data: Iterable,
    category_col: str | None,
    value_col: str | None,
    percent_col: str | None,
) -> Tuple[Sequence[str], Sequence[float], Sequence[float] | None]:
    """Extract columns from a DataFrame, mapping, or tuple rows."""
    # pandas DataFrame support (optional dependency)
    try:  # pragma: no cover - optional
        import pandas as pd
    except Exception:  # pragma: no cover - optional
        pd = None

    if pd is not None and isinstance(data, pd.DataFrame):
        if category_col is None or value_col is None:
            raise ValueError("category_col and value_col are required for DataFrame input")
        categories = data[category_col].tolist()
        values = data[value_col].to_numpy()
        percents = data[percent_col].to_numpy() if percent_col and percent_col in data else None
        return categories, values, percents

    # Iterable of tuples/mappings
    try:
        rows = list(data)
    except TypeError as exc:  # pragma: no cover - defensive
        raise ValueError("data must be an iterable of rows") from exc

    if not rows:
        raise ValueError("data must not be empty")

    first = rows[0]
    if isinstance(first, dict):
        if category_col is None or value_col is None:
            raise ValueError("category_col and value_col are required for mapping rows")
        categories = [row[category_col] for row in rows]
        values = [row[value_col] for row in rows]
        percents = [row[percent_col] for row in rows] if percent_col else None
        return categories, values, percents

    try:
        tuples = [tuple(row) for row in rows]
    except Exception as exc:  # pragma: no cover - defensive
        raise ValueError("data rows must be tuple-like") from exc

    if len(tuples[0]) < 2:
        raise ValueError("each data row must have at least (category, value)")

    categories = [t[0] for t in tuples]
    values = [t[1] for t in tuples]
    percents = [t[2] for t in tuples] if len(tuples[0]) >= 3 else None
    return categories, values, percents


def resolve_formatter(formatter: str | Callable[[float], str]) -> Callable[[float], str]:
    return lambda x: _format_value(x, formatter)


def sort_series(
    cats: List[str], values: np.ndarray, percents: np.ndarray, order: str | None, by: str = "value"
) -> InputData:
    if order is None:
        return InputData(cats, values, percents)

    order = order.lower()
    if order not in {"asc", "desc"}:
        raise ValueError("sort must be None, 'asc', or 'desc'")
    if by not in {"value", "percent"}:
        raise ValueError("sort key must be 'value' or 'percent'")

    key = values if by == "value" else percents
    idx = np.argsort(key)
    if order == "desc":
        idx = idx[::-1]

    cats_sorted = [cats[i] for i in idx]
    vals_sorted = values[idx]
    pcts_sorted = percents[idx]
    return InputData(cats_sorted, vals_sorted, pcts_sorted)


def px_to_data_offset(ax: plt.Axes, px: float, axis: str = "x") -> float:
    """Convert a pixel offset to data units along x or y."""
    inv = ax.transData.inverted()
    if axis == "x":
        x0, _ = inv.transform((0, 0))
        x1, _ = inv.transform((px, 0))
        return x1 - x0
    x0, y0 = inv.transform((0, 0))
    x1, y1 = inv.transform((0, px))
    return y1 - y0


def lighten_color(color: str, amount: float = 0.35) -> Tuple[float, float, float, float]:
    """Lighten a color by mixing it with white."""
    c = np.array(mcolors.to_rgba(color))
    white = np.array([1, 1, 1, c[3]])
    return tuple((1 - amount) * c + amount * white)


__all__ = [
    "InputData",
    "resolve_data",
    "resolve_palette",
    "resolve_theme",
    "resolve_formatter",
    "sort_series",
    "px_to_data_offset",
    "lighten_color",
]
