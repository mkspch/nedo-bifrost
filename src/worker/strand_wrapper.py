"""Bifrost Strands (hair, cables, ropes) -> NeDO ribbon/tube mesh wrapper.

Allows 1D Bifrost strands to be simulated using the full NeDO neural cloth
optimizer (including self-collision, DAT, wind, pins, and attachments) without
retraining the neural network, then maps the simulated vertices back onto the
original strand topology.
"""
from __future__ import annotations

import numpy as np


def _orthonormal_frame(tangent: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    t = tangent / max(float(np.linalg.norm(tangent)), 1e-8)
    ref = np.array([1.0, 0.0, 0.0], dtype=np.float32) if abs(t[0]) < 0.9 else np.array([0.0, 1.0, 0.0], dtype=np.float32)
    b1 = np.cross(t, ref)
    b1 /= max(float(np.linalg.norm(b1)), 1e-8)
    b2 = np.cross(t, b1)
    b2 /= max(float(np.linalg.norm(b2)), 1e-8)
    return b1, b2


def build_strand_mesh(
    positions: np.ndarray,
    offsets: np.ndarray,
    width: float = 0.5,
    profile: str = "Ribbon Strip",
    pin_roots: bool = True,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, list[np.ndarray]]:
    """Expand 1D strands into a triangle ribbon strip (2 verts/pt) or cable tube (3 verts/pt).

    Returns:
        mesh_verts: (M, 3) float32
        mesh_faces: (F, 3) int32
        pin_indices: (P,) int64 root vertex indices (empty if pin_roots=False)
        ring_map: list of length `len(positions)` mapping each original strand point to its mesh vertex ids
    """
    pts = np.asarray(positions, dtype=np.float32)
    off = np.asarray(offsets, dtype=np.int64).ravel()
    if len(pts) == 0 or len(off) < 2:
        return np.empty((0, 3), dtype=np.float32), np.empty((0, 3), dtype=np.int32), np.empty((0,), dtype=np.int64), []

    is_tube = (str(profile) == "Cable Tube")
    hw = max(float(width) * 0.5, 1e-4)
    n_strands = len(off) - 1

    verts_list: list[np.ndarray] = []
    faces_list: list[np.ndarray] = []
    pin_list: list[int] = []
    ring_map: list[np.ndarray] = []
    v_cursor = 0

    for si in range(n_strands):
        s0, s1 = int(off[si]), int(off[si + 1])
        cnt = s1 - s0
        if cnt < 2:
            for _ in range(max(0, cnt)):
                ring_map.append(np.empty((0,), dtype=np.int64))
            continue

        seg_pts = pts[s0:s1]
        # Smooth tangents along strand
        tangents = np.zeros_like(seg_pts)
        tangents[0] = seg_pts[1] - seg_pts[0]
        tangents[-1] = seg_pts[-1] - seg_pts[-2]
        if cnt > 2:
            tangents[1:-1] = seg_pts[2:] - seg_pts[:-2]

        b1, b2 = _orthonormal_frame(tangents[0])
        if is_tube:
            angles = (0.0, 2.0 * np.pi / 3.0, 4.0 * np.pi / 3.0)
            for pi in range(cnt):
                t = tangents[pi]
                tn = float(np.linalg.norm(t))
                if tn > 1e-8:
                    tu = t / tn
                    # Parallel transport frame to prevent sudden ribbon twists
                    b1 = b1 - tu * float(np.dot(b1, tu))
                    b1_n = float(np.linalg.norm(b1))
                    if b1_n < 1e-6:
                        b1, b2 = _orthonormal_frame(tu)
                    else:
                        b1 /= b1_n
                        b2 = np.cross(tu, b1)
                ring_ids = np.arange(v_cursor, v_cursor + 3, dtype=np.int64)
                ring_map.append(ring_ids)
                for ang in angles:
                    verts_list.append(seg_pts[pi] + hw * (np.cos(ang) * b1 + np.sin(ang) * b2))
                if pi == 0 and pin_roots:
                    pin_list.extend(ring_ids.tolist())
                if pi > 0:
                    p0 = v_cursor - 3
                    p1 = v_cursor
                    for k in range(3):
                        kn = (k + 1) % 3
                        faces_list.append(np.array([p0 + k, p0 + kn, p1 + kn], dtype=np.int32))
                        faces_list.append(np.array([p0 + k, p1 + kn, p1 + k], dtype=np.int32))
                v_cursor += 3
        else:
            for pi in range(cnt):
                t = tangents[pi]
                tn = float(np.linalg.norm(t))
                if tn > 1e-8:
                    tu = t / tn
                    b1 = b1 - tu * float(np.dot(b1, tu))
                    b1_n = float(np.linalg.norm(b1))
                    if b1_n < 1e-6:
                        b1, b2 = _orthonormal_frame(tu)
                    else:
                        b1 /= b1_n
                pair_ids = np.array([v_cursor, v_cursor + 1], dtype=np.int64)
                ring_map.append(pair_ids)
                verts_list.append(seg_pts[pi] - hw * b1)
                verts_list.append(seg_pts[pi] + hw * b1)
                if pi == 0 and pin_roots:
                    pin_list.extend(pair_ids.tolist())
                if pi > 0:
                    a0, a1 = v_cursor - 2, v_cursor - 1
                    b0, b1_i = v_cursor, v_cursor + 1
                    faces_list.append(np.array([a0, a1, b1_i], dtype=np.int32))
                    faces_list.append(np.array([a0, b1_i, b0], dtype=np.int32))
                v_cursor += 2

    mesh_verts = np.stack(verts_list, axis=0).astype(np.float32) if verts_list else np.empty((0, 3), dtype=np.float32)
    mesh_faces = np.stack(faces_list, axis=0).astype(np.int32) if faces_list else np.empty((0, 3), dtype=np.int32)
    pin_arr = np.asarray(pin_list, dtype=np.int64) if pin_list else np.empty((0,), dtype=np.int64)
    return mesh_verts, mesh_faces, pin_arr, ring_map


def unpack_strand_positions(mesh_verts: np.ndarray, ring_map: list[np.ndarray], k_verts: int = 2) -> np.ndarray:
    """Recover centerline strand point positions by averaging each cross-section ring."""
    if not ring_map:
        return np.empty((0, 3), dtype=np.float32)
    n = len(ring_map)
    if k_verts in (2, 3) and len(mesh_verts) == n * k_verts:
        return mesh_verts.reshape(n, k_verts, 3).mean(axis=1).astype(np.float32)
    out = np.zeros((n, 3), dtype=np.float32)
    for i, ids in enumerate(ring_map):
        if len(ids) > 0:
            out[i] = mesh_verts[ids].mean(axis=0)
    return out
