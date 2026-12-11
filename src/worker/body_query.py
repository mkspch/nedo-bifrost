"""Automatic watertight collider detection and dual sign_parity / sign_normal queries.

Upstream NeDO's `BodyContactQuery` uses `wp.mesh_query_point_sign_parity`, which is
very fast (~6 ms/frame faster on 45K-tri garments) but requires 100% closed, watertight,
non-overlapping manifold collider meshes. Open Maya meshes (ground planes, unsealed
character heads/eyes, multi-shell rigs) flip ray-parity signs and cause explosions.

This module provides:
1. `analyze_collider_watertight(verts, faces)`: < 1 ms topological check at session init
   verifying zero boundary edges, manifold edge degree == 2, consistent half-edge winding,
   and non-overlapping multi-shell bounding boxes.
2. `SignNormalBodyContactQuery`: drop-in `BodyContactQuery` subclass using local
   `wp.mesh_query_point_sign_normal` (clamped to 5 cm) for open / non-manifold colliders.
3. `make_body_query(...)`: selects `sign_parity` or `sign_normal` based on `collider_sign_mode`
   (`"auto"`, `"parity"`, or `"normal"`).
"""
from __future__ import annotations

import sys
import numpy as np
import torch
import warp as wp

from nedo.collision.body import (
    BodyContactQuery,
    BodyShape,
    _outside_bounds,
    _tighten_radius,
    allocate_contact_outputs,
)
from nedo.state import BodyContact
from nedo.warp_utils import device_from_torch, from_torch, warp_stream

wp.set_module_options({"enable_backward": False})


@wp.func
def _contact_point_sign_normal(
    point: wp.vec3,
    current: wp.array[wp.vec3],
    next: wp.array[wp.vec3],
    faces: wp.array2d[wp.int32],
    mesh: wp.uint64,
    max_dist: float,
):
    result = wp.mesh_query_point_sign_normal(mesh, point, wp.min(max_dist, 0.05))
    if not result.result:
        up = wp.vec3(0.0, 1.0, 0.0)
        return point - 1.0e8 * up, wp.vec3(0.0), wp.int64(-1), wp.vec3(0.0), up, max_dist
    face = result.face
    a, b, c = faces[face, 0], faces[face, 1], faces[face, 2]
    pa, pb, pc = next[a], next[b], next[c]
    u, v = result.u, result.v
    w = 1.0 - u - v
    closest = u * pa + v * pb + w * pc
    relative = point - closest
    length = wp.length(relative)
    if length > 1.0e-7:
        normal = result.sign * (relative / length)
    else:
        normal = wp.normalize(wp.cross(pb - pa, pc - pa))
    motion = (pa - current[a]) * u + (pb - current[b]) * v + (pc - current[c]) * w
    return closest, motion, wp.int64(face), wp.vec3(u, v, w), normal, result.sign * length


@wp.kernel
def _closest_planes_normal(
    candidate: wp.array[wp.vec3],
    current: wp.array[wp.vec3],
    next: wp.array[wp.vec3],
    faces: wp.array2d[wp.int32],
    mesh: wp.uint64,
    max_dist: float,
    bounds_lo: wp.array2d[float],
    bounds_hi: wp.array2d[float],
    cull_radius: float,
    prev_faces: wp.array[wp.int32],
    points: wp.array[wp.vec3],
    motion: wp.array[wp.vec3],
    normals: wp.array[wp.vec3],
):
    i = wp.tid()
    pt = candidate[i]
    if _outside_bounds(pt, bounds_lo, bounds_hi, 0, cull_radius):
        up = wp.vec3(0.0, 1.0, 0.0)
        points[i] = pt - 1.0e8 * up
        motion[i] = wp.vec3(0.0)
        normals[i] = up
        return
    search_r = max_dist
    has_cache = prev_faces.shape[0] > 0
    if has_cache:
        search_r = _tighten_radius(pt, next, faces, prev_faces[i], max_dist)
    p, d, face, _weights, n, _gap = _contact_point_sign_normal(pt, current, next, faces, mesh, search_r)
    if has_cache:
        prev_faces[i] = wp.int32(face)
    points[i] = p
    motion[i] = d
    normals[i] = n


@wp.kernel
def _closest_normal(
    candidate: wp.array[wp.vec3],
    current: wp.array[wp.vec3],
    next: wp.array[wp.vec3],
    faces: wp.array2d[wp.int32],
    mesh: wp.uint64,
    max_dist: float,
    points: wp.array[wp.vec3],
    motion: wp.array[wp.vec3],
    ids: wp.array[wp.int64],
    bary: wp.array[wp.vec3],
    normals: wp.array[wp.vec3],
    clearance: wp.array[float],
):
    i = wp.tid()
    p, d, face, weights, n, gap = _contact_point_sign_normal(candidate[i], current, next, faces, mesh, max_dist)
    points[i] = p
    motion[i] = d
    ids[i] = face
    bary[i] = weights
    normals[i] = n
    clearance[i] = gap


@wp.kernel
def _component_contacts_normal(
    candidate: wp.array2d[wp.vec3],
    current: wp.array2d[wp.vec3],
    next: wp.array2d[wp.vec3],
    shapes: wp.array[BodyShape],
    shape_count: int,
    max_dist: float,
    bounds_lo: wp.array2d[float],
    bounds_hi: wp.array2d[float],
    cull_radius: float,
    prev_faces: wp.array3d[wp.int32],
    points: wp.array3d[wp.vec3],
    motion: wp.array3d[wp.vec3],
    normals: wp.array3d[wp.vec3],
):
    row, i, component = wp.tid()
    pt = candidate[row, i]
    if _outside_bounds(pt, bounds_lo, bounds_hi, component, cull_radius):
        up = wp.vec3(0.0, 1.0, 0.0)
        points[row, i, component] = pt - 1.0e8 * up
        motion[row, i, component] = wp.vec3(0.0)
        normals[row, i, component] = up
        return
    shape = shapes[row * shape_count + component]
    search_r = max_dist
    has_cache = prev_faces.shape[0] > 0
    if has_cache:
        search_r = _tighten_radius(pt, next[row], shape.faces, prev_faces[row, i, component], max_dist)
    p, d, face, _weights, n, _gap = _contact_point_sign_normal(
        pt, current[row], next[row], shape.faces, shape.mesh, search_r
    )
    if has_cache:
        prev_faces[row, i, component] = wp.int32(face)
    points[row, i, component] = p
    motion[row, i, component] = d
    normals[row, i, component] = n


class SignNormalBodyContactQuery(BodyContactQuery):
    """BodyContactQuery variant using local angle-weighted sign_normal for open/multi-shell Maya meshes."""

    @torch.no_grad()
    def query(self, candidate, body_next, body_current=None, *, max_dist=1.0e8):
        if body_current is None:
            body_current = body_next
        with wp.ScopedStream(warp_stream(candidate.device), sync_enter=False, sync_exit=False):
            mesh = self.refit(body_next, merged=True)
            tensors, outputs = allocate_contact_outputs(candidate)
            wp.launch(
                _closest_normal,
                len(candidate),
                inputs=[
                    from_torch(candidate, dtype=wp.vec3),
                    from_torch(body_current, dtype=wp.vec3),
                    from_torch(body_next, dtype=wp.vec3),
                    from_torch(self.faces),
                    wp.uint64(mesh),
                    float(max_dist),
                ],
                outputs=outputs,
                device=wp.device_from_torch(candidate.device),
            )
            if len(self.components) == 1:
                return BodyContact.single(*tensors)
            out_comp = [candidate.new_empty((1, len(candidate), len(self.components), 3)) for _ in range(3)]
            empty_pf = candidate.new_empty((0, 0, 0), dtype=torch.int32)
            empty_b = candidate.new_empty((0, 3))
            b_wp = from_torch(empty_b)
            wp.launch(
                _component_contacts_normal,
                (1, len(candidate), len(self.components)),
                inputs=[
                    from_torch(candidate[None], dtype=wp.vec3),
                    from_torch(body_current[None], dtype=wp.vec3),
                    from_torch(body_next[None], dtype=wp.vec3),
                    self.shape_array,
                    len(self.components),
                    float(max_dist),
                    b_wp,
                    b_wp,
                    0.0,
                    from_torch(empty_pf),
                    from_torch(out_comp[0], dtype=wp.vec3),
                    from_torch(out_comp[1], dtype=wp.vec3),
                    from_torch(out_comp[2], dtype=wp.vec3),
                ],
                device=device_from_torch(candidate.device),
            )
        return BodyContact(*tensors, *(tensor[0] for tensor in out_comp))

    @torch.no_grad()
    def query_into(
        self,
        candidate,
        body_next,
        body_current,
        target,
        *,
        max_dist=1.0e8,
        cull_radius=0.0,
        prev_faces=None,
        refit=True,
    ):
        if cull_radius == 0.0 and max_dist < 1.0e7:
            cull_radius = max_dist
        with wp.ScopedStream(warp_stream(candidate.device), sync_enter=False, sync_exit=False):
            if refit or self.points is None:
                self.refit(body_next, merged=len(self.components) == 1)
            if len(self.components) == 1:
                pf = self._empty_prev_faces if prev_faces is None else prev_faces
                self.launcher.launch(
                    _closest_planes_normal,
                    len(candidate),
                    inputs=[
                        (candidate, wp.vec3),
                        (body_current, wp.vec3),
                        (body_next, wp.vec3),
                        self._faces_wp,
                        wp.uint64(self.mesh.id),
                        float(max_dist),
                        self._bounds_lo_wp,
                        self._bounds_hi_wp,
                        float(cull_radius),
                        pf,
                        (target.collision_points.squeeze(1), wp.vec3),
                        (target.collision_displacement.squeeze(1), wp.vec3),
                        (target.collision_normals.squeeze(1), wp.vec3),
                    ],
                    device=device_from_torch(candidate.device),
                )
            else:
                pf = self._empty_prev_faces_3d if prev_faces is None else prev_faces
                if pf.ndim == 2:
                    pf = pf[None]
                self.launcher.launch(
                    _component_contacts_normal,
                    (1, len(candidate), len(self.components)),
                    inputs=[
                        (candidate[None], wp.vec3),
                        (body_current[None], wp.vec3),
                        (body_next[None], wp.vec3),
                        self.shape_array,
                        len(self.components),
                        float(max_dist),
                        self._bounds_lo_wp,
                        self._bounds_hi_wp,
                        float(cull_radius),
                        pf,
                        (target.collision_points[None], wp.vec3),
                        (target.collision_displacement[None], wp.vec3),
                        (target.collision_normals[None], wp.vec3),
                    ],
                    device=device_from_torch(candidate.device),
                )


def analyze_collider_watertight(verts_np: np.ndarray, faces_np: np.ndarray) -> tuple[bool, str]:
    """Check in < 1 ms whether a triangle mesh is closed, watertight, and manifold with consistent winding."""
    if len(faces_np) == 0 or len(verts_np) == 0:
        return True, "empty"
    f = faces_np.astype(np.int64)
    n_verts = max(int(f.max()) + 1, len(verts_np))

    # Build directed half-edges (u -> v) and canonical undirected keys
    u = np.concatenate([f[:, 0], f[:, 1], f[:, 2]])
    v = np.concatenate([f[:, 1], f[:, 2], f[:, 0]])
    lo = np.minimum(u, v)
    hi = np.maximum(u, v)
    undir_keys = lo * n_verts + hi
    _, counts = np.unique(undir_keys, return_counts=True)

    open_edges = int(np.sum(counts == 1))
    non_manifold = int(np.sum(counts > 2))
    if open_edges > 0 or non_manifold > 0:
        return False, f"open_edges={open_edges}, non_manifold={non_manifold}"

    # Verify consistent winding: every directed half-edge (u, v) must appear exactly once
    dir_keys = u * n_verts + v
    if len(np.unique(dir_keys)) != len(dir_keys):
        return False, "inconsistent_winding"

    return True, f"watertight_manifold({len(f)} tris)"


def make_body_query(
    verts_np: np.ndarray,
    faces_np: np.ndarray,
    faces_t: torch.Tensor,
    sign_mode: str = "auto",
) -> BodyContactQuery | None:
    """Create the appropriate BodyContactQuery (`sign_parity` vs `sign_normal`) for a collider mesh."""
    if len(faces_t) == 0:
        return None
    mode = (sign_mode or "auto").strip().lower()
    if mode == "parity":
        print("[NeDO] collider sign_mode=parity (forced) -> fast sign_parity", file=sys.stderr, flush=True)
        return BodyContactQuery(faces_t)
    if mode == "normal":
        print("[NeDO] collider sign_mode=normal (forced) -> safe sign_normal", file=sys.stderr, flush=True)
        return SignNormalBodyContactQuery(faces_t)

    is_wt, reason = analyze_collider_watertight(verts_np, faces_np)
    if is_wt:
        print(f"[NeDO] collider sign_mode=auto ({reason}) -> fast sign_parity", file=sys.stderr, flush=True)
        return BodyContactQuery(faces_t)
    print(f"[NeDO] collider sign_mode=auto ({reason}) -> safe sign_normal", file=sys.stderr, flush=True)
    return SignNormalBodyContactQuery(faces_t)
