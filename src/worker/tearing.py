"""Cloth tearing engines for NeDO (CUDA-Graph compatible).

Supports three modes selected via `make_nedo_cloth.tear_mode`:
1. `Triangle Erosion` (Fastest, 0 CUDA Graph recaptures):
   Zeroes `model.face_area[fi] = 0.0` and adjacent `model.bending_weight[bi] = 0.0`
   in-place on GPU when any triangle edge stretches past `tear_threshold`, then filters
   eroded faces out of the Bifrost output mesh once per animation frame.
2. `Pre-Split Seams` (Clean Rip, 0 CUDA Graph recaptures, 0 missing triangles):
   On frame 1, un-welds shared vertices along tearable edges and couples coincident
   triangle corners with high-stiffness `BreakableStitchEnergy` weld bonds. When
   tension pulls a bond past its `break_distance`, a GPU kernel flips `active_weights = 0`
   in-place — producing crisp edge-split rips with zero tensor reallocation.
3. `Dynamic Edge Split` (Legacy, CUDA-Graph gated):
   Keeps `cuda_graph=True` on all non-tearing frames and gates CPU vertex splitting
   behind a 0.05 ms GPU over-stretch check.
"""
from __future__ import annotations

import numpy as np
import torch


# ---------------------------------------------------------------------------
# Mode 1: GPU-Masked Triangle Erosion (0 CUDA Graph recaptures)
# ---------------------------------------------------------------------------

def build_hinge_face_map(faces_np: np.ndarray, bending_indices_np: np.ndarray) -> np.ndarray:
    """Map each bending hinge row (B, 4) -> (fi_left, fi_right) triangle indices.

    `bending_indices` rows are (v0, v1, opp_a, opp_b) where (v0, v1) is the shared edge.
    Returns (B, 2) int64 array (-1 if a side is not found).
    """
    n_b = len(bending_indices_np)
    out = np.full((n_b, 2), -1, dtype=np.int64)
    if n_b == 0 or len(faces_np) == 0:
        return out

    edge_to_faces: dict[tuple[int, int], list[int]] = {}
    for fi in range(len(faces_np)):
        a, b, c = int(faces_np[fi, 0]), int(faces_np[fi, 1]), int(faces_np[fi, 2])
        for u, v in ((a, b), (b, c), (c, a)):
            key = (u, v) if u < v else (v, u)
            edge_to_faces.setdefault(key, []).append(fi)

    for bi in range(n_b):
        u, v = int(bending_indices_np[bi, 0]), int(bending_indices_np[bi, 1])
        key = (u, v) if u < v else (v, u)
        fl = edge_to_faces.get(key)
        if fl:
            out[bi, 0] = fl[0]
            out[bi, 1] = fl[1] if len(fl) > 1 else fl[0]
    return out


@torch.no_grad()
def gpu_erode_overstretched_faces(
    positions: torch.Tensor,
    rest_edge_lens: torch.Tensor,
    faces_t: torch.Tensor,
    face_active: torch.Tensor,
    face_area: torch.Tensor,
    bending_weight: torch.Tensor,
    hinge_faces: torch.Tensor,
    tear_threshold: float | torch.Tensor,
    tear_weights: torch.Tensor | None = None,
    protected_verts: torch.Tensor | None = None,
) -> int:
    """In-place GPU triangle erosion inside fixed-address NeDO tensors (0 CUDA Graph recaptures).

    `tear_threshold` may be a scalar float or a 1D (F,) GPU tensor (setting 1e9 for non-eroding sources).
    Returns number of newly eroded triangles on this frame.
    """
    if len(faces_t) == 0:
        return 0
    if not isinstance(tear_threshold, torch.Tensor) and tear_threshold <= 1.0:
        return 0

    p0 = positions[faces_t[:, 0]]
    p1 = positions[faces_t[:, 1]]
    p2 = positions[faces_t[:, 2]]
    l0 = torch.linalg.norm(p1 - p0, dim=-1)
    l1 = torch.linalg.norm(p2 - p1, dim=-1)
    l2 = torch.linalg.norm(p0 - p2, dim=-1)
    curr_lens = torch.stack([l0, l1, l2], dim=-1)
    ratios = curr_lens / torch.clamp(rest_edge_lens, min=1e-6)
    max_ratio = ratios.max(dim=-1).values

    if tear_weights is not None and len(tear_weights) >= int(faces_t.max().item()) + 1:
        tw = (tear_weights[faces_t[:, 0]] + tear_weights[faces_t[:, 1]] + tear_weights[faces_t[:, 2]]) / 3.0
        thresh = torch.clamp(tear_threshold * torch.clamp(tw, min=0.05, max=100.0), min=1.01)
    else:
        thresh = tear_threshold

    newly_eroded = face_active & (max_ratio > thresh)
    if protected_verts is not None and len(protected_verts) > 0:
        # Don't erode triangles whose ALL 3 vertices are pinned/attached
        all_prot = protected_verts[faces_t[:, 0]] & protected_verts[faces_t[:, 1]] & protected_verts[faces_t[:, 2]]
        newly_eroded = newly_eroded & (~all_prot)

    n_new = int(newly_eroded.sum().item())
    if n_new == 0:
        return 0

    face_active[newly_eroded] = False
    face_area[newly_eroded] = 0.0

    if len(hinge_faces) > 0 and len(bending_weight) == len(hinge_faces):
        valid_h = (hinge_faces[:, 0] >= 0) & (hinge_faces[:, 1] >= 0)
        f0 = hinge_faces[:, 0].clamp(min=0)
        f1 = hinge_faces[:, 1].clamp(min=0)
        hinge_dead = valid_h & (~(face_active[f0] & face_active[f1]))
        bending_weight[hinge_dead] = 0.0

    return n_new


# ---------------------------------------------------------------------------
# Mode 2: Pre-Split Seams (0 CUDA Graph recaptures, 0 missing triangles)
# ---------------------------------------------------------------------------

def build_presplit_tear_mesh(
    rest_np: np.ndarray,
    pos_np: np.ndarray,
    vel_np: np.ndarray,
    faces_np: np.ndarray,
    pinned_np: np.ndarray,
    tear_threshold: float,
    tear_weights_np: np.ndarray | None = None,
    mass_w_np: np.ndarray | None = None,
    stretch_w_np: np.ndarray | None = None,
    bend_w_np: np.ndarray | None = None,
) -> dict:
    """Un-weld tearable cloth vertices on frame 1 and generate breakable weld stitches.

    Pinned vertices (and vertices with tear_weights > 5.0) stay welded. All other
    interior vertices are split per incident triangle and coupled back together via
    high-stiffness vertex-pair BreakableStitchEnergy bonds whose break_distance is
    calibrated from local rest edge length and `tear_threshold`.
    """
    n_orig = len(rest_np)
    n_faces = len(faces_np)

    # Compute per-vertex average incident rest edge length for break_distance scaling
    v_edge_sum = np.zeros(n_orig, dtype=np.float64)
    v_edge_cnt = np.zeros(n_orig, dtype=np.int64)
    for fi in range(n_faces):
        a, b, c = int(faces_np[fi, 0]), int(faces_np[fi, 1]), int(faces_np[fi, 2])
        for u, v in ((a, b), (b, c), (c, a)):
            el = float(np.linalg.norm(rest_np[v] - rest_np[u]))
            v_edge_sum[u] += el
            v_edge_cnt[u] += 1
            v_edge_sum[v] += el
            v_edge_cnt[v] += 1
    v_avg_edge = v_edge_sum / np.maximum(v_edge_cnt, 1)

    # Determine which vertices stay welded vs. pre-split
    keep_welded = pinned_np.copy()
    if tear_weights_np is not None and len(tear_weights_np) == n_orig:
        keep_welded |= (tear_weights_np > 5.0)

    # Build new vertex table: start with welded vertices mapped 1:1, then per-face copies
    new_rest: list[np.ndarray] = []
    new_pos: list[np.ndarray] = []
    new_vel: list[np.ndarray] = []
    new_pin: list[bool] = []
    new_orig_id: list[int] = []

    welded_map = np.full(n_orig, -1, dtype=np.int64)
    for vi in range(n_orig):
        if keep_welded[vi]:
            welded_map[vi] = len(new_rest)
            new_rest.append(rest_np[vi])
            new_pos.append(pos_np[vi])
            new_vel.append(vel_np[vi])
            new_pin.append(bool(pinned_np[vi]))
            new_orig_id.append(vi)

    new_faces = np.empty_like(faces_np)
    # Track which new vertex ID represents original vertex `v` inside triangle `fi`
    face_orig_to_new: list[dict[int, int]] = []
    for fi in range(n_faces):
        m: dict[int, int] = {}
        for c in range(3):
            vi = int(faces_np[fi, c])
            if welded_map[vi] >= 0:
                nv = int(welded_map[vi])
            else:
                nv = len(new_rest)
                new_rest.append(rest_np[vi])
                new_pos.append(pos_np[vi])
                new_vel.append(vel_np[vi])
                new_pin.append(False)
                new_orig_id.append(vi)
            new_faces[fi, c] = nv
            m[vi] = nv
        face_orig_to_new.append(m)

    # For every shared original edge (u, v) between adjacent faces (f0, f1), create weld bonds
    edge_to_faces: dict[tuple[int, int], list[int]] = {}
    for fi in range(n_faces):
        a, b, c = int(faces_np[fi, 0]), int(faces_np[fi, 1]), int(faces_np[fi, 2])
        for u, v in ((a, b), (b, c), (c, a)):
            key = (u, v) if u < v else (v, u)
            edge_to_faces.setdefault(key, []).append(fi)

    bond_pairs: set[tuple[int, int]] = set()
    stitch_idx_list: list[list[int]] = []
    stitch_brk_list: list[float] = []
    bond_faces_list: list[list[int]] = []
    bond_thresh_list: list[float] = []
    stretch_factor = max(0.01, float(tear_threshold) - 1.0)

    for (u, v), fl in edge_to_faces.items():
        if len(fl) < 2:
            continue
        f0, f1 = fl[0], fl[1]
        for orig_v in (u, v):
            a_new = face_orig_to_new[f0][orig_v]
            b_new = face_orig_to_new[f1][orig_v]
            if a_new == b_new:
                continue
            pair = (a_new, b_new) if a_new < b_new else (b_new, a_new)
            if pair in bond_pairs:
                continue
            bond_pairs.add(pair)
            stitch_idx_list.append([pair[0], pair[1], pair[1]])
            tw = float(np.clip(tear_weights_np[orig_v], 0.05, 100.0)) if (tear_weights_np is not None and len(tear_weights_np) == n_orig) else 1.0
            # Primary trigger: true dimensionless triangle edge stretch ratio (> tear_threshold * tw)
            bond_faces_list.append([f0, f1])
            bond_thresh_list.append(max(1.01, float(tear_threshold) * tw))
            # Secondary safety trigger: weld gap itself exceeds 0.5 * local_edge * (tear_stretch - 1)
            brk_m = max(1e-5, float(v_avg_edge[orig_v]) * stretch_factor * 0.5 * tw)
            stitch_brk_list.append(brk_m)

    orig_ids_arr = np.asarray(new_orig_id, dtype=np.int64)
    out = {
        "rest": np.asarray(new_rest, dtype=np.float32),
        "positions": np.asarray(new_pos, dtype=np.float32),
        "velocity": np.asarray(new_vel, dtype=np.float32),
        "faces": new_faces.astype(np.int64),
        "pinned": np.asarray(new_pin, dtype=bool),
        "orig_ids": orig_ids_arr,
        "stitch_indices": np.asarray(stitch_idx_list, dtype=np.int64) if stitch_idx_list else np.empty((0, 3), dtype=np.int64),
        "stitch_ratios": np.zeros(len(stitch_idx_list), dtype=np.float32),
        "stitch_break_distances": np.asarray(stitch_brk_list, dtype=np.float32),
        "bond_faces": np.asarray(bond_faces_list, dtype=np.int64) if bond_faces_list else np.empty((0, 2), dtype=np.int64),
        "bond_thresholds": np.asarray(bond_thresh_list, dtype=np.float32),
        "mass_weights": mass_w_np[orig_ids_arr] if (mass_w_np is not None and len(mass_w_np) == n_orig) else None,
        "stretch_weights": stretch_w_np[orig_ids_arr] if (stretch_w_np is not None and len(stretch_w_np) == n_orig) else None,
        "bend_weights": bend_w_np[orig_ids_arr] if (bend_w_np is not None and len(bend_w_np) == n_orig) else None,
    }
    return out


@torch.no_grad()
def gpu_has_overstretched_edge(
    positions: torch.Tensor,
    rest: torch.Tensor,
    faces_t: torch.Tensor,
    tear_threshold: float | torch.Tensor,
    tear_weights: torch.Tensor | None = None,
) -> bool:
    """Fast 0.05 ms GPU gate for Dynamic Edge Split mode (skips CPU round-trip when intact)."""
    if len(faces_t) == 0:
        return False
    if not isinstance(tear_threshold, torch.Tensor) and tear_threshold <= 1.0:
        return False
    p0, p1, p2 = positions[faces_t[:, 0]], positions[faces_t[:, 1]], positions[faces_t[:, 2]]
    r0, r1, r2 = rest[faces_t[:, 0]], rest[faces_t[:, 1]], rest[faces_t[:, 2]]
    c_lens = torch.stack([
        torch.linalg.norm(p1 - p0, dim=-1),
        torch.linalg.norm(p2 - p1, dim=-1),
        torch.linalg.norm(p0 - p2, dim=-1),
    ], dim=-1)
    r_lens = torch.stack([
        torch.linalg.norm(r1 - r0, dim=-1),
        torch.linalg.norm(r2 - r1, dim=-1),
        torch.linalg.norm(r0 - r2, dim=-1),
    ], dim=-1)
    ratios = c_lens / torch.clamp(r_lens, min=1e-6)
    max_r = ratios.max(dim=-1).values
    if tear_weights is not None and len(tear_weights) >= int(faces_t.max().item()) + 1:
        tw = (tear_weights[faces_t[:, 0]] + tear_weights[faces_t[:, 1]] + tear_weights[faces_t[:, 2]]) / 3.0
        thresh = torch.clamp(tear_threshold * torch.clamp(tw, min=0.05, max=100.0), min=1.01)
        return bool((max_r > thresh).any().item())
    return bool((max_r > tear_threshold).any().item())


def split_overstretched_cloth(
    rest: np.ndarray,
    positions: np.ndarray,
    velocity: np.ndarray,
    faces: np.ndarray,
    pinned: np.ndarray,
    protected: np.ndarray,
    cloth_counts: list[int],
    cloth_face_counts: list[int],
    tear_threshold: float,
    max_splits: int = 8,
    tear_weights: np.ndarray | None = None,
    source_thresholds: list[float] | None = None,
) -> tuple[bool, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, list[int], list[int], list[tuple[int, int]]]:
    """Inspect cloth edges and split up to `max_splits` vertices where stretch > tear_threshold.

    Args:
        protected: (V,) bool mask of vertices that must not be split (pinned | attached).
        source_thresholds: Optional per-cloth-source thresholds (use 1e9 for non-splitting sources).

    Returns:
        (changed, rest, positions, velocity, faces, pinned, cloth_counts, cloth_face_counts, extra_vt_pairs)
        where `extra_vt_pairs` is a list of (vertex_id, face_id) pairs across newly opened cracks
        to exclude from immediate self-collision.
    """
    if len(faces) == 0 or (source_thresholds is None and tear_threshold <= 1.0):
        return False, rest, positions, velocity, faces, pinned, cloth_counts, cloth_face_counts, [], None

    # Build unique undirected edges from faces
    e01 = faces[:, [0, 1]]
    e12 = faces[:, [1, 2]]
    e20 = faces[:, [2, 0]]
    all_e = np.concatenate([e01, e12, e20], axis=0)
    all_e = np.sort(all_e, axis=1)
    edges = np.unique(all_e, axis=0)

    rest_vec = rest[edges[:, 1]] - rest[edges[:, 0]]
    rest_len = np.linalg.norm(rest_vec, axis=1)
    curr_vec = positions[edges[:, 1]] - positions[edges[:, 0]]
    curr_len = np.linalg.norm(curr_vec, axis=1)

    valid = rest_len > 1e-8
    ratios = np.zeros_like(rest_len)
    ratios[valid] = curr_len[valid] / rest_len[valid]

    if source_thresholds is not None and len(source_thresholds) == len(cloth_counts):
        v_th = np.empty(len(rest), dtype=np.float32)
        cur = 0
        for si, cnt in enumerate(cloth_counts):
            th_i = float(source_thresholds[si])
            v_th[cur:cur + cnt] = th_i if th_i > 1.0 else 1e9
            cur += cnt
        edge_base_th = np.minimum(v_th[edges[:, 0]], v_th[edges[:, 1]])
    else:
        edge_base_th = float(tear_threshold)

    if tear_weights is not None and len(tear_weights) == len(rest):
        edge_w = 0.5 * (tear_weights[edges[:, 0]] + tear_weights[edges[:, 1]])
        edge_thresh = np.maximum(1.01, edge_base_th * np.clip(edge_w, 0.05, 100.0))
        over = np.nonzero(ratios > edge_thresh)[0]
    else:
        over = np.nonzero(ratios > edge_base_th)[0]
    if len(over) == 0:
        return False, rest, positions, velocity, faces, pinned, cloth_counts, cloth_face_counts, [], None

    # Sort overstretched edges from highest stretch to lowest
    order = over[np.argsort(-ratios[over])]

    rest_list = list(rest)
    pos_list = list(positions)
    vel_list = list(velocity)
    pin_list = list(pinned)
    prot_list = list(protected)
    faces_mut = faces.copy()
    new_cloth_counts = list(cloth_counts)

    vert_src: list[int] = []
    for si, cnt in enumerate(cloth_counts):
        vert_src.extend([si] * cnt)

    n_verts = len(rest_list)
    v2f: list[list[int]] = [[] for _ in range(n_verts)]
    for fi in range(len(faces_mut)):
        f0, f1, f2 = int(faces_mut[fi, 0]), int(faces_mut[fi, 1]), int(faces_mut[fi, 2])
        v2f[f0].append(fi)
        v2f[f1].append(fi)
        v2f[f2].append(fi)

    split_verts: set[int] = set()
    extra_vt_pairs: list[tuple[int, int]] = []
    splits_done = 0

    for ei in order:
        if splits_done >= max_splits:
            break
        u, v = int(edges[ei, 0]), int(edges[ei, 1])
        candidates = []
        for cand, other in ((u, v), (v, u)):
            if cand in split_verts:
                continue
            if prot_list[cand]:
                continue
            if len(v2f[cand]) < 2:
                continue
            candidates.append((cand, other))
        if not candidates:
            continue

        candidates.sort(key=lambda pair: -len(v2f[pair[0]]))
        p, other = candidates[0]

        p_pos = pos_list[p]
        d = pos_list[other] - p_pos
        d_norm = float(np.linalg.norm(d))
        if d_norm < 1e-8:
            continue
        d = d / d_norm

        inc_faces = v2f[p]
        side_a: list[int] = []
        side_b: list[int] = []
        for fi in inc_faces:
            f0, f1, f2 = int(faces_mut[fi, 0]), int(faces_mut[fi, 1]), int(faces_mut[fi, 2])
            centroid = (pos_list[f0] + pos_list[f1] + pos_list[f2]) / 3.0
            if float(np.dot(centroid - p_pos, d)) >= 0.0:
                side_a.append(fi)
            else:
                side_b.append(fi)

        if not side_a or not side_b:
            continue

        # Prevent creating isolated single-triangle confetti shards (which have tiny mass and explode)
        def _has_shared_edge(face_list: list[int], ignore_v: int) -> bool:
            if len(face_list) >= 2:
                return True
            # Single face on one side: ensure it still shares at least one edge with another face
            fi0 = face_list[0]
            vs = [int(faces_mut[fi0, 0]), int(faces_mut[fi0, 1]), int(faces_mut[fi0, 2])]
            other_vs = [x for x in vs if x != ignore_v]
            if len(other_vs) == 2:
                a0, a1 = other_vs
                shared = set(v2f[a0]).intersection(v2f[a1])
                if len(shared) >= 2:
                    return True
            return False

        if not _has_shared_edge(side_a, p) or not _has_shared_edge(side_b, p):
            continue

        p_new = len(rest_list)
        # Keep exact position (no artificial contact-radius violation) and damp/clamp split velocity
        rest_list.append(rest_list[p].copy())
        pos_list.append(pos_list[p].copy())
        v_damped = (vel_list[p] * 0.4).astype(np.float32)
        v_spd = float(np.linalg.norm(v_damped))
        if v_spd > 2.5:
            v_damped = (v_damped * (2.5 / v_spd)).astype(np.float32)
        vel_list.append(v_damped.copy())
        vel_list[p] = v_damped
        pin_list.append(pin_list[p])
        prot_list.append(prot_list[p])
        src_i = vert_src[p]
        vert_src.append(src_i)
        new_cloth_counts[src_i] += 1

        v2f.append([])
        v2f[p] = side_a
        for fi in side_b:
            for c in range(3):
                if faces_mut[fi, c] == p:
                    faces_mut[fi, c] = p_new
            v2f[p_new].append(fi)

        # Exclude newly split vertex from self-colliding with its former opposite-side faces
        for fi in side_b:
            extra_vt_pairs.append((p, fi))
        for fi in side_a:
            extra_vt_pairs.append((p_new, fi))

        split_verts.add(p)
        splits_done += 1

    if splits_done == 0:
        return False, rest, positions, velocity, faces, pinned, cloth_counts, cloth_face_counts, [], None

    new_rest = np.asarray(rest_list, dtype=np.float32)
    new_pos = np.asarray(pos_list, dtype=np.float32)
    new_vel = np.asarray(vel_list, dtype=np.float32)
    new_pin = np.asarray(pin_list, dtype=bool)
    old_to_new: np.ndarray | None = None

    if len(cloth_counts) > 1:
        perm_parts = []
        src_arr = np.asarray(vert_src, dtype=np.int64)
        for si in range(len(cloth_counts)):
            perm_parts.append(np.nonzero(src_arr == si)[0])
        perm = np.concatenate(perm_parts, axis=0)
        inv_perm = np.empty_like(perm)
        inv_perm[perm] = np.arange(len(perm), dtype=np.int64)
        new_rest = new_rest[perm]
        new_pos = new_pos[perm]
        new_vel = new_vel[perm]
        new_pin = new_pin[perm]
        faces_mut = inv_perm[faces_mut]
        extra_vt_pairs = [(int(inv_perm[vi]), fi) for (vi, fi) in extra_vt_pairs]
        old_to_new = inv_perm[:len(rest)].copy()

    return True, new_rest, new_pos, new_vel, faces_mut, new_pin, new_cloth_counts, list(cloth_face_counts), extra_vt_pairs, old_to_new
