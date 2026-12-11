"""Dynamic edge-splitting cloth tearing for NeDO.

When any cloth edge stretches past `tear_threshold` (current_len / rest_len),
splits the mesh by duplicating the highest-tension endpoint across a plane
perpendicular to the overstretched edge (propagating the rip naturally along
the maximum-tension direction), while preserving positions, rest coordinates,
velocities, and pin flags for seamless NeDO continuation without retraining.

To prevent self-collision explosions on dense meshes right after a split,
newly separated crack-edge vertex/face pairs are returned as `extra_vt_pairs`
so the contact detector does not apply a spurious interpenetration blast
between two triangles that shared a vertex 1 millisecond earlier.
"""
from __future__ import annotations

import numpy as np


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
) -> tuple[bool, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, list[int], list[int], list[tuple[int, int]]]:
    """Inspect cloth edges and split up to `max_splits` vertices where stretch > tear_threshold.

    Args:
        protected: (V,) bool mask of vertices that must not be split (pinned | attached).

    Returns:
        (changed, rest, positions, velocity, faces, pinned, cloth_counts, cloth_face_counts, extra_vt_pairs)
        where `extra_vt_pairs` is a list of (vertex_id, face_id) pairs across newly opened cracks
        to exclude from immediate self-collision.
    """
    if tear_threshold <= 1.0 or len(faces) == 0:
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

    if tear_weights is not None and len(tear_weights) == len(rest):
        edge_w = 0.5 * (tear_weights[edges[:, 0]] + tear_weights[edges[:, 1]])
        edge_thresh = np.maximum(1.01, tear_threshold * np.clip(edge_w, 0.05, 100.0))
        over = np.nonzero(ratios > edge_thresh)[0]
    else:
        over = np.nonzero(ratios > tear_threshold)[0]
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
