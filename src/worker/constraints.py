"""Constraint builders mapping Bifrost NeDO constraints to upstream NeDO tensors.

Supports:
- Pin constraints (static or animated per-vertex world targets)
- Attach constraints (body-mesh closest-triangle barycentric + local frame offset)
- Stitch constraints (garment panel sewing edges + ratios -> StitchEnergy)
- Glue constraints (vertex-to-vertex proximity welding -> StitchEnergy)
"""
from __future__ import annotations

from dataclasses import dataclass, field
import numpy as np
import torch
import warp as wp

from nedo.energy import StitchEnergy
from nedo.warp_utils import KernelLauncher, from_torch, warp_stream

wp.set_module_options({"enable_backward": False})


@wp.kernel
def _breakable_stitch_constraints(
    x: wp.array[wp.vec3],
    x_prev: wp.array[wp.vec3],
    indices: wp.array2d[wp.int64],
    ratios: wp.array[float],
    weights: wp.array[float],
    stiffness: float,
    ids: wp.array[wp.int64],
    targets: wp.array[wp.vec3],
    prev_targets: wp.array[wp.vec3],
    attachment_weights: wp.array[float],
    attachment_damping: wp.array[float],
    vertex_mass: wp.array[float],
    attachment_stiffness: float,
    dt: float,
    values: wp.array[float],
    gradient: wp.array[wp.vec3],
):
    row = wp.tid()
    if row < indices.shape[0]:
        w = weights[row]
        if w > 0.0:
            i, j, k = indices[row, 0], indices[row, 1], indices[row, 2]
            r = ratios[row]
            gap = (x[i] - x[j]) - r * (x[k] - x[j])
            eff_k = stiffness * w
            if values.shape[0] > 0:
                wp.atomic_add(values, 0, 0.5 * eff_k * wp.dot(gap, gap))
            if gradient.shape[0] > 0:
                force = eff_k * gap
                wp.atomic_add(gradient, i, force)
                wp.atomic_add(gradient, j, -(1.0 - r) * force)
                wp.atomic_add(gradient, k, -r * force)
    if row < ids.shape[0]:
        aw = attachment_weights[row]
        if aw > 0.0:
            vid = ids[row]
            gap = x[vid] - targets[row]
            eff_ak = attachment_stiffness * aw
            if values.shape[0] > 0:
                wp.atomic_add(values, 1, 0.5 * eff_ak * wp.dot(gap, gap))
            if gradient.shape[0] > 0:
                wp.atomic_add(gradient, vid, eff_ak * gap)
            d_ratio = attachment_damping[row]
            if d_ratio > 0.0 and dt > 0.0 and x_prev.shape[0] > vid and vertex_mass.shape[0] > vid:
                m_v = wp.max(vertex_mass[vid], 1e-8)
                # Mass-normalized Kelvin-Voigt critical damping: c = 2 * zeta * sqrt(k_eff * m)
                c_dt = (2.0 * d_ratio * wp.sqrt(eff_ak * m_v)) / dt
                t_prev = prev_targets[row] if prev_targets.shape[0] > row else targets[row]
                rel_disp = (x[vid] - x_prev[vid]) - (targets[row] - t_prev)
                if values.shape[0] > 0:
                    wp.atomic_add(values, 1, 0.5 * c_dt * wp.dot(rel_disp, rel_disp))
                if gradient.shape[0] > 0:
                    wp.atomic_add(gradient, vid, c_dt * rel_disp)


class BreakableStitchEnergy(StitchEnergy):
    """Drop-in subclass of upstream StitchEnergy supporting per-stitch break_distance
    and animated per-stitch / per-attachment GPU weights inside CUDA Graph."""

    def __init__(
        self,
        base,
        indices: torch.Tensor,
        ratios: torch.Tensor,
        stiffness: float,
        attachment_ids: torch.Tensor,
        attachment_stiffness: float,
        break_distances: torch.Tensor | None = None,
        active_weights: torch.Tensor | None = None,
        attachment_weights: torch.Tensor | None = None,
        attachment_damping: torch.Tensor | None = None,
        vertex_mass: torch.Tensor | None = None,
        dt: float = 0.0,
    ):
        wp.init()
        self.base = base
        self.indices = indices.contiguous()
        self.ratios = ratios.contiguous()
        self.stiffness = float(stiffness)
        self.attachment_ids = attachment_ids.contiguous()
        self.attachment_stiffness = float(attachment_stiffness)
        self.dt = float(dt)
        self.break_distances = (
            break_distances.contiguous()
            if break_distances is not None and len(break_distances) == len(self.indices)
            else torch.zeros(len(self.indices), dtype=torch.float32, device=self.indices.device)
        )
        self.has_breakable = bool((self.break_distances > 0.0).any().item()) if len(self.break_distances) > 0 else False
        self.active_weights = (
            active_weights
            if active_weights is not None and len(active_weights) == len(self.indices)
            else torch.ones(len(self.indices), dtype=torch.float32, device=self.indices.device)
        )
        self._intact_mask = torch.ones_like(self.active_weights)
        self._user_stitch_weights = self.active_weights.clone()
        self.attachment_weights = (
            attachment_weights
            if attachment_weights is not None and len(attachment_weights) == len(self.attachment_ids)
            else torch.ones(len(self.attachment_ids), dtype=torch.float32, device=self.attachment_ids.device)
        )
        self.attachment_damping = (
            attachment_damping.contiguous()
            if attachment_damping is not None and len(attachment_damping) == len(self.attachment_ids)
            else torch.zeros(len(self.attachment_ids), dtype=torch.float32, device=self.attachment_ids.device)
        )
        self.vertex_mass = (
            vertex_mass.contiguous()
            if vertex_mass is not None
            else torch.empty(0, dtype=torch.float32, device=self.attachment_ids.device)
        )
        self.targets = None
        self.prev_targets = None
        self.launcher = KernelLauncher()
        self.empty_values = self.ratios.new_empty(0)
        self.empty_vectors = self.ratios.new_empty((0, 3))
        self._indices_wp = from_torch(self.indices)
        self._ratios_wp = from_torch(self.ratios)
        self._weights_wp = from_torch(self.active_weights)
        self._ids_wp = from_torch(self.attachment_ids)
        self._att_weights_wp = from_torch(self.attachment_weights)
        self._att_damping_wp = from_torch(self.attachment_damping)
        self._vertex_mass_wp = from_torch(self.vertex_mass)
        self._empty_targets_wp = from_torch(self.empty_vectors, dtype=wp.vec3)

    @torch.no_grad()
    def reset_weights(self) -> None:
        if len(self.active_weights) > 0:
            self._intact_mask.fill_(1.0)
            self.active_weights.copy_(self._user_stitch_weights)

    @torch.no_grad()
    def set_stitch_weights(self, weights: torch.Tensor) -> None:
        if len(self.active_weights) > 0 and len(weights) == len(self.active_weights):
            self._user_stitch_weights.copy_(weights)
            self.active_weights.copy_(self._user_stitch_weights * self._intact_mask)

    @torch.no_grad()
    def set_attachment_weights(self, weights: torch.Tensor) -> None:
        if len(self.attachment_weights) > 0 and len(weights) == len(self.attachment_weights):
            self.attachment_weights.copy_(weights)

    @torch.no_grad()
    def update_broken(self, positions: torch.Tensor) -> int:
        """Permanently snap any stitch whose gap exceeds its break_distance (in meters)."""
        if not self.has_breakable or len(self.indices) == 0:
            return 0
        i = self.indices[:, 0]
        j = self.indices[:, 1]
        k = self.indices[:, 2]
        r = self.ratios.unsqueeze(-1)
        gap = (positions[i] - positions[j]) - r * (positions[k] - positions[j])
        dist = gap.norm(dim=-1)
        snap = (self._intact_mask > 0.0) & (self.break_distances > 0.0) & (dist > self.break_distances)
        n_snapped = int(snap.sum().item())
        if n_snapped > 0:
            self._intact_mask[snap] = 0.0
            self.active_weights[snap] = 0.0
        return n_snapped

    @torch.no_grad()
    def update_broken_by_strain(
        self,
        positions: torch.Tensor,
        faces_t: torch.Tensor,
        rest_centroid_dist: torch.Tensor,
        bond_faces: torch.Tensor,
        bond_thresholds: torch.Tensor,
        bond_offset: int = 0,
    ) -> int:
        """Snap Pre-Split Seams weld bonds from directional centroid-to-centroid seam-normal strain.

        Measures ||centroid(f1) - centroid(f0)|| / rest_centroid_dist so a horizontal pull only
        snaps vertical seams (horizontal seams stay welded -> crisp crack, zero triangle confetti).
        """
        n_b = len(bond_faces)
        if n_b == 0 or len(self.active_weights) < bond_offset + n_b:
            return 0
        c = (positions[faces_t[:, 0]] + positions[faces_t[:, 1]] + positions[faces_t[:, 2]]) * (1.0 / 3.0)
        c_dist = torch.linalg.norm(c[bond_faces[:, 1]] - c[bond_faces[:, 0]], dim=-1)
        bond_strain = c_dist / torch.clamp(rest_centroid_dist, min=1e-6)
        sl = slice(bond_offset, bond_offset + n_b)
        snap = (self._intact_mask[sl] > 0.0) & (bond_strain > bond_thresholds)
        n_snapped = int(snap.sum().item())
        if n_snapped > 0:
            self._intact_mask[sl][snap] = 0.0
            self.active_weights[sl][snap] = 0.0
        return n_snapped

    def _constraints(self, candidate, x_prev, values, gradient):
        if len(self.attachment_ids) and self.targets is None:
            raise ValueError("body attachment targets must be set before evaluation")
        count = max(len(self.indices), len(self.attachment_ids))
        if count:
            targets = self._empty_targets_wp if self.targets is None else (self.targets, wp.vec3)
            prev_targets = self._empty_targets_wp if self.prev_targets is None else (self.prev_targets, wp.vec3)
            xp = self._empty_targets_wp if x_prev is None else (x_prev, wp.vec3)
            with wp.ScopedStream(warp_stream(candidate.device), sync_enter=False, sync_exit=False):
                self.launcher.launch(
                    _breakable_stitch_constraints,
                    count,
                    inputs=[
                        (candidate, wp.vec3),
                        xp,
                        self._indices_wp,
                        self._ratios_wp,
                        self._weights_wp,
                        self.stiffness,
                        self._ids_wp,
                        targets,
                        prev_targets,
                        self._att_weights_wp,
                        self._att_damping_wp,
                        self._vertex_mass_wp,
                        self.attachment_stiffness,
                        self.dt,
                        values,
                        (gradient, wp.vec3),
                    ],
                )

    @torch.no_grad()
    def evaluate(self, candidate, *args, **kwargs):
        value, terms = self.base.evaluate(candidate, *args, **kwargs)
        x_prev = args[1] if len(args) >= 2 else None
        values = candidate.new_zeros(2)
        self._constraints(candidate, x_prev, values, self.empty_vectors)
        terms["stitch"] = values[0]
        if len(self.attachment_ids):
            terms["attachment"] = values[1]
        return value + values.sum(), terms

    @torch.no_grad()
    def gradient(self, candidate, *args, **kwargs):
        gradient = self.base.gradient(candidate, *args, **kwargs)
        x_prev = args[1] if len(args) >= 2 else None
        self._constraints(candidate, x_prev, self.empty_values, gradient)
        return gradient


@dataclass
class CompiledConstraints:
    pinned_mask: torch.Tensor              # (V,) bool
    pin_indices: torch.Tensor              # (P,) long
    stitch_indices: torch.Tensor           # (S, 3) long
    stitch_ratios: torch.Tensor            # (S,) float32
    stitch_stiffness: float
    attachment_ids: torch.Tensor           # (A,) long
    attachment_body_ids: torch.Tensor      # (A, 3) long
    attachment_barycentric: torch.Tensor   # (A, 3) float32
    attachment_offsets: torch.Tensor       # (A, 3) float32
    attachment_stiffness: float
    prescribe_pins: bool = True
    custom_target_keys: list[str] = field(default_factory=list)
    custom_target_counts: list[int] = field(default_factory=list)
    custom_target_init_m: torch.Tensor | None = None
    stitch_break_distances: torch.Tensor | None = None
    initial_stitch_weights: torch.Tensor | None = None
    initial_attachment_weights: torch.Tensor | None = None
    attachment_damping: torch.Tensor | None = None
    stitch_weight_bindings: list[dict] = field(default_factory=list)
    attach_weight_bindings: list[dict] = field(default_factory=list)
    # v1.3.0: Distance / Internal Struts (2-point Hookean springs with rest lengths)
    dist_pairs: torch.Tensor | None = None          # (D, 2) long
    dist_rest_lengths: torch.Tensor | None = None   # (D,) float32
    dist_stiffness: torch.Tensor | None = None      # (D,) float32
    dist_break_distances: torch.Tensor | None = None  # (D,) float32
    dist_weights: torch.Tensor | None = None        # (D,) float32
    # v1.3.0: Closed-cloth internal Pressure constraints
    pressure_specs: list[dict] = field(default_factory=list)


def _closest_point_on_triangles(points: np.ndarray, tri_verts: np.ndarray, tri_faces: np.ndarray):
    """Find closest triangle, barycentric coords, and local offset for each point.

    Uses brute-force vectorized projection for small/medium attachment sets
    (typical garment attachments have <2,000 attached vertices).
    """
    a = tri_verts[tri_faces[:, 0]]  # (F, 3)
    b = tri_verts[tri_faces[:, 1]]
    c = tri_verts[tri_faces[:, 2]]
    ab = b - a
    ac = c - a
    centroids = (a + b + c) / 3.0

    # Precompute triangle local orthonormal frames matching nedo.scene.attachment_targets
    e0 = ab / np.clip(np.linalg.norm(ab, axis=-1, keepdims=True), 1e-8, None)
    n = np.cross(ab, ac)
    n = n / np.clip(np.linalg.norm(n, axis=-1, keepdims=True), 1e-8, None)
    e1 = np.cross(n, e0)

    n_pts = len(points)
    out_face_vids = np.zeros((n_pts, 3), dtype=np.int64)
    out_bary = np.zeros((n_pts, 3), dtype=np.float32)
    out_offset = np.zeros((n_pts, 3), dtype=np.float32)
    out_dist = np.full(n_pts, np.inf, dtype=np.float32)

    if len(tri_faces) == 0 or n_pts == 0:
        return out_face_vids, out_bary, out_offset, out_dist

    # For each point, shortlist top-K triangles by centroid distance then do exact projection
    k_shortlist = min(64, len(tri_faces))
    for pi, p in enumerate(points):
        diff_c = centroids - p
        d2_c = np.einsum("ij,ij->i", diff_c, diff_c)
        cand = np.argpartition(d2_c, k_shortlist - 1)[:k_shortlist]

        best_d2 = np.inf
        best_f = cand[0]
        best_w = (1.0, 0.0, 0.0)
        best_q = a[cand[0]]

        for fi in cand:
            pa = a[fi]
            pb = b[fi]
            pc = c[fi]
            v0 = pb - pa
            v1 = pc - pa
            v2 = p - pa
            d00 = float(np.dot(v0, v0))
            d01 = float(np.dot(v0, v1))
            d11 = float(np.dot(v1, v1))
            d20 = float(np.dot(v2, v0))
            d21 = float(np.dot(v2, v1))
            denom = d00 * d11 - d01 * d01
            if abs(denom) < 1e-12:
                u, v = 0.0, 0.0
            else:
                v = (d11 * d20 - d01 * d21) / denom
                w = (d00 * d21 - d01 * d20) / denom
                # Clamp barycentric to triangle
                v = max(0.0, min(1.0, v))
                w = max(0.0, min(1.0 - v, w))
                u = 1.0 - v - w
            q = u * pa + v * pb + w * pc
            dq = p - q
            d2 = float(np.dot(dq, dq))
            if d2 < best_d2:
                best_d2 = d2
                best_f = fi
                best_w = (u, v, w)
                best_q = q

        out_face_vids[pi] = tri_faces[best_f]
        out_bary[pi] = best_w
        delta = p - best_q
        out_offset[pi] = np.array([
            float(np.dot(delta, e0[best_f])),
            float(np.dot(delta, e1[best_f])),
            float(np.dot(delta, n[best_f])),
        ], dtype=np.float32)
        out_dist[pi] = float(np.sqrt(best_d2))

    return out_face_vids, out_bary, out_offset, out_dist


def compute_attachment_targets(
    body_positions: torch.Tensor,
    body_ids: torch.Tensor,
    barycentric: torch.Tensor,
    local_offsets: torch.Tensor,
) -> torch.Tensor:
    """Recompute world-space attachment targets on an animated collider mesh."""
    if len(body_ids) == 0:
        return body_positions.new_empty((0, 3))
    tri = body_positions[body_ids]  # (A, 3, 3)
    base = (tri * barycentric.unsqueeze(-1)).sum(dim=1)
    ab = tri[:, 1] - tri[:, 0]
    ac = tri[:, 2] - tri[:, 0]
    e0 = ab / ab.norm(dim=-1, keepdim=True).clamp_min(1e-8)
    n = torch.cross(ab, ac, dim=-1)
    n = n / n.norm(dim=-1, keepdim=True).clamp_min(1e-8)
    e1 = torch.cross(n, e0, dim=-1)
    world_offset = (
        local_offsets[:, 0:1] * e0
        + local_offsets[:, 1:2] * e1
        + local_offsets[:, 2:3] * n
    )
    return base + world_offset


def build_glue_pairs_from_proximity(
    positions_a: np.ndarray,
    offset_a: int,
    positions_b: np.ndarray,
    offset_b: int,
    max_distance: float,
) -> tuple[np.ndarray, np.ndarray]:
    """Find closest vertex pairs across two meshes within `max_distance` and return stitch tuples."""
    if len(positions_a) == 0 or len(positions_b) == 0 or max_distance <= 0.0:
        return np.empty((0, 3), dtype=np.int64), np.empty((0,), dtype=np.float32)

    from scipy.spatial import cKDTree

    tree_b = cKDTree(positions_b)
    dists, idx_b = tree_b.query(positions_a, distance_upper_bound=max_distance)
    valid = np.isfinite(dists) & (idx_b < len(positions_b))
    va = np.nonzero(valid)[0] + offset_a
    vb = idx_b[valid] + offset_b
    if len(va) == 0:
        return np.empty((0, 3), dtype=np.int64), np.empty((0,), dtype=np.float32)
    # StitchEnergy gap = (x[i] - x[j]) - r * (x[k] - x[j]). With r=0 and k=j, gap = x[i] - x[j].
    indices = np.stack([va, vb, vb], axis=-1).astype(np.int64)
    ratios = np.zeros(len(va), dtype=np.float32)
    return indices, ratios


def compute_island_ids(
    num_vertices: int,
    elem_list: list[np.ndarray] | None,
    counts: list[int],
    offsets: list[int],
) -> np.ndarray:
    """Assign a unique island ID per disconnected mesh piece across all sources in a domain.

    Separate sources always receive distinct island IDs, and disconnected shards inside a single
    merged mesh (e.g. Voronoi-shattered walls) also receive distinct island IDs via connected
    components over their face/tet topology.
    """
    islands = np.zeros(num_vertices, dtype=np.int64)
    next_id = 0
    if elem_list and len(elem_list) == len(counts):
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components

        for nv, off, elems in zip(counts, offsets, elem_list):
            if nv <= 0:
                continue
            if elems is not None and len(elems) > 0:
                local_e = np.asarray(elems, dtype=np.int64) - off
                # Connect vertex 0 of each face/tet to its other vertices (sufficient for connectivity)
                k = local_e.shape[1]
                rows = np.repeat(local_e[:, 0], k - 1)
                cols = local_e[:, 1:].reshape(-1)
                valid = (rows >= 0) & (rows < nv) & (cols >= 0) & (cols < nv)
                rows, cols = rows[valid], cols[valid]
                data = np.ones(len(rows), dtype=np.int8)
                adj = coo_matrix((data, (rows, cols)), shape=(nv, nv))
                n_comp, labels = connected_components(adj, directed=False)
                islands[off:off + nv] = labels.astype(np.int64) + next_id
                next_id += int(n_comp)
            else:
                islands[off:off + nv] = next_id
                next_id += 1
    else:
        for nv, off in zip(counts, offsets):
            if nv > 0:
                islands[off:off + nv] = next_id
                next_id += 1
    return islands


def build_auto_glue_pairs(
    positions: np.ndarray,
    island_ids: np.ndarray,
    max_distance: float,
    max_per_vertex: int = 4,
) -> tuple[np.ndarray, np.ndarray]:
    """Automatically glue nearby vertices belonging to different sources/islands within `max_distance`."""
    if len(positions) == 0 or max_distance <= 0.0:
        return np.empty((0, 3), dtype=np.int64), np.empty((0,), dtype=np.float32)

    from scipy.spatial import cKDTree

    tree = cKDTree(positions)
    pairs = tree.query_pairs(r=max_distance, output_type="ndarray")
    if len(pairs) == 0:
        return np.empty((0, 3), dtype=np.int64), np.empty((0,), dtype=np.float32)

    u = pairs[:, 0]
    v = pairs[:, 1]
    diff_island = island_ids[u] != island_ids[v]
    u = u[diff_island]
    v = v[diff_island]
    if len(u) == 0:
        return np.empty((0, 3), dtype=np.int64), np.empty((0,), dtype=np.float32)

    # Sort by distance so capping per-vertex bonds always keeps the closest cross-island neighbors
    dists = np.linalg.norm(positions[u] - positions[v], axis=-1)
    order = np.argsort(dists)
    u = u[order]
    v = v[order]
    if max_per_vertex > 0:
        deg = np.zeros(len(positions), dtype=np.int32)
        keep_u: list[int] = []
        keep_v: list[int] = []
        for a, b in zip(u.tolist(), v.tolist()):
            if deg[a] < max_per_vertex and deg[b] < max_per_vertex:
                deg[a] += 1
                deg[b] += 1
                keep_u.append(a)
                keep_v.append(b)
        if not keep_u:
            return np.empty((0, 3), dtype=np.int64), np.empty((0,), dtype=np.float32)
        va = np.asarray(keep_u, dtype=np.int64)
        vb = np.asarray(keep_v, dtype=np.int64)
    else:
        va = u.astype(np.int64)
        vb = v.astype(np.int64)

    indices = np.stack([va, vb, vb], axis=-1).astype(np.int64)
    ratios = np.zeros(len(va), dtype=np.float32)
    return indices, ratios


def compile_constraints(
    num_vertices: int,
    rest_positions: np.ndarray,
    body_positions: np.ndarray,
    body_faces: np.ndarray,
    pin_indices_list: list[np.ndarray],
    attach_specs: list[dict],
    stitch_specs: list[dict],
    glue_specs: list[dict],
    device: torch.device,
) -> CompiledConstraints:
    """Merge all pin, attach, stitch, and glue constraints into unified GPU tensors."""
    pinned_np = np.zeros(num_vertices, dtype=bool)
    prescribe_pins = True
    for arr in pin_indices_list:
        if arr is not None and len(arr) > 0:
            valid = arr[(arr >= 0) & (arr < num_vertices)]
            pinned_np[valid] = True

    stitch_idx_chunks: list[np.ndarray] = []
    stitch_rat_chunks: list[np.ndarray] = []
    stitch_brk_chunks: list[np.ndarray] = []
    stitch_w_chunks: list[np.ndarray] = []
    stitch_k_chunks: list[float] = []
    stitch_weight_bindings: list[dict] = []
    stitch_stiffness: float | None = None
    stitch_cursor = 0

    for spec in stitch_specs:
        idx = spec.get("indices")
        rat = spec.get("ratios")
        brk = float(spec.get("break_distance", 0.0))
        if idx is not None and len(idx) > 0:
            if idx.ndim == 2 and idx.shape[1] == 2:
                idx3 = np.stack([idx[:, 0], idx[:, 1], idx[:, 1]], axis=-1).astype(np.int64)
                r = np.zeros(len(idx), dtype=np.float32)
            else:
                idx3 = idx.astype(np.int64)
                r = np.zeros(len(idx), dtype=np.float32) if rat is None else rat.astype(np.float32)
            n_s = len(idx3)
            w_arr = spec.get("weights")
            if w_arr is not None and len(w_arr) == n_s:
                w_init = np.clip(w_arr.astype(np.float32), 0.0, 1e6)
            elif w_arr is not None and len(w_arr) == 1:
                w_init = np.full(n_s, float(np.clip(w_arr[0], 0.0, 1e6)), dtype=np.float32)
            else:
                w_init = np.ones(n_s, dtype=np.float32)
            if spec.get("weight_key"):
                stitch_weight_bindings.append({
                    "key": spec["weight_key"],
                    "start": stitch_cursor,
                    "end": stitch_cursor + n_s,
                    "kind": "stitch",
                    "local_ids": None,
                })
            stitch_idx_chunks.append(idx3)
            stitch_rat_chunks.append(r)
            brk_arr = spec.get("break_distances")
            if brk_arr is not None and len(brk_arr) == n_s:
                stitch_brk_chunks.append(np.asarray(brk_arr, dtype=np.float32))
            else:
                stitch_brk_chunks.append(np.full(n_s, brk, dtype=np.float32))
            stitch_w_chunks.append(w_init)
            stitch_cursor += n_s
            k = float(spec.get("stiffness", 1000.0))
            stitch_k_chunks.append(k)
            if spec.get("weight_key"):
                stitch_weight_bindings[-1]["stiff_k"] = k
            stitch_stiffness = k if stitch_stiffness is None else max(stitch_stiffness, k)

    for spec in glue_specs:
        if spec.get("auto_all"):
            pos_list = spec["pos_list"]
            src_offsets = spec["offsets"]
            counts = [len(p) for p in pos_list]
            all_pos = np.concatenate(pos_list, axis=0) if pos_list else np.empty((0, 3), dtype=np.float32)
            # Map local compact index -> global domain vertex index
            local_to_global = np.concatenate([
                np.arange(off, off + cnt, dtype=np.int64) for off, cnt in zip(src_offsets, counts)
            ]) if pos_list else np.empty((0,), dtype=np.int64)
            compact_offsets = []
            c_off = 0
            for cnt in counts:
                compact_offsets.append(c_off)
                c_off += cnt
            # Re-base elem_list to compact offsets if provided
            raw_el = spec.get("elem_list")
            compact_el = None
            if raw_el and len(raw_el) == len(pos_list):
                compact_el = [
                    (np.asarray(el, dtype=np.int64) - old_off + new_off) if (el is not None and len(el) > 0) else None
                    for el, old_off, new_off in zip(raw_el, src_offsets, compact_offsets)
                ]
            islands = compute_island_ids(len(all_pos), compact_el, counts, compact_offsets)
            g_idx, g_rat = build_auto_glue_pairs(
                all_pos,
                islands,
                float(spec.get("max_distance", 0.01)),
            )
            if len(g_idx) > 0:
                g_idx = local_to_global[g_idx]
            base_off_w = 0
            src_len_w = num_vertices
        else:
            g_idx, g_rat = build_glue_pairs_from_proximity(
                spec["positions_a"],
                int(spec["offset_a"]),
                spec["positions_b"],
                int(spec["offset_b"]),
                float(spec.get("max_distance", 0.01)),
            )
            base_off_w = int(spec["offset_a"])
            src_len_w = len(spec["positions_a"])
        if len(g_idx) > 0:
            n_g = len(g_idx)
            brk = float(spec.get("break_distance", 0.0))
            local_a = (g_idx[:, 0] - base_off_w).astype(np.int64)
            w_arr = spec.get("weights")
            if w_arr is not None and len(w_arr) == src_len_w:
                w_init = np.clip(w_arr[local_a].astype(np.float32), 0.0, 1e6)
            elif w_arr is not None and len(w_arr) == n_g:
                w_init = np.clip(w_arr.astype(np.float32), 0.0, 1e6)
            elif w_arr is not None and len(w_arr) == 1:
                w_init = np.full(n_g, float(np.clip(w_arr[0], 0.0, 1e6)), dtype=np.float32)
            else:
                w_init = np.ones(n_g, dtype=np.float32)
            if spec.get("weight_key"):
                stitch_weight_bindings.append({
                    "key": spec["weight_key"],
                    "start": stitch_cursor,
                    "end": stitch_cursor + n_g,
                    "kind": "glue",
                    "local_ids": local_a,
                    "src_len": src_len_w,
                })
            stitch_idx_chunks.append(g_idx)
            stitch_rat_chunks.append(g_rat)
            stitch_brk_chunks.append(np.full(n_g, brk, dtype=np.float32))
            stitch_w_chunks.append(w_init)
            stitch_cursor += n_g
            k = float(spec.get("stiffness", 5000.0))
            stitch_k_chunks.append(k)
            if spec.get("weight_key"):
                stitch_weight_bindings[-1]["stiff_k"] = k
            stitch_stiffness = k if stitch_stiffness is None else max(stitch_stiffness, k)

    if stitch_stiffness is None:
        stitch_stiffness = 1000.0
    elif stitch_stiffness > 0.0:
        for i_k, k_val in enumerate(stitch_k_chunks):
            scale = k_val / stitch_stiffness
            if abs(scale - 1.0) > 1e-6:
                stitch_w_chunks[i_k] = stitch_w_chunks[i_k] * scale
        for b in stitch_weight_bindings:
            b["stiff_scale"] = b.pop("stiff_k", stitch_stiffness) / stitch_stiffness

    attach_id_chunks: list[np.ndarray] = []
    attach_body_chunks: list[np.ndarray] = []
    attach_bary_chunks: list[np.ndarray] = []
    attach_off_chunks: list[np.ndarray] = []
    attach_w_chunks: list[np.ndarray] = []
    attach_k_chunks: list[float] = []
    attach_damp_chunks: list[np.ndarray] = []
    attach_weight_bindings: list[dict] = []
    attach_cursor = 0
    attachment_stiffness: float | None = None
    custom_target_keys: list[str] = []
    custom_target_counts: list[int] = []
    custom_target_pos_chunks: list[np.ndarray] = []
    custom_v_offset = len(body_positions)

    for spec in attach_specs:
        vids = spec.get("vertex_ids")
        if vids is None or len(vids) == 0:
            continue
        raw_mask = (vids >= 0) & (vids < num_vertices)
        vids = vids[raw_mask].astype(np.int64)
        local_vids = spec.get("local_vertex_ids")
        if local_vids is not None and len(local_vids) == len(raw_mask):
            local_vids = local_vids[raw_mask].astype(np.int64)
        else:
            local_vids = vids.copy()
        if len(vids) == 0:
            continue

        t_pos = spec.get("target_positions")
        t_faces = spec.get("target_faces")
        b_mode = str(spec.get("binding_mode", "Closest Surface"))
        if b_mode == "Match Vertex (Goal)" and t_pos is not None and len(t_pos) > 0:
            # 1:1 vertex-index goal matching (Maya nCloth Input Mesh Attract / Vellum Pin to Target)
            v_off = custom_v_offset
            custom_target_keys.append(str(spec["target_key"]))
            custom_target_counts.append(len(t_pos))
            custom_target_pos_chunks.append(t_pos.astype(np.float32))
            custom_v_offset += len(t_pos)
            valid_g = (local_vids >= 0) & (local_vids < len(t_pos))
            vids = vids[valid_g]
            local_vids = local_vids[valid_g]
            kept_idx = np.nonzero(valid_g)[0].astype(np.int64)
            f_vids = np.stack([local_vids, local_vids, local_vids], axis=-1).astype(np.int64)
            bary = np.zeros((len(vids), 3), dtype=np.float32)
            bary[:, 0] = 1.0
            off = np.zeros((len(vids), 3), dtype=np.float32)
        else:
            if t_pos is not None and t_faces is not None and len(t_pos) > 0 and len(t_faces) > 0:
                use_pos = t_pos
                use_faces = t_faces
                v_off = custom_v_offset
                custom_target_keys.append(str(spec["target_key"]))
                custom_target_counts.append(len(t_pos))
                custom_target_pos_chunks.append(t_pos.astype(np.float32))
                custom_v_offset += len(t_pos)
            else:
                if len(body_positions) == 0 or len(body_faces) == 0:
                    continue
                use_pos = body_positions
                use_faces = body_faces
                v_off = 0

            max_dist = float(spec.get("max_distance", 0.0))
            pts = rest_positions[vids]
            f_vids, bary, off, dists = _closest_point_on_triangles(pts, use_pos, use_faces)
            kept_idx = np.arange(len(vids), dtype=np.int64)
            if max_dist > 0.0:
                keep = dists <= max_dist
                vids, local_vids, f_vids, bary, off = vids[keep], local_vids[keep], f_vids[keep], bary[keep], off[keep]
                kept_idx = kept_idx[keep]
        if len(vids) > 0:
            n_a = len(vids)
            w_arr = spec.get("weights")
            src_nv = int(spec.get("src_num_verts", 0))
            if w_arr is not None and len(w_arr) == len(raw_mask):
                w_init = np.clip(w_arr[raw_mask][kept_idx].astype(np.float32), 0.0, 1e6)
            elif w_arr is not None and src_nv > 0 and len(w_arr) == src_nv:
                w_init = np.clip(w_arr[local_vids].astype(np.float32), 0.0, 1e6)
            elif w_arr is not None and len(w_arr) == 1:
                w_init = np.full(n_a, float(np.clip(w_arr[0], 0.0, 1e6)), dtype=np.float32)
            else:
                w_init = np.ones(n_a, dtype=np.float32)
            if spec.get("weight_key"):
                attach_weight_bindings.append({
                    "key": spec["weight_key"],
                    "start": attach_cursor,
                    "end": attach_cursor + n_a,
                    "raw_len": len(raw_mask),
                    "raw_mask": raw_mask,
                    "kept_idx": kept_idx,
                    "local_ids": local_vids,
                    "src_len": src_nv,
                })
            attach_id_chunks.append(vids)
            attach_body_chunks.append(f_vids + v_off)
            attach_bary_chunks.append(bary)
            attach_off_chunks.append(off)
            attach_w_chunks.append(w_init)
            d_ratio = max(0.0, float(spec.get("damping_ratio", 0.0)))
            attach_damp_chunks.append(np.full(n_a, d_ratio, dtype=np.float32))
            attach_cursor += n_a
            k_att = float(spec.get("stiffness", 1000.0))
            attach_k_chunks.append(k_att)
            if spec.get("weight_key"):
                attach_weight_bindings[-1]["stiff_k"] = k_att
            attachment_stiffness = k_att if attachment_stiffness is None else max(attachment_stiffness, k_att)

    if attachment_stiffness is None:
        attachment_stiffness = 1000.0
    elif attachment_stiffness > 0.0:
        for i_k, k_val in enumerate(attach_k_chunks):
            scale = k_val / attachment_stiffness
            if abs(scale - 1.0) > 1e-6:
                attach_w_chunks[i_k] = attach_w_chunks[i_k] * scale
        for b in attach_weight_bindings:
            b["stiff_scale"] = b.pop("stiff_k", attachment_stiffness) / attachment_stiffness

    stitch_indices = (
        torch.as_tensor(np.concatenate(stitch_idx_chunks, axis=0), dtype=torch.long, device=device)
        if stitch_idx_chunks
        else torch.empty((0, 3), dtype=torch.long, device=device)
    )
    stitch_ratios = (
        torch.as_tensor(np.concatenate(stitch_rat_chunks, axis=0), dtype=torch.float32, device=device)
        if stitch_rat_chunks
        else torch.empty((0,), dtype=torch.float32, device=device)
    )
    stitch_break_distances = (
        torch.as_tensor(np.concatenate(stitch_brk_chunks, axis=0), dtype=torch.float32, device=device)
        if stitch_brk_chunks
        else torch.empty((0,), dtype=torch.float32, device=device)
    )
    initial_stitch_weights = (
        torch.as_tensor(np.concatenate(stitch_w_chunks, axis=0), dtype=torch.float32, device=device)
        if stitch_w_chunks
        else torch.empty((0,), dtype=torch.float32, device=device)
    )
    attachment_ids = (
        torch.as_tensor(np.concatenate(attach_id_chunks, axis=0), dtype=torch.long, device=device)
        if attach_id_chunks
        else torch.empty((0,), dtype=torch.long, device=device)
    )
    attachment_body_ids = (
        torch.as_tensor(np.concatenate(attach_body_chunks, axis=0), dtype=torch.long, device=device)
        if attach_body_chunks
        else torch.empty((0, 3), dtype=torch.long, device=device)
    )
    attachment_barycentric = (
        torch.as_tensor(np.concatenate(attach_bary_chunks, axis=0), dtype=torch.float32, device=device)
        if attach_bary_chunks
        else torch.empty((0, 3), dtype=torch.float32, device=device)
    )
    attachment_offsets = (
        torch.as_tensor(np.concatenate(attach_off_chunks, axis=0), dtype=torch.float32, device=device)
        if attach_off_chunks
        else torch.empty((0, 3), dtype=torch.float32, device=device)
    )
    initial_attachment_weights = (
        torch.as_tensor(np.concatenate(attach_w_chunks, axis=0), dtype=torch.float32, device=device)
        if attach_w_chunks
        else torch.empty((0,), dtype=torch.float32, device=device)
    )
    attachment_damping = (
        torch.as_tensor(np.concatenate(attach_damp_chunks, axis=0), dtype=torch.float32, device=device)
        if attach_damp_chunks
        else torch.empty((0,), dtype=torch.float32, device=device)
    )

    pinned_t = torch.as_tensor(pinned_np, dtype=torch.bool, device=device)
    pin_indices_t = pinned_t.nonzero().flatten()
    custom_target_init_m = (
        torch.as_tensor(np.concatenate(custom_target_pos_chunks, axis=0), dtype=torch.float32, device=device)
        if custom_target_pos_chunks
        else torch.empty((0, 3), dtype=torch.float32, device=device)
    )

    return CompiledConstraints(
        pinned_mask=pinned_t,
        pin_indices=pin_indices_t,
        stitch_indices=stitch_indices,
        stitch_ratios=stitch_ratios,
        stitch_stiffness=stitch_stiffness,
        attachment_ids=attachment_ids,
        attachment_body_ids=attachment_body_ids,
        attachment_barycentric=attachment_barycentric,
        attachment_offsets=attachment_offsets,
        attachment_stiffness=attachment_stiffness,
        prescribe_pins=prescribe_pins,
        custom_target_keys=custom_target_keys,
        custom_target_counts=custom_target_counts,
        custom_target_init_m=custom_target_init_m,
        stitch_break_distances=stitch_break_distances,
        initial_stitch_weights=initial_stitch_weights,
        initial_attachment_weights=initial_attachment_weights,
        attachment_damping=attachment_damping,
        stitch_weight_bindings=stitch_weight_bindings,
        attach_weight_bindings=attach_weight_bindings,
    )


# ---------------------------------------------------------------------------
# v1.3.0: Closed-cloth Pressure, Distance Springs & Internal Struts
# ---------------------------------------------------------------------------

@wp.kernel
def _distance_spring_constraints(
    x: wp.array[wp.vec3],
    pairs: wp.array2d[wp.int64],
    rest_len: wp.array[float],
    stiffness: wp.array[float],
    weights: wp.array[float],
    values: wp.array[float],
    gradient: wp.array[wp.vec3],
):
    row = wp.tid()
    w = weights[row]
    if w <= 0.0:
        return
    ia = pairs[row, 0]
    ib = pairs[row, 1]
    d = x[ib] - x[ia]
    dist = wp.length(d)
    if dist <= 1e-8:
        return
    diff = dist - rest_len[row]
    eff_k = stiffness[row] * w
    if values.shape[0] > 0:
        wp.atomic_add(values, 0, 0.5 * eff_k * diff * diff)
    if gradient.shape[0] > 0:
        f = eff_k * diff * (d / dist)
        wp.atomic_add(gradient, ia, -f)
        wp.atomic_add(gradient, ib, f)


@wp.kernel
def _pressure_volume_sum(
    x: wp.array[wp.vec3],
    faces: wp.array2d[wp.int64],
    vol_out: wp.array[float],
):
    tid = wp.tid()
    p0 = x[faces[tid, 0]]
    p1 = x[faces[tid, 1]]
    p2 = x[faces[tid, 2]]
    # Signed tetrahedron volume relative to origin (exact for closed meshes)
    wp.atomic_add(vol_out, 0, wp.dot(p0, wp.cross(p1, p2)) * (1.0 / 6.0))


@wp.kernel
def _pressure_gradient(
    x: wp.array[wp.vec3],
    faces: wp.array2d[wp.int64],
    vol_out: wp.array[float],
    target_vol_buf: wp.array[float],
    stiffness: float,
    gradient: wp.array[wp.vec3],
):
    tid = wp.tid()
    v_curr = vol_out[0]
    target_vol = target_vol_buf[0]
    # Constraint C = v_curr - target_vol; E = 0.5 * k * C^2; dE/dx = k * C * dV/dx
    coeff = stiffness * (v_curr - target_vol) * (1.0 / 6.0)
    i0 = faces[tid, 0]
    i1 = faces[tid, 1]
    i2 = faces[tid, 2]
    p0 = x[i0]
    p1 = x[i1]
    p2 = x[i2]
    wp.atomic_add(gradient, i0, coeff * wp.cross(p1, p2))
    wp.atomic_add(gradient, i1, coeff * wp.cross(p2, p0))
    wp.atomic_add(gradient, i2, coeff * wp.cross(p0, p1))


class ExtendedConstraintEnergy(BreakableStitchEnergy):
    """Extends BreakableStitchEnergy with v1.3.0 Distance, Internal Struts & Pressure energies.

    All operations run in Warp on fixed GPU buffers so CUDA Graph capture stays active.
    """

    def __init__(
        self,
        *args,
        dist_pairs: torch.Tensor | None = None,
        dist_rest_lengths: torch.Tensor | None = None,
        dist_stiffness: torch.Tensor | None = None,
        dist_break_distances: torch.Tensor | None = None,
        dist_weights: torch.Tensor | None = None,
        pressure_entries: list[dict] | None = None,
        **kwargs,
    ):
        super().__init__(*args, **kwargs)
        dev = self.indices.device
        self.dist_pairs = (
            dist_pairs.contiguous()
            if dist_pairs is not None and len(dist_pairs) > 0
            else torch.empty((0, 2), dtype=torch.long, device=dev)
        )
        self.dist_rest_lengths = (
            dist_rest_lengths.contiguous()
            if dist_rest_lengths is not None and len(dist_rest_lengths) == len(self.dist_pairs)
            else torch.zeros(len(self.dist_pairs), dtype=torch.float32, device=dev)
        )
        self.dist_stiffness = (
            dist_stiffness.contiguous()
            if dist_stiffness is not None and len(dist_stiffness) == len(self.dist_pairs)
            else torch.full((len(self.dist_pairs),), 1000.0, dtype=torch.float32, device=dev)
        )
        self.dist_break_distances = (
            dist_break_distances.contiguous()
            if dist_break_distances is not None and len(dist_break_distances) == len(self.dist_pairs)
            else torch.zeros(len(self.dist_pairs), dtype=torch.float32, device=dev)
        )
        self.dist_weights = (
            dist_weights.contiguous().clone()
            if dist_weights is not None and len(dist_weights) == len(self.dist_pairs)
            else torch.ones(len(self.dist_pairs), dtype=torch.float32, device=dev)
        )
        self._dist_init_weights = self.dist_weights.clone()
        self._dist_intact_mask = torch.ones_like(self.dist_weights)
        self.has_breakable_dist = (
            bool((self.dist_break_distances > 0.0).any().item()) if len(self.dist_break_distances) > 0 else False
        )
        self.has_breakable = self.has_breakable or self.has_breakable_dist

        self._dist_pairs_wp = from_torch(self.dist_pairs) if len(self.dist_pairs) > 0 else None
        self._dist_rest_wp = from_torch(self.dist_rest_lengths) if len(self.dist_pairs) > 0 else None
        self._dist_stiff_wp = from_torch(self.dist_stiffness) if len(self.dist_pairs) > 0 else None
        self._dist_w_wp = from_torch(self.dist_weights) if len(self.dist_pairs) > 0 else None

        # Each pressure entry shares fixed-address GPU `target_vol_buf` so pump_rate & animated pressure_scale run inside CUDA Graph!
        self.pressure_entries: list[dict] = []
        if pressure_entries:
            for pe in pressure_entries:
                f_t = pe["faces"].contiguous()
                vb = torch.zeros(1, dtype=torch.float32, device=dev)
                signed_v0 = float(pe.get("signed_rest_vol", pe.get("rest_vol", pe["target_vol"])))
                rest_v = abs(signed_v0)
                eff_k = float(pe["stiffness"]) / max(rest_v, 1e-6)
                tvb = pe.get("target_vol_buf")
                if tvb is None:
                    tvb = torch.tensor([float(pe["target_vol"])], dtype=torch.float32, device=dev)
                self.pressure_entries.append({
                    "faces": f_t,
                    "faces_wp": from_torch(f_t),
                    "signed_rest_vol": signed_v0,
                    "rest_vol": rest_v,
                    "base_scale": float(pe.get("pressure_scale", 1.0)),
                    "pump_rate": float(pe.get("pump_rate", 0.0)),
                    "target_vol": float(pe["target_vol"]),
                    "target_vol_buf": tvb,
                    "target_vol_buf_wp": from_torch(tvb),
                    "stiffness": float(pe["stiffness"]),
                    "eff_stiffness": eff_k,
                    "vol_buf": vb,
                    "vol_buf_wp": from_torch(vb),
                })

    @torch.no_grad()
    def update_pressure_targets(self, elapsed_sec: float, live_scales: list[float] | None = None, live_rates: list[float] | None = None) -> None:
        """Update fixed-address GPU target volume buffers in-place (zero CUDA Graph rebuilds)."""
        for idx, pe in enumerate(self.pressure_entries):
            base_s = float(live_scales[idx]) if (live_scales is not None and idx < len(live_scales)) else pe["base_scale"]
            rate = float(live_rates[idx]) if (live_rates is not None and idx < len(live_rates)) else pe["pump_rate"]
            eff_scale = max(0.05, base_s + rate * max(0.0, float(elapsed_sec)))
            pe["target_vol_buf"].fill_(pe["signed_rest_vol"] * eff_scale)

    @torch.no_grad()
    def reset_weights(self) -> None:
        super().reset_weights()
        if len(self.dist_weights) > 0:
            self._dist_intact_mask.fill_(1.0)
            self.dist_weights.copy_(self._dist_init_weights)

    @torch.no_grad()
    def update_broken(self, positions: torch.Tensor) -> int:
        n_snapped = super().update_broken(positions)
        if self.has_breakable_dist and len(self.dist_pairs) > 0:
            d = positions[self.dist_pairs[:, 1]] - positions[self.dist_pairs[:, 0]]
            dist = d.norm(dim=-1)
            snap = (
                (self._dist_intact_mask > 0.0)
                & (self.dist_break_distances > 0.0)
                & (dist > self.dist_rest_lengths + self.dist_break_distances)
            )
            n_d = int(snap.sum().item())
            if n_d > 0:
                self._dist_intact_mask[snap] = 0.0
                self.dist_weights[snap] = 0.0
                n_snapped += n_d
        return n_snapped

    def _ext_eval_and_grad(self, candidate, values, gradient):
        with wp.ScopedStream(warp_stream(candidate.device), sync_enter=False, sync_exit=False):
            if len(self.dist_pairs) > 0 and self._dist_pairs_wp is not None:
                self.launcher.launch(
                    _distance_spring_constraints,
                    len(self.dist_pairs),
                    inputs=[
                        (candidate, wp.vec3),
                        self._dist_pairs_wp,
                        self._dist_rest_wp,
                        self._dist_stiff_wp,
                        self._dist_w_wp,
                        values,
                        (gradient, wp.vec3),
                    ],
                )
            for idx_p, pe in enumerate(self.pressure_entries):
                nf = len(pe["faces"])
                if nf == 0 or pe["stiffness"] <= 0.0:
                    continue
                pe["vol_buf"].zero_()
                self.launcher.launch(
                    _pressure_volume_sum,
                    nf,
                    inputs=[(candidate, wp.vec3), pe["faces_wp"], pe["vol_buf_wp"]],
                )
                if values.shape[0] > 1:
                    dv = pe["vol_buf"] - pe["target_vol_buf"]
                    values[1].add_(0.5 * pe["eff_stiffness"] * (dv[0] * dv[0]))
                if gradient.shape[0] > 0:
                    self.launcher.launch(
                        _pressure_gradient,
                        nf,
                        inputs=[
                            (candidate, wp.vec3),
                            pe["faces_wp"],
                            pe["vol_buf_wp"],
                            pe["target_vol_buf_wp"],
                            pe["eff_stiffness"],
                            (gradient, wp.vec3),
                        ],
                    )

    @torch.no_grad()
    def evaluate(self, candidate, *args, **kwargs):
        val, terms = super().evaluate(candidate, *args, **kwargs)
        if len(self.dist_pairs) > 0 or self.pressure_entries:
            ext_v = candidate.new_zeros(2)
            self._ext_eval_and_grad(candidate, ext_v, self.empty_vectors)
            if len(self.dist_pairs) > 0:
                terms["distance"] = ext_v[0]
            if self.pressure_entries:
                terms["pressure"] = ext_v[1]
            val = val + ext_v.sum()
        return val, terms

    @torch.no_grad()
    def gradient(self, candidate, *args, **kwargs):
        grad = super().gradient(candidate, *args, **kwargs)
        if len(self.dist_pairs) > 0 or self.pressure_entries:
            self._ext_eval_and_grad(candidate, self.empty_values, grad)
        return grad


def compute_closed_mesh_volume(positions: np.ndarray, faces: np.ndarray) -> float:
    """Exact signed volume of a closed triangle mesh."""
    if len(positions) == 0 or len(faces) == 0:
        return 0.0
    p0 = positions[faces[:, 0]]
    p1 = positions[faces[:, 1]]
    p2 = positions[faces[:, 2]]
    return float(np.sum(np.einsum("ij,ij->i", p0, np.cross(p1, p2))) / 6.0)


def build_internal_struts(
    positions: np.ndarray,
    faces: np.ndarray,
    v_offset: int = 0,
    strut_count: int = 256,
    max_distance: float = 0.0,
    rest_scale: float = 1.0,
) -> tuple[np.ndarray, np.ndarray]:
    """Generate interior elastic struts connecting opposite walls of a closed mesh.

    Fast vectorized normal-aligned pairing using vertex normals + inward ray scoring.
    """
    n_v = len(positions)
    if n_v < 4 or len(faces) == 0 or strut_count <= 0:
        return np.empty((0, 2), dtype=np.int64), np.empty((0,), dtype=np.float32)

    # Compute smooth outward vertex normals
    v_nrm = np.zeros_like(positions, dtype=np.float64)
    p0, p1, p2 = positions[faces[:, 0]], positions[faces[:, 1]], positions[faces[:, 2]]
    fn = np.cross(p1 - p0, p2 - p0)
    np.add.at(v_nrm, faces[:, 0], fn)
    np.add.at(v_nrm, faces[:, 1], fn)
    np.add.at(v_nrm, faces[:, 2], fn)
    n_len = np.clip(np.linalg.norm(v_nrm, axis=-1, keepdims=True), 1e-8, None)
    v_nrm = (v_nrm / n_len).astype(np.float32)

    # Ensure outward winding using signed volume sign
    if compute_closed_mesh_volume(positions, faces) < 0.0:
        v_nrm = -v_nrm

    bbox_diag = float(np.linalg.norm(positions.max(axis=0) - positions.min(axis=0)))
    max_d = max_distance if max_distance > 0.0 else bbox_diag * 1.1
    min_d = bbox_diag * 0.05

    step = max(1, n_v // max(1, int(strut_count)))
    sample_ids = np.arange(0, n_v, step, dtype=np.int64)[:int(strut_count)]

    pairs_set: set[tuple[int, int]] = set()
    pairs: list[tuple[int, int]] = []
    rests: list[float] = []

    for i in sample_ids:
        pi = positions[i]
        inward = -v_nrm[i]
        diff = positions - pi
        dist = np.linalg.norm(diff, axis=-1)
        valid = (dist >= min_d) & (dist <= max_d)
        if not valid.any():
            continue
        dir_u = diff[valid] / dist[valid, None]
        # Prefer opposite wall vertices well-aligned with the inward normal and facing back
        align = dir_u @ inward
        facing = -(v_nrm[valid] @ inward)
        score = align + 0.5 * facing
        good = (align > 0.65) & (facing > 0.25)
        if not good.any():
            good = align > 0.5
        if not good.any():
            continue
        cand_idx = np.nonzero(valid)[0][good]
        cand_score = score[good]
        # Pick best aligned opposite hit (weighted slightly toward closer wall so struts stay inside)
        cand_dist = dist[cand_idx]
        best_local = int(np.argmax(cand_score - 0.15 * (cand_dist / max(bbox_diag, 1e-6))))
        j = int(cand_idx[best_local])
        a, b = (int(i), j) if i < j else (j, int(i))
        if a != b and (a, b) not in pairs_set:
            pairs_set.add((a, b))
            pairs.append((a + v_offset, b + v_offset))
            rests.append(float(dist[j]) * float(rest_scale))

    if not pairs:
        return np.empty((0, 2), dtype=np.int64), np.empty((0,), dtype=np.float32)
    return np.asarray(pairs, dtype=np.int64), np.asarray(rests, dtype=np.float32)


def build_distance_pairs_from_proximity(
    pos_list: list[np.ndarray],
    offsets: list[int],
    elem_list: list[np.ndarray] | None,
    max_distance: float,
    rest_scale: float = 1.0,
    max_per_vertex: int = 4,
) -> tuple[np.ndarray, np.ndarray]:
    """Connect nearby vertices across sources/islands holding their initial gap (`rest_scale`)."""
    if not pos_list or max_distance <= 0.0:
        return np.empty((0, 2), dtype=np.int64), np.empty((0,), dtype=np.float32)
    counts = [len(p) for p in pos_list]
    all_pos = np.concatenate(pos_list, axis=0)
    local_to_global = np.concatenate([
        np.arange(off, off + cnt, dtype=np.int64) for off, cnt in zip(offsets, counts)
    ])
    compact_offsets = []
    c_off = 0
    for cnt in counts:
        compact_offsets.append(c_off)
        c_off += cnt
    compact_el = None
    if elem_list and len(elem_list) == len(pos_list):
        compact_el = [
            (np.asarray(el, dtype=np.int64) - old_off + new_off) if (el is not None and len(el) > 0) else None
            for el, old_off, new_off in zip(elem_list, offsets, compact_offsets)
        ]
    islands = compute_island_ids(len(all_pos), compact_el, counts, compact_offsets)
    idx3, _ = build_auto_glue_pairs(all_pos, islands, max_distance, max_per_vertex=max_per_vertex)
    if len(idx3) == 0:
        return np.empty((0, 2), dtype=np.int64), np.empty((0,), dtype=np.float32)
    va = idx3[:, 0]
    vb = idx3[:, 1]
    rests = np.linalg.norm(all_pos[vb] - all_pos[va], axis=-1).astype(np.float32) * float(rest_scale)
    global_pairs = np.stack([local_to_global[va], local_to_global[vb]], axis=-1).astype(np.int64)
    return global_pairs, rests
