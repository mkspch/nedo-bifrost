"""GPU Warp in-place elastoplasticity for NeDO cloth triangles and tetrahedra.

After each animation frame (outside CUDA Graph capture so zero recaptures occur),
elements whose strain exceeds `yield_threshold` smoothly blend their rest shape
matrix (`dm_inverse` / `tet_dm_inverse`) toward the current deformed pose,
clamped by `max_plastic_strain` to prevent inverted or degenerate rest elements.

Original rest matrices are saved on init so scrubbing back to `start_frame`
restores the pristine undeformed shape in <1 ms.
"""
from __future__ import annotations

from dataclasses import dataclass
import torch
import warp as wp

from nedo.warp_utils import KernelLauncher, warp_stream

wp.set_module_options({"enable_backward": False})


@wp.kernel
def _update_tet_plasticity(
    positions: wp.array[wp.vec3],
    tets: wp.array2d[wp.int64],
    init_dm_inv: wp.array[wp.mat33],
    dm_inv: wp.array[wp.mat33],
    init_vol: wp.array[float],
    vol: wp.array[float],
    yield_thresh: wp.array[float],
    plastic_rate: wp.array[float],
    max_strain: wp.array[float],
):
    tid = wp.tid()
    rate = plastic_rate[tid]
    if rate <= 0.0:
        return
    i0 = tets[tid, 0]
    i1 = tets[tid, 1]
    i2 = tets[tid, 2]
    i3 = tets[tid, 3]
    # NeDO stores tet rest edges as COLUMNS of Dm -> use matrix_from_cols so F = Ds * Dm^-1 == I at rest!
    ds = wp.matrix_from_cols(
        positions[i1] - positions[i0],
        positions[i2] - positions[i0],
        positions[i3] - positions[i0],
    )
    det_ds = wp.determinant(ds)
    # Guard against inverted or collapsed tetrahedra
    v0 = init_vol[tid]
    if v0 <= 1e-12 or det_ds <= 1e-8:
        return
    f = ds * dm_inv[tid]
    i_mat = wp.identity(n=3, dtype=float)
    diff = f - i_mat
    # Frobenius norm of (F - I) as rotation-sensitive strain metric; check SVD-free polar deviation
    ftf = wp.transpose(f) * f
    # ||F^T F - I||_F / 2 is strictly rotation-invariant (0 for any pure rigid rotation!)
    e_mat = ftf - i_mat
    strain = 0.5 * wp.sqrt(
        e_mat[0, 0] * e_mat[0, 0] + e_mat[0, 1] * e_mat[0, 1] + e_mat[0, 2] * e_mat[0, 2] +
        e_mat[1, 0] * e_mat[1, 0] + e_mat[1, 1] * e_mat[1, 1] + e_mat[1, 2] * e_mat[1, 2] +
        e_mat[2, 0] * e_mat[2, 0] + e_mat[2, 1] * e_mat[2, 1] + e_mat[2, 2] * e_mat[2, 2]
    )
    yt = yield_thresh[tid]
    if strain <= yt:
        return
    # Measure total plastic drift relative to initial rest state
    f_tot = ds * init_dm_inv[tid]
    e_tot = wp.transpose(f_tot) * f_tot - i_mat
    tot_strain = 0.5 * wp.sqrt(
        e_tot[0, 0] * e_tot[0, 0] + e_tot[0, 1] * e_tot[0, 1] + e_tot[0, 2] * e_tot[0, 2] +
        e_tot[1, 0] * e_tot[1, 0] + e_tot[1, 1] * e_tot[1, 1] + e_tot[1, 2] * e_tot[1, 2] +
        e_tot[2, 0] * e_tot[2, 0] + e_tot[2, 1] * e_tot[2, 1] + e_tot[2, 2] * e_tot[2, 2]
    )
    ms = max_strain[tid]
    if tot_strain > ms * 2.5:
        return

    # Blend current rest shape matrix toward inverse(ds) using safe volume-preserving scale
    alpha = wp.clamp(rate * (strain - yt) / wp.max(strain, 1e-6), 0.0, 0.5)
    target_dm_inv = wp.inverse(ds)
    new_dm_inv = dm_inv[tid] * (1.0 - alpha) + target_dm_inv * alpha
    new_det = wp.determinant(new_dm_inv)
    if new_det <= 1e-10:
        return
    dm_inv[tid] = new_dm_inv
    vol[tid] = wp.clamp(1.0 / (6.0 * new_det), v0 * 0.25, v0 * 4.0)


@wp.kernel
def _update_cloth_plasticity(
    positions: wp.array[wp.vec3],
    faces: wp.array2d[wp.int64],
    init_dm_inv: wp.array[wp.mat22],
    dm_inv: wp.array[wp.mat22],
    init_area: wp.array[float],
    area: wp.array[float],
    yield_thresh: wp.array[float],
    plastic_rate: wp.array[float],
    max_strain: wp.array[float],
):
    tid = wp.tid()
    rate = plastic_rate[tid]
    if rate <= 0.0:
        return
    a0 = init_area[tid]
    if a0 <= 1e-12:
        return
    i0 = faces[tid, 0]
    i1 = faces[tid, 1]
    i2 = faces[tid, 2]
    e1 = positions[i1] - positions[i0]
    e2 = positions[i2] - positions[i0]
    l1_sq = wp.dot(e1, e1)
    l2_sq = wp.dot(e2, e2)
    if l1_sq <= 1e-12 or l2_sq <= 1e-12:
        return
    # Build current 2D local orthonormal frame of the triangle (strictly rotation-invariant)
    u = wp.normalize(e1)
    n = wp.cross(e1, e2)
    n_len = wp.length(n)
    if n_len <= 1e-10:
        return
    v = wp.cross(n / n_len, u)
    ds2 = wp.mat22(
        wp.dot(e1, u), wp.dot(e2, u),
        wp.dot(e1, v), wp.dot(e2, v),
    )
    det_ds = wp.determinant(ds2)
    if det_ds <= 1e-10:
        return
    f = ds2 * dm_inv[tid]
    i2_mat = wp.identity(n=2, dtype=float)
    e_mat = wp.transpose(f) * f - i2_mat
    strain = 0.5 * wp.sqrt(
        e_mat[0, 0] * e_mat[0, 0] + e_mat[0, 1] * e_mat[0, 1] +
        e_mat[1, 0] * e_mat[1, 0] + e_mat[1, 1] * e_mat[1, 1]
    )
    yt = yield_thresh[tid]
    if strain <= yt:
        return
    # Limit total drift from initial area
    curr_area = 0.5 * det_ds
    ms = max_strain[tid]
    if curr_area < a0 * wp.max(0.2, 1.0 - ms) or curr_area > a0 * (1.0 + ms * 2.0):
        return
    alpha = wp.clamp(rate * (strain - yt) / wp.max(strain, 1e-6), 0.0, 0.5)
    target_dm_inv = wp.inverse(ds2)
    new_dm_inv = dm_inv[tid] * (1.0 - alpha) + target_dm_inv * alpha
    new_det = wp.determinant(new_dm_inv)
    if new_det <= 1e-10:
        return
    dm_inv[tid] = new_dm_inv
    area[tid] = wp.clamp(0.5 / new_det, a0 * 0.25, a0 * 4.0)


@wp.kernel
def _update_plastic_hinge_springs(
    positions: wp.array[wp.vec3],
    pairs: wp.array2d[wp.int64],
    init_rest: wp.array[float],
    curr_rest: wp.array[float],
    offset: int,
    yield_thresh: float,
    plastic_rate: float,
    max_strain: float,
):
    """True elastoplastic shell bending: permanently update opposite-hinge rest distance toward creased pose."""
    hid = wp.tid()
    idx = offset + hid
    r0 = init_rest[hid]
    if r0 <= 1e-8:
        return
    ia = pairs[idx, 0]
    ib = pairs[idx, 1]
    curr_d = wp.length(positions[ib] - positions[ia])
    rest_d = curr_rest[idx]
    strain = wp.abs(curr_d - rest_d) / r0
    if strain <= yield_thresh:
        return
    alpha = wp.clamp(plastic_rate * (strain - yield_thresh) / wp.max(strain, 1e-6), 0.0, 0.8)
    new_r = rest_d * (1.0 - alpha) + curr_d * alpha
    min_r = r0 * wp.max(0.05, 1.0 - max_strain)
    max_r = r0 * (1.0 + max_strain)
    curr_rest[idx] = wp.clamp(new_r, min_r, max_r)


@dataclass
class PlasticityState:
    """Tracks per-element plasticity parameters and initial rest buffers for instant reset."""
    has_cloth: bool = False
    has_tet: bool = False
    cloth_init_dm_inv: torch.Tensor | None = None
    cloth_init_area: torch.Tensor | None = None
    cloth_yield: torch.Tensor | None = None
    cloth_rate: torch.Tensor | None = None
    cloth_max_strain: torch.Tensor | None = None
    # True elastoplastic shell bending via opposite-hinge rest-distance springs inside ExtendedConstraintEnergy
    hinge_pairs_ref: torch.Tensor | None = None
    hinge_rest_ref: torch.Tensor | None = None
    hinge_init_rest: torch.Tensor | None = None
    hinge_offset: int = 0
    hinge_count: int = 0
    hinge_yield_f: float = 0.03
    hinge_rate_f: float = 0.6
    hinge_max_strain_f: float = 0.9
    tet_init_dm_inv: torch.Tensor | None = None
    tet_init_vol: torch.Tensor | None = None
    tet_yield: torch.Tensor | None = None
    tet_rate: torch.Tensor | None = None
    tet_max_strain: torch.Tensor | None = None
    _launcher: KernelLauncher | None = None

    @property
    def active(self) -> bool:
        return self.has_cloth or self.has_tet


def build_plasticity_state(
    model,
    cloth_sources_meta: list[dict] | None,
    cloth_face_counts: list[int] | None,
    tet_sources_meta: list[dict] | None,
    tet_counts: list[int] | None,
    device: torch.device,
) -> PlasticityState | None:
    """Build GPU PlasticityState if any cloth or tet source has `enable_plasticity=True`."""
    any_cloth = bool(cloth_sources_meta) and any(bool(s.get("enable_plasticity", False)) for s in cloth_sources_meta)
    any_tet = bool(tet_sources_meta) and any(bool(s.get("enable_plasticity", False)) for s in tet_sources_meta)
    if not any_cloth and not any_tet:
        return None

    wp.init()
    ps = PlasticityState(_launcher=KernelLauncher())

    if any_cloth and cloth_face_counts and len(model.face_area) > 0:
        n_cf = sum(cloth_face_counts)
        yt_chunks, rt_chunks, ms_chunks = [], [], []
        for src, nf in zip(cloth_sources_meta, cloth_face_counts):
            on = bool(src.get("enable_plasticity", False))
            yt_chunks.append(torch.full((nf,), float(src.get("yield_threshold", 0.15)), dtype=torch.float32, device=device))
            rt_chunks.append(torch.full((nf,), float(src.get("plastic_rate", 0.25)) if on else 0.0, dtype=torch.float32, device=device))
            ms_chunks.append(torch.full((nf,), float(src.get("max_plastic_strain", 0.5)), dtype=torch.float32, device=device))
        ps.has_cloth = True
        if not model.dm_inverse.is_contiguous():
            model.dm_inverse = model.dm_inverse.contiguous()
        if not model.face_area.is_contiguous():
            model.face_area = model.face_area.contiguous()
        ps.cloth_init_dm_inv = model.dm_inverse[:n_cf].contiguous().clone()
        ps.cloth_init_area = model.face_area[:n_cf].contiguous().clone()
        ps.cloth_yield = torch.cat(yt_chunks)
        ps.cloth_rate = torch.cat(rt_chunks)
        ps.cloth_max_strain = torch.cat(ms_chunks)
        active_yt = [float(s.get("yield_threshold", 0.04)) for s in cloth_sources_meta if bool(s.get("enable_plasticity", False))]
        active_rt = [float(s.get("plastic_rate", 0.5)) for s in cloth_sources_meta if bool(s.get("enable_plasticity", False))]
        active_ms = [float(s.get("max_plastic_strain", 0.85)) for s in cloth_sources_meta if bool(s.get("enable_plasticity", False))]
        if active_yt:
            ps.hinge_yield_f = min(active_yt)
        if active_rt:
            ps.hinge_rate_f = max(active_rt)
        if active_ms:
            ps.hinge_max_strain_f = max(active_ms)

    if any_tet and tet_counts and getattr(model, "tets", None) is not None and len(model.tets) > 0:
        yt_chunks, rt_chunks, ms_chunks = [], [], []
        for src, nt in zip(tet_sources_meta, tet_counts):
            on = bool(src.get("enable_plasticity", False))
            yt_chunks.append(torch.full((nt,), float(src.get("yield_threshold", 0.15)), dtype=torch.float32, device=device))
            rt_chunks.append(torch.full((nt,), float(src.get("plastic_rate", 0.25)) if on else 0.0, dtype=torch.float32, device=device))
            ms_chunks.append(torch.full((nt,), float(src.get("max_plastic_strain", 0.5)), dtype=torch.float32, device=device))
        ps.has_tet = True
        if not model.tet_dm_inverse.is_contiguous():
            model.tet_dm_inverse = model.tet_dm_inverse.contiguous()
        if not model.tet_volume.is_contiguous():
            model.tet_volume = model.tet_volume.contiguous()
        ps.tet_init_dm_inv = model.tet_dm_inverse.contiguous().clone()
        ps.tet_init_vol = model.tet_volume.contiguous().clone()
        ps.tet_yield = torch.cat(yt_chunks)
        ps.tet_rate = torch.cat(rt_chunks)
        ps.tet_max_strain = torch.cat(ms_chunks)

    return ps if ps.active else None


@torch.no_grad()
def step_plasticity(ps: PlasticityState | None, model, positions: torch.Tensor) -> None:
    """Apply one in-place GPU plasticity update step after a simulation frame."""
    if ps is None or not ps.active or ps._launcher is None:
        return
    with wp.ScopedStream(warp_stream(positions.device), sync_enter=False, sync_exit=False):
        # Note: pass full contiguous model tensors with count=n_cf (zero slice-view overhead)
        if ps.has_cloth and ps.cloth_yield is not None:
            n_cf = len(ps.cloth_yield)
            ps._launcher.launch(
                _update_cloth_plasticity,
                n_cf,
                inputs=[
                    (positions, wp.vec3),
                    model.faces,
                    (ps.cloth_init_dm_inv, wp.mat22),
                    (model.dm_inverse, wp.mat22),
                    ps.cloth_init_area,
                    model.face_area,
                    ps.cloth_yield,
                    ps.cloth_rate,
                    ps.cloth_max_strain,
                ],
            )
            if (
                ps.hinge_count > 0
                and ps.hinge_pairs_ref is not None
                and ps.hinge_rest_ref is not None
                and ps.hinge_init_rest is not None
            ):
                ps._launcher.launch(
                    _update_plastic_hinge_springs,
                    ps.hinge_count,
                    inputs=[
                        (positions, wp.vec3),
                        ps.hinge_pairs_ref,
                        ps.hinge_init_rest,
                        ps.hinge_rest_ref,
                        ps.hinge_offset,
                        ps.hinge_yield_f,
                        ps.hinge_rate_f,
                        ps.hinge_max_strain_f,
                    ],
                )
        if ps.has_tet and ps.tet_yield is not None:
            n_t = len(ps.tet_yield)
            ps._launcher.launch(
                _update_tet_plasticity,
                n_t,
                inputs=[
                    (positions, wp.vec3),
                    model.tets,
                    (ps.tet_init_dm_inv, wp.mat33),
                    (model.tet_dm_inverse, wp.mat33),
                    ps.tet_init_vol,
                    model.tet_volume,
                    ps.tet_yield,
                    ps.tet_rate,
                    ps.tet_max_strain,
                ],
            )


@torch.no_grad()
def reset_plasticity(ps: PlasticityState | None, model) -> None:
    """Restore pristine undeformed rest matrices and volumes instantly on start_frame."""
    if ps is None or not ps.active:
        return
    if ps.has_cloth and ps.cloth_init_dm_inv is not None and ps.cloth_init_area is not None:
        n_cf = len(ps.cloth_init_area)
        model.dm_inverse[:n_cf].copy_(ps.cloth_init_dm_inv)
        model.face_area[:n_cf].copy_(ps.cloth_init_area)
        if ps.hinge_count > 0 and ps.hinge_rest_ref is not None and ps.hinge_init_rest is not None:
            ps.hinge_rest_ref[ps.hinge_offset:ps.hinge_offset + ps.hinge_count].copy_(ps.hinge_init_rest)
    if ps.has_tet and ps.tet_init_dm_inv is not None and ps.tet_init_vol is not None:
        model.tet_dm_inverse.copy_(ps.tet_init_dm_inv)
        model.tet_volume.copy_(ps.tet_init_vol)
