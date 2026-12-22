"""Stateful NeDO GPU simulation session manager for Maya Bifrost.

Handles:
- Cloth meshes (single or multi-layer, merged into one unified NeDO Model)
- Volumetric tetrahedral meshes (TetModelBuilder + TetEnergy)
- Panel stitching, vertex gluing, pin constraints, and animated body attachments
- Per-vertex external accelerations & drags from Bifrost Simulation::Influence::*
- Maya cm <-> NeDO meter unit scaling
- Sequential frame stepping, auto-reset at start_frame, and in-memory frame cache
"""
from __future__ import annotations

from dataclasses import dataclass, field
import math
from pathlib import Path
import time
from typing import Any

import numpy as np
import torch
import warp as wp

from .win_compat import configure_environment, install_triton_fallback_if_needed

configure_environment()
install_triton_fallback_if_needed()

from nedo.collision.hash import Detector
from nedo.collision.topology import contact_filter_keys, stitch_contact_filter_keys
from nedo.config import Material, NetworkConfig, PhysicsConfig, SolverConfig, TetMaterial, load_checkpoint
from nedo.energy import StitchEnergy
from nedo.model import Model, ModelBuilder, TetModelBuilder
from nedo.nn.network import LearnedOptimizer
from nedo.state import Control, State

from .body_query import make_body_query
from .collision_backends import apply_collision_search_mode
from .constraints import (
    BreakableStitchEnergy,
    CompiledConstraints,
    ExtendedConstraintEnergy,
    build_distance_pairs_from_proximity,
    build_internal_struts,
    compile_constraints,
    compute_attachment_targets,
    compute_closed_mesh_volume,
)
from .influences import BifrostNeDOSolver
from .plasticity import PlasticityState, build_plasticity_state, reset_plasticity, step_plasticity
from .tearing import (
    build_hinge_face_map,
    build_presplit_tear_mesh,
    gpu_erode_overstretched_faces,
    gpu_has_overstretched_edge,
    split_overstretched_cloth,
)


class NetworkCache:
    """Caches loaded LearnedOptimizer checkpoints on GPU across sessions."""

    def __init__(self, device: torch.device):
        self.device = device
        self._cache: dict[str, LearnedOptimizer] = {}

    def get(self, weights_path: str | Path, use_compile: bool = False) -> LearnedOptimizer:
        key = f"{Path(weights_path).resolve()}::compile={int(use_compile)}"
        if key not in self._cache:
            ckpt = load_checkpoint(str(Path(weights_path).resolve()))
            net_cfg = NetworkConfig(**ckpt["config"]["network"])
            net = LearnedOptimizer(
                width=net_cfg.width,
                depth=net_cfg.depth,
                initial_scale=net_cfg.initial_scale,
            )
            net.load_state_dict(ckpt["network"])
            net.to(self.device).eval()
            for p in net.parameters():
                p.requires_grad_(False)
            if use_compile and hasattr(torch, "compile"):
                try:
                    net = torch.compile(net, mode="reduce-overhead")
                except Exception as exc:
                    print(f"[NeDO] torch.compile unavailable on this system ({exc}); using eager mode.", flush=True)
            self._cache[key] = net
        return self._cache[key]


@dataclass
class SubSolverState:
    """One active NeDO solver domain (either merged cloth domain or merged tet domain)."""
    kind: str  # "cloth" or "tet"
    solver: BifrostNeDOSolver
    constraints: CompiledConstraints
    rest_positions_m: torch.Tensor
    init_positions_m: torch.Tensor
    init_velocity_m: torch.Tensor
    state: State
    body_prev_m: torch.Tensor
    vertex_counts: list[int]  # per-source vertex counts for splitting outputs back
    custom_attach_prev_m: torch.Tensor = field(default_factory=lambda: torch.empty((0, 3), dtype=torch.float32))
    cloth_counts: list[int] = field(default_factory=list)
    tet_counts: list[int] = field(default_factory=list)
    # Cloth tearing state (only used when enable_tearing=True)
    enable_tearing: bool = False
    tear_mode: str = "Triangle Erosion"
    tear_threshold: float = 1.35
    has_erosion: bool = False
    has_presplit: bool = False
    has_dynamic_split: bool = False
    erode_face_thresholds: torch.Tensor | None = None
    dynamic_split_source_thresholds: list[float] | None = None
    torn: bool = False
    init_faces_np: np.ndarray | None = None
    curr_faces_np: np.ndarray | None = None
    init_cloth_counts: list[int] = field(default_factory=list)
    init_cloth_face_counts: list[int] = field(default_factory=list)
    cloth_face_counts: list[int] = field(default_factory=list)
    # GPU-masked Triangle Erosion buffers (fixed-address, 0 CUDA Graph recaptures)
    init_face_area: torch.Tensor | None = None
    init_bending_weight: torch.Tensor | None = None
    erode_faces_t: torch.Tensor | None = None
    erode_rest_edge_lens: torch.Tensor | None = None
    erode_face_active: torch.Tensor | None = None
    erode_hinge_faces: torch.Tensor | None = None
    # Pre-Split Seams directional seam-normal strain snap buffers (0 CUDA Graph recaptures)
    presplit_bond_faces: torch.Tensor | None = None
    presplit_bond_thresholds: torch.Tensor | None = None
    presplit_rest_centroid_dist: torch.Tensor | None = None
    presplit_bond_offset: int = 0
    init_pinned_np: np.ndarray | None = None
    curr_pinned_np: np.ndarray | None = None
    cloth_material: Material | None = None
    tet_material: TetMaterial | None = None
    tet_model: Model | None = None
    physics_cfg: PhysicsConfig | None = None
    solver_cfg: SolverConfig | None = None
    network: Any = None
    body_faces_t: torch.Tensor | None = None
    # Per-source start_frame support: list of (v_start, v_end, start_frame)
    source_start_frames: list[tuple[int, int, int]] = field(default_factory=list)
    base_pinned_mask: torch.Tensor | None = None
    had_sleeping: bool = False
    init_stitch_indices: torch.Tensor | None = None
    init_attachment_ids: torch.Tensor | None = None
    # v1.2.0: Optional Surface-Only Tet Output (compacted exterior boundary vertices & faces)
    tet_surface_gather_idx: torch.Tensor | None = None
    tet_surface_faces_np: np.ndarray | None = None
    tet_out_counts: list[int] = field(default_factory=list)
    tet_surface_face_counts: list[int] = field(default_factory=list)
    # v1.3.0: GPU Warp elastoplasticity state (in-place, 0 CUDA Graph recaptures)
    plasticity: PlasticityState | None = None
    # v1.3.0: Optional interactive Maya grab brush impulse (pos_m, force_m_s2, radius_m, active)
    interactive_impulse: dict[str, Any] | None = None


@dataclass
class SimulationSession:
    session_id: int
    topology_hash: str
    device: torch.device
    scene_scale: float
    start_frame: int
    fps: float
    dt: float
    enable_memory_cache: bool
    cloth_domain: SubSolverState | None = None
    tet_domain: SubSolverState | None = None
    hybrid_domain: SubSolverState | None = None
    last_frame: int = -10**9
    frame_cache: dict[int, tuple] = field(default_factory=dict)
    max_cache_frames: int = 500

    init_meta: dict[str, Any] | None = None
    init_arrays: dict[str, np.ndarray] | None = None
    network: Any = None
    physics_cfg: PhysicsConfig | None = None
    solver_cfg: SolverConfig | None = None
    collider_sign_mode: str = "auto"
    body_verts_np: np.ndarray | None = None
    body_faces_np: np.ndarray | None = None
    body_verts_t: torch.Tensor | None = None
    body_faces_t: torch.Tensor | None = None
    has_deferred_sources: bool = False
    cloth_start_frames: list[int] = field(default_factory=list)
    tet_start_frames: list[int] = field(default_factory=list)
    active_cloth_ids: list[int] = field(default_factory=list)
    active_tet_ids: list[int] = field(default_factory=list)
    compute_energy: bool = False
    last_diagnostics: dict[str, float] = field(default_factory=dict)
    last_tet_faces: np.ndarray | None = None
    last_tet_counts: list[int] = field(default_factory=list)
    last_tet_face_counts: list[int] = field(default_factory=list)
    last_diag_values: np.ndarray | None = None
    last_diag_mode: str = "Off"
    last_diag_strand_pts: np.ndarray | None = None
    last_diag_strand_vals: np.ndarray | None = None

    def _active_domains(self) -> tuple[SubSolverState, ...]:
        return tuple(d for d in (self.hybrid_domain, self.cloth_domain, self.tet_domain) if d is not None)

    def _extract_live_source_states(self) -> tuple[dict[tuple[str, int], tuple[torch.Tensor, torch.Tensor]], torch.Tensor | None]:
        """Extract current (positions_m, velocity_m) per original ('cloth'|'tet', orig_idx) and stitch weights."""
        live: dict[tuple[str, int], tuple[torch.Tensor, torch.Tensor]] = {}
        stitch_w: torch.Tensor | None = None
        if self.hybrid_domain is not None:
            dom = self.hybrid_domain
            off = 0
            for orig_i, cnt in zip(self.active_cloth_ids, dom.cloth_counts):
                live[("cloth", orig_i)] = (dom.state.positions[off:off + cnt].clone(), dom.state.velocity[off:off + cnt].clone())
                off += cnt
            for orig_i, cnt in zip(self.active_tet_ids, dom.tet_counts):
                live[("tet", orig_i)] = (dom.state.positions[off:off + cnt].clone(), dom.state.velocity[off:off + cnt].clone())
                off += cnt
            if isinstance(dom.solver.energy, BreakableStitchEnergy) and len(dom.solver.energy.active_weights) > 0:
                stitch_w = dom.solver.energy.active_weights.clone()
        else:
            if self.cloth_domain is not None:
                dom = self.cloth_domain
                off = 0
                for orig_i, cnt in zip(self.active_cloth_ids, dom.vertex_counts):
                    live[("cloth", orig_i)] = (dom.state.positions[off:off + cnt].clone(), dom.state.velocity[off:off + cnt].clone())
                    off += cnt
                if isinstance(dom.solver.energy, BreakableStitchEnergy) and len(dom.solver.energy.active_weights) > 0:
                    stitch_w = dom.solver.energy.active_weights.clone()
            if self.tet_domain is not None:
                dom = self.tet_domain
                off = 0
                for orig_i, cnt in zip(self.active_tet_ids, dom.vertex_counts):
                    live[("tet", orig_i)] = (dom.state.positions[off:off + cnt].clone(), dom.state.velocity[off:off + cnt].clone())
                    off += cnt
        return live, stitch_w

    def _rebuild_for_active_sources(
        self,
        new_cloth_ids: list[int],
        new_tet_ids: list[int],
        preserve_live: bool = True,
    ) -> None:
        """Rebuild solver domains to include only sources whose start_frame <= current frame."""
        assert self.init_meta is not None and self.init_arrays is not None
        live, stitch_w = self._extract_live_source_states() if preserve_live else ({}, None)
        body_prev_saved = None
        for d in self._active_domains():
            body_prev_saved = d.body_prev_m.clone()
            break

        all_cloth = self.init_meta.get("cloth_sources", [])
        all_tet = self.init_meta.get("tet_sources", [])
        sub_cloth = [all_cloth[i] for i in new_cloth_ids]
        sub_tet = [all_tet[i] for i in new_tet_ids]

        sub_arrays: dict[str, np.ndarray] = {}
        for k, v in self.init_arrays.items():
            if not k.startswith("cloth_") and not k.startswith("tet_"):
                sub_arrays[k] = v
        for new_i, orig_i in enumerate(new_cloth_ids):
            for suf in ("positions", "rest", "velocity", "faces", "mass_weights", "stretch_weights", "bend_weights", "tear_weights"):
                ok = f"cloth_{orig_i}_{suf}"
                if ok in self.init_arrays:
                    sub_arrays[f"cloth_{new_i}_{suf}"] = self.init_arrays[ok]
        for new_i, orig_i in enumerate(new_tet_ids):
            for suf in ("positions", "rest", "velocity", "tets", "mass_weights", "stiffness_weights"):
                ok = f"tet_{orig_i}_{suf}"
                if ok in self.init_arrays:
                    sub_arrays[f"tet_{new_i}_{suf}"] = self.init_arrays[ok]

        c_remap = {orig_i: new_i for new_i, orig_i in enumerate(new_cloth_ids)}
        t_remap = {orig_i: new_i for new_i, orig_i in enumerate(new_tet_ids)}
        sub_cons = []
        for c in self.init_meta.get("constraints", []):
            dom_k = c.get("domain", "cloth")
            rmap = c_remap if dom_k == "cloth" else t_remap
            ctype = c.get("type", "")
            c_copy = dict(c)
            if ctype == "glue":
                sa, sb = int(c.get("source_index_a", 0)), int(c.get("source_index_b", 1))
                if sa not in rmap or sb not in rmap:
                    c_copy["enable"] = False
                else:
                    c_copy["source_index_a"] = rmap[sa]
                    c_copy["source_index_b"] = rmap[sb]
            else:
                si = int(c.get("source_index", 0))
                if si not in rmap:
                    c_copy["enable"] = False
                else:
                    c_copy["source_index"] = rmap[si]
            sub_cons.append(c_copy)

        self.cloth_domain = None
        self.tet_domain = None
        self.hybrid_domain = None
        if sub_cloth and sub_tet:
            self.hybrid_domain = _build_hybrid_domain(
                sub_cloth, sub_tet, sub_cons, sub_arrays,
                self.body_verts_np, self.body_faces_np, self.body_verts_t, self.body_faces_t,
                self.physics_cfg, self.solver_cfg, self.network, self.scene_scale, self.device,
                collider_sign_mode=self.collider_sign_mode,
            )
        else:
            if sub_cloth:
                self.cloth_domain = _build_cloth_domain(
                    sub_cloth, sub_cons, sub_arrays,
                    self.body_verts_np, self.body_faces_np, self.body_verts_t, self.body_faces_t,
                    self.physics_cfg, self.solver_cfg, self.network, self.scene_scale, self.device,
                    collider_sign_mode=self.collider_sign_mode,
                )
            if sub_tet:
                self.tet_domain = _build_tet_domain(
                    sub_tet, sub_cons, sub_arrays,
                    self.body_verts_np, self.body_faces_np, self.body_verts_t, self.body_faces_t,
                    self.physics_cfg, self.solver_cfg, self.network, self.scene_scale, self.device,
                    collider_sign_mode=self.collider_sign_mode,
                )

        self.active_cloth_ids = list(new_cloth_ids)
        self.active_tet_ids = list(new_tet_ids)

        if preserve_live and live:
            if self.hybrid_domain is not None:
                dom = self.hybrid_domain
                off = 0
                for orig_i, cnt in zip(self.active_cloth_ids, dom.cloth_counts):
                    if ("cloth", orig_i) in live and len(live[("cloth", orig_i)][0]) == cnt:
                        dom.state.positions[off:off + cnt] = live[("cloth", orig_i)][0]
                        dom.state.velocity[off:off + cnt] = live[("cloth", orig_i)][1]
                    off += cnt
                for orig_i, cnt in zip(self.active_tet_ids, dom.tet_counts):
                    if ("tet", orig_i) in live and len(live[("tet", orig_i)][0]) == cnt:
                        dom.state.positions[off:off + cnt] = live[("tet", orig_i)][0]
                        dom.state.velocity[off:off + cnt] = live[("tet", orig_i)][1]
                    off += cnt
                if stitch_w is not None and isinstance(dom.solver.energy, BreakableStitchEnergy) and len(dom.solver.energy.active_weights) == len(stitch_w):
                    dom.solver.energy.active_weights.copy_(stitch_w)
                if body_prev_saved is not None:
                    dom.body_prev_m = body_prev_saved.clone()
            else:
                if self.cloth_domain is not None:
                    dom = self.cloth_domain
                    off = 0
                    for orig_i, cnt in zip(self.active_cloth_ids, dom.vertex_counts):
                        if ("cloth", orig_i) in live and len(live[("cloth", orig_i)][0]) == cnt:
                            dom.state.positions[off:off + cnt] = live[("cloth", orig_i)][0]
                            dom.state.velocity[off:off + cnt] = live[("cloth", orig_i)][1]
                        off += cnt
                    if stitch_w is not None and isinstance(dom.solver.energy, BreakableStitchEnergy) and len(dom.solver.energy.active_weights) == len(stitch_w):
                        dom.solver.energy.active_weights.copy_(stitch_w)
                    if body_prev_saved is not None:
                        dom.body_prev_m = body_prev_saved.clone()
                if self.tet_domain is not None:
                    dom = self.tet_domain
                    off = 0
                    for orig_i, cnt in zip(self.active_tet_ids, dom.vertex_counts):
                        if ("tet", orig_i) in live and len(live[("tet", orig_i)][0]) == cnt:
                            dom.state.positions[off:off + cnt] = live[("tet", orig_i)][0]
                            dom.state.velocity[off:off + cnt] = live[("tet", orig_i)][1]
                        off += cnt
                    if body_prev_saved is not None:
                        dom.body_prev_m = body_prev_saved.clone()

    def _rebuild_cloth_topology(
        self,
        dom: SubSolverState,
        rest_np: np.ndarray,
        pos_np: np.ndarray,
        vel_np: np.ndarray,
        faces_np: np.ndarray,
        pinned_np: np.ndarray,
        cloth_counts: list[int],
        old_to_new: np.ndarray | None = None,
    ) -> None:
        rest_t = torch.as_tensor(rest_np, dtype=torch.float32, device=self.device)
        pos_t = torch.as_tensor(pos_np, dtype=torch.float32, device=self.device)
        vel_t = torch.as_tensor(vel_np, dtype=torch.float32, device=self.device)
        faces_t = torch.as_tensor(faces_np, dtype=torch.long, device=self.device)
        pinned_t = torch.as_tensor(pinned_np, dtype=torch.bool, device=self.device)

        compiled = dom.constraints
        old_n_cloth = sum(dom.cloth_counts) if dom.cloth_counts else len(dom.state.positions)
        new_n_cloth = len(pos_t)
        dn = new_n_cloth - old_n_cloth

        # Remap stitch_indices and attachment_ids when multi-panel cloth vertices were permuted
        if old_to_new is not None:
            if dom.init_stitch_indices is None and len(compiled.stitch_indices) > 0:
                dom.init_stitch_indices = compiled.stitch_indices.clone()
            if dom.init_attachment_ids is None and len(compiled.attachment_ids) > 0:
                dom.init_attachment_ids = compiled.attachment_ids.clone()
            lut = torch.as_tensor(old_to_new, dtype=torch.long, device=self.device)
            n_lut = len(lut)
            if len(compiled.stitch_indices) > 0:
                si = compiled.stitch_indices
                mask = (si >= 0) & (si < n_lut)
                si_new = si.clone()
                si_new[mask] = lut[si[mask]]
                if dn != 0:
                    si_new[si >= n_lut] += dn
                compiled.stitch_indices = si_new
            if len(compiled.attachment_ids) > 0:
                ai = compiled.attachment_ids
                mask = (ai >= 0) & (ai < n_lut)
                ai_new = ai.clone()
                ai_new[mask] = lut[ai[mask]]
                if dn != 0:
                    ai_new[ai >= n_lut] += dn
                compiled.attachment_ids = ai_new

        if dom.kind == "hybrid" and dom.tet_model is not None:
            # Rebuild cloth_model and re-merge with unchanged tet_model (tet verts shifted by +dn)
            cloth_model = ModelBuilder(rest_t, faces_t, pinned=pinned_t).build(
                material=dom.cloth_material,
                config=dom.physics_cfg,
                filter_rings=dom.solver_cfg.filter_rings,
            )
            tet_model = dom.tet_model
            merged_rest = torch.cat([cloth_model.rest, tet_model.rest], dim=0).contiguous()
            merged_faces = torch.cat([cloth_model.faces, tet_model.faces + new_n_cloth], dim=0).contiguous()
            merged_edges = torch.cat([cloth_model.edges, tet_model.edges + new_n_cloth], dim=0).contiguous()
            merged_graph_edges = torch.cat([cloth_model.edges, tet_model.graph_edges + new_n_cloth], dim=0).contiguous()
            merged_dm_inv = torch.cat([cloth_model.dm_inverse, tet_model.dm_inverse], dim=0).contiguous()
            merged_face_area = torch.cat([cloth_model.face_area, tet_model.face_area], dim=0).contiguous()
            merged_mass = torch.cat([cloth_model.vertex_mass, tet_model.vertex_mass], dim=0).contiguous()
            merged_edge_len = torch.cat([cloth_model.rest_edge_length, tet_model.rest_edge_length], dim=0).contiguous()
            merged_pinned = torch.cat([cloth_model.pinned, tet_model.pinned], dim=0).contiguous()

            if len(compiled.stitch_indices) > 0:
                vt_filter, ee_filter = stitch_contact_filter_keys(
                    merged_faces, merged_edges, len(merged_rest), dom.solver_cfg.filter_rings,
                    compiled.stitch_indices, compiled.stitch_ratios,
                )
            else:
                vt_filter, ee_filter = contact_filter_keys(
                    merged_faces, merged_edges, len(merged_rest), dom.solver_cfg.filter_rings,
                )

            model = Model(
                rest=merged_rest,
                faces=merged_faces,
                edges=merged_edges,
                bending_indices=cloth_model.bending_indices,
                bending_weight=cloth_model.bending_weight,
                dm_inverse=merged_dm_inv,
                face_area=merged_face_area,
                vertex_mass=merged_mass,
                rest_edge_length=merged_edge_len,
                pinned=merged_pinned,
                vertex_triangle_filter=vt_filter,
                edge_edge_filter=ee_filter,
                material=dom.cloth_material,
                config=dom.physics_cfg,
                tets=(tet_model.tets + new_n_cloth).contiguous(),
                tet_dm_inverse=tet_model.tet_dm_inverse,
                tet_volume=tet_model.tet_volume,
                tet_stiffness_scale=tet_model.tet_stiffness_scale,
                tet_material=dom.tet_material,
                graph_edges=merged_graph_edges,
            )
            # Exclude rest-space crack pairs within cloth so dense tears don't blast apart
            if dom.torn or new_n_cloth > sum(dom.init_cloth_counts):
                from dataclasses import replace as _dc_replace
                excl_rad = max(float(dom.physics_cfg.cloth_contact_radius) * 2.5, 0.006)
                uncapped = _dc_replace(dom.solver_cfg, vt_buffer_size=None, ee_buffer_size=None)
                rest_pairs = Detector(cloth_model, uncapped).detect(cloth_model.rest, excl_rad, capture=False)
                nf, ne = len(model.faces), len(model.edges)
                if len(rest_pairs.vertex_ids) > 0:
                    vt_ex = rest_pairs.vertex_ids.to(torch.int64) * nf + rest_pairs.face_ids.to(torch.int64)
                    model.vertex_triangle_filter = torch.cat((model.vertex_triangle_filter, vt_ex)).unique(sorted=True)
                if len(rest_pairs.edge_a) > 0:
                    ea, eb = rest_pairs.edge_a.to(torch.int64), rest_pairs.edge_b.to(torch.int64)
                    ee_ex = torch.cat((ea * ne + eb, eb * ne + ea))
                    model.edge_edge_filter = torch.cat((model.edge_edge_filter, ee_ex)).unique(sorted=True)

            old_tet_pos = dom.state.positions[old_n_cloth:]
            old_tet_vel = dom.state.velocity[old_n_cloth:]
            full_pos_t = torch.cat([pos_t, old_tet_pos], dim=0).contiguous()
            full_vel_t = torch.cat([vel_t, old_tet_vel], dim=0).contiguous()
            full_rest_t = merged_rest
            pin_indices_t = merged_pinned.nonzero().flatten()

            old_energy = dom.solver.energy
            solver = BifrostNeDOSolver(
                model, dom.network, dom.body_faces_t,
                config=dom.solver_cfg,
                prescribe_pins=compiled.prescribe_pins,
                body_query=dom.solver.body_query,
                pin_indices=pin_indices_t,
            )
            solver.energy.base.has_cloth_elasticity = True
            if len(compiled.stitch_indices) > 0 or len(compiled.attachment_ids) > 0:
                new_se = BreakableStitchEnergy(
                    solver.energy,
                    compiled.stitch_indices,
                    compiled.stitch_ratios,
                    compiled.stitch_stiffness,
                    compiled.attachment_ids,
                    compiled.attachment_stiffness,
                    break_distances=compiled.stitch_break_distances,
                )
                if isinstance(old_energy, BreakableStitchEnergy) and len(old_energy.active_weights) == len(new_se.active_weights):
                    new_se.active_weights.copy_(old_energy.active_weights)
                solver.energy = new_se

            # Shift any tet source_start_frames by +dn
            if dn != 0 and dom.source_start_frames:
                shifted = []
                for v0, v1, sf in dom.source_start_frames:
                    if v0 >= old_n_cloth:
                        shifted.append((v0 + dn, v1 + dn, sf))
                    else:
                        shifted.append((v0, v1, sf))
                dom.source_start_frames = shifted

            dom.solver = solver
            dom.rest_positions_m = full_rest_t
            dom.state = State(positions=full_pos_t, velocity=full_vel_t)
            dom.base_pinned_mask = merged_pinned.clone()
            dom.curr_faces_np = faces_np
            dom.curr_pinned_np = pinned_np
            dom.cloth_counts = list(cloth_counts)
            dom.vertex_counts = list(cloth_counts) + list(dom.tet_counts)
            return

        pin_indices_t = pinned_t.nonzero().flatten()
        stitches_arg = (
            (compiled.stitch_indices, compiled.stitch_ratios)
            if len(compiled.stitch_indices) > 0
            else None
        )
        builder = ModelBuilder(rest_t, faces_t, pinned=pinned_t, stitches=stitches_arg)
        model = builder.build(
            material=dom.cloth_material,
            config=dom.physics_cfg,
            filter_rings=dom.solver_cfg.filter_rings,
        )
        # Exclude newly split crack edges/vertices (which coincide at distance 0 in rest space)
        # from both VT and EE self-collision so dense meshes never blast apart on tear.
        if dom.torn or len(rest_t) > len(dom.init_positions_m):
            from dataclasses import replace as _dc_replace
            excl_rad = max(float(dom.physics_cfg.cloth_contact_radius) * 2.5, 0.006)
            uncapped = _dc_replace(dom.solver_cfg, vt_buffer_size=None, ee_buffer_size=None)
            rest_pairs = Detector(model, uncapped).detect(model.rest, excl_rad, capture=False)
            nf, ne = len(model.faces), len(model.edges)
            if len(rest_pairs.vertex_ids) > 0:
                vt_ex = rest_pairs.vertex_ids.to(torch.int64) * nf + rest_pairs.face_ids.to(torch.int64)
                model.vertex_triangle_filter = torch.cat((model.vertex_triangle_filter, vt_ex)).unique(sorted=True)
            if len(rest_pairs.edge_a) > 0:
                ea, eb = rest_pairs.edge_a.to(torch.int64), rest_pairs.edge_b.to(torch.int64)
                ee_ex = torch.cat((ea * ne + eb, eb * ne + ea))
                model.edge_edge_filter = torch.cat((model.edge_edge_filter, ee_ex)).unique(sorted=True)
        old_energy = dom.solver.energy
        solver = BifrostNeDOSolver(
            model, dom.network, dom.body_faces_t,
            config=dom.solver_cfg,
            prescribe_pins=compiled.prescribe_pins,
            body_query=dom.solver.body_query,
            pin_indices=pin_indices_t,
        )
        if len(compiled.stitch_indices) > 0 or len(compiled.attachment_ids) > 0:
            new_se = BreakableStitchEnergy(
                solver.energy,
                compiled.stitch_indices,
                compiled.stitch_ratios,
                compiled.stitch_stiffness,
                compiled.attachment_ids,
                compiled.attachment_stiffness,
                break_distances=compiled.stitch_break_distances,
            )
            if isinstance(old_energy, BreakableStitchEnergy) and len(old_energy.active_weights) == len(new_se.active_weights):
                new_se.active_weights.copy_(old_energy.active_weights)
            solver.energy = new_se

        dom.solver = solver
        dom.rest_positions_m = rest_t
        dom.state = State(positions=pos_t, velocity=vel_t)
        dom.base_pinned_mask = pinned_t.clone()
        dom.curr_faces_np = faces_np
        dom.curr_pinned_np = pinned_np
        dom.vertex_counts = list(cloth_counts)
        dom.cloth_counts = list(cloth_counts)

    def _park_offset(self, si: int) -> torch.Tensor:
        return torch.tensor([0.0, -50.0 - 10.0 * si, 0.0], dtype=torch.float32, device=self.device)

    def _apply_sleeping_park(self, dom: SubSolverState, frame: int) -> None:
        any_parked = False
        for si, (v0, v1, sf) in enumerate(dom.source_start_frames):
            if sf > frame:
                dom.state.positions[v0:v1].copy_(dom.init_positions_m[v0:v1] + self._park_offset(si))
                dom.state.velocity[v0:v1].zero_()
                if dom.state.previous_velocity is not None:
                    dom.state.previous_velocity[v0:v1].zero_()
                any_parked = True
        if any_parked and dom.solver.iteration_graph is not None:
            dom.solver.iteration_graph.resident = None

    def _wake_deferred_sources(self, dom: SubSolverState, prev_frame: int, frame: int) -> None:
        any_woke = False
        for v0, v1, sf in dom.source_start_frames:
            if prev_frame < sf <= frame:
                dom.state.positions[v0:v1].copy_(dom.init_positions_m[v0:v1])
                dom.state.velocity[v0:v1].copy_(dom.init_velocity_m[v0:v1])
                if dom.state.previous_velocity is not None:
                    dom.state.previous_velocity[v0:v1].copy_(dom.init_velocity_m[v0:v1])
                any_woke = True
        if any_woke and dom.solver.iteration_graph is not None:
            dom.solver.iteration_graph.resident = None

    def reset(self) -> None:
        for dom in self._active_domains():
            dom.last_attach_targets_m = None
            reset_plasticity(dom.plasticity, dom.solver.model)
            if isinstance(dom.solver.energy, StitchEnergy):
                dom.solver.energy.targets = None
            if dom.init_stitch_indices is not None:
                dom.constraints.stitch_indices = dom.init_stitch_indices.clone()
            if dom.init_attachment_ids is not None:
                dom.constraints.attachment_ids = dom.init_attachment_ids.clone()
            if dom.enable_tearing and (dom.has_erosion or dom.has_presplit) and not (dom.has_dynamic_split and dom.torn):
                # Instant GPU reset for Triangle Erosion & Pre-Split Seams (zero topology rebuild)
                if dom.has_erosion and dom.erode_face_active is not None:
                    dom.erode_face_active.fill_(True)
                    if dom.init_face_area is not None:
                        dom.solver.model.face_area[:len(dom.init_face_area)].copy_(dom.init_face_area)
                    if dom.init_bending_weight is not None:
                        dom.solver.model.bending_weight[:len(dom.init_bending_weight)].copy_(dom.init_bending_weight)
                    if dom.init_faces_np is not None:
                        dom.curr_faces_np = dom.init_faces_np.copy()
                    if dom.init_cloth_face_counts:
                        dom.cloth_face_counts = list(dom.init_cloth_face_counts)
                dom.state = State(
                    positions=dom.init_positions_m.clone(),
                    velocity=dom.init_velocity_m.clone(),
                )
                dom.solver.iteration_graph = None
                dom.torn = False
            elif dom.enable_tearing and dom.torn and dom.init_faces_np is not None:
                n_init_c = sum(dom.init_cloth_counts) if dom.init_cloth_counts else len(dom.init_positions_m)
                self._rebuild_cloth_topology(
                    dom,
                    dom.rest_positions_m.detach().cpu().numpy()[:n_init_c],
                    dom.init_positions_m.detach().cpu().numpy()[:n_init_c],
                    dom.init_velocity_m.detach().cpu().numpy()[:n_init_c],
                    dom.init_faces_np.copy(),
                    dom.init_pinned_np.copy() if dom.init_pinned_np is not None else np.zeros(n_init_c, dtype=bool),
                    list(dom.init_cloth_counts),
                )
                if dom.kind == "hybrid":
                    dom.state = State(
                        positions=dom.init_positions_m.clone(),
                        velocity=dom.init_velocity_m.clone(),
                    )
                dom.torn = False
            else:
                dom.state = State(
                    positions=dom.init_positions_m.clone(),
                    velocity=dom.init_velocity_m.clone(),
                )
                dom.solver.iteration_graph = None
            if dom.base_pinned_mask is not None and len(dom.base_pinned_mask) == len(dom.solver.model.pinned):
                dom.solver.model.pinned.copy_(dom.base_pinned_mask)
                dom.solver.pin_indices = dom.base_pinned_mask.nonzero().flatten()
                dom.solver.has_pins = dom.solver.pin_indices.numel() > 0
            dom.had_sleeping = False
            if isinstance(dom.solver.energy, BreakableStitchEnergy):
                dom.solver.energy.reset_weights()
            self._apply_sleeping_park(dom, self.start_frame)
        self.last_diagnostics.clear()
        self.last_diag_values = None
        self.last_diag_strand_pts = None
        self.last_diag_strand_vals = None
        self.last_frame = self.start_frame
        self.frame_cache.clear()

    def _compute_vertex_diagnostics(self, mode: str) -> tuple[np.ndarray | None, np.ndarray | None, np.ndarray | None]:
        """Compute per-vertex diagnostic scalar array + optional live bond strands (Constraint Tension)."""
        if mode not in ("Strain / Stretch", "Contact Force", "Bending / Creases", "Constraint Tension"):
            return None, None, None
        parts: list[np.ndarray] = []
        strand_pts_parts: list[np.ndarray] = []
        strand_val_parts: list[np.ndarray] = []
        inv_s = 1.0 / self.scene_scale if self.scene_scale > 0 else 1.0
        with torch.no_grad():
            for dom in self._active_domains():
                pos = dom.state.positions
                nv = len(pos)
                vals = torch.zeros(nv, dtype=torch.float32, device=pos.device)
                if mode == "Strain / Stretch":
                    rest = dom.rest_positions_m
                    edges = getattr(dom.solver.model, "edges", None)
                    if (edges is None or len(edges) == 0) and hasattr(dom.solver.model, "faces") and len(dom.solver.model.faces) > 0:
                        f = dom.solver.model.faces
                        edges = torch.cat([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]], dim=0)
                    if edges is not None and len(edges) > 0 and len(rest) == nv:
                        e0 = edges[:, 0].long()
                        e1 = edges[:, 1].long()
                        l0 = torch.linalg.norm(rest[e1] - rest[e0], dim=-1).clamp_min(1e-6)
                        l1 = torch.linalg.norm(pos[e1] - pos[e0], dim=-1)
                        strain_e = torch.abs(l1 / l0 - 1.0)
                        vals.scatter_reduce_(0, e0, strain_e, reduce="amax", include_self=True)
                        vals.scatter_reduce_(0, e1, strain_e, reduce="amax", include_self=True)
                elif mode == "Contact Force":
                    # Read active body contact planes (works with both CUDA Graph resident state and standard step)
                    bc = getattr(dom.state, "body_contact", None)
                    ig = getattr(dom.solver, "iteration_graph", None)
                    if bc is None and ig is not None:
                        bc = getattr(ig, "body", None)
                    if bc is not None and hasattr(bc, "collision_points") and len(bc.collision_points) == nv:
                        r_b = float(dom.solver.model.config.body_contact_radius)
                        k_b = float(dom.solver.model.config.body_contact_stiffness)
                        if k_b > 0.0 and r_b > 0.0:
                            pts = bc.collision_points
                            nrm = bc.collision_normals
                            valid = (nrm.square().sum(dim=-1) > 1e-8)
                            dist = ((pos[:, None, :] - pts) * nrm).sum(dim=-1)
                            pen = torch.where(valid, torch.clamp(r_b * 1.25 - dist, min=0.0), torch.zeros_like(dist))
                            vals.add_(k_b * pen.amax(dim=-1))
                    # Read active self-collision pairs (CUDA Graph active_pairs or host collision_snapshot)
                    contacts = None
                    if ig is not None and getattr(ig, "resident", None) is not None:
                        try:
                            contacts = ig.active_pairs()
                        except Exception:
                            contacts = None
                    if contacts is None:
                        snap = getattr(dom.state, "collision_snapshot", None)
                        contacts = getattr(snap, "contacts", None) if snap is not None else None
                    if contacts is not None and len(contacts.vertex_ids) > 0 and hasattr(dom.solver.model, "faces") and len(dom.solver.model.faces) > 0:
                        r_c = float(dom.solver.model.config.cloth_contact_radius)
                        k_c = float(dom.solver.model.config.cloth_contact_stiffness)
                        if k_c > 0.0 and r_c > 0.0:
                            v_ids = contacts.vertex_ids.long()
                            f_ids = contacts.face_ids.long()
                            f_verts = dom.solver.model.faces[f_ids]
                            f_pts = pos[f_verts]
                            fn = torch.cross(f_pts[:, 1] - f_pts[:, 0], f_pts[:, 2] - f_pts[:, 0], dim=-1)
                            fn_norm = torch.linalg.norm(fn, dim=-1, keepdim=True).clamp_min(1e-8)
                            dist = torch.abs(((pos[v_ids] - f_pts[:, 0]) * (fn / fn_norm)).sum(dim=-1))
                            pen_c = torch.clamp(r_c * 1.25 - dist, min=0.0) * k_c
                            vals.scatter_add_(0, v_ids, pen_c)
                            vals.scatter_add_(0, f_verts[:, 0].long(), pen_c * 0.333)
                            vals.scatter_add_(0, f_verts[:, 1].long(), pen_c * 0.333)
                            vals.scatter_add_(0, f_verts[:, 2].long(), pen_c * 0.333)
                elif mode == "Bending / Creases":
                    bi = getattr(dom.solver.model, "bending_indices", None)
                    bw = getattr(dom.solver.model, "bending_weight", None)
                    if bi is not None and len(bi) > 0:
                        i0, i1, i2, i3 = bi[:, 0].long(), bi[:, 1].long(), bi[:, 2].long(), bi[:, 3].long()
                        e = pos[i1] - pos[i0]
                        n_l = torch.cross(e, pos[i2] - pos[i0], dim=-1)
                        n_r = torch.cross(pos[i3] - pos[i0], e, dim=-1)
                        n_l = n_l / torch.linalg.norm(n_l, dim=-1, keepdim=True).clamp_min(1e-8)
                        n_r = n_r / torch.linalg.norm(n_r, dim=-1, keepdim=True).clamp_min(1e-8)
                        # 0.0 = flat, 1.0 = 90-deg fold, 2.0 = 180-deg sharp crease
                        bend_val = torch.clamp(1.0 - (n_l * n_r).sum(dim=-1), min=0.0)
                        if bw is not None and len(bw) == len(bend_val):
                            bend_val = bend_val * (bw > 0.0).to(bend_val.dtype)
                        vals.scatter_reduce_(0, i0, bend_val, reduce="amax", include_self=True)
                        vals.scatter_reduce_(0, i1, bend_val, reduce="amax", include_self=True)
                elif mode == "Constraint Tension":
                    en = dom.solver.energy
                    if isinstance(en, StitchEnergy):
                        if len(en.indices) > 0 and en.stiffness > 0.0:
                            i0, i1, i2 = en.indices[:, 0].long(), en.indices[:, 1].long(), en.indices[:, 2].long()
                            r = en.ratios.unsqueeze(-1)
                            p0 = pos[i0]
                            p1 = pos[i1] + r * (pos[i2] - pos[i1])
                            gap = p0 - p1
                            w = getattr(en, "active_weights", None)
                            eff_k = en.stiffness * w if (w is not None and len(w) == len(i0)) else en.stiffness
                            f_mag = torch.linalg.norm(gap, dim=-1) * eff_k
                            vals.scatter_add_(0, i0, f_mag)
                            vals.scatter_add_(0, i1, f_mag * (1.0 - en.ratios))
                            vals.scatter_add_(0, i2, f_mag * en.ratios)
                            # Emit live 2-point bond strands for all intact (weight > 0) glue/stitch bonds
                            intact = (w > 0.0) if (w is not None and len(w) == len(i0)) else torch.ones(len(i0), dtype=torch.bool, device=pos.device)
                            if intact.any():
                                segs = torch.stack([p0[intact], p1[intact]], dim=1) * inv_s  # (B, 2, 3)
                                strand_pts_parts.append(segs.reshape(-1, 3).detach().cpu().numpy().astype(np.float32, copy=False))
                                strand_val_parts.append(f_mag[intact].detach().cpu().numpy().astype(np.float32, copy=False))
                        if len(en.attachment_ids) > 0 and en.attachment_stiffness > 0.0:
                            att_targets = getattr(dom, "last_attach_targets_m", None)
                            if att_targets is None:
                                att_targets = en.targets
                            if att_targets is not None and len(att_targets) == len(en.attachment_ids):
                                aids = en.attachment_ids.long()
                                p_a = pos[aids]
                                gap = p_a - att_targets
                                aw = getattr(en, "attachment_weights", None)
                                eff_ak = en.attachment_stiffness * aw if (aw is not None and len(aw) == len(aids)) else en.attachment_stiffness
                                f_att = torch.linalg.norm(gap, dim=-1) * eff_ak
                                vals.scatter_add_(0, aids, f_att)
                                # Emit live 2-point spring strands from attached vertices to their current animated target points
                                active_a = (aw > 0.0) if (aw is not None and len(aw) == len(aids)) else torch.ones(len(aids), dtype=torch.bool, device=pos.device)
                                if active_a.any():
                                    a_segs = torch.stack([p_a[active_a], att_targets[active_a]], dim=1) * inv_s
                                    strand_pts_parts.append(a_segs.reshape(-1, 3).detach().cpu().numpy().astype(np.float32, copy=False))
                                    strand_val_parts.append(f_att[active_a].detach().cpu().numpy().astype(np.float32, copy=False))
                        # v1.3.0: Emit live 2-point strands for Distance / Internal Strut springs
                        if isinstance(en, ExtendedConstraintEnergy) and len(en.dist_pairs) > 0:
                            da = en.dist_pairs[:, 0].long()
                            db = en.dist_pairs[:, 1].long()
                            pa_d = pos[da]
                            pb_d = pos[db]
                            dist_d = torch.linalg.norm(pb_d - pa_d, dim=-1)
                            f_d = torch.abs(dist_d - en.dist_rest_lengths) * en.dist_stiffness * en.dist_weights
                            vals.scatter_add_(0, da, f_d)
                            vals.scatter_add_(0, db, f_d)
                            intact_d = (en.dist_weights > 0.0)
                            if intact_d.any():
                                d_segs = torch.stack([pa_d[intact_d], pb_d[intact_d]], dim=1) * inv_s
                                strand_pts_parts.append(d_segs.reshape(-1, 3).detach().cpu().numpy().astype(np.float32, copy=False))
                                strand_val_parts.append(f_d[intact_d].detach().cpu().numpy().astype(np.float32, copy=False))
                        # v1.3.0: Add per-vertex Pressure force magnitude into Constraint Tension heatmap
                        if isinstance(en, ExtendedConstraintEnergy) and en.pressure_entries:
                            for pe in en.pressure_entries:
                                pf = pe["faces"].long()
                                if len(pf) == 0 or pe["stiffness"] <= 0.0:
                                    continue
                                p0, p1, p2 = pos[pf[:, 0]], pos[pf[:, 1]], pos[pf[:, 2]]
                                v_curr = (p0 * torch.cross(p1, p2, dim=-1)).sum() * (1.0 / 6.0)
                                v_tgt = pe["target_vol_buf"][0]
                                coeff = torch.abs(pe["eff_stiffness"] * (v_curr - v_tgt)) * (1.0 / 6.0)
                                f0 = torch.linalg.norm(torch.cross(p1, p2, dim=-1), dim=-1) * coeff
                                f1 = torch.linalg.norm(torch.cross(p2, p0, dim=-1), dim=-1) * coeff
                                f2 = torch.linalg.norm(torch.cross(p0, p1, dim=-1), dim=-1) * coeff
                                vals.scatter_add_(0, pf[:, 0], f0)
                                vals.scatter_add_(0, pf[:, 1], f1)
                                vals.scatter_add_(0, pf[:, 2], f2)
                if dom.tet_surface_gather_idx is not None:
                    vals = vals[dom.tet_surface_gather_idx]
                parts.append(vals.detach().cpu().numpy().astype(np.float32, copy=False))
        v_out = np.concatenate(parts, axis=0) if parts else None
        sp_out = np.concatenate(strand_pts_parts, axis=0) if strand_pts_parts else None
        sv_out = np.concatenate(strand_val_parts, axis=0) if strand_val_parts else None
        return v_out, sp_out, sv_out

    def _pack_current_maya_outputs(self) -> tuple[np.ndarray, np.ndarray, np.ndarray | None, np.ndarray | None]:
        inv_s = 1.0 / self.scene_scale if self.scene_scale > 0 else 1.0
        pos_parts: list[np.ndarray] = []
        vel_parts: list[np.ndarray] = []
        faces_out: np.ndarray | None = None
        tet_faces_out: np.ndarray | None = None
        for dom in self._active_domains():
            if dom.tet_surface_gather_idx is not None:
                # Gather only exterior boundary tet vertices (+ all cloth vertices if hybrid) on GPU!
                pos_src = dom.state.positions
                vel_src = dom.state.velocity
                has_sleeping = any(sf > self.last_frame for _, _, sf in dom.source_start_frames)
                if has_sleeping:
                    pos_src = pos_src.clone()
                    vel_src = vel_src.clone()
                    for v0, v1, sf in dom.source_start_frames:
                        if sf > self.last_frame:
                            pos_src[v0:v1].copy_(dom.init_positions_m[v0:v1])
                            vel_src[v0:v1].zero_()
                p_np = (pos_src[dom.tet_surface_gather_idx].detach().cpu().numpy() * inv_s).astype(np.float32)
                v_np = (vel_src[dom.tet_surface_gather_idx].detach().cpu().numpy() * inv_s).astype(np.float32)
                if dom.tet_surface_faces_np is not None and len(dom.tet_surface_faces_np) > 0:
                    tet_faces_out = dom.tet_surface_faces_np
            else:
                p_np = (dom.state.positions.detach().cpu().numpy() * inv_s).astype(np.float32)
                v_np = (dom.state.velocity.detach().cpu().numpy() * inv_s).astype(np.float32)
                # Display sleeping sources at their static init pose (never underground parked offset)
                for v0, v1, sf in dom.source_start_frames:
                    if sf > self.last_frame:
                        p_np[v0:v1] = (dom.init_positions_m[v0:v1].detach().cpu().numpy() * inv_s).astype(np.float32)
                        v_np[v0:v1] = 0.0
            pos_parts.append(p_np)
            vel_parts.append(v_np)
            if dom.enable_tearing and dom.curr_faces_np is not None:
                faces_out = dom.curr_faces_np.astype(np.int32)
        if not pos_parts:
            empty = np.zeros((0, 3), dtype=np.float32)
            return empty, empty, None, None
        return np.concatenate(pos_parts, axis=0), np.concatenate(vel_parts, axis=0), faces_out, tet_faces_out

    def _build_custom_attach_m(
        self, dom: SubSolverState, extra_arrays: dict[str, np.ndarray] | None
    ) -> torch.Tensor:
        keys = dom.constraints.custom_target_keys
        if not keys:
            return torch.empty((0, 3), dtype=torch.float32, device=self.device)
        init_m = dom.constraints.custom_target_init_m
        counts = dom.constraints.custom_target_counts
        if extra_arrays and init_m is not None and len(counts) == len(keys):
            parts = []
            off = 0
            any_dyn = False
            for k, cnt in zip(keys, counts):
                arr = extra_arrays.get(k)
                if arr is not None and len(arr) == cnt:
                    parts.append(torch.as_tensor(arr * self.scene_scale, dtype=torch.float32, device=self.device))
                    any_dyn = True
                else:
                    parts.append(init_m[off:off + cnt])
                off += cnt
            if any_dyn:
                return torch.cat(parts, dim=0)
        if init_m is not None:
            return init_m.clone()
        return torch.empty((0, 3), dtype=torch.float32, device=self.device)

    def _update_dynamic_constraint_weights(
        self,
        dom: SubSolverState,
        extra_arrays: dict[str, np.ndarray] | None,
    ) -> None:
        if not extra_arrays or not isinstance(dom.solver.energy, BreakableStitchEnergy):
            return
        se = dom.solver.energy
        if dom.constraints.stitch_weight_bindings and len(se.active_weights) > 0:
            w_np = se._user_stitch_weights.detach().cpu().numpy().copy()
            changed = False
            for b in dom.constraints.stitch_weight_bindings:
                arr = extra_arrays.get(b["key"])
                if arr is None:
                    continue
                n_s = b["end"] - b["start"]
                sc = float(b.get("stiff_scale", 1.0))
                if b["kind"] == "glue" and b["local_ids"] is not None and len(arr) == b.get("src_len", -1):
                    w_np[b["start"]:b["end"]] = np.clip(arr[b["local_ids"]].astype(np.float32), 0.0, 1e6) * sc
                    changed = True
                elif len(arr) == n_s:
                    w_np[b["start"]:b["end"]] = np.clip(arr.astype(np.float32), 0.0, 1e6) * sc
                    changed = True
                elif len(arr) == 1:
                    w_np[b["start"]:b["end"]] = float(np.clip(arr[0], 0.0, 1e6)) * sc
                    changed = True
            if changed:
                se.set_stitch_weights(torch.as_tensor(w_np, dtype=torch.float32, device=self.device))

        if dom.constraints.attach_weight_bindings and len(se.attachment_weights) > 0:
            aw_np = se.attachment_weights.detach().cpu().numpy().copy()
            changed = False
            for b in dom.constraints.attach_weight_bindings:
                arr = extra_arrays.get(b["key"])
                if arr is None:
                    continue
                sc = float(b.get("stiff_scale", 1.0))
                if len(arr) == b["raw_len"]:
                    aw_np[b["start"]:b["end"]] = np.clip(arr[b["raw_mask"]][b["kept_idx"]].astype(np.float32), 0.0, 1e6) * sc
                    changed = True
                elif b["src_len"] > 0 and len(arr) == b["src_len"]:
                    aw_np[b["start"]:b["end"]] = np.clip(arr[b["local_ids"]].astype(np.float32), 0.0, 1e6) * sc
                    changed = True
                elif len(arr) == 1:
                    aw_np[b["start"]:b["end"]] = float(np.clip(arr[0], 0.0, 1e6)) * sc
                    changed = True
            if changed:
                se.set_attachment_weights(torch.as_tensor(aw_np, dtype=torch.float32, device=self.device))

    def _gather_tear_weights(
        self,
        dom: SubSolverState,
        n_cloth_curr: int,
        extra_arrays: dict[str, np.ndarray] | None,
    ) -> np.ndarray | None:
        if not extra_arrays:
            return None
        counts = dom.cloth_counts or dom.vertex_counts
        has_any = any(f"cloth_{i}_tear_weights" in extra_arrays for i in range(len(counts)))
        if not has_any:
            return None
        chunks = []
        for i, cnt in enumerate(counts):
            arr = extra_arrays.get(f"cloth_{i}_tear_weights")
            if arr is not None and len(arr) == cnt:
                chunks.append(arr.astype(np.float32))
            else:
                chunks.append(np.ones(cnt, dtype=np.float32))
        merged = np.concatenate(chunks, axis=0)
        return merged if len(merged) == n_cloth_curr else None

    def _step_domain(
        self,
        dom: SubSolverState,
        frame: int,
        substeps: int,
        body_next_m: torch.Tensor,
        custom_attach_next_m: torch.Tensor,
        pin_targets_m: torch.Tensor | None,
        ext_accel_m: torch.Tensor | None,
        ext_drag: torch.Tensor | None,
        extra_arrays: dict[str, np.ndarray] | None = None,
    ) -> dict[str, float]:
        # v1.3.0: Inject live Maya Interactive Grab Brush 3D camera-ray impulse into ext_accel_m (0 CUDA Graph rebuilds!)
        imp = dom.interactive_impulse
        if imp and imp.get("active", False):
            ip_force = torch.tensor(imp["force_m_s2"], dtype=torch.float32, device=self.device)
            ip_rad = max(float(imp.get("radius_m", 0.25)), 1e-4)
            if "ray_origin_m" in imp and "ray_dir" in imp:
                ray_o = torch.tensor(imp["ray_origin_m"], dtype=torch.float32, device=self.device)
                ray_d = torch.tensor(imp["ray_dir"], dtype=torch.float32, device=self.device)
                ray_d = ray_d / torch.clamp(torch.linalg.norm(ray_d), min=1e-8)
                rel = dom.state.positions - ray_o
                t = torch.clamp((rel * ray_d).sum(dim=-1, keepdim=True), min=0.0)
                perp_dist = torch.linalg.norm(rel - t * ray_d, dim=-1)
                falloff = torch.clamp(1.0 - perp_dist / ip_rad, min=0.0)
            else:
                ip_pos = torch.tensor(imp["pos_m"], dtype=torch.float32, device=self.device)
                dists = torch.linalg.norm(dom.state.positions - ip_pos, dim=-1)
                falloff = torch.clamp(1.0 - dists / ip_rad, min=0.0)
            falloff = falloff * falloff
            if falloff.any():
                brush_acc = falloff.unsqueeze(-1) * ip_force.unsqueeze(0)
                ext_accel_m = brush_acc if ext_accel_m is None else (ext_accel_m + brush_acc)

        # Enable/disable custom influence injection (CUDA-graph compatible via fixed GPU buffers)
        has_inf = (
            (ext_accel_m is not None and bool(torch.any(ext_accel_m != 0.0)))
            or (ext_drag is not None and bool(torch.any(ext_drag != 0.0)))
        )
        dom.solver.set_influences(ext_accel_m if has_inf else None, ext_drag if has_inf else None)
        self._update_dynamic_constraint_weights(dom, extra_arrays)
        if isinstance(dom.solver.energy, ExtendedConstraintEnergy) and dom.solver.energy.pressure_entries:
            elapsed_sec = max(0.0, float(frame - self.start_frame) / max(float(self.fps), 1e-3))
            live_ps = None
            live_pr = None
            if extra_arrays is not None:
                if "pressure_scales" in extra_arrays and len(extra_arrays["pressure_scales"]) > 0:
                    live_ps = extra_arrays["pressure_scales"].tolist()
                if "pressure_pump_rates" in extra_arrays and len(extra_arrays["pressure_pump_rates"]) > 0:
                    live_pr = extra_arrays["pressure_pump_rates"].tolist()
            dom.solver.energy.update_pressure_targets(elapsed_sec, live_scales=live_ps, live_rates=live_pr)
        has_breakable = isinstance(dom.solver.energy, BreakableStitchEnergy) and dom.solver.energy.has_breakable

        body_start = dom.body_prev_m
        if len(body_start) != len(body_next_m):
            body_start = body_next_m
        elif len(body_next_m) > 0:
            # Prevent start_frame / end_frame park-teleport (-10000 units) from sweeping through simulated geometry
            jump_y = torch.abs(body_next_m[:, 1] - body_start[:, 1])
            teleported = jump_y > (5000.0 * self.scene_scale)
            if teleported.any():
                body_start = torch.where(teleported.unsqueeze(-1), body_next_m, body_start)

        custom_start = dom.custom_attach_prev_m
        if len(custom_start) != len(custom_attach_next_m):
            custom_start = custom_attach_next_m

        # Build substep controls by interpolating collider body (and custom attach targets) across substeps
        controls: list[Control] = []
        for s in range(substeps):
            t0 = s / substeps
            t1 = (s + 1) / substeps
            if len(body_next_m) > 0:
                b_curr = torch.lerp(body_start, body_next_m, t0)
                b_next = torch.lerp(body_start, body_next_m, t1)
            else:
                b_curr = body_next_m
                b_next = body_next_m

            att_targets = None
            att_targets_prev = None
            if len(dom.constraints.attachment_ids) > 0:
                if len(custom_attach_next_m) > 0:
                    c_curr = torch.lerp(custom_start, custom_attach_next_m, t0)
                    c_next = torch.lerp(custom_start, custom_attach_next_m, t1)
                    att_verts_curr = torch.cat([b_curr, c_curr], dim=0) if len(b_curr) > 0 else c_curr
                    att_verts_next = torch.cat([b_next, c_next], dim=0) if len(b_next) > 0 else c_next
                else:
                    att_verts_curr = b_curr
                    att_verts_next = b_next
                if len(att_verts_next) > 0:
                    att_targets = compute_attachment_targets(
                        att_verts_next,
                        dom.constraints.attachment_body_ids,
                        dom.constraints.attachment_barycentric,
                        dom.constraints.attachment_offsets,
                    )
                    if len(att_verts_curr) == len(att_verts_next):
                        att_targets_prev = compute_attachment_targets(
                            att_verts_curr,
                            dom.constraints.attachment_body_ids,
                            dom.constraints.attachment_barycentric,
                            dom.constraints.attachment_offsets,
                        )

            p_targets = None
            if dom.solver.has_pins:
                if pin_targets_m is not None and len(pin_targets_m) == len(dom.solver.pin_indices):
                    p_targets = pin_targets_m
                else:
                    p_targets = dom.state.positions[dom.solver.pin_indices]

            ctrl = Control(
                body_current=b_curr,
                body_next=b_next,
                pin_targets=p_targets,
                attachment_targets=att_targets,
            )
            object.__setattr__(ctrl, "prev_attachment_targets", att_targets_prev)
            controls.append(ctrl)

        if has_breakable:
            terms = {}
            for si, ctrl in enumerate(controls):
                want_e = self.compute_energy and (si == len(controls) - 1)
                terms = dom.solver.step_many(dom.state, [ctrl], compute_last_energy=want_e)
                dom.solver.energy.update_broken(dom.state.positions)
        else:
            terms = dom.solver.step_many(dom.state, controls, compute_last_energy=self.compute_energy)
        dom.body_prev_m = body_next_m.clone()
        dom.custom_attach_prev_m = custom_attach_next_m.clone()
        if controls and controls[-1].attachment_targets is not None:
            dom.last_attach_targets_m = controls[-1].attachment_targets.detach().clone()

        if self.compute_energy and terms:
            e_tot = sum(float(v) for v in terms.values())
            e_el = float(terms.get("elasticity", terms.get("tet_elasticity", 0.0)))
            e_bd = float(terms.get("bending", 0.0))
            e_con = float(terms.get("body_contact", 0.0)) + float(terms.get("cloth_contact", 0.0)) + float(terms.get("pair_contact", 0.0))
            e_st = float(terms.get("stitch", 0.0)) + float(terms.get("attachment", 0.0))
            self.last_diagnostics["energy_total"] = self.last_diagnostics.get("energy_total", 0.0) + e_tot
            self.last_diagnostics["energy_elastic"] = self.last_diagnostics.get("energy_elastic", 0.0) + e_el
            self.last_diagnostics["energy_bending"] = self.last_diagnostics.get("energy_bending", 0.0) + e_bd
            self.last_diagnostics["energy_contact"] = self.last_diagnostics.get("energy_contact", 0.0) + e_con
            self.last_diagnostics["energy_stitch"] = self.last_diagnostics.get("energy_stitch", 0.0) + e_st

        # Keep still-sleeping deferred sources parked safely underground (0.01 ms GPU copy)
        if self.has_deferred_sources:
            self._apply_sleeping_park(dom, frame)

        # Check breakable stitch/glue/distance thresholds after step (for non-breakable no-op)
        if not has_breakable and isinstance(dom.solver.energy, BreakableStitchEnergy):
            dom.solver.energy.update_broken(dom.state.positions)

        # v1.3.0: Update in-place GPU elastoplastic rest state (0 CUDA Graph recaptures)
        if dom.plasticity is not None:
            step_plasticity(dom.plasticity, dom.solver.model, dom.state.positions)

        # Check cloth tearing once per animation frame (cloth or hybrid domain, independent per-source modes)
        if dom.enable_tearing and dom.kind in ("cloth", "hybrid") and dom.curr_faces_np is not None:
            n_cloth_curr = sum(dom.cloth_counts) if dom.cloth_counts else len(dom.state.positions)
            if dom.has_erosion and dom.erode_faces_t is not None and dom.erode_face_active is not None:
                tear_w_np = self._gather_tear_weights(dom, n_cloth_curr, extra_arrays)
                tear_w_t = torch.as_tensor(tear_w_np, dtype=torch.float32, device=self.device) if tear_w_np is not None else None
                prot_t = dom.solver.model.pinned[:n_cloth_curr].clone()
                if len(dom.constraints.attachment_ids) > 0:
                    aids = dom.constraints.attachment_ids
                    valid_a = aids[(aids >= 0) & (aids < n_cloth_curr)]
                    if len(valid_a) > 0:
                        prot_t[valid_a] = True
                n_eroded = gpu_erode_overstretched_faces(
                    dom.state.positions[:n_cloth_curr],
                    dom.erode_rest_edge_lens,
                    dom.erode_faces_t,
                    dom.erode_face_active,
                    dom.solver.model.face_area[:len(dom.erode_faces_t)],
                    dom.solver.model.bending_weight[:len(dom.erode_hinge_faces)] if dom.erode_hinge_faces is not None else dom.solver.model.bending_weight,
                    dom.erode_hinge_faces if dom.erode_hinge_faces is not None else torch.empty((0, 2), dtype=torch.long, device=self.device),
                    dom.erode_face_thresholds if dom.erode_face_thresholds is not None else dom.tear_threshold,
                    tear_weights=tear_w_t,
                    protected_verts=prot_t,
                )
                if n_eroded > 0:
                    dom.torn = True
                    active_np = dom.erode_face_active.detach().cpu().numpy()
                    dom.curr_faces_np = dom.init_faces_np[active_np]
                    if dom.init_cloth_face_counts:
                        new_fc: list[int] = []
                        f_cur = 0
                        for cnt in dom.init_cloth_face_counts:
                            new_fc.append(int(active_np[f_cur:f_cur + cnt].sum()))
                            f_cur += cnt
                        dom.cloth_face_counts = new_fc
                    if dom.solver.iteration_graph is not None:
                        dom.solver.iteration_graph.resident = None
            if dom.has_presplit:
                # Directional centroid-to-centroid seam-normal strain snapping (0 recaptures, 0 confetti!)
                if (
                    isinstance(dom.solver.energy, BreakableStitchEnergy)
                    and dom.presplit_bond_faces is not None
                    and dom.presplit_bond_thresholds is not None
                    and dom.presplit_rest_centroid_dist is not None
                    and dom.erode_faces_t is not None
                ):
                    n_snap = dom.solver.energy.update_broken_by_strain(
                        dom.state.positions[:n_cloth_curr],
                        dom.erode_faces_t,
                        dom.presplit_rest_centroid_dist,
                        dom.presplit_bond_faces,
                        dom.presplit_bond_thresholds,
                        bond_offset=dom.presplit_bond_offset,
                    )
                    if n_snap > 0:
                        dom.torn = True
            if dom.has_dynamic_split:
                # Dynamic Edge Split (CUDA Graph stays ON for all non-tearing frames via 0.05 ms GPU gate)
                tear_w = self._gather_tear_weights(dom, n_cloth_curr, extra_arrays)
                tear_w_t = torch.as_tensor(tear_w, dtype=torch.float32, device=self.device) if tear_w is not None else None
                faces_chk_t = torch.as_tensor(dom.curr_faces_np, dtype=torch.long, device=self.device)
                gate_th: float | torch.Tensor = dom.tear_threshold
                if dom.dynamic_split_source_thresholds and dom.cloth_face_counts and sum(dom.cloth_face_counts) == len(faces_chk_t):
                    f_th_list = []
                    for si, cnt in enumerate(dom.cloth_face_counts):
                        th_i = float(dom.dynamic_split_source_thresholds[si]) if si < len(dom.dynamic_split_source_thresholds) else 1e9
                        f_th_list.append(np.full(cnt, th_i if th_i > 1.0 else 1e9, dtype=np.float32))
                    gate_th = torch.as_tensor(np.concatenate(f_th_list), dtype=torch.float32, device=self.device)
                if gpu_has_overstretched_edge(
                    dom.state.positions[:n_cloth_curr],
                    dom.rest_positions_m[:n_cloth_curr],
                    faces_chk_t,
                    gate_th,
                    tear_weights=tear_w_t,
                ):
                    curr_pin = dom.curr_pinned_np if dom.curr_pinned_np is not None else np.zeros(n_cloth_curr, dtype=bool)
                    protected = curr_pin.copy()
                    if len(dom.constraints.attachment_ids) > 0:
                        att_ids_np = dom.constraints.attachment_ids.detach().cpu().numpy()
                        att_ids_np = att_ids_np[(att_ids_np >= 0) & (att_ids_np < len(protected))]
                        protected[att_ids_np] = True
                    changed, n_rest, n_pos, n_vel, n_faces, n_pin, n_counts, _, _, old_to_new = split_overstretched_cloth(
                        dom.rest_positions_m[:n_cloth_curr].detach().cpu().numpy(),
                        dom.state.positions[:n_cloth_curr].detach().cpu().numpy(),
                        dom.state.velocity[:n_cloth_curr].detach().cpu().numpy(),
                        dom.curr_faces_np,
                        curr_pin,
                        protected,
                        dom.cloth_counts or dom.vertex_counts,
                        dom.cloth_face_counts,
                        dom.tear_threshold,
                        max_splits=24,
                        tear_weights=tear_w,
                        source_thresholds=dom.dynamic_split_source_thresholds,
                    )
                    if changed:
                        dom.torn = True
                        self._rebuild_cloth_topology(dom, n_rest, n_pos, n_vel, n_faces, n_pin, n_counts, old_to_new=old_to_new)

        return {k: float(v) for k, v in terms.items()} if terms else {}

    def step_frame(
        self,
        frame: int,
        fps: float,
        collider_positions_maya: np.ndarray,
        pin_targets_cloth_maya: np.ndarray | None,
        pin_targets_tet_maya: np.ndarray | None,
        ext_accel_cloth_maya: np.ndarray | None,
        ext_drag_cloth: np.ndarray | None,
        ext_accel_tet_maya: np.ndarray | None,
        ext_drag_tet: np.ndarray | None,
        force_reset: bool = False,
        extra_arrays: dict[str, np.ndarray] | None = None,
        diagnostic_display: str = "Off",
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray | None, list[int], list[int], float, bool]:
        """Advance or fetch simulated vertex positions, velocities, & optional dynamic faces for `frame`."""
        t0 = time.perf_counter()

        def _get_counts():
            if self.hybrid_domain is not None:
                c_cnt = list(self.hybrid_domain.cloth_counts)
                cf_cnt = list(self.hybrid_domain.cloth_face_counts)
                t_cnt = list(self.hybrid_domain.tet_out_counts or self.hybrid_domain.tet_counts)
                tf_cnt = list(self.hybrid_domain.tet_surface_face_counts)
                return c_cnt, cf_cnt, t_cnt, tf_cnt
            c_cnt = list(self.cloth_domain.cloth_counts or self.cloth_domain.vertex_counts) if self.cloth_domain else []
            cf_cnt = list(self.cloth_domain.cloth_face_counts) if self.cloth_domain else []
            t_cnt = list(self.tet_domain.tet_out_counts or self.tet_domain.vertex_counts) if self.tet_domain else []
            tf_cnt = list(self.tet_domain.tet_surface_face_counts) if self.tet_domain else []
            return c_cnt, cf_cnt, t_cnt, tf_cnt

        # Reset at start_frame or explicit reset
        if force_reset or frame <= self.start_frame:
            self.reset()
            body_m = (
                torch.as_tensor(collider_positions_maya * self.scene_scale, dtype=torch.float32, device=self.device)
                if len(collider_positions_maya) > 0
                else torch.empty((0, 3), dtype=torch.float32, device=self.device)
            )
            for dom in self._active_domains():
                dom.body_prev_m = body_m.clone()
                dom.custom_attach_prev_m = self._build_custom_attach_m(dom, extra_arrays)
            pos, vel, faces, tet_faces = self._pack_current_maya_outputs()
            c_cnt, cf_cnt, t_cnt, tf_cnt = _get_counts()
            self.last_tet_faces = tet_faces
            self.last_tet_counts = t_cnt
            self.last_tet_face_counts = tf_cnt
            diag_v, diag_sp, diag_sv = self._compute_vertex_diagnostics(diagnostic_display)
            self.last_diag_values = diag_v
            self.last_diag_strand_pts = diag_sp
            self.last_diag_strand_vals = diag_sv
            self.last_diag_mode = diagnostic_display
            if self.enable_memory_cache:
                self.frame_cache[self.start_frame] = (
                    pos.copy(), vel.copy(),
                    faces.copy() if faces is not None else None,
                    tet_faces.copy() if tet_faces is not None else None,
                    list(c_cnt), list(cf_cnt), list(t_cnt), list(tf_cnt),
                    diag_v.copy() if diag_v is not None else None,
                    diag_sp.copy() if diag_sp is not None else None,
                    diag_sv.copy() if diag_sv is not None else None,
                    diagnostic_display,
                )
            return pos, vel, faces, c_cnt, cf_cnt, (time.perf_counter() - t0) * 1000.0, False

        # Bypass & invalidate RAM frame cache whenever the Interactive Grab Brush is actively pulling/pushing
        brush_active = any(
            (d.interactive_impulse is not None and d.interactive_impulse.get("active", False))
            for d in self._active_domains()
        )
        if brush_active and self.frame_cache:
            for fk in [k for k in list(self.frame_cache.keys()) if k >= frame]:
                self.frame_cache.pop(fk, None)

        # Cache hit for scrubbing (recompute diag_v live if paused on last_frame and mode changed)
        if self.enable_memory_cache and not brush_active and frame in self.frame_cache:
            pos, vel, faces, tf, c_cnt, cf_cnt, tc, tfc, cached_diag, cached_sp, cached_sv, cached_mode = self.frame_cache[frame]
            self.last_tet_faces = tf
            self.last_tet_counts = list(tc)
            self.last_tet_face_counts = list(tfc)
            if diagnostic_display in ("Strain / Stretch", "Contact Force", "Bending / Creases", "Constraint Tension"):
                if cached_mode == diagnostic_display and cached_diag is not None:
                    self.last_diag_values = cached_diag
                    self.last_diag_strand_pts = cached_sp
                    self.last_diag_strand_vals = cached_sv
                elif frame == self.last_frame:
                    dv, dsp, dsv = self._compute_vertex_diagnostics(diagnostic_display)
                    self.last_diag_values = dv
                    self.last_diag_strand_pts = dsp
                    self.last_diag_strand_vals = dsv
                else:
                    self.last_diag_values = cached_diag
                    self.last_diag_strand_pts = cached_sp
                    self.last_diag_strand_vals = cached_sv
            else:
                self.last_diag_values = None
                self.last_diag_strand_pts = None
                self.last_diag_strand_vals = None
            self.last_diag_mode = diagnostic_display
            return pos, vel, faces, c_cnt, cf_cnt, (time.perf_counter() - t0) * 1000.0, True

        # Backward scrub without cache -> reset & step from start_frame
        if frame < self.last_frame:
            self.reset()

        self.last_diagnostics.clear()

        # Wake any deferred sources whose start_frame falls in (last_frame, frame] in-place (ZERO CUDA Graph rebuild!)
        if self.has_deferred_sources:
            for dom in self._active_domains():
                self._wake_deferred_sources(dom, self.last_frame, frame)

        frame_delta = max(1, frame - self.last_frame)
        frame_dt = (1.0 / max(fps, 1.0)) * frame_delta
        substeps = max(1, int(round(frame_dt / self.dt)))

        body_next_m = (
            torch.as_tensor(collider_positions_maya * self.scene_scale, dtype=torch.float32, device=self.device)
            if len(collider_positions_maya) > 0
            else torch.empty((0, 3), dtype=torch.float32, device=self.device)
        )

        if self.hybrid_domain is not None:
            n_cloth = sum(self.hybrid_domain.cloth_counts)
            n_tet = sum(self.hybrid_domain.tet_counts)
            # Combine cloth + tet pin targets if supplied
            p_parts = []
            if pin_targets_cloth_maya is not None and len(pin_targets_cloth_maya) > 0:
                p_parts.append(pin_targets_cloth_maya * self.scene_scale)
            if pin_targets_tet_maya is not None and len(pin_targets_tet_maya) > 0:
                p_parts.append(pin_targets_tet_maya * self.scene_scale)
            p_t = torch.as_tensor(np.concatenate(p_parts, axis=0), dtype=torch.float32, device=self.device) if p_parts else None

            # Combine cloth + tet external accelerations / drags
            has_ac = ext_accel_cloth_maya is not None and len(ext_accel_cloth_maya) > 0
            has_at = ext_accel_tet_maya is not None and len(ext_accel_tet_maya) > 0
            if has_ac or has_at:
                ac = ext_accel_cloth_maya if has_ac else np.zeros((n_cloth, 3), dtype=np.float32)
                at = ext_accel_tet_maya if has_at else np.zeros((n_tet, 3), dtype=np.float32)
                a_t = torch.as_tensor(np.concatenate([ac, at], axis=0), dtype=torch.float32, device=self.device)
            else:
                a_t = None

            has_dc = ext_drag_cloth is not None and len(ext_drag_cloth) > 0
            has_dt = ext_drag_tet is not None and len(ext_drag_tet) > 0
            if has_dc or has_dt:
                dc = ext_drag_cloth if has_dc else np.zeros((n_cloth,), dtype=np.float32)
                dt_arr = ext_drag_tet if has_dt else np.zeros((n_tet,), dtype=np.float32)
                d_t = torch.as_tensor(np.concatenate([dc, dt_arr], axis=0), dtype=torch.float32, device=self.device)
            else:
                d_t = None

            c_t = self._build_custom_attach_m(self.hybrid_domain, extra_arrays)
            self._step_domain(self.hybrid_domain, frame, substeps, body_next_m, c_t, p_t, a_t, d_t, extra_arrays)

        if self.cloth_domain is not None:
            p_t = (
                torch.as_tensor(pin_targets_cloth_maya * self.scene_scale, dtype=torch.float32, device=self.device)
                if pin_targets_cloth_maya is not None and len(pin_targets_cloth_maya) > 0
                else None
            )
            a_t = (
                torch.as_tensor(ext_accel_cloth_maya, dtype=torch.float32, device=self.device)
                if ext_accel_cloth_maya is not None and len(ext_accel_cloth_maya) > 0
                else None
            )
            d_t = (
                torch.as_tensor(ext_drag_cloth, dtype=torch.float32, device=self.device)
                if ext_drag_cloth is not None and len(ext_drag_cloth) > 0
                else None
            )
            c_t = self._build_custom_attach_m(self.cloth_domain, extra_arrays)
            self._step_domain(self.cloth_domain, frame, substeps, body_next_m, c_t, p_t, a_t, d_t, extra_arrays)

        if self.tet_domain is not None:
            p_t = (
                torch.as_tensor(pin_targets_tet_maya * self.scene_scale, dtype=torch.float32, device=self.device)
                if pin_targets_tet_maya is not None and len(pin_targets_tet_maya) > 0
                else None
            )
            a_t = (
                torch.as_tensor(ext_accel_tet_maya, dtype=torch.float32, device=self.device)
                if ext_accel_tet_maya is not None and len(ext_accel_tet_maya) > 0
                else None
            )
            d_t = (
                torch.as_tensor(ext_drag_tet, dtype=torch.float32, device=self.device)
                if ext_drag_tet is not None and len(ext_drag_tet) > 0
                else None
            )
            c_t = self._build_custom_attach_m(self.tet_domain, extra_arrays)
            self._step_domain(self.tet_domain, frame, substeps, body_next_m, c_t, p_t, a_t, d_t, extra_arrays)

        self.last_frame = frame
        pos, vel, faces, tet_faces = self._pack_current_maya_outputs()
        c_cnt, cf_cnt, t_cnt, tf_cnt = _get_counts()
        self.last_tet_faces = tet_faces
        self.last_tet_counts = t_cnt
        self.last_tet_face_counts = tf_cnt
        diag_v, diag_sp, diag_sv = self._compute_vertex_diagnostics(diagnostic_display)
        self.last_diag_values = diag_v
        self.last_diag_strand_pts = diag_sp
        self.last_diag_strand_vals = diag_sv
        self.last_diag_mode = diagnostic_display
        if self.enable_memory_cache:
            if len(self.frame_cache) >= self.max_cache_frames:
                oldest = min(self.frame_cache.keys())
                del self.frame_cache[oldest]
            self.frame_cache[frame] = (
                pos.copy(), vel.copy(),
                faces.copy() if faces is not None else None,
                tet_faces.copy() if tet_faces is not None else None,
                list(c_cnt), list(cf_cnt), list(t_cnt), list(tf_cnt),
                diag_v.copy() if diag_v is not None else None,
                diag_sp.copy() if diag_sp is not None else None,
                diag_sv.copy() if diag_sv is not None else None,
                diagnostic_display,
            )

        return pos, vel, faces, c_cnt, cf_cnt, (time.perf_counter() - t0) * 1000.0, False


def build_session(
    session_id: int,
    meta: dict[str, Any],
    arrays: dict[str, np.ndarray],
    net_cache: NetworkCache,
    device: torch.device,
) -> SimulationSession:
    """Construct a SimulationSession (cloth and/or tet domains) from IPC init data."""
    wp.init()
    settings = meta.get("settings", {})
    scene_scale = float(settings.get("scene_units_in_meters", 0.01))
    start_frame = int(settings.get("master_start_frame", 1))
    fps = float(settings.get("fps", 24.0))
    dt = float(settings.get("dt", 1.0 / 300.0))
    enable_gravity = bool(settings.get("enable_gravity", True))
    gravity_mag = float(settings.get("gravity", 9.81)) if enable_gravity else 0.0
    damping_rate = float(settings.get("damping_rate", 0.0))
    enable_memory_cache = bool(settings.get("enable_memory_cache", True))

    weights_path = settings.get("weights_path", "")
    if not weights_path:
        base = Path(__file__).resolve().parents[2]
        candidates = [
            base / "weights" / "2026-12-08.pt",
            base / "weights" / "2026-12-05.pt",
            base / "pack" / "weights" / "2026-12-08.pt",
            base / "pack" / "weights" / "2026-12-05.pt",
        ]
        default_w = next((p for p in candidates if p.exists()), candidates[0])
        weights_path = str(default_w)
    use_compile = bool(settings.get("use_torch_compile", False))
    network = net_cache.get(weights_path, use_compile=use_compile)

    physics_cfg = PhysicsConfig(
        dt=dt,
        gravity=gravity_mag,
        damping_rate=damping_rate,
        body_contact_radius=float(settings.get("body_contact_radius", 0.002)),
        body_contact_stiffness=float(settings.get("body_contact_stiffness", 1000.0)),
        cloth_contact_radius=float(settings.get("cloth_contact_radius", 0.002)),
        cloth_contact_stiffness=float(settings.get("cloth_contact_stiffness", 1000.0)),
        friction_eps=float(settings.get("friction_eps", 0.01)),
    )
    # v1.3.0: Performance & reproducibility flags
    use_tf32 = bool(settings.get("use_tf32", True))
    if torch.cuda.is_available():
        torch.backends.cuda.matmul.allow_tf32 = use_tf32
        torch.backends.cudnn.allow_tf32 = use_tf32
    deterministic = bool(settings.get("deterministic_mode", False))
    try:
        torch.use_deterministic_algorithms(deterministic, warn_only=True)
    except Exception:
        pass

    solver_cfg = SolverConfig(
        iterations=int(settings.get("iterations", 30)),
        cuda_graph=bool(settings.get("enable_cuda_graph", True)),
        dat=bool(settings.get("enable_dat", True)),
        query_radius=float(settings.get("query_radius", 0.02)),
        dat_gamma=float(settings.get("dat_gamma", 0.85)),
        rest_exclusion_radius=float(settings.get("rest_exclusion_radius", 0.0)),
        reuse_contacts=True,
        initialization=str(settings.get("initialization", "adaptive")),
    )
    solver_cfg = apply_collision_search_mode(
        solver_cfg, str(settings.get("collision_search_mode", "Standard (Spatial Hash)"))
    )

    override_sc_fric = bool(settings.get("override_self_collision_friction", False))
    sc_fric_val = float(settings.get("self_collision_friction", 0.2)) if override_sc_fric else None
    if sc_fric_val is not None:
        for cs in meta.get("cloth_sources", []):
            cs.setdefault("material", {})["cloth_friction"] = sc_fric_val
        for ts in meta.get("tet_sources", []):
            ts.setdefault("material", {})["cloth_friction"] = sc_fric_val

    collider_sign_mode = str(settings.get("collider_sign_mode", "auto"))
    compute_energy = bool(settings.get("compute_energy", False))

    body_verts_np = arrays.get("collider_positions", np.empty((0, 3), dtype=np.float32)) * scene_scale
    body_faces_np = arrays.get("collider_faces", np.empty((0, 3), dtype=np.int32)).astype(np.int64)
    body_faces_t = torch.as_tensor(body_faces_np, dtype=torch.long, device=device)
    body_verts_t = torch.as_tensor(body_verts_np, dtype=torch.float32, device=device)

    cloth_sources = meta.get("cloth_sources", [])
    tet_sources = meta.get("tet_sources", [])
    cloth_sfs = [int(s.get("start_frame", start_frame)) for s in cloth_sources]
    tet_sfs = [int(s.get("start_frame", start_frame)) for s in tet_sources]
    has_deferred = any(sf > start_frame for sf in cloth_sfs) or any(sf > start_frame for sf in tet_sfs)

    session = SimulationSession(
        session_id=session_id,
        topology_hash=str(meta.get("topology_hash", "")),
        device=device,
        scene_scale=scene_scale,
        start_frame=start_frame,
        fps=fps,
        dt=dt,
        enable_memory_cache=enable_memory_cache,
        last_frame=start_frame,
        collider_sign_mode=collider_sign_mode,
        has_deferred_sources=has_deferred,
        cloth_start_frames=cloth_sfs,
        tet_start_frames=tet_sfs,
        compute_energy=compute_energy,
    )

    if cloth_sources and tet_sources:
        session.hybrid_domain = _build_hybrid_domain(
            cloth_sources, tet_sources, meta.get("constraints", []), arrays,
            body_verts_np, body_faces_np, body_verts_t, body_faces_t,
            physics_cfg, solver_cfg, network, scene_scale, device,
            collider_sign_mode=collider_sign_mode,
        )
    else:
        if cloth_sources:
            session.cloth_domain = _build_cloth_domain(
                cloth_sources, meta.get("constraints", []), arrays,
                body_verts_np, body_faces_np, body_verts_t, body_faces_t,
                physics_cfg, solver_cfg, network, scene_scale, device,
                collider_sign_mode=collider_sign_mode,
            )
        if tet_sources:
            session.tet_domain = _build_tet_domain(
                tet_sources, meta.get("constraints", []), arrays,
                body_verts_np, body_faces_np, body_verts_t, body_faces_t,
                physics_cfg, solver_cfg, network, scene_scale, device,
                collider_sign_mode=collider_sign_mode,
            )

    if has_deferred:
        for dom in session._active_domains():
            session._apply_sleeping_park(dom, start_frame)

    return session


def _build_tet_surface_extractor(
    tet_sources_meta: list[dict[str, Any]],
    tet_counts: list[int],
    tet_offsets: list[int],
    tet_model: Model,
    device: torch.device,
    cloth_vertex_count: int = 0,
) -> tuple[torch.Tensor | None, np.ndarray | None, list[int], list[int]]:
    """Precompute GPU gather indices & compacted exterior faces for tet sources with surface_only_output=True."""
    any_surf = any(bool(s.get("surface_only_output", False)) for s in tet_sources_meta)
    if not any_surf or not tet_counts:
        return None, None, list(tet_counts), []

    bnd_faces_np = tet_model.faces.detach().cpu().numpy().astype(np.int64)
    gather_chunks: list[np.ndarray] = []
    if cloth_vertex_count > 0:
        gather_chunks.append(np.arange(cloth_vertex_count, dtype=np.int64))

    out_faces_chunks: list[np.ndarray] = []
    out_counts: list[int] = []
    out_face_counts: list[int] = []

    for i, src in enumerate(tet_sources_meta):
        v0 = tet_offsets[i]
        v1 = v0 + tet_counts[i]
        if bool(src.get("surface_only_output", False)) and len(bnd_faces_np) > 0:
            mask = (bnd_faces_np[:, 0] >= v0) & (bnd_faces_np[:, 0] < v1)
            f_i = bnd_faces_np[mask]
            if len(f_i) > 0:
                uniq_v, inv = np.unique(f_i, return_inverse=True)
                gather_chunks.append(uniq_v + cloth_vertex_count)
                out_faces_chunks.append(inv.reshape(-1, 3).astype(np.int32))
                out_counts.append(len(uniq_v))
                out_face_counts.append(len(f_i))
                continue
        gather_chunks.append(np.arange(v0, v1, dtype=np.int64) + cloth_vertex_count)
        out_counts.append(tet_counts[i])
        out_face_counts.append(0)

    gather_idx = torch.as_tensor(np.concatenate(gather_chunks, axis=0), dtype=torch.long, device=device)
    surf_faces = np.concatenate(out_faces_chunks, axis=0) if out_faces_chunks else None
    return gather_idx, surf_faces, out_counts, out_face_counts


def _apply_per_cloth_materials(
    cloth_model: Model,
    sources_meta: list[dict[str, Any]],
    vertex_counts: list[int],
    face_counts: list[int],
    arrays: dict[str, np.ndarray] | None = None,
) -> None:
    """Scale vertex_mass, face_area (stretch/area), and bending_weight per cloth source
    and per-vertex paintable weight maps (mass_weights, stretch_weights, bend_weights)."""
    dev = cloth_model.rest.device
    base_d = sources_meta[0].get("material", {})
    base_dens = max(float(base_d.get("density", 0.2)), 1e-6)
    base_ke = float(base_d.get("tri_ke", 10.0))
    base_ka = float(base_d.get("tri_ka", 20.0))
    base_stiff = max(base_ke + base_ka, 1e-6)
    base_bend = max(float(base_d.get("edge_ke", 1e-3)), 1e-9)

    v_off = 0
    f_off = 0
    n_verts = len(cloth_model.rest)
    vert_bend_scale = torch.ones(n_verts, dtype=cloth_model.bending_weight.dtype, device=dev)
    has_bend_mod = False

    for i, src in enumerate(sources_meta):
        nv = vertex_counts[i]
        nf = face_counts[i]
        mat = src.get("material", {})
        dens_scale = max(float(mat.get("density", base_dens)), 1e-6) / base_dens
        stiff_scale = max(float(mat.get("tri_ke", base_ke)) + float(mat.get("tri_ka", base_ka)), 1e-6) / base_stiff
        bend_scale = max(float(mat.get("edge_ke", base_bend)), 0.0) / base_bend

        # Mass (per-source + optional per-vertex mass_weights)
        mw = arrays.get(f"cloth_{i}_mass_weights") if arrays else None
        if mw is not None and len(mw) == nv:
            mw_t = torch.as_tensor(np.clip(mw.astype(np.float32), 1e-3, 1e4), dtype=cloth_model.vertex_mass.dtype, device=dev)
            cloth_model.vertex_mass[v_off:v_off + nv].mul_(mw_t * dens_scale)
        elif abs(dens_scale - 1.0) > 1e-6:
            cloth_model.vertex_mass[v_off:v_off + nv].mul_(dens_scale)

        # Stretch/area (per-source + optional per-vertex stretch_weights averaged onto faces)
        sw = arrays.get(f"cloth_{i}_stretch_weights") if arrays else None
        if sw is not None and len(sw) == nv:
            sw_t = torch.as_tensor(np.clip(sw.astype(np.float32), 1e-3, 1e4), dtype=cloth_model.face_area.dtype, device=dev)
            local_f = cloth_model.faces[f_off:f_off + nf] - v_off
            face_w = sw_t[local_f].mean(dim=1)
            cloth_model.face_area[f_off:f_off + nf].mul_(face_w * stiff_scale)
        elif abs(stiff_scale - 1.0) > 1e-6:
            cloth_model.face_area[f_off:f_off + nf].mul_(stiff_scale)

        # Bending (per-source + optional per-vertex bend_weights)
        bw = arrays.get(f"cloth_{i}_bend_weights") if arrays else None
        if bw is not None and len(bw) == nv:
            bw_t = torch.as_tensor(np.clip(bw.astype(np.float32), 0.0, 1e4), dtype=vert_bend_scale.dtype, device=dev)
            vert_bend_scale[v_off:v_off + nv] = bw_t * bend_scale
            has_bend_mod = True
        elif abs(bend_scale - 1.0) > 1e-6:
            vert_bend_scale[v_off:v_off + nv] = bend_scale
            has_bend_mod = True

        v_off += nv
        f_off += nf

    if len(cloth_model.bending_indices) > 0 and has_bend_mod:
        h_scale = 0.5 * (vert_bend_scale[cloth_model.bending_indices[:, 0]] + vert_bend_scale[cloth_model.bending_indices[:, 1]])
        cloth_model.bending_weight.mul_(h_scale)


def _apply_presplit_to_cloth_sources(
    sources_meta: list[dict[str, Any]],
    rest_list: list[np.ndarray],
    pos_list: list[np.ndarray],
    vel_list: list[np.ndarray],
    face_list: list[np.ndarray],
    offsets: list[int],
    pin_lists: list[np.ndarray],
    attach_specs: list[dict[str, Any]],
    stitch_specs: list[dict[str, Any]],
    glue_specs: list[dict[str, Any]],
    arrays: dict[str, np.ndarray],
) -> tuple[
    list[np.ndarray], list[np.ndarray], list[np.ndarray], list[np.ndarray],
    list[int], list[int],
    list[np.ndarray], dict[str, np.ndarray],
    bool, np.ndarray | None, np.ndarray | None, int,
]:
    """Pre-split any cloth sources with `enable_tearing=True` and `tear_mode=='Pre-Split Seams'`.

    Works uniformly for single-cloth, multi-cloth, and hybrid (cloth+tet) domains, and remaps
    all cloth constraints (`pin_lists`, `attach_specs`, `stitch_specs`, `glue_specs`) + per-source
    weight maps onto the post-split vertex layout.
    """
    any_presplit = any(
        bool(s.get("enable_tearing", False)) and str(s.get("tear_mode", "Triangle Erosion")) == "Pre-Split Seams"
        for s in sources_meta
    )
    vertex_counts = [len(p) for p in pos_list]
    if not any_presplit or not pos_list:
        return (
            rest_list, pos_list, vel_list, face_list,
            vertex_counts, offsets,
            pin_lists, arrays,
            False, None, None, 0,
        )

    n_total_orig = sum(vertex_counts)
    # Mark all vertices referenced by user pin/attach/stitch constraints as welded so they map 1:1
    global_welded = np.zeros(n_total_orig, dtype=bool)
    for pl in pin_lists:
        v = pl[(pl >= 0) & (pl < n_total_orig)]
        global_welded[v] = True
    for asp in attach_specs:
        v = asp["vertex_ids"]
        v = v[(v >= 0) & (v < n_total_orig)]
        global_welded[v] = True
    for sp in stitch_specs:
        idx = sp.get("indices")
        if idx is not None and len(idx) > 0:
            v = np.asarray(idx, dtype=np.int64).ravel()
            v = v[(v >= 0) & (v < n_total_orig)]
            global_welded[v] = True

    new_rest_list: list[np.ndarray] = []
    new_pos_list: list[np.ndarray] = []
    new_vel_list: list[np.ndarray] = []
    new_face_list: list[np.ndarray] = []
    new_counts: list[int] = []
    new_offsets: list[int] = []
    orig_to_new = np.zeros(n_total_orig, dtype=np.int64)
    arrays_out = dict(arrays)

    # Collect per-source presplit weld specs to append AFTER user stitch_specs
    presplit_stitch_specs: list[dict[str, Any]] = []
    bond_faces_chunks: list[np.ndarray] = []
    bond_thresh_chunks: list[np.ndarray] = []

    running_voff = 0
    running_foff = 0
    presplit_active = False

    for i, src in enumerate(sources_meta):
        old_off = offsets[i]
        nv = len(pos_list[i])
        local_faces = face_list[i] - old_off
        nf = len(local_faces)
        is_ps = bool(src.get("enable_tearing", False)) and str(src.get("tear_mode", "Triangle Erosion")) == "Pre-Split Seams"

        if is_ps and nf > 0:
            base_pin_i = global_welded[old_off:old_off + nv]
            tear_th_i = float(src.get("tear_threshold", 1.35))
            ps = build_presplit_tear_mesh(
                rest_list[i], pos_list[i], vel_list[i], local_faces, base_pin_i, tear_th_i,
                tear_weights_np=arrays_out.get(f"cloth_{i}_tear_weights"),
                mass_w_np=arrays_out.get(f"cloth_{i}_mass_weights"),
                stretch_w_np=arrays_out.get(f"cloth_{i}_stretch_weights"),
                bend_w_np=arrays_out.get(f"cloth_{i}_bend_weights"),
            )
            orig_ids = ps["orig_ids"]
            local_map = np.zeros(nv, dtype=np.int64)
            for ni, oi in enumerate(orig_ids):
                local_map[int(oi)] = running_voff + ni
            orig_to_new[old_off:old_off + nv] = local_map

            new_rest_list.append(ps["rest"])
            new_pos_list.append(ps["positions"])
            new_vel_list.append(ps["velocity"])
            new_face_list.append(ps["faces"] + running_voff)
            new_counts.append(len(ps["positions"]))
            new_offsets.append(running_voff)

            if len(ps["stitch_indices"]) > 0:
                k_edge = float(src.get("material", {}).get("k_edge", 20.0))
                weld_k = max(200.0, k_edge * 15.0)
                presplit_stitch_specs.append({
                    "indices": ps["stitch_indices"] + running_voff,
                    "ratios": ps["stitch_ratios"],
                    "stiffness": weld_k,
                    "break_distances": ps["stitch_break_distances"],
                    "weight_key": "",
                    "weights": None,
                })
                bond_faces_chunks.append(ps["bond_faces"] + running_foff)
                bond_thresh_chunks.append(ps["bond_thresholds"])
            if ps["mass_weights"] is not None:
                arrays_out[f"cloth_{i}_mass_weights"] = ps["mass_weights"]
            if ps["stretch_weights"] is not None:
                arrays_out[f"cloth_{i}_stretch_weights"] = ps["stretch_weights"]
            if ps["bend_weights"] is not None:
                arrays_out[f"cloth_{i}_bend_weights"] = ps["bend_weights"]

            running_voff += len(ps["positions"])
            running_foff += nf
            presplit_active = True
        else:
            orig_to_new[old_off:old_off + nv] = np.arange(running_voff, running_voff + nv, dtype=np.int64)
            new_rest_list.append(rest_list[i])
            new_pos_list.append(pos_list[i])
            new_vel_list.append(vel_list[i])
            new_face_list.append(local_faces + running_voff)
            new_counts.append(nv)
            new_offsets.append(running_voff)
            running_voff += nv
            running_foff += nf

    # Remap all user cloth constraints through the unified orig_to_new mapping
    new_pin_lists = [orig_to_new[pl[(pl >= 0) & (pl < n_total_orig)]] for pl in pin_lists]
    for asp in attach_specs:
        v = asp["vertex_ids"]
        valid = (v >= 0) & (v < n_total_orig)
        mapped = orig_to_new[v[valid]]
        asp["vertex_ids"] = mapped
        # Update local_vertex_ids relative to its source if single-source or keep global-safe
        asp["local_vertex_ids"] = mapped.copy()
        asp["src_num_verts"] = running_voff
    for sp in stitch_specs:
        idx = sp.get("indices")
        if idx is not None and len(idx) > 0:
            arr = np.asarray(idx, dtype=np.int64)
            clamped = np.clip(arr, 0, max(n_total_orig - 1, 0))
            sp["indices"] = orig_to_new[clamped]
    for gs in glue_specs:
        if gs.get("auto_all"):
            gs["all_positions"] = np.concatenate(new_pos_list, axis=0) if new_pos_list else np.empty((0, 3), dtype=np.float32)
            gs["counts"] = list(new_counts)
            gs["offsets"] = list(new_offsets)
            gs["elem_list"] = list(new_face_list)
            continue
        sa = gs.get("source_index_a")
        sb = gs.get("source_index_b")
        if sa is not None and 0 <= sa < len(new_pos_list):
            gs["positions_a"] = new_pos_list[sa]
            gs["offset_a"] = new_offsets[sa]
        if sb is not None and 0 <= sb < len(new_pos_list):
            gs["positions_b"] = new_pos_list[sb]
            gs["offset_b"] = new_offsets[sb]

    # Count existing user stitch rows (each row is 3 vertex indices) before appending presplit welds
    presplit_bond_offset = 0
    for sp in stitch_specs:
        idx = sp.get("indices")
        if idx is not None and len(idx) > 0:
            arr = np.asarray(idx, dtype=np.int64)
            presplit_bond_offset += (len(arr) // 3) if arr.ndim == 1 else len(arr)

    stitch_specs.extend(presplit_stitch_specs)
    bond_faces_np = np.concatenate(bond_faces_chunks, axis=0) if bond_faces_chunks else None
    bond_thresh_np = np.concatenate(bond_thresh_chunks, axis=0) if bond_thresh_chunks else None

    return (
        new_rest_list, new_pos_list, new_vel_list, new_face_list,
        new_counts, new_offsets,
        new_pin_lists, arrays_out,
        presplit_active, bond_faces_np, bond_thresh_np, presplit_bond_offset,
    )


def _build_cloth_tearing_buffers(
    sources_meta: list[dict[str, Any]],
    face_list: list[np.ndarray],
    c_faces_np: np.ndarray,
    c_rest_t: torch.Tensor,
    solver: BifrostNeDOSolver,
    presplit_bond_faces_np: np.ndarray | None,
    presplit_bond_thresh_np: np.ndarray | None,
    device: torch.device,
) -> dict[str, Any]:
    """Allocate per-source tearing metadata and fixed-address GPU buffers for cloth or hybrid domains."""
    has_erosion = any(
        bool(s.get("enable_tearing", False)) and str(s.get("tear_mode", "Triangle Erosion")) == "Triangle Erosion"
        for s in sources_meta
    )
    has_presplit = any(
        bool(s.get("enable_tearing", False)) and str(s.get("tear_mode", "Triangle Erosion")) == "Pre-Split Seams"
        for s in sources_meta
    ) and presplit_bond_faces_np is not None and len(presplit_bond_faces_np) > 0
    has_dynamic_split = any(
        bool(s.get("enable_tearing", False))
        and str(s.get("tear_mode", "Triangle Erosion")) not in ("Triangle Erosion", "Pre-Split Seams")
        for s in sources_meta
    )
    enable_tearing = has_erosion or has_presplit or has_dynamic_split
    tear_mode = str(sources_meta[0].get("tear_mode", "Triangle Erosion")) if sources_meta else "Triangle Erosion"
    tear_threshold = float(sources_meta[0].get("tear_threshold", 1.35)) if sources_meta else 1.35

    init_face_area = None
    init_bending_weight = None
    erode_faces_t = None
    erode_rest_edge_lens = None
    erode_face_active = None
    erode_hinge_faces = None
    erode_face_thresholds = None

    if (has_erosion or has_presplit) and len(c_faces_np) > 0:
        n_cf = len(c_faces_np)
        erode_faces_t = torch.as_tensor(c_faces_np, dtype=torch.long, device=device)
        erode_rest_edge_lens = torch.stack([
            torch.linalg.norm(c_rest_t[erode_faces_t[:, 1]] - c_rest_t[erode_faces_t[:, 0]], dim=-1),
            torch.linalg.norm(c_rest_t[erode_faces_t[:, 2]] - c_rest_t[erode_faces_t[:, 1]], dim=-1),
            torch.linalg.norm(c_rest_t[erode_faces_t[:, 0]] - c_rest_t[erode_faces_t[:, 2]], dim=-1),
        ], dim=-1)
        if has_erosion:
            init_face_area = solver.model.face_area[:n_cf].clone()
            init_bending_weight = solver.model.bending_weight.clone()
            erode_face_active = torch.ones(n_cf, dtype=torch.bool, device=device)
            bi_np = solver.model.bending_indices.detach().cpu().numpy()
            erode_hinge_faces = torch.as_tensor(build_hinge_face_map(c_faces_np, bi_np), dtype=torch.long, device=device)
            f_th_chunks = []
            for i, s in enumerate(sources_meta):
                nf_i = len(face_list[i])
                is_er = bool(s.get("enable_tearing", False)) and str(s.get("tear_mode", "Triangle Erosion")) == "Triangle Erosion"
                th_i = float(s.get("tear_threshold", 1.35)) if is_er else 1e9
                f_th_chunks.append(np.full(nf_i, th_i if th_i > 1.0 else 1e9, dtype=np.float32))
            erode_face_thresholds = torch.as_tensor(np.concatenate(f_th_chunks), dtype=torch.float32, device=device)

    presplit_bond_faces_t = (
        torch.as_tensor(presplit_bond_faces_np, dtype=torch.long, device=device)
        if has_presplit
        else None
    )
    presplit_bond_thresh_t = (
        torch.as_tensor(presplit_bond_thresh_np, dtype=torch.float32, device=device)
        if has_presplit
        else None
    )
    presplit_rest_cdist_t = None
    if presplit_bond_faces_t is not None and erode_faces_t is not None and len(erode_faces_t) > 0:
        rc = (c_rest_t[erode_faces_t[:, 0]] + c_rest_t[erode_faces_t[:, 1]] + c_rest_t[erode_faces_t[:, 2]]) * (1.0 / 3.0)
        presplit_rest_cdist_t = torch.linalg.norm(
            rc[presplit_bond_faces_t[:, 1]] - rc[presplit_bond_faces_t[:, 0]], dim=-1
        )

    dynamic_split_source_thresholds = None
    if has_dynamic_split:
        dynamic_split_source_thresholds = [
            float(s.get("tear_threshold", 1.35))
            if (bool(s.get("enable_tearing", False)) and str(s.get("tear_mode", "Triangle Erosion")) not in ("Triangle Erosion", "Pre-Split Seams"))
            else 1e9
            for s in sources_meta
        ]

    return {
        "enable_tearing": enable_tearing,
        "tear_mode": tear_mode,
        "tear_threshold": tear_threshold,
        "has_erosion": has_erosion,
        "has_presplit": has_presplit,
        "has_dynamic_split": has_dynamic_split,
        "erode_face_thresholds": erode_face_thresholds,
        "dynamic_split_source_thresholds": dynamic_split_source_thresholds,
        "init_face_area": init_face_area,
        "init_bending_weight": init_bending_weight,
        "erode_faces_t": erode_faces_t,
        "erode_rest_edge_lens": erode_rest_edge_lens,
        "erode_face_active": erode_face_active,
        "erode_hinge_faces": erode_hinge_faces,
        "presplit_bond_faces": presplit_bond_faces_t,
        "presplit_bond_thresholds": presplit_bond_thresh_t,
        "presplit_rest_centroid_dist": presplit_rest_cdist_t,
    }


def _build_hybrid_domain(
    cloth_sources_meta, tet_sources_meta, constraints_meta, arrays,
    body_verts_np, body_faces_np, body_verts_t, body_faces_t,
    physics_cfg, solver_cfg, network, scene_scale, device,
    collider_sign_mode: str = "auto",
) -> SubSolverState:
    """Build ONE unified NeDO Model containing both cloth and tet domains for two-way cloth <-> tet collision."""
    # 1. Gather cloth geometry
    c_rest_list, c_pos_list, c_vel_list, c_face_list = [], [], [], []
    cloth_counts: list[int] = []
    c_offsets: list[int] = []
    c_voff = 0
    for i, _src in enumerate(cloth_sources_meta):
        pos = arrays[f"cloth_{i}_positions"] * scene_scale
        rest = arrays.get(f"cloth_{i}_rest", arrays[f"cloth_{i}_positions"]) * scene_scale
        vel = arrays.get(f"cloth_{i}_velocity", np.zeros_like(pos)) * scene_scale
        faces = arrays[f"cloth_{i}_faces"].astype(np.int64) + c_voff
        c_rest_list.append(rest)
        c_pos_list.append(pos)
        c_vel_list.append(vel)
        c_face_list.append(faces)
        cloth_counts.append(len(pos))
        c_offsets.append(c_voff)
        c_voff += len(pos)

    c_rest_np = np.concatenate(c_rest_list, axis=0)
    c_pos_np = np.concatenate(c_pos_list, axis=0)
    c_vel_np = np.concatenate(c_vel_list, axis=0)
    c_faces_np = np.concatenate(c_face_list, axis=0)
    n_cloth = len(c_pos_np)

    # 2. Gather tet geometry + per-tet density & stiffness scale (supports mixed soft + rigid tet bodies!)
    t_rest_list, t_pos_list, t_vel_list, t_tet_list = [], [], [], []
    t_dens_chunks, t_stiff_chunks = [], []
    tet_counts: list[int] = []
    t_offsets: list[int] = []
    t_voff = 0
    base_e = max(float(tet_sources_meta[0].get("material", {}).get("young_modulus", 1e5)), 1e-6)
    for i, src in enumerate(tet_sources_meta):
        pos = arrays[f"tet_{i}_positions"] * scene_scale
        rest = arrays.get(f"tet_{i}_rest", arrays[f"tet_{i}_positions"]) * scene_scale
        vel = arrays.get(f"tet_{i}_velocity", np.zeros_like(pos)) * scene_scale
        tets = arrays[f"tet_{i}_tets"].astype(np.int64)
        nv = len(pos)
        if len(tets) > 0:
            tmin, tmax = int(tets.min()), int(tets.max())
            if tmin < 0 or tmax >= nv:
                raise ValueError(
                    f"Tet source {i} has out-of-bounds tet_indices [{tmin}..{tmax}] for {nv} mesh vertices."
                )
        mat_i = src.get("material", {})
        dens_i = float(mat_i.get("density", 1000.0))
        e_i = float(mat_i.get("young_modulus", base_e))
        d_arr = np.full(len(tets), dens_i, dtype=np.float32)
        s_arr = np.full(len(tets), max(e_i / base_e, 1e-6), dtype=np.float32)
        tmw = arrays.get(f"tet_{i}_mass_weights")
        if tmw is not None and len(tmw) == nv and len(tets) > 0:
            d_arr *= np.clip(tmw[tets].mean(axis=1).astype(np.float32), 1e-3, 1e4)
        tsw = arrays.get(f"tet_{i}_stiffness_weights")
        if tsw is not None and len(tsw) == nv and len(tets) > 0:
            s_arr *= np.clip(tsw[tets].mean(axis=1).astype(np.float32), 1e-3, 1e4)
        t_dens_chunks.append(d_arr)
        t_stiff_chunks.append(s_arr)
        t_rest_list.append(rest)
        t_pos_list.append(pos)
        t_vel_list.append(vel)
        t_tet_list.append(tets + t_voff)
        tet_counts.append(nv)
        t_offsets.append(t_voff)
        t_voff += nv

    t_rest_np = np.concatenate(t_rest_list, axis=0)
    t_pos_np = np.concatenate(t_pos_list, axis=0)
    t_vel_np = np.concatenate(t_vel_list, axis=0)
    t_tets_np = np.concatenate(t_tet_list, axis=0)
    t_dens_t = torch.as_tensor(np.concatenate(t_dens_chunks, axis=0), dtype=torch.float32, device=device)
    t_stiff_t = torch.as_tensor(np.concatenate(t_stiff_chunks, axis=0), dtype=torch.float32, device=device)

    # 3. Materials
    c_mat_d = cloth_sources_meta[0].get("material", {})
    cloth_mat = Material(
        density=float(c_mat_d.get("density", 0.2)),
        tri_ke=float(c_mat_d.get("tri_ke", 10.0)),
        tri_ka=float(c_mat_d.get("tri_ka", 20.0)),
        edge_ke=float(c_mat_d.get("edge_ke", 1e-3)),
        friction=float(c_mat_d.get("friction", 0.6)),
        cloth_friction=c_mat_d.get("cloth_friction", None),
    )
    t_mat_d = tet_sources_meta[0].get("material", {})
    tet_mat = TetMaterial(
        density=float(t_mat_d.get("density", 1000.0)),
        young_modulus=float(t_mat_d.get("young_modulus", 1e5)),
        poisson_ratio=float(t_mat_d.get("poisson_ratio", 0.4)),
        friction=float(t_mat_d.get("friction", 0.6)),
    )

    # 4. Collect constraints for both domains, applying Pre-Split Seams to cloth before offsetting tet indices
    c_pins, c_att, c_st, c_gl = _collect_domain_constraints(
        "cloth", constraints_meta, arrays, c_pos_list, c_offsets, scene_scale, elem_list=c_face_list,
    )
    (
        c_rest_list, c_pos_list, c_vel_list, c_face_list,
        cloth_counts, c_offsets,
        c_pins, arrays,
        presplit_active, presplit_bond_faces_np, presplit_bond_thresh_np, presplit_bond_offset,
    ) = _apply_presplit_to_cloth_sources(
        cloth_sources_meta, c_rest_list, c_pos_list, c_vel_list, c_face_list, c_offsets,
        c_pins, c_att, c_st, c_gl, arrays,
    )
    c_rest_np = np.concatenate(c_rest_list, axis=0)
    c_pos_np = np.concatenate(c_pos_list, axis=0)
    c_vel_np = np.concatenate(c_vel_list, axis=0)
    c_faces_np = np.concatenate(c_face_list, axis=0)
    n_cloth = len(c_pos_np)

    t_offsets_global = [o + n_cloth for o in t_offsets]
    t_pins, t_att, t_st, t_gl = _collect_domain_constraints(
        "tet", constraints_meta, arrays, t_pos_list, t_offsets_global, scene_scale, elem_list=t_tet_list,
    )

    all_pos_np = np.concatenate([c_pos_np, t_pos_np], axis=0)
    all_rest_np = np.concatenate([c_rest_np, t_rest_np], axis=0)
    all_vel_np = np.concatenate([c_vel_np, t_vel_np], axis=0)

    compiled = compile_constraints(
        len(all_pos_np), all_pos_np, body_verts_np, body_faces_np,
        c_pins + t_pins, c_att + t_att, c_st + t_st, c_gl + t_gl, device,
    )

    # 5. Build cloth & tet sub-models using upstream builders, then merge into ONE unified Model
    c_rest_t = torch.as_tensor(c_rest_np, dtype=torch.float32, device=device)
    c_faces_t = torch.as_tensor(c_faces_np, dtype=torch.long, device=device)
    t_rest_t = torch.as_tensor(t_rest_np, dtype=torch.float32, device=device)
    t_tets_t = torch.as_tensor(t_tets_np, dtype=torch.long, device=device)

    cloth_model = ModelBuilder(
        c_rest_t, c_faces_t, pinned=compiled.pinned_mask[:n_cloth],
    ).build(material=cloth_mat, config=physics_cfg, filter_rings=solver_cfg.filter_rings)
    _apply_per_cloth_materials(cloth_model, cloth_sources_meta, cloth_counts, [len(f) for f in c_face_list], arrays)

    tet_model = TetModelBuilder(
        t_rest_t, t_tets_t, pinned=compiled.pinned_mask[n_cloth:],
        tet_density=t_dens_t, tet_stiffness_scale=t_stiff_t,
    ).build(material=tet_mat, config=physics_cfg, filter_rings=solver_cfg.filter_rings)

    merged_rest = torch.cat([cloth_model.rest, tet_model.rest], dim=0).contiguous()
    merged_faces = torch.cat([cloth_model.faces, tet_model.faces + n_cloth], dim=0).contiguous()
    merged_edges = torch.cat([cloth_model.edges, tet_model.edges + n_cloth], dim=0).contiguous()
    merged_graph_edges = torch.cat([cloth_model.edges, tet_model.graph_edges + n_cloth], dim=0).contiguous()
    merged_dm_inv = torch.cat([cloth_model.dm_inverse, tet_model.dm_inverse], dim=0).contiguous()
    # tet_model.face_area is all zeros -> tet boundary faces contribute ZERO cloth stretching energy!
    merged_face_area = torch.cat([cloth_model.face_area, tet_model.face_area], dim=0).contiguous()
    merged_mass = torch.cat([cloth_model.vertex_mass, tet_model.vertex_mass], dim=0).contiguous()
    merged_edge_len = torch.cat([cloth_model.rest_edge_length, tet_model.rest_edge_length], dim=0).contiguous()
    merged_pinned = torch.cat([cloth_model.pinned, tet_model.pinned], dim=0).contiguous()

    # Recompute contact filters on merged surface (excludes adjacent rings within cloth & tet, ALLOWS cloth <-> tet!)
    if len(compiled.stitch_indices) > 0:
        vt_filter, ee_filter = stitch_contact_filter_keys(
            merged_faces, merged_edges, len(merged_rest), solver_cfg.filter_rings,
            compiled.stitch_indices, compiled.stitch_ratios,
        )
    else:
        vt_filter, ee_filter = contact_filter_keys(
            merged_faces, merged_edges, len(merged_rest), solver_cfg.filter_rings,
        )

    hybrid_model = Model(
        rest=merged_rest,
        faces=merged_faces,
        edges=merged_edges,
        bending_indices=cloth_model.bending_indices,
        bending_weight=cloth_model.bending_weight,
        dm_inverse=merged_dm_inv,
        face_area=merged_face_area,
        vertex_mass=merged_mass,
        rest_edge_length=merged_edge_len,
        pinned=merged_pinned,
        vertex_triangle_filter=vt_filter,
        edge_edge_filter=ee_filter,
        material=cloth_mat,
        config=physics_cfg,
        tets=(tet_model.tets + n_cloth).contiguous(),
        tet_dm_inverse=tet_model.tet_dm_inverse,
        tet_volume=tet_model.tet_volume,
        tet_stiffness_scale=tet_model.tet_stiffness_scale,
        tet_material=tet_mat,
        graph_edges=merged_graph_edges,
    )
    if presplit_active:
        from dataclasses import replace as _dc_replace_psh
        excl_rad = max(float(physics_cfg.cloth_contact_radius) * 2.5, 0.006)
        uncapped = _dc_replace_psh(solver_cfg, vt_buffer_size=None, ee_buffer_size=None)
        rest_pairs = Detector(hybrid_model, uncapped).detect(hybrid_model.rest, excl_rad, capture=False)
        nf, ne = len(hybrid_model.faces), len(hybrid_model.edges)
        if len(rest_pairs.vertex_ids) > 0:
            vt_ex = rest_pairs.vertex_ids.to(torch.int64) * nf + rest_pairs.face_ids.to(torch.int64)
            hybrid_model.vertex_triangle_filter = torch.cat((hybrid_model.vertex_triangle_filter, vt_ex)).unique(sorted=True)
        if len(rest_pairs.edge_a) > 0:
            ea, eb = rest_pairs.edge_a.to(torch.int64), rest_pairs.edge_b.to(torch.int64)
            ee_ex = torch.minimum(ea, eb) * ne + torch.maximum(ea, eb)
            hybrid_model.edge_edge_filter = torch.cat((hybrid_model.edge_edge_filter, ee_ex)).unique(sorted=True)

    body_q = make_body_query(body_verts_np, body_faces_np, body_faces_t, collider_sign_mode)
    solver = BifrostNeDOSolver(
        hybrid_model, network, body_faces_t,
        config=solver_cfg,
        prescribe_pins=compiled.prescribe_pins,
        body_query=body_q,
        pin_indices=compiled.pin_indices,
    )
    # Enable cloth stretching & bending on cloth faces (tet boundary faces have face_area == 0 so they contribute 0)
    solver.energy.base.has_cloth_elasticity = True

    if len(compiled.stitch_indices) > 0 or len(compiled.attachment_ids) > 0:
        solver.energy = BreakableStitchEnergy(
            solver.energy,
            compiled.stitch_indices,
            compiled.stitch_ratios,
            compiled.stitch_stiffness,
            compiled.attachment_ids,
            compiled.attachment_stiffness,
            break_distances=compiled.stitch_break_distances,
            active_weights=compiled.initial_stitch_weights,
            attachment_weights=compiled.initial_attachment_weights,
            attachment_damping=compiled.attachment_damping,
            vertex_mass=solver.model.vertex_mass,
            dt=float(solver.model.config.dt),
        )

    # v1.3.0: Attach Pressure, Distance & Internal Struts energies on cloth domain
    ext_dist_pairs, ext_dist_rests, ext_dist_stiff, ext_dist_brk = [], [], [], []
    ext_pressure_entries = []
    for ci, c in enumerate(constraints_meta):
        if c.get("domain", "cloth") != "cloth" or not c.get("enable", True):
            continue
        ct = c.get("type", "")
        si = int(c.get("source_index", 0))
        if ct == "pressure" and 0 <= si < len(c_face_list):
            f_arr = c_face_list[si].astype(np.int64)
            v0 = compute_closed_mesh_volume(c_pos_np, f_arr)
            p_scale = float(c.get("pressure_scale", 1.0))
            ext_pressure_entries.append({
                "faces": torch.as_tensor(f_arr, dtype=torch.long, device=device),
                "signed_rest_vol": v0,
                "rest_vol": abs(v0),
                "pressure_scale": p_scale,
                "pump_rate": float(c.get("pump_rate", 0.0)),
                "target_vol": v0 * p_scale,
                "stiffness": float(c.get("stiffness", 15.0)),
            })
        elif ct == "struts" and 0 <= si < len(c_face_list):
            f_local = c_face_list[si].astype(np.int64) - c_offsets[si]
            sp, sr = build_internal_struts(
                c_pos_list[si],
                f_local,
                v_offset=c_offsets[si],
                strut_count=int(c.get("strut_count", 256)),
                max_distance=float(c.get("max_distance", 0.0)) * scene_scale,
                rest_scale=float(c.get("rest_scale", 1.0)),
            )
            if len(sp) > 0:
                ext_dist_pairs.append(sp)
                ext_dist_rests.append(sr)
                ext_dist_stiff.append(np.full(len(sp), float(c.get("stiffness", 500.0)), dtype=np.float32))
                ext_dist_brk.append(np.zeros(len(sp), dtype=np.float32))
        elif ct == "distance":
            st_pts = arrays.get(f"constraint_{ci}_strand_positions")
            if st_pts is not None and len(st_pts) >= 2:
                from scipy.spatial import cKDTree
                st_m = st_pts.astype(np.float32) * scene_scale
                tree = cKDTree(c_pos_np)
                _, nn = tree.query(st_m)
                n_seg = len(nn) // 2
                pa = nn[0::2][:n_seg]
                pb = nn[1::2][:n_seg]
                dp = np.stack([pa, pb], axis=-1).astype(np.int64)
                dr = np.linalg.norm(c_pos_np[pb] - c_pos_np[pa], axis=-1).astype(np.float32) * float(c.get("rest_scale", 1.0))
                ext_dist_pairs.append(dp)
                ext_dist_rests.append(dr)
                ext_dist_stiff.append(np.full(len(dp), float(c.get("stiffness", 1000.0)), dtype=np.float32))
                ext_dist_brk.append(np.full(len(dp), float(c.get("break_distance", 0.0)) * scene_scale, dtype=np.float32))
            else:
                sel_idx = arrays.get(f"constraint_{ci}_indices")
                chosen = sorted({int(x) for x in sel_idx.ravel() if 0 <= int(x) < len(c_pos_list)}) if (sel_idx is not None and len(sel_idx) > 0) else list(range(len(c_pos_list)))
                if len(chosen) >= 2:
                    dp, dr = build_distance_pairs_from_proximity(
                        [c_pos_list[k] for k in chosen],
                        [c_offsets[k] for k in chosen],
                        [c_face_list[k] for k in chosen],
                        max_distance=float(c.get("max_distance", 2.0)) * scene_scale,
                        rest_scale=float(c.get("rest_scale", 1.0)),
                    )
                    if len(dp) > 0:
                        ext_dist_pairs.append(dp)
                        ext_dist_rests.append(dr)
                        ext_dist_stiff.append(np.full(len(dp), float(c.get("stiffness", 1000.0)), dtype=np.float32))
                        ext_dist_brk.append(np.full(len(dp), float(c.get("break_distance", 0.0)) * scene_scale, dtype=np.float32))
    if ext_dist_pairs or ext_pressure_entries:
        dp_t = torch.as_tensor(np.concatenate(ext_dist_pairs, axis=0), dtype=torch.long, device=device) if ext_dist_pairs else None
        dr_t = torch.as_tensor(np.concatenate(ext_dist_rests, axis=0), dtype=torch.float32, device=device) if ext_dist_rests else None
        ds_t = torch.as_tensor(np.concatenate(ext_dist_stiff, axis=0), dtype=torch.float32, device=device) if ext_dist_stiff else None
        db_t = torch.as_tensor(np.concatenate(ext_dist_brk, axis=0), dtype=torch.float32, device=device) if ext_dist_brk else None
        base_en = solver.energy.base if isinstance(solver.energy, StitchEnergy) else solver.energy
        solver.energy = ExtendedConstraintEnergy(
            base_en,
            compiled.stitch_indices,
            compiled.stitch_ratios,
            compiled.stitch_stiffness,
            compiled.attachment_ids,
            compiled.attachment_stiffness,
            break_distances=compiled.stitch_break_distances,
            active_weights=compiled.initial_stitch_weights,
            attachment_weights=compiled.initial_attachment_weights,
            attachment_damping=compiled.attachment_damping,
            vertex_mass=solver.model.vertex_mass,
            dt=float(solver.model.config.dt),
            dist_pairs=dp_t,
            dist_rest_lengths=dr_t,
            dist_stiffness=ds_t,
            dist_break_distances=db_t,
            pressure_entries=ext_pressure_entries,
        )

    hybrid_plasticity = build_plasticity_state(
        solver.model, cloth_sources_meta, [len(f) for f in c_face_list], tet_sources_meta, [len(t) for t in t_tet_list], device
    )

    cloth_face_counts = [len(f) for f in c_face_list]
    tb = _build_cloth_tearing_buffers(
        cloth_sources_meta, c_face_list, c_faces_np, c_rest_t, solver,
        presplit_bond_faces_np, presplit_bond_thresh_np, device,
    )

    source_start_frames: list[tuple[int, int, int]] = []
    for i, src in enumerate(cloth_sources_meta):
        sf = int(src.get("start_frame", -10**9))
        source_start_frames.append((c_offsets[i], c_offsets[i] + cloth_counts[i], sf))
    for i, src in enumerate(tet_sources_meta):
        sf = int(src.get("start_frame", -10**9))
        v0 = n_cloth + t_offsets[i]
        source_start_frames.append((v0, v0 + tet_counts[i], sf))

    tet_surf_gather, tet_surf_faces, tet_out_counts, tet_surf_face_counts = _build_tet_surface_extractor(
        tet_sources_meta, tet_counts, t_offsets, tet_model, device, cloth_vertex_count=n_cloth,
    )

    pos_t = torch.as_tensor(all_pos_np, dtype=torch.float32, device=device)
    vel_t = torch.as_tensor(all_vel_np, dtype=torch.float32, device=device)
    rest_t = torch.as_tensor(all_rest_np, dtype=torch.float32, device=device)

    return SubSolverState(
        kind="hybrid",
        solver=solver,
        constraints=compiled,
        rest_positions_m=rest_t,
        init_positions_m=pos_t,
        init_velocity_m=vel_t,
        state=State(positions=pos_t.clone(), velocity=vel_t.clone()),
        body_prev_m=body_verts_t.clone(),
        vertex_counts=cloth_counts + tet_counts,
        custom_attach_prev_m=(
            compiled.custom_target_init_m.clone()
            if compiled.custom_target_init_m is not None
            else torch.empty((0, 3), dtype=torch.float32, device=device)
        ),
        cloth_counts=cloth_counts,
        tet_counts=tet_counts,
        tet_surface_gather_idx=tet_surf_gather,
        tet_surface_faces_np=tet_surf_faces,
        tet_out_counts=tet_out_counts,
        tet_surface_face_counts=tet_surf_face_counts,
        enable_tearing=tb["enable_tearing"],
        tear_mode=tb["tear_mode"],
        tear_threshold=tb["tear_threshold"],
        has_erosion=tb["has_erosion"],
        has_presplit=tb["has_presplit"],
        has_dynamic_split=tb["has_dynamic_split"],
        erode_face_thresholds=tb["erode_face_thresholds"],
        dynamic_split_source_thresholds=tb["dynamic_split_source_thresholds"],
        torn=False,
        init_faces_np=c_faces_np.copy(),
        curr_faces_np=c_faces_np.copy(),
        init_cloth_counts=list(cloth_counts),
        init_cloth_face_counts=list(cloth_face_counts),
        cloth_face_counts=cloth_face_counts,
        init_face_area=tb["init_face_area"],
        init_bending_weight=tb["init_bending_weight"],
        erode_faces_t=tb["erode_faces_t"],
        erode_rest_edge_lens=tb["erode_rest_edge_lens"],
        erode_face_active=tb["erode_face_active"],
        erode_hinge_faces=tb["erode_hinge_faces"],
        presplit_bond_faces=tb["presplit_bond_faces"],
        presplit_bond_thresholds=tb["presplit_bond_thresholds"],
        presplit_rest_centroid_dist=tb["presplit_rest_centroid_dist"],
        presplit_bond_offset=presplit_bond_offset,
        init_pinned_np=compiled.pinned_mask[:n_cloth].detach().cpu().numpy().copy(),
        curr_pinned_np=compiled.pinned_mask[:n_cloth].detach().cpu().numpy().copy(),
        cloth_material=cloth_mat,
        tet_material=tet_mat,
        tet_model=tet_model,
        physics_cfg=physics_cfg,
        solver_cfg=solver_cfg,
        network=network,
        body_faces_t=body_faces_t,
        source_start_frames=source_start_frames,
        base_pinned_mask=merged_pinned.clone(),
        plasticity=hybrid_plasticity,
    )


def _build_cloth_domain(
    sources_meta, constraints_meta, arrays,
    body_verts_np, body_faces_np, body_verts_t, body_faces_t,
    physics_cfg, solver_cfg, network, scene_scale, device,
    collider_sign_mode: str = "auto",
) -> SubSolverState:
    rest_list, pos_list, vel_list, face_list = [], [], [], []
    vertex_counts: list[int] = []
    offsets: list[int] = []
    v_offset = 0

    for i, src in enumerate(sources_meta):
        pos = arrays[f"cloth_{i}_positions"] * scene_scale
        rest = arrays.get(f"cloth_{i}_rest", arrays[f"cloth_{i}_positions"]) * scene_scale
        vel = arrays.get(f"cloth_{i}_velocity", np.zeros_like(pos)) * scene_scale
        faces = arrays[f"cloth_{i}_faces"].astype(np.int64) + v_offset
        rest_list.append(rest)
        pos_list.append(pos)
        vel_list.append(vel)
        face_list.append(faces)
        vertex_counts.append(len(pos))
        offsets.append(v_offset)
        v_offset += len(pos)

    rest_np = np.concatenate(rest_list, axis=0)
    pos_np = np.concatenate(pos_list, axis=0)
    vel_np = np.concatenate(vel_list, axis=0)
    faces_np = np.concatenate(face_list, axis=0)

    # Extract cloth material (uses first cloth source material; extensible to per-face later)
    mat_d = sources_meta[0].get("material", {})
    material = Material(
        density=float(mat_d.get("density", 0.2)),
        tri_ke=float(mat_d.get("tri_ke", 10.0)),
        tri_ka=float(mat_d.get("tri_ka", 20.0)),
        edge_ke=float(mat_d.get("edge_ke", 1e-3)),
        friction=float(mat_d.get("friction", 0.6)),
        cloth_friction=mat_d.get("cloth_friction", None),
    )

    # Gather constraints targeting cloth domain (use start-frame pos_np for body attachments & glue proximity)
    pin_lists, attach_specs, stitch_specs, glue_specs = _collect_domain_constraints(
        "cloth", constraints_meta, arrays, pos_list, offsets, scene_scale, elem_list=face_list,
    )
    (
        rest_list, pos_list, vel_list, face_list,
        vertex_counts, offsets,
        pin_lists, arrays,
        presplit_active, presplit_bond_faces_np, presplit_bond_thresh_np, presplit_bond_offset,
    ) = _apply_presplit_to_cloth_sources(
        sources_meta, rest_list, pos_list, vel_list, face_list, offsets,
        pin_lists, attach_specs, stitch_specs, glue_specs, arrays,
    )
    rest_np = np.concatenate(rest_list, axis=0)
    pos_np = np.concatenate(pos_list, axis=0)
    vel_np = np.concatenate(vel_list, axis=0)
    faces_np = np.concatenate(face_list, axis=0)

    compiled = compile_constraints(
        len(pos_np), pos_np, body_verts_np, body_faces_np,
        pin_lists, attach_specs, stitch_specs, glue_specs, device,
    )

    rest_t = torch.as_tensor(rest_np, dtype=torch.float32, device=device)
    pos_t = torch.as_tensor(pos_np, dtype=torch.float32, device=device)
    vel_t = torch.as_tensor(vel_np, dtype=torch.float32, device=device)
    faces_t = torch.as_tensor(faces_np, dtype=torch.long, device=device)

    stitches_arg = (
        (compiled.stitch_indices, compiled.stitch_ratios)
        if len(compiled.stitch_indices) > 0
        else None
    )
    builder = ModelBuilder(rest_t, faces_t, pinned=compiled.pinned_mask, stitches=stitches_arg)
    model = builder.build(material=material, config=physics_cfg, filter_rings=solver_cfg.filter_rings)
    if presplit_active:
        from dataclasses import replace as _dc_replace_ps
        excl_rad = max(float(physics_cfg.cloth_contact_radius) * 2.5, 0.006)
        uncapped = _dc_replace_ps(solver_cfg, vt_buffer_size=None, ee_buffer_size=None)
        rest_pairs = Detector(model, uncapped).detect(model.rest, excl_rad, capture=False)
        nf, ne = len(model.faces), len(model.edges)
        if len(rest_pairs.vertex_ids) > 0:
            vt_ex = rest_pairs.vertex_ids.to(torch.int64) * nf + rest_pairs.face_ids.to(torch.int64)
            model.vertex_triangle_filter = torch.cat((model.vertex_triangle_filter, vt_ex)).unique(sorted=True)
        if len(rest_pairs.edge_a) > 0:
            ea, eb = rest_pairs.edge_a.to(torch.int64), rest_pairs.edge_b.to(torch.int64)
            ee_ex = torch.minimum(ea, eb) * ne + torch.maximum(ea, eb)
            model.edge_edge_filter = torch.cat((model.edge_edge_filter, ee_ex)).unique(sorted=True)
    _apply_per_cloth_materials(model, sources_meta, vertex_counts, [len(f) for f in face_list], arrays)

    body_q = make_body_query(body_verts_np, body_faces_np, body_faces_t, collider_sign_mode)
    solver = BifrostNeDOSolver(
        model, network, body_faces_t,
        config=solver_cfg,
        prescribe_pins=compiled.prescribe_pins,
        body_query=body_q,
        pin_indices=compiled.pin_indices,
    )
    if len(compiled.stitch_indices) > 0 or len(compiled.attachment_ids) > 0:
        solver.energy = BreakableStitchEnergy(
            solver.energy,
            compiled.stitch_indices,
            compiled.stitch_ratios,
            compiled.stitch_stiffness,
            compiled.attachment_ids,
            compiled.attachment_stiffness,
            break_distances=compiled.stitch_break_distances,
            active_weights=compiled.initial_stitch_weights,
            attachment_weights=compiled.initial_attachment_weights,
            attachment_damping=compiled.attachment_damping,
            vertex_mass=solver.model.vertex_mass,
            dt=float(solver.model.config.dt),
        )

    # v1.3.0: Attach Pressure, Distance & Internal Struts energies on cloth domain
    ext_dist_pairs, ext_dist_rests, ext_dist_stiff, ext_dist_brk = [], [], [], []
    ext_pressure_entries = []
    for ci, c in enumerate(constraints_meta):
        if c.get("domain", "cloth") != "cloth" or not c.get("enable", True):
            continue
        ct = c.get("type", "")
        si = int(c.get("source_index", 0))
        if ct == "pressure" and 0 <= si < len(face_list):
            f_arr = face_list[si].astype(np.int64)
            v0 = compute_closed_mesh_volume(pos_np, f_arr)
            p_scale = float(c.get("pressure_scale", 1.0))
            ext_pressure_entries.append({
                "faces": torch.as_tensor(f_arr, dtype=torch.long, device=device),
                "signed_rest_vol": v0,
                "rest_vol": abs(v0),
                "pressure_scale": p_scale,
                "pump_rate": float(c.get("pump_rate", 0.0)),
                "target_vol": v0 * p_scale,
                "stiffness": float(c.get("stiffness", 15.0)),
            })
        elif ct == "struts" and 0 <= si < len(face_list):
            f_local = face_list[si].astype(np.int64) - offsets[si]
            sp, sr = build_internal_struts(
                pos_list[si], f_local, v_offset=offsets[si],
                strut_count=int(c.get("strut_count", 256)),
                max_distance=float(c.get("max_distance", 0.0)) * scene_scale,
                rest_scale=float(c.get("rest_scale", 1.0)),
            )
            if len(sp) > 0:
                ext_dist_pairs.append(sp)
                ext_dist_rests.append(sr)
                ext_dist_stiff.append(np.full(len(sp), float(c.get("stiffness", 500.0)), dtype=np.float32))
                ext_dist_brk.append(np.zeros(len(sp), dtype=np.float32))
        elif ct == "distance":
            st_pts = arrays.get(f"constraint_{ci}_strand_positions")
            if st_pts is not None and len(st_pts) >= 2:
                from scipy.spatial import cKDTree
                st_m = st_pts.astype(np.float32) * scene_scale
                tree = cKDTree(pos_np)
                _, nn = tree.query(st_m)
                n_seg = len(nn) // 2
                pa, pb = nn[0::2][:n_seg], nn[1::2][:n_seg]
                dp = np.stack([pa, pb], axis=-1).astype(np.int64)
                dr = np.linalg.norm(pos_np[pb] - pos_np[pa], axis=-1).astype(np.float32) * float(c.get("rest_scale", 1.0))
                ext_dist_pairs.append(dp)
                ext_dist_rests.append(dr)
                ext_dist_stiff.append(np.full(len(dp), float(c.get("stiffness", 1000.0)), dtype=np.float32))
                ext_dist_brk.append(np.full(len(dp), float(c.get("break_distance", 0.0)) * scene_scale, dtype=np.float32))
            else:
                sel_idx = arrays.get(f"constraint_{ci}_indices")
                chosen = sorted({int(x) for x in sel_idx.ravel() if 0 <= int(x) < len(pos_list)}) if (sel_idx is not None and len(sel_idx) > 0) else list(range(len(pos_list)))
                if len(chosen) >= 2:
                    dp, dr = build_distance_pairs_from_proximity(
                        [pos_list[k] for k in chosen], [offsets[k] for k in chosen], [face_list[k] for k in chosen],
                        max_distance=float(c.get("max_distance", 2.0)) * scene_scale,
                        rest_scale=float(c.get("rest_scale", 1.0)),
                    )
                    if len(dp) > 0:
                        ext_dist_pairs.append(dp)
                        ext_dist_rests.append(dr)
                        ext_dist_stiff.append(np.full(len(dp), float(c.get("stiffness", 1000.0)), dtype=np.float32))
                        ext_dist_brk.append(np.full(len(dp), float(c.get("break_distance", 0.0)) * scene_scale, dtype=np.float32))
    # v1.3.0: If any cloth source has enable_plasticity=True, inject opposite-hinge rest-distance springs
    # so bent aluminum & crumpled paper hold their new creased angles rigidly instead of unfolding!
    plastic_hinge_offset = sum(len(p) for p in ext_dist_pairs)
    plastic_hinge_count = 0
    if any(bool(s.get("enable_plasticity", False)) for s in sources_meta) and len(solver.model.bending_indices) > 0:
        h_idx = solver.model.bending_indices.detach().cpu().numpy()
        # Map each hinge to its source by vertex offset so only elastoplastic sources get plastic hinge springs
        src_end_offs = [off + cnt for off, cnt in zip(offsets, vertex_counts)]
        ph_pairs, ph_rests, ph_stiff = [], [], []
        bw_zero_mask = np.zeros(len(h_idx), dtype=bool)
        for hi in range(len(h_idx)):
            o0, o1 = int(h_idx[hi, 0]), int(h_idx[hi, 1])
            s_id = 0
            for si_k, end_v in enumerate(src_end_offs):
                if o0 < end_v:
                    s_id = si_k
                    break
            if bool(sources_meta[s_id].get("enable_plasticity", False)):
                d0 = float(np.linalg.norm(pos_np[o1] - pos_np[o0]))
                if d0 > 1e-6:
                    ph_pairs.append((o0, o1))
                    ph_rests.append(d0)
                    # Scale opposite-hinge stiffness from bend_stiffness (stiff enough for rigid sheet metal under gravity)
                    bk = float(sources_meta[s_id].get("bend_stiffness", 0.005))
                    ph_stiff.append(max(15.0, min(350.0, bk * 2500.0)))
                    bw_zero_mask[hi] = True
        if ph_pairs:
            ext_dist_pairs.append(np.asarray(ph_pairs, dtype=np.int64))
            ext_dist_rests.append(np.asarray(ph_rests, dtype=np.float32))
            ext_dist_stiff.append(np.asarray(ph_stiff, dtype=np.float32))
            ext_dist_brk.append(np.zeros(len(ph_pairs), dtype=np.float32))
            plastic_hinge_count = len(ph_pairs)
            # Zero flat-rest elastic bending on those hinges so it never fights the plastic crease springs
            bw_mask_t = torch.as_tensor(bw_zero_mask, dtype=torch.bool, device=device)
            solver.model.bending_weight[bw_mask_t] = 0.0

    if ext_dist_pairs or ext_pressure_entries:
        dp_t = torch.as_tensor(np.concatenate(ext_dist_pairs, axis=0), dtype=torch.long, device=device) if ext_dist_pairs else None
        dr_t = torch.as_tensor(np.concatenate(ext_dist_rests, axis=0), dtype=torch.float32, device=device) if ext_dist_rests else None
        ds_t = torch.as_tensor(np.concatenate(ext_dist_stiff, axis=0), dtype=torch.float32, device=device) if ext_dist_stiff else None
        db_t = torch.as_tensor(np.concatenate(ext_dist_brk, axis=0), dtype=torch.float32, device=device) if ext_dist_brk else None
        base_en = solver.energy.base if isinstance(solver.energy, StitchEnergy) else solver.energy
        solver.energy = ExtendedConstraintEnergy(
            base_en, compiled.stitch_indices, compiled.stitch_ratios, compiled.stitch_stiffness,
            compiled.attachment_ids, compiled.attachment_stiffness,
            break_distances=compiled.stitch_break_distances, active_weights=compiled.initial_stitch_weights,
            attachment_weights=compiled.initial_attachment_weights, attachment_damping=compiled.attachment_damping,
            vertex_mass=solver.model.vertex_mass, dt=float(solver.model.config.dt),
            dist_pairs=dp_t, dist_rest_lengths=dr_t, dist_stiffness=ds_t, dist_break_distances=db_t,
            pressure_entries=ext_pressure_entries,
        )

    cloth_plasticity = build_plasticity_state(
        solver.model, sources_meta, [len(f) for f in face_list], None, None, device
    )
    if cloth_plasticity is not None and plastic_hinge_count > 0 and isinstance(solver.energy, ExtendedConstraintEnergy):
        cloth_plasticity.hinge_pairs_ref = solver.energy.dist_pairs
        cloth_plasticity.hinge_rest_ref = solver.energy.dist_rest_lengths
        cloth_plasticity.hinge_offset = plastic_hinge_offset
        cloth_plasticity.hinge_count = plastic_hinge_count
        cloth_plasticity.hinge_init_rest = solver.energy.dist_rest_lengths[plastic_hinge_offset:plastic_hinge_offset + plastic_hinge_count].contiguous().clone()

    face_counts = [len(f) for f in face_list]
    tb = _build_cloth_tearing_buffers(
        sources_meta, face_list, faces_np, rest_t, solver,
        presplit_bond_faces_np, presplit_bond_thresh_np, device,
    )

    source_start_frames: list[tuple[int, int, int]] = []
    for i, src in enumerate(sources_meta):
        sf = int(src.get("start_frame", -10**9))
        source_start_frames.append((offsets[i], offsets[i] + vertex_counts[i], sf))

    return SubSolverState(
        kind="cloth",
        solver=solver,
        constraints=compiled,
        rest_positions_m=rest_t,
        init_positions_m=pos_t,
        init_velocity_m=vel_t,
        state=State(positions=pos_t.clone(), velocity=vel_t.clone()),
        body_prev_m=body_verts_t.clone(),
        vertex_counts=vertex_counts,
        custom_attach_prev_m=(
            compiled.custom_target_init_m.clone()
            if compiled.custom_target_init_m is not None
            else torch.empty((0, 3), dtype=torch.float32, device=device)
        ),
        cloth_counts=list(vertex_counts),
        plasticity=cloth_plasticity,
        enable_tearing=tb["enable_tearing"],
        tear_mode=tb["tear_mode"],
        tear_threshold=tb["tear_threshold"],
        has_erosion=tb["has_erosion"],
        has_presplit=tb["has_presplit"],
        has_dynamic_split=tb["has_dynamic_split"],
        erode_face_thresholds=tb["erode_face_thresholds"],
        dynamic_split_source_thresholds=tb["dynamic_split_source_thresholds"],
        torn=False,
        init_faces_np=faces_np.copy(),
        curr_faces_np=faces_np.copy(),
        init_cloth_counts=list(vertex_counts),
        init_cloth_face_counts=list(face_counts),
        cloth_face_counts=face_counts,
        init_face_area=tb["init_face_area"],
        init_bending_weight=tb["init_bending_weight"],
        erode_faces_t=tb["erode_faces_t"],
        erode_rest_edge_lens=tb["erode_rest_edge_lens"],
        erode_face_active=tb["erode_face_active"],
        erode_hinge_faces=tb["erode_hinge_faces"],
        presplit_bond_faces=tb["presplit_bond_faces"],
        presplit_bond_thresholds=tb["presplit_bond_thresholds"],
        presplit_rest_centroid_dist=tb["presplit_rest_centroid_dist"],
        presplit_bond_offset=presplit_bond_offset,
        init_pinned_np=compiled.pinned_mask.detach().cpu().numpy().copy(),
        curr_pinned_np=compiled.pinned_mask.detach().cpu().numpy().copy(),
        cloth_material=material,
        physics_cfg=physics_cfg,
        solver_cfg=solver_cfg,
        network=network,
        body_faces_t=body_faces_t,
        source_start_frames=source_start_frames,
        base_pinned_mask=compiled.pinned_mask.clone(),
    )


def _build_tet_domain(
    sources_meta, constraints_meta, arrays,
    body_verts_np, body_faces_np, body_verts_t, body_faces_t,
    physics_cfg, solver_cfg, network, scene_scale, device,
    collider_sign_mode: str = "auto",
) -> SubSolverState:
    rest_list, pos_list, vel_list, tet_list = [], [], [], []
    t_dens_chunks, t_stiff_chunks = [], []
    vertex_counts: list[int] = []
    offsets: list[int] = []
    v_offset = 0
    base_e = max(float(sources_meta[0].get("material", {}).get("young_modulus", 100000.0)), 1e-6)

    for i, src in enumerate(sources_meta):
        pos = arrays[f"tet_{i}_positions"] * scene_scale
        rest = arrays.get(f"tet_{i}_rest", arrays[f"tet_{i}_positions"]) * scene_scale
        vel = arrays.get(f"tet_{i}_velocity", np.zeros_like(pos)) * scene_scale
        raw_tets = arrays[f"tet_{i}_tets"].astype(np.int64)
        if len(raw_tets) > 0:
            tmax = int(raw_tets.max())
            tmin = int(raw_tets.min())
            if tmin < 0 or tmax >= len(pos):
                raise ValueError(
                    f"Tet source {i} has out-of-bounds tet_indices [{tmin}..{tmax}] for mesh with "
                    f"{len(pos)} vertices (note: separate_mesh / bake_instanced_geometry strip interior tet vertices; "
                    f"use transform_points inside a for_each loop over scattered point transforms instead)."
                )
        mat_i = src.get("material", {})
        dens_i = float(mat_i.get("density", 1000.0))
        e_i = float(mat_i.get("young_modulus", base_e))
        d_arr = np.full(len(raw_tets), dens_i, dtype=np.float32)
        s_arr = np.full(len(raw_tets), max(e_i / base_e, 1e-6), dtype=np.float32)
        tmw = arrays.get(f"tet_{i}_mass_weights")
        if tmw is not None and len(tmw) == len(pos) and len(raw_tets) > 0:
            d_arr *= np.clip(tmw[raw_tets].mean(axis=1).astype(np.float32), 1e-3, 1e4)
        tsw = arrays.get(f"tet_{i}_stiffness_weights")
        if tsw is not None and len(tsw) == len(pos) and len(raw_tets) > 0:
            s_arr *= np.clip(tsw[raw_tets].mean(axis=1).astype(np.float32), 1e-3, 1e4)
        t_dens_chunks.append(d_arr)
        t_stiff_chunks.append(s_arr)
        tets = raw_tets + v_offset
        rest_list.append(rest)
        pos_list.append(pos)
        vel_list.append(vel)
        tet_list.append(tets)
        vertex_counts.append(len(pos))
        offsets.append(v_offset)
        v_offset += len(pos)

    rest_np = np.concatenate(rest_list, axis=0)
    pos_np = np.concatenate(pos_list, axis=0)
    vel_np = np.concatenate(vel_list, axis=0)
    tets_np = np.concatenate(tet_list, axis=0)
    t_dens_t = torch.as_tensor(np.concatenate(t_dens_chunks, axis=0), dtype=torch.float32, device=device)
    t_stiff_t = torch.as_tensor(np.concatenate(t_stiff_chunks, axis=0), dtype=torch.float32, device=device)

    mat_d = sources_meta[0].get("material", {})
    tet_mat = TetMaterial(
        density=float(mat_d.get("density", 1000.0)),
        young_modulus=float(mat_d.get("young_modulus", 100000.0)),
        poisson_ratio=float(mat_d.get("poisson_ratio", 0.4)),
        friction=float(mat_d.get("friction", 0.6)),
        cloth_friction=mat_d.get("cloth_friction", None),
    )

    pin_lists, attach_specs, stitch_specs, glue_specs = _collect_domain_constraints(
        "tet", constraints_meta, arrays, pos_list, offsets, scene_scale, elem_list=tet_list,
    )
    compiled = compile_constraints(
        len(pos_np), pos_np, body_verts_np, body_faces_np,
        pin_lists, attach_specs, stitch_specs, glue_specs, device,
    )

    rest_t = torch.as_tensor(rest_np, dtype=torch.float32, device=device)
    pos_t = torch.as_tensor(pos_np, dtype=torch.float32, device=device)
    vel_t = torch.as_tensor(vel_np, dtype=torch.float32, device=device)
    tets_t = torch.as_tensor(tets_np, dtype=torch.long, device=device)

    builder = TetModelBuilder(
        rest_t, tets_t, pinned=compiled.pinned_mask,
        tet_density=t_dens_t, tet_stiffness_scale=t_stiff_t,
    )
    model = builder.build(material=tet_mat, config=physics_cfg, filter_rings=solver_cfg.filter_rings)

    body_q = make_body_query(body_verts_np, body_faces_np, body_faces_t, collider_sign_mode)
    solver = BifrostNeDOSolver(
        model, network, body_faces_t,
        config=solver_cfg,
        prescribe_pins=compiled.prescribe_pins,
        body_query=body_q,
        pin_indices=compiled.pin_indices,
    )
    if len(compiled.stitch_indices) > 0 or len(compiled.attachment_ids) > 0:
        solver.energy = BreakableStitchEnergy(
            solver.energy,
            compiled.stitch_indices,
            compiled.stitch_ratios,
            compiled.stitch_stiffness,
            compiled.attachment_ids,
            compiled.attachment_stiffness,
            break_distances=compiled.stitch_break_distances,
            active_weights=compiled.initial_stitch_weights,
            attachment_weights=compiled.initial_attachment_weights,
            attachment_damping=compiled.attachment_damping,
            vertex_mass=solver.model.vertex_mass,
            dt=float(solver.model.config.dt),
        )

    tet_surf_gather, tet_surf_faces, tet_out_counts, tet_surf_face_counts = _build_tet_surface_extractor(
        sources_meta, vertex_counts, offsets, model, device, cloth_vertex_count=0,
    )
    tet_plasticity = build_plasticity_state(
        solver.model, None, None, sources_meta, [len(t) for t in tet_list], device
    )

    source_start_frames: list[tuple[int, int, int]] = []
    for i, src in enumerate(sources_meta):
        sf = int(src.get("start_frame", -10**9))
        source_start_frames.append((offsets[i], offsets[i] + vertex_counts[i], sf))

    return SubSolverState(
        kind="tet",
        solver=solver,
        constraints=compiled,
        rest_positions_m=rest_t,
        init_positions_m=pos_t,
        init_velocity_m=vel_t,
        state=State(positions=pos_t.clone(), velocity=vel_t.clone()),
        body_prev_m=body_verts_t.clone(),
        vertex_counts=vertex_counts,
        custom_attach_prev_m=(
            compiled.custom_target_init_m.clone()
            if compiled.custom_target_init_m is not None
            else torch.empty((0, 3), dtype=torch.float32, device=device)
        ),
        source_start_frames=source_start_frames,
        base_pinned_mask=compiled.pinned_mask.clone(),
        tet_surface_gather_idx=tet_surf_gather,
        tet_surface_faces_np=tet_surf_faces,
        tet_out_counts=tet_out_counts,
        tet_surface_face_counts=tet_surf_face_counts,
        plasticity=tet_plasticity,
    )


def _collect_domain_constraints(domain, constraints_meta, arrays, rest_list, offsets, scene_scale, elem_list=None):
    pin_lists: list[np.ndarray] = []
    attach_specs: list[dict] = []
    stitch_specs: list[dict] = []
    glue_specs: list[dict] = []

    for ci, c in enumerate(constraints_meta):
        if c.get("domain", "cloth") != domain or not c.get("enable", True):
            continue
        ctype = c.get("type", "")
        src_idx = int(c.get("source_index", 0))
        base_off = offsets[src_idx] if 0 <= src_idx < len(offsets) else 0

        w_key = f"constraint_{ci}_weights"
        w_arr = arrays.get(w_key)

        if ctype == "pin":
            idx = arrays.get(f"constraint_{ci}_indices")
            if idx is not None and len(idx) > 0:
                if w_arr is not None and len(w_arr) > 0 and 0 <= src_idx < len(rest_list):
                    # Animated/releasable pin -> high-stiffness self-anchor attachment inside CUDA Graph
                    local_idx = idx.astype(np.int64)
                    valid_l = (local_idx >= 0) & (local_idx < len(rest_list[src_idx]))
                    local_idx = local_idx[valid_l]
                    if len(local_idx) > 0:
                        anchor_pts = rest_list[src_idx][local_idx]
                        n_p = len(anchor_pts)
                        tri_v = np.empty((n_p * 3, 3), dtype=np.float32)
                        tri_v[0::3] = anchor_pts
                        tri_v[1::3] = anchor_pts + np.array([1e-3, 0.0, 0.0], dtype=np.float32)
                        tri_v[2::3] = anchor_pts + np.array([0.0, 1e-3, 0.0], dtype=np.float32)
                        tri_f = np.arange(n_p * 3, dtype=np.int64).reshape(n_p, 3)
                        attach_specs.append({
                            "vertex_ids": local_idx + base_off,
                            "local_vertex_ids": local_idx,
                            "src_num_verts": len(rest_list[src_idx]),
                            "max_distance": 0.0,
                            "stiffness": 500.0,
                            "target_key": f"pin_anchor_{ci}",
                            "target_positions": tri_v,
                            "target_faces": tri_f,
                            "weight_key": w_key,
                            "weights": w_arr,
                        })
                else:
                    pin_lists.append(idx.astype(np.int64) + base_off)
        elif ctype == "attach":
            idx = arrays.get(f"constraint_{ci}_indices")
            b_mode = str(c.get("binding_mode", "Closest Surface"))
            max_dist_m = float(c.get("max_distance", 0.0)) * scene_scale
            if (idx is None or len(idx) == 0) and (max_dist_m > 0.0 or b_mode == "Match Vertex (Goal)") and 0 <= src_idx < len(rest_list):
                idx = np.arange(len(rest_list[src_idx]), dtype=np.int64)
            if idx is not None and len(idx) > 0:
                local_idx = idx.astype(np.int64)
                spec: dict[str, Any] = {
                    "vertex_ids": local_idx + base_off,
                    "local_vertex_ids": local_idx,
                    "src_num_verts": len(rest_list[src_idx]) if 0 <= src_idx < len(rest_list) else 0,
                    "binding_mode": b_mode,
                    "max_distance": max_dist_m,
                    "stiffness": float(c.get("stiffness", 1000.0)),
                    "damping_ratio": float(c.get("damping_ratio", 0.0)),
                    "weight_key": w_key if w_arr is not None else "",
                    "weights": w_arr,
                }
                t_key = f"constraint_{ci}_target_positions"
                t_pos = arrays.get(t_key)
                t_faces = arrays.get(f"constraint_{ci}_target_faces")
                if t_pos is not None and len(t_pos) > 0 and (b_mode == "Match Vertex (Goal)" or (t_faces is not None and len(t_faces) > 0)):
                    spec["target_key"] = t_key
                    spec["target_positions"] = t_pos * scene_scale
                    if t_faces is not None and len(t_faces) > 0:
                        spec["target_faces"] = t_faces.astype(np.int64)
                attach_specs.append(spec)
        elif ctype == "stitch":
            smode = str(c.get("binding_mode", "Manual Indices"))
            if smode == "Auto Proximity":
                sel_idx = arrays.get(f"constraint_{ci}_indices")
                if sel_idx is not None and len(sel_idx) > 0:
                    chosen = sorted({int(x) for x in sel_idx.ravel() if 0 <= int(x) < len(rest_list)})
                else:
                    chosen = []
                if rest_list:
                    if chosen:
                        sel_pos = [rest_list[k] for k in chosen]
                        sel_off = [offsets[k] for k in chosen]
                        sel_el = [elem_list[k] for k in chosen] if (elem_list and len(elem_list) == len(rest_list)) else None
                    else:
                        sel_pos = list(rest_list)
                        sel_off = list(offsets)
                        sel_el = list(elem_list) if elem_list else None
                    glue_specs.append({
                        "auto_all": True,
                        "pos_list": sel_pos,
                        "offsets": sel_off,
                        "elem_list": sel_el,
                        "max_distance": float(c.get("max_distance", 1.0)) * scene_scale,
                        "stiffness": float(c.get("stiffness", 1000.0)),
                        "break_distance": float(c.get("break_distance", 0.0)) * scene_scale,
                        "weight_key": w_key if w_arr is not None else "",
                        "weights": w_arr,
                    })
            else:
                idx = arrays.get(f"constraint_{ci}_indices")
                rat = arrays.get(f"constraint_{ci}_ratios")
                if idx is not None and len(idx) > 0:
                    stitch_specs.append({
                        "indices": idx.astype(np.int64) + base_off,
                        "ratios": rat,
                        "stiffness": float(c.get("stiffness", 1000.0)),
                        "break_distance": float(c.get("break_distance", 0.0)) * scene_scale,
                        "weight_key": w_key if w_arr is not None else "",
                        "weights": w_arr,
                    })
        elif ctype == "glue":
            gmode = str(c.get("binding_mode", "Source Pair (A <-> B)"))
            sa = int(c.get("source_index_a", 0))
            sb = int(c.get("source_index_b", min(1, len(rest_list) - 1)))
            # Optional explicit list of source indices matched from nedo_glue_constraint.geometry fan-in
            sel_idx = arrays.get(f"constraint_{ci}_indices")
            if sel_idx is not None and len(sel_idx) > 0:
                chosen = sorted({int(x) for x in sel_idx.ravel() if 0 <= int(x) < len(rest_list)})
            else:
                chosen = []
            if chosen or gmode == "All Sources (Auto)" or sa < 0 or sb < 0:
                if rest_list:
                    if chosen:
                        sel_pos = [rest_list[k] for k in chosen]
                        sel_off = [offsets[k] for k in chosen]
                        sel_el = [elem_list[k] for k in chosen] if (elem_list and len(elem_list) == len(rest_list)) else None
                    else:
                        sel_pos = list(rest_list)
                        sel_off = list(offsets)
                        sel_el = list(elem_list) if elem_list else None
                    glue_specs.append({
                        "auto_all": True,
                        "pos_list": sel_pos,
                        "offsets": sel_off,
                        "elem_list": sel_el,
                        "max_distance": float(c.get("max_distance", 1.0)) * scene_scale,
                        "stiffness": float(c.get("stiffness", 5000.0)),
                        "break_distance": float(c.get("break_distance", 0.0)) * scene_scale,
                        "weight_key": w_key if w_arr is not None else "",
                        "weights": w_arr,
                    })
            elif 0 <= sa < len(rest_list) and 0 <= sb < len(rest_list):
                glue_specs.append({
                    "source_index_a": sa,
                    "source_index_b": sb,
                    "positions_a": rest_list[sa],
                    "offset_a": offsets[sa],
                    "positions_b": rest_list[sb],
                    "offset_b": offsets[sb],
                    "max_distance": float(c.get("max_distance", 1.0)) * scene_scale,
                    "stiffness": float(c.get("stiffness", 5000.0)),
                    "break_distance": float(c.get("break_distance", 0.0)) * scene_scale,
                    "weight_key": w_key if w_arr is not None else "",
                    "weights": w_arr,
                })

    return pin_lists, attach_specs, stitch_specs, glue_specs
