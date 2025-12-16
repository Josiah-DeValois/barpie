import os

from barpie.compat import patch_numpy_typing

# Keep MKL threading tame for sandboxes and patch numpy.typing for Pillow.
os.environ.setdefault("MKL_THREADING_LAYER", "SEQUENTIAL")
patch_numpy_typing()
