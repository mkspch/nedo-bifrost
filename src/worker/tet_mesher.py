"""Surface-to-tetrahedral volumetric mesh generator for Simulation::NeDO::tetrahedralize_mesh.

Supports two modes:
  - `fTetWild` (default): Boundary-conforming, inversion-free tetrahedralization via
    `pytetwild` (fTetWild SIGGRAPH 2020), robust to non-watertight and self-intersecting meshes.
  - `VoxelCage`: Fast uniform Kuhn-split (6 tets/voxel) tetrahedral grid culled by
    NVIDIA Warp SDF (`wp.mesh_query_point_sign_normal`) — zero external dependencies.
"""
from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path
from typing import Any

import numpy as np

_PYFTETWILD_MOD: Any = None


def _load_pyftetwild():
    """Load pytetwild's compiled C++ extension directly without requiring PyVista."""
    global _PYFTETWILD_MOD
    if _PYFTETWILD_MOD is not None:
        return _PYFTETWILD_MOD

    # Find pytetwild package directory in sys.path / site-packages
    pkg_dir: Path | None = None
    for sp in sys.path:
        cand = Path(sp) / "pytetwild"
        if cand.is_dir():
            pkg_dir = cand
            break
    if pkg_dir is None:
        raise ImportError("pytetwild is not installed in the portable Python runtime.")

    libs_dir = pkg_dir.parent / "pytetwild.libs"
    if libs_dir.is_dir() and hasattr(os, "add_dll_directory"):
        os.add_dll_directory(str(libs_dir))

    pyd_files = sorted(pkg_dir.glob("PyfTetWildWrapper*.pyd")) + sorted(pkg_dir.glob("PyfTetWildWrapper*.so"))
    if not pyd_files:
        raise ImportError(f"PyfTetWildWrapper binary not found in {pkg_dir}")

    spec = importlib.util.spec_from_file_location("PyfTetWildWrapper", str(pyd_files[0]))
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not create module spec for {pyd_files[0]}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    _PYFTETWILD_MOD = mod
    return mod


def _ensure_positive_volumes(verts: np.ndarray, tets: np.ndarray) -> np.ndarray:
    """Guarantee every tetrahedron has strictly positive signed volume (required by NeDO FEM)."""
    v0 = verts[tets[:, 0]]
    v1 = verts[tets[:, 1]]
    v2 = verts[tets[:, 2]]
    v3 = verts[tets[:, 3]]
    det = np.einsum("ij,ij->i", np.cross(v1 - v0, v2 - v0), v3 - v0)
    fixed = tets.copy()
    inv = det < 0.0
    if np.any(inv):
        fixed[inv, 1], fixed[inv, 2] = tets[inv, 2], tets[inv, 1]
    # Drop degenerate zero-volume tets if any
    keep = np.abs(det) > 1e-18
    if not np.all(keep):
        fixed = fixed[keep]
    return fixed.astype(np.int32, copy=False)


def extract_boundary_triangles(verts: np.ndarray, tets: np.ndarray) -> np.ndarray:
    """Extract outward-oriented surface boundary triangles (faces belonging to exactly 1 tet)."""
    if len(tets) == 0:
        return np.empty((0, 3), dtype=np.int32)
    # For a positive-volume tet (0,1,2,3) with det((v1-v0)x(v2-v0) . (v3-v0)) > 0,
    # the outward-facing CCW faces are:
    #   (0, 2, 1) [opposite 3], (0, 1, 3) [opposite 2], (1, 2, 3) [opposite 0], (2, 0, 3) [opposite 1]
    f0 = tets[:, [0, 2, 1]]
    f1 = tets[:, [0, 1, 3]]
    f2 = tets[:, [1, 2, 3]]
    f3 = tets[:, [2, 0, 3]]
    all_faces = np.vstack([f0, f1, f2, f3])
    sorted_faces = np.sort(all_faces, axis=1)
    _, idx, counts = np.unique(sorted_faces, axis=0, return_index=True, return_counts=True)
    bnd = all_faces[idx[counts == 1]].astype(np.int32, copy=False)
    return bnd


def _tetrahedralize_ftetwild(
    positions: np.ndarray,
    faces: np.ndarray,
    edge_length_factor: float = 0.05,
    envelope_epsilon: float = 1e-3,
    optimize: bool = True,
) -> tuple[np.ndarray, np.ndarray]:
    wrapper = _load_pyftetwild()
    v64 = np.ascontiguousarray(positions, dtype=np.float64)
    f32 = np.ascontiguousarray(faces, dtype=np.uint32)
    elf = float(np.clip(edge_length_factor, 1e-4, 1.0))
    eps = float(np.clip(envelope_epsilon, 1e-5, 0.25))
    empty_v = np.empty((0, 3), dtype=np.float64)
    empty_t = np.empty((0, 4), dtype=np.int32)
    empty_s = np.empty((0,), dtype=np.float64)
    out_v, out_t = wrapper.tetrahedralize_mesh(
        v64,
        f32,
        bool(optimize),
        False,   # skip_simplify
        elf,     # edge_length_fac
        0.0,     # edge_length_abs
        eps,     # epsilon
        10.0,    # stop_energy
        False,   # coarsen
        0,       # num_threads (auto)
        80,      # num_opt_iter
        6,       # loglevel (minimal)
        True,    # quiet
        False,   # vtk_ordering
        False,   # disable_filtering
        empty_v,
        empty_t,
        empty_s,
    )
    return np.ascontiguousarray(out_v, dtype=np.float32), np.ascontiguousarray(out_t, dtype=np.int32)


def _tetrahedralize_voxel_cage(
    positions: np.ndarray,
    faces: np.ndarray,
    edge_length_factor: float = 0.05,
    voxel_size: float = 0.0,
) -> tuple[np.ndarray, np.ndarray]:
    """Build a uniform Kuhn-split (6 tets/voxel) tetrahedral grid culled by Warp SDF."""
    import warp as wp

    wp.init()
    pos32 = np.ascontiguousarray(positions, dtype=np.float32)
    faces32 = np.ascontiguousarray(faces, dtype=np.int32)

    pmin = pos32.min(axis=0)
    pmax = pos32.max(axis=0)
    ext = pmax - pmin
    diag = float(np.linalg.norm(ext))
    if diag < 1e-6:
        raise ValueError("Input mesh bounding box is degenerate.")

    h = float(voxel_size) if voxel_size > 1e-6 else max(diag * float(np.clip(edge_length_factor, 0.01, 0.5)), diag / 80.0)
    pad = h * 0.5
    origin = pmin - pad
    dims = np.maximum(np.ceil((ext + 2.0 * pad) / h).astype(np.int32), 1)
    # Safety cap to prevent accidental OOM if user types tiny voxel_size
    dims = np.minimum(dims, 128)
    nx, ny, nz = int(dims[0]), int(dims[1]), int(dims[2])

    # Cell centers
    cx = origin[0] + (np.arange(nx, dtype=np.float32) + 0.5) * h
    cy = origin[1] + (np.arange(ny, dtype=np.float32) + 0.5) * h
    cz = origin[2] + (np.arange(nz, dtype=np.float32) + 0.5) * h
    gx, gy, gz = np.meshgrid(cx, cy, cz, indexing="ij")
    centers = np.stack([gx, gy, gz], axis=-1).reshape(-1, 3)

    # Query inside/outside via Warp mesh_query_point_sign_normal on CPU or CUDA
    device = "cuda:0" if wp.is_cuda_available() else "cpu"
    wp_mesh = wp.Mesh(
        points=wp.array(pos32, dtype=wp.vec3, device=device),
        indices=wp.array(faces32.ravel(), dtype=wp.int32, device=device),
    )

    @wp.kernel
    def _query_inside(
        mesh: wp.uint64,
        pts: wp.array(dtype=wp.vec3),
        max_dist: float,
        out_sign: wp.array(dtype=wp.float32),
    ):
        tid = wp.tid()
        q = wp.mesh_query_point_sign_normal(mesh, pts[tid], max_dist)
        if q.result:
            out_sign[tid] = q.sign
        else:
            out_sign[tid] = 1.0

    pts_wp = wp.array(centers, dtype=wp.vec3, device=device)
    signs_wp = wp.empty(len(centers), dtype=wp.float32, device=device)
    wp.launch(_query_inside, dim=len(centers), inputs=[wp_mesh.id, pts_wp, float(diag * 2.0), signs_wp], device=device)
    inside_mask = signs_wp.numpy().reshape(nx, ny, nz) < 0.0

    ijk = np.argwhere(inside_mask)
    if len(ijk) == 0:
        raise ValueError("VoxelCage found 0 interior voxels (try smaller voxel_size or check mesh normals).")

    # Grid corner vertices (nx+1, ny+1, nz+1)
    vx = origin[0] + np.arange(nx + 1, dtype=np.float32) * h
    vy = origin[1] + np.arange(ny + 1, dtype=np.float32) * h
    vz = origin[2] + np.arange(nz + 1, dtype=np.float32) * h
    vgx, vgy, vgz = np.meshgrid(vx, vy, vz, indexing="ij")
    all_verts = np.stack([vgx, vgy, vgz], axis=-1).reshape(-1, 3)

    stride_y = nz + 1
    stride_x = (ny + 1) * (nz + 1)
    i0, j0, k0 = ijk[:, 0], ijk[:, 1], ijk[:, 2]
    c000 = i0 * stride_x + j0 * stride_y + k0
    c100 = c000 + stride_x
    c010 = c000 + stride_y
    c110 = c100 + stride_y
    c001 = c000 + 1
    c101 = c100 + 1
    c011 = c010 + 1
    c111 = c110 + 1

    # 6-tet Kuhn triangulation of each cube (consistent across shared faces!)
    t0 = np.stack([c000, c100, c110, c111], axis=1)
    t1 = np.stack([c000, c110, c010, c111], axis=1)
    t2 = np.stack([c000, c010, c011, c111], axis=1)
    t3 = np.stack([c000, c011, c001, c111], axis=1)
    t4 = np.stack([c000, c001, c101, c111], axis=1)
    t5 = np.stack([c000, c101, c100, c111], axis=1)
    raw_tets = np.vstack([t0, t1, t2, t3, t4, t5]).astype(np.int32)

    # Compact to only referenced vertices
    used_verts, inv_map = np.unique(raw_tets, return_inverse=True)
    out_verts = np.ascontiguousarray(all_verts[used_verts], dtype=np.float32)
    out_tets = np.ascontiguousarray(inv_map.reshape(-1, 4), dtype=np.int32)
    return out_verts, out_tets


def tetrahedralize_surface(
    positions: np.ndarray,
    faces: np.ndarray,
    mode: str = "fTetWild",
    edge_length_factor: float = 0.05,
    envelope_epsilon: float = 1e-3,
    optimize: bool = True,
    voxel_size: float = 0.0,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Tetrahedralize a triangulated surface mesh.

    Returns:
        (tet_positions_float32 [Nv, 3], boundary_faces_int32 [Fb, 3], tet_indices_int32 [Nt, 4])
    """
    m = mode.strip().lower()
    if m in ("voxelcage", "voxel", "grid", "kuhn"):
        verts, tets = _tetrahedralize_voxel_cage(positions, faces, edge_length_factor, voxel_size)
    else:
        verts, tets = _tetrahedralize_ftetwild(positions, faces, edge_length_factor, envelope_epsilon, optimize)

    tets = _ensure_positive_volumes(verts, tets)
    bnd_faces = extract_boundary_triangles(verts, tets)
    return verts, bnd_faces, tets
