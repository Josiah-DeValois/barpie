"""Theme and palette definitions for barpie."""

from __future__ import annotations

from typing import Dict, List

# Brewer-inspired palette that works well on light backgrounds.
DEFAULT_PALETTE: List[str] = [
    "#276133",
    "#2d8f46",
    "#4caf50",
    "#73c88a",
    "#9bd5aa",
    "#c8e6c9",
]

# Colorblind-friendly palette (Okabe-Ito).
COLORBLIND_PALETTE: List[str] = [
    "#0072B2",
    "#E69F00",
    "#009E73",
    "#D55E00",
    "#56B4E9",
    "#F0E442",
    "#CC79A7",
    "#999999",
]

THEMES: Dict[str, dict] = {
    "default": {
        "rc": {
            "axes.facecolor": "#ffffff",
            "figure.facecolor": "#ffffff",
            "axes.edgecolor": "#e5e5e5",
            "axes.grid": True,
            "grid.alpha": 0.3,
            "grid.color": "#d4d4d4",
            "axes.titlesize": 14,
            "axes.labelsize": 12,
            "xtick.labelsize": 11,
            "ytick.labelsize": 11,
        },
        "palette": DEFAULT_PALETTE,
        "remainder": "#d3d3d3",
    },
    "minimal": {
        "rc": {
            "axes.facecolor": "#ffffff",
            "figure.facecolor": "#ffffff",
            "axes.edgecolor": "#dddddd",
            "axes.grid": False,
            "axes.titlesize": 14,
            "axes.labelsize": 12,
            "xtick.labelsize": 11,
            "ytick.labelsize": 11,
        },
        "palette": ["#4a5568", "#2d3748", "#718096", "#a0aec0", "#cbd5e0"],
        "remainder": "#e2e8f0",
    },
    "dark": {
        "rc": {
            "axes.facecolor": "#0f172a",
            "figure.facecolor": "#0f172a",
            "axes.edgecolor": "#1f2937",
            "axes.grid": True,
            "grid.alpha": 0.35,
            "grid.color": "#1f2937",
            "text.color": "#e5e7eb",
            "axes.labelcolor": "#e5e7eb",
            "xtick.color": "#e5e7eb",
            "ytick.color": "#e5e7eb",
            "axes.titlesize": 15,
            "axes.labelsize": 13,
            "xtick.labelsize": 12,
            "ytick.labelsize": 12,
        },
        "palette": ["#22d3ee", "#a78bfa", "#38bdf8", "#f472b6", "#c084fc"],
        "remainder": "#334155",
    },
    "presentation": {
        "rc": {
            "axes.facecolor": "#ffffff",
            "figure.facecolor": "#ffffff",
            "axes.edgecolor": "#e5e7eb",
            "axes.grid": False,
            "axes.titlesize": 16,
            "axes.labelsize": 14,
            "xtick.labelsize": 12,
            "ytick.labelsize": 12,
        },
        "palette": ["#f97316", "#2563eb", "#0ea5e9", "#22c55e", "#eab308"],
        "remainder": "#e5e7eb",
    },
}


__all__ = ["THEMES", "DEFAULT_PALETTE", "COLORBLIND_PALETTE"]
