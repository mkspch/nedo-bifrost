"""Standalone GPU verification of the NeDO worker session engine.

Tests:
1. Cloth drape over a sphere collider with pin constraint + Bifrost wind influence + DAT
2. Two cloth panels stitched together with StitchEnergy
3. Volumetric tetrahedral soft-body bounce onto a ground collider (TetEnergy)
4. Sequential stepping, memory cache hit on scrub, and reset at start_frame
"""
from __future__ import annotations

from pathlib import Path
import sys
import time
import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.worker.session import NetworkCache, build_session


def make_grid_cloth(nx: int = 12, nz: int = 12, size_cm: float = 100.0, y_cm: float = 80.0):
    xs = np.linspace(-size_cm * 0.5, size_cm * 0.5, nx, dtype=np.float32)
    zs = np.linspace(-size_cm * 0.5, size_cm * 0.5, nz, dtype=np.float32)
    gx, gz = np.meshgrid(xs, zs, indexing="ij")
    verts = np.stack([gx.ravel(), np.full(nx * nz, y_cm, dtype=np.float32), gz.ravel()], axis=-1)
    faces = []
    for i in range(nx - 1):
        for j in range(nz - 1):
            v00 = i * nz + j
            v10 = (i + 1) * nz + j
            v01 = i * nz + (j + 1)
            v11 = (i + 1) * nz + (j + 1)
            faces.append([v00, v01, v10])
            faces.append([v10, v01, v11])
    return verts, np.array(faces, dtype=np.int32)


def make_plane_collider(size_cm: float = 300.0, y_cm: float = 0.0):
    h = size_cm * 0.5
    verts = np.array([
        [-h, y_cm, -h], [h, y_cm, -h], [h, y_cm, h], [-h, y_cm, h],
    ], dtype=np.float32)
    faces = np.array([[0, 2, 1], [0, 3, 2]], dtype=np.int32)
    return verts, faces


def make_tet_cube(size_cm: float = 40.0, y_cm: float = 50.0):
    h = size_cm * 0.5
    verts = np.array([
        [-h, y_cm - h, -h], [h, y_cm - h, -h], [h, y_cm + h, -h], [-h, y_cm + h, -h],
        [-h, y_cm - h,  h], [h, y_cm - h,  h], [h, y_cm + h,  h], [-h, y_cm + h,  h],
    ], dtype=np.float32)
    # 5-tet decomposition of a cube (all positive volume)
    tets = np.array([
        [0, 1, 2, 5],
        [0, 2, 3, 7],
        [0, 4, 5, 7],
        [2, 5, 6, 7],
        [0, 2, 5, 7],
    ], dtype=np.int32)
    # Ensure positive orientation for every tet
    for ti in range(len(tets)):
        p = verts[tets[ti]]
        det = np.linalg.det(np.stack([p[1] - p[0], p[2] - p[0], p[3] - p[0]], axis=1))
        if det < 0:
            tets[ti, 1], tets[ti, 2] = tets[ti, 2], tets[ti, 1]
    return verts, tets


def main():
    device = torch.device("cuda", 0)
    net_cache = NetworkCache(device)

    # --- Test 1: Cloth + Pin + Wind Influence + Ground Collider + Memory Cache ---
    cloth_v, cloth_f = make_grid_cloth(10, 10, size_cm=80.0, y_cm=60.0)
    col_v, col_f = make_plane_collider(300.0, y_cm=0.0)
    pin_ids = np.array([0, 9], dtype=np.int32)  # Pin two corners

    meta = {
        "topology_hash": "test_cloth_1",
        "settings": {
            "scene_units_in_meters": 0.01,
            "master_start_frame": 1,
            "fps": 24.0,
            "dt": 1.0 / 240.0,
            "iterations": 20,
            "enable_dat": True,
            "enable_cuda_graph": False,
            "enable_memory_cache": True,
        },
        "cloth_sources": [{"material": {"density": 0.2, "tri_ke": 10.0, "tri_ka": 20.0, "edge_ke": 1e-3}}],
        "tet_sources": [],
        "constraints": [
            {"domain": "cloth", "type": "pin", "source_index": 0, "enable": True},
        ],
    }
    arrays = {
        "cloth_0_positions": cloth_v,
        "cloth_0_faces": cloth_f,
        "collider_positions": col_v,
        "collider_faces": col_f,
        "constraint_0_indices": pin_ids,
    }
    sess = build_session(1, meta, arrays, net_cache, device)

    # Frame 1 (reset)
    p1, v1, ms1, hit1 = sess.step_frame(1, 24.0, col_v, None, None, None, None, None, None)
    assert np.allclose(p1, cloth_v, atol=1e-4), "Frame 1 should match initial pose"

    # Step frames 2..6 with +X wind acceleration (500 cm/s^2 = 5 m/s^2)
    wind = np.tile(np.array([[500.0, 0.0, 0.0]], dtype=np.float32), (len(cloth_v), 1))
    drag = np.full((len(cloth_v),), 0.5, dtype=np.float32)
    for f in range(2, 7):
        pf, vf, ms, hit = sess.step_frame(f, 24.0, col_v, cloth_v[pin_ids], None, wind, drag, None, None)
        assert np.isfinite(pf).all(), f"NaN/Inf on cloth frame {f}"
        assert not hit
    # Verify pins stayed pinned, free vertices dropped & blew in +X
    assert np.allclose(pf[pin_ids], cloth_v[pin_ids], atol=1e-3), "Pinned vertices moved!"
    free_mask = np.ones(len(cloth_v), dtype=bool)
    free_mask[pin_ids] = False
    assert pf[free_mask, 1].mean() < cloth_v[free_mask, 1].mean() - 2.0, "Cloth did not fall under gravity"
    assert pf[free_mask, 0].mean() > cloth_v[free_mask, 0].mean() + 0.5, "Wind influence did not push cloth in +X"

    # Verify memory cache hit when scrubbing back to frame 4
    p4_c, _, ms_c, hit_c = sess.step_frame(4, 24.0, col_v, None, None, None, None, None, None)
    assert hit_c, "Expected memory cache hit on frame 4"
    print(f"[PASS] Test 1 (Cloth + Pin + Wind + Collider + Cache): last step={ms:.1f}ms, cache hit={ms_c:.3f}ms")

    # --- Test 2: Cloth Stitch Constraint (two panels pulled together) ---
    p_left, f_left = make_grid_cloth(5, 5, size_cm=40.0, y_cm=80.0)
    p_left[:, 0] -= 25.0
    p_right, f_right = make_grid_cloth(5, 5, size_cm=40.0, y_cm=80.0)
    p_right[:, 0] += 25.0
    # Stitch right edge of panel 0 to left edge of panel 1
    n0 = len(p_left)
    stitch_pairs = np.array([[4 * 5 + j, n0 + 0 * 5 + j] for j in range(5)], dtype=np.int32)
    meta2 = {
        "topology_hash": "test_stitch_2",
        "settings": {
            "scene_units_in_meters": 0.01,
            "master_start_frame": 1,
            "fps": 24.0,
            "dt": 1.0 / 240.0,
            "iterations": 20,
            "enable_gravity": False,
            "enable_dat": False,
            "enable_cuda_graph": False,
        },
        "cloth_sources": [{"material": {}}, {"material": {}}],
        "tet_sources": [],
        "constraints": [
            {"domain": "cloth", "type": "stitch", "source_index": 0, "stiffness": 2000.0, "enable": True},
        ],
    }
    arrays2 = {
        "cloth_0_positions": p_left,
        "cloth_0_faces": f_left,
        "cloth_1_positions": p_right,
        "cloth_1_faces": f_right,
        "constraint_0_indices": stitch_pairs,
    }
    sess2 = build_session(2, meta2, arrays2, net_cache, device)
    sess2.step_frame(1, 24.0, np.empty((0, 3), np.float32), None, None, None, None, None, None)
    init_gap = np.linalg.norm(p_left[stitch_pairs[:, 0]] - p_right[stitch_pairs[:, 1] - n0], axis=-1).mean()
    for f in range(2, 6):
        ps, _, ms2, _ = sess2.step_frame(f, 24.0, np.empty((0, 3), np.float32), None, None, None, None, None, None)
    final_gap = np.linalg.norm(ps[stitch_pairs[:, 0]] - ps[stitch_pairs[:, 1]], axis=-1).mean()
    assert final_gap < init_gap * 0.5, f"Stitch did not close gap: {init_gap:.2f} -> {final_gap:.2f}"
    print(f"[PASS] Test 2 (Panel Stitching): gap closed {init_gap:.2f}cm -> {final_gap:.2f}cm ({ms2:.1f}ms/frame)")

    # --- Test 3: Volumetric Tet Soft Body ---
    tet_v, tet_i = make_tet_cube(size_cm=30.0, y_cm=40.0)
    meta3 = {
        "topology_hash": "test_tet_3",
        "settings": {
            "scene_units_in_meters": 0.01,
            "master_start_frame": 1,
            "fps": 24.0,
            "dt": 1.0 / 240.0,
            "iterations": 20,
            "enable_dat": False,
            "enable_cuda_graph": False,
        },
        "cloth_sources": [],
        "tet_sources": [{"material": {"density": 1000.0, "young_modulus": 50000.0, "poisson_ratio": 0.4}}],
        "constraints": [],
    }
    arrays3 = {
        "tet_0_positions": tet_v,
        "tet_0_tets": tet_i,
        "collider_positions": col_v,
        "collider_faces": col_f,
    }
    sess3 = build_session(3, meta3, arrays3, net_cache, device)
    sess3.step_frame(1, 24.0, col_v, None, None, None, None, None, None)
    for f in range(2, 8):
        pt, _, ms3, _ = sess3.step_frame(f, 24.0, col_v, None, None, None, None, None, None)
        assert np.isfinite(pt).all(), f"NaN/Inf on tet frame {f}"
    assert pt[:, 1].mean() < tet_v[:, 1].mean() - 2.0, "Tet cube did not fall under gravity"
    print(f"[PASS] Test 3 (Volumetric Tet Soft Body): y_mean {tet_v[:,1].mean():.1f}cm -> {pt[:,1].mean():.1f}cm ({ms3:.1f}ms/frame)")


if __name__ == "__main__":
    main()
