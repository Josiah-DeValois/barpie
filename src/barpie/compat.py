"""Small compatibility helpers for environments with older NumPy or strict sandboxes."""

from __future__ import annotations

import os
from typing import Any

# Avoid OpenMP shared-memory issues in constrained sandboxes.
os.environ.setdefault("MKL_THREADING_LAYER", "SEQUENTIAL")


def patch_numpy_typing() -> None:
    """Ensure numpy.typing exposes NDArray for Pillow/Matplotlib imports."""
    try:
        import numpy.typing as npt  # noqa: WPS433
    except Exception:
        return

    if hasattr(npt, "NDArray"):
        return

    class _FakeNDArray:
        @classmethod
        def __class_getitem__(cls, _item: Any) -> "._FakeNDArray":  # type: ignore
            return cls

    try:
        npt.NDArray = _FakeNDArray  # type: ignore[attr-defined]
    except Exception:
        # Best-effort; if this fails the user likely has a modern NumPy anyway.
        return


__all__ = ["patch_numpy_typing"]
