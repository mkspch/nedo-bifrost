"""Windows compatibility layer for upstream zhojyu/nedo.

Ensures NeDO runs cleanly on Windows even when Triton is not installed by
providing a fallback stub for `nedo.nn.fused.FusedOptimizer` where
`supports()` returns False so `Solver` transparently uses PyTorch CUDA
(`LearnedOptimizer.forward()`). Also configures persistent Warp kernel cache.
"""
from __future__ import annotations

import os
from pathlib import Path
import sys
import types


def configure_environment(pack_root: Path | None = None) -> None:
    """Configure Warp cache path and ensure third_party/nedo is importable."""
    if pack_root is not None:
        warp_cache = pack_root / "runtime" / ".warp_cache"
        warp_cache.mkdir(parents=True, exist_ok=True)
        os.environ.setdefault("WARP_CACHE_PATH", str(warp_cache))

    # Allow running directly from repo checkout during development
    repo_root = Path(__file__).resolve().parents[2]
    tp_nedo = repo_root / "third_party" / "nedo"
    if tp_nedo.is_dir() and str(tp_nedo) not in sys.path:
        sys.path.insert(0, str(tp_nedo))


def install_triton_fallback_if_needed() -> bool:
    """Install a no-op FusedOptimizer stub if Triton cannot be imported.

    Returns True if Triton is available, False if fallback was installed.
    """
    try:
        import triton  # noqa: F401
        return True
    except Exception:
        pass

    # Pre-populate nedo.nn.fused before nedo.solver.solver imports it
    if "nedo.nn.fused" not in sys.modules:
        stub = types.ModuleType("nedo.nn.fused")

        class FusedOptimizer:
            """Fallback stub when Triton is unavailable on Windows."""

            @staticmethod
            def supports(_network) -> bool:
                return False

            def __init__(self, *_args, **_kwargs):
                raise RuntimeError("FusedOptimizer requires Triton")

        stub.FusedOptimizer = FusedOptimizer
        sys.modules["nedo.nn.fused"] = stub
    return False
