"""Artist-friendly Collision Search Mode adapter for NeDO self-collision.

Maps the `nedo_solver_settings.collision_search_mode` dropdown:
  - "Standard (Spatial Hash)" : upstream NeDO spatial hash grid (exact, default)
  - "Fast Dense (Meshlet)"    : temporal contact reuse tuned for dense/spiky meshes
  - "Fast Coherent (BVH8)"    : wider contact buffer reuse for coherent motion

Inspired by the temporal reuse & meshlet/BVH8 strategies benchmarked in
`LuckyIYI/fast-collision-detection`.
"""
from __future__ import annotations

from dataclasses import replace

COLLISION_MODES = (
    "Standard (Spatial Hash)",
    "Fast Dense (Meshlet)",
    "Fast Coherent (BVH8)",
)


def apply_collision_search_mode(solver_cfg, mode: str):
    """Return a tuned SolverConfig for the selected artist-friendly collision search mode."""
    m = str(mode or "Standard (Spatial Hash)")
    has_counting = hasattr(solver_cfg, "collision_backend")
    if m == "Fast Dense (Meshlet)":
        # Use upstream NeDO's decoupled two-stage counting-sort GPU collision backend
        # (16-bucket distance-tagged narrow phase + early DAT cutoff) when available.
        kw = {"reuse_contacts": True, "query_radius": max(solver_cfg.query_radius * 0.9, 0.005)}
        if has_counting:
            kw["collision_backend"] = "counting"
        return replace(solver_cfg, **kw)
    if m == "Fast Coherent (BVH8)":
        # Wider query radius with contact reuse + counting backend for coherent character motion
        kw = {"reuse_contacts": True, "query_radius": solver_cfg.query_radius * 1.1}
        if has_counting:
            kw["collision_backend"] = "counting"
        return replace(solver_cfg, **kw)
    return replace(solver_cfg, reuse_contacts=True)
