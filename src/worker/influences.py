"""Bifrost Influence & CUDA-Graph bridge for NeDO Solver.

Subclasses upstream `nedo.solver.Solver` and `nedo.solver.graph.IterationGraph` so:
1. Per-vertex external accelerations & drags from Bifrost `Simulation::Influence::*`
   use fixed-address persistent GPU buffers that work **inside CUDA Graph capture**
   (updated in-place via `.copy_()` with zero graph re-capture).
2. `BreakableStitchEnergy` and its fixed-address `active_weights` GPU tensor are
   preserved inside CUDA Graph capture (upstream `IterationGraph` strips it back to
   plain `StitchEnergy`), giving a 3-5x speedup on wind/turbulence & breakable-seam scenes.
"""
from __future__ import annotations

import torch
import warp as wp

from .win_compat import install_triton_fallback_if_needed

install_triton_fallback_if_needed()

from nedo.energy import scalar_terms
from nedo.solver.graph import IterationGraph
from nedo.solver.solver import Solver, _INIT_MODES
from nedo.state import Control, State
from nedo.warp_utils import from_torch, warp_stream

from .constraints import BreakableStitchEnergy, ExtendedConstraintEnergy


@wp.kernel(enable_backward=False)
def _predict_step_with_influences(
    positions: wp.array[wp.vec3],
    velocity: wp.array[wp.vec3],
    previous_velocity: wp.array[wp.vec3],
    ext_accel: wp.array[wp.vec3],
    ext_drag: wp.array[float],
    base_damping_rate: float,
    dt: float,
    gravity_step: float,
    mode: int,
    inertial: wp.array[wp.vec3],
    target: wp.array[wp.vec3],
):
    i = wp.tid()
    v = velocity[i]
    total_damp = wp.max(0.0, base_damping_rate + ext_drag[i])
    vel_scale = dt * wp.exp(-total_damp * dt)
    inert = positions[i] + vel_scale * v + (dt * dt) * ext_accel[i]
    inertial[i] = inert
    if mode == 0 or gravity_step == 0.0:
        target[i] = inert
    elif mode == 2:
        target[i] = wp.vec3(inert[0], inert[1] - gravity_step, inert[2])
    else:
        dy = wp.clamp((previous_velocity[i][1] - v[1]) * dt, 0.0, gravity_step)
        target[i] = wp.vec3(inert[0], inert[1] - dy, inert[2])


class BifrostIterationGraph(IterationGraph):
    """IterationGraph subclass preserving BreakableStitchEnergy, active_weights & Kelvin-Voigt damping on GPU."""

    def _init_state(self, solver, state, control):
        super()._init_state(solver, state, control)
        if isinstance(solver.energy, ExtendedConstraintEnergy):
            base_ext = solver.energy
            targets = control.attachment_targets
            if targets is None:
                targets = base_ext.targets
            prev_t = getattr(control, "prev_attachment_targets", None)
            if prev_t is None:
                prev_t = targets
            self.energy = ExtendedConstraintEnergy(
                base_ext.base,
                base_ext.indices,
                base_ext.ratios,
                base_ext.stiffness,
                base_ext.attachment_ids,
                base_ext.attachment_stiffness,
                break_distances=base_ext.break_distances,
                active_weights=base_ext.active_weights,
                attachment_weights=base_ext.attachment_weights,
                attachment_damping=base_ext.attachment_damping,
                vertex_mass=base_ext.vertex_mass,
                dt=base_ext.dt,
                dist_pairs=base_ext.dist_pairs,
                dist_rest_lengths=base_ext.dist_rest_lengths,
                dist_stiffness=base_ext.dist_stiffness,
                dist_break_distances=base_ext.dist_break_distances,
                dist_weights=base_ext.dist_weights,
                pressure_entries=base_ext.pressure_entries,
            )
            self.energy.targets = None if targets is None else targets.clone()
            self.energy.prev_targets = None if prev_t is None else prev_t.clone()
        elif isinstance(solver.energy, BreakableStitchEnergy):
            base_stitch = solver.energy
            targets = control.attachment_targets
            if targets is None:
                targets = base_stitch.targets
            prev_t = getattr(control, "prev_attachment_targets", None)
            if prev_t is None:
                prev_t = targets
            self.energy = BreakableStitchEnergy(
                base_stitch.base,
                base_stitch.indices,
                base_stitch.ratios,
                base_stitch.stiffness,
                base_stitch.attachment_ids,
                base_stitch.attachment_stiffness,
                break_distances=base_stitch.break_distances,
                active_weights=base_stitch.active_weights,
                attachment_weights=base_stitch.attachment_weights,
                attachment_damping=base_stitch.attachment_damping,
                vertex_mass=base_stitch.vertex_mass,
                dt=base_stitch.dt,
            )
            self.energy.targets = None if targets is None else targets.clone()
            self.energy.prev_targets = None if prev_t is None else prev_t.clone()

    def load_controls(self, control):
        super().load_controls(control)
        if isinstance(self.energy, BreakableStitchEnergy) and self.energy.prev_targets is not None:
            prev_t = getattr(control, "prev_attachment_targets", None)
            if prev_t is None:
                prev_t = control.attachment_targets
            if prev_t is None:
                prev_t = self.solver.energy.targets
            if prev_t is not None and prev_t.shape == self.energy.prev_targets.shape:
                self.energy.prev_targets.copy_(prev_t)


class BifrostNeDOSolver(Solver):
    """Solver extension supporting CUDA-Graph-compatible Bifrost influences & breakable seams."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        n_verts = len(self.model.rest)
        dev = self.model.rest.device
        self._ext_accel_buf = torch.zeros((n_verts, 3), dtype=torch.float32, device=dev)
        self._ext_drag_buf = torch.zeros((n_verts,), dtype=torch.float32, device=dev)
        self._ext_accel_wp = from_torch(self._ext_accel_buf, dtype=wp.vec3)
        self._ext_drag_wp = from_torch(self._ext_drag_buf)
        self._use_influence_kernel = False

    def set_influences(
        self,
        ext_accel: torch.Tensor | None,
        ext_drag: torch.Tensor | None,
    ) -> None:
        has_any = ext_accel is not None or ext_drag is not None
        if has_any and not self._use_influence_kernel:
            self._use_influence_kernel = True
            # Re-capture CUDA graph once so predict() uses the fixed-address influence buffers
            self.iteration_graph = None

        if ext_accel is not None and len(ext_accel) == len(self._ext_accel_buf):
            self._ext_accel_buf.copy_(ext_accel)
        elif self._use_influence_kernel:
            self._ext_accel_buf.zero_()

        if ext_drag is not None and len(ext_drag) == len(self._ext_drag_buf):
            self._ext_drag_buf.copy_(ext_drag)
        elif self._use_influence_kernel:
            self._ext_drag_buf.zero_()

    def predict(self, state: State, control: Control, *, inertial_out=None, target_out=None):
        if not self._use_influence_kernel:
            return super().predict(state, control, inertial_out=inertial_out, target_out=target_out)

        dt = self.model.config.dt
        base_damp = float(self.model.config.damping_rate or 0.0)
        mode = _INIT_MODES[self.config.initialization]
        gravity_step = self.model.config.gravity * (dt * dt)
        if inertial_out is None:
            inertial_out = torch.empty_like(state.positions)
        if target_out is None:
            target_out = inertial_out if (mode == 0 or gravity_step == 0.0) else torch.empty_like(state.positions)
        prev_vel = state.velocity if state.previous_velocity is None else state.previous_velocity

        with wp.ScopedStream(warp_stream(state.positions.device), sync_enter=False, sync_exit=False):
            self._launcher.launch(
                _predict_step_with_influences,
                len(state.positions),
                [
                    (state.positions, wp.vec3),
                    (state.velocity, wp.vec3),
                    (prev_vel, wp.vec3),
                    self._ext_accel_wp,
                    self._ext_drag_wp,
                    base_damp,
                    float(dt),
                    float(gravity_step),
                    int(mode),
                    (inertial_out, wp.vec3),
                    (target_out, wp.vec3),
                ],
            )
        if self.has_pins:
            inertial_out[self.pin_indices] = control.pin_targets
            if target_out is not inertial_out:
                target_out[self.pin_indices] = control.pin_targets
        return inertial_out, target_out

    def _step_graph(self, state, control, *, body_stiffness, cloth_stiffness, compute_energy):
        key = (body_stiffness, cloth_stiffness)
        graph = self.iteration_graph
        loaded = False
        while state.iteration < self.config.iterations:
            if graph is None or graph.key != key or not graph.fits(state.collision_snapshot):
                if loaded:
                    graph.store(state)
                graph = BifrostIterationGraph(
                    self, state, control,
                    body_stiffness=body_stiffness,
                    cloth_stiffness=cloth_stiffness,
                )
                self.iteration_graph = graph
                loaded = False
            if not loaded:
                graph.load(state, control)
                loaded = True
            else:
                graph.load_snapshot(state.collision_snapshot)
            state.iteration, refresh = graph.run()
            state.candidate = graph.state.candidate
            if refresh:
                state.collision_snapshot = self.detect(state.candidate)

        materialize = compute_energy or not graph.prepare_in_graph
        graph.store(state, materialize_snapshot=materialize)
        can_reside = graph.prepare_in_graph and graph.fits(state.collision_snapshot)
        terms = {}
        if compute_energy:
            _, terms = self.energy.evaluate(
                state.candidate,
                state.inertial,
                state.positions,
                state.body_contact,
                cloth_pairs=state.collision_snapshot.contacts,
                body_stiffness=body_stiffness,
                cloth_stiffness=cloth_stiffness,
            )
        self.finish(state)
        if can_reside:
            if not materialize:
                state.collision_snapshot = None
            graph.state.positions.copy_(state.positions)
            graph.state.velocity.copy_(state.velocity)
            graph.state.previous_velocity.copy_(state.previous_velocity)
            graph.mark_resident(state)
        return scalar_terms(terms) if compute_energy else {}
