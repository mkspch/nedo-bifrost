# `simulate_nedo`

Runs the **NeDO (Neural Deformable Optimizer)** GPU physics solver for cloth, stitched garment panels, and tetrahedral volumetric soft bodies (including coupled cloth + soft-body hybrid scenes).

Connect one or more sources (`make_nedo_cloth`, `make_nedo_tet`, `make_nedo_strand`), colliders (`make_nedo_collider` or native `Simulation::Common::collider`), optional Bifrost influences, constraints (`nedo_pin_constraint`, `nedo_attach_constraint`, `nedo_stitch_constraint`, `nedo_glue_constraint`, `nedo_pressure_constraint`, `nedo_distance_constraint`, `nedo_struts_constraint`), and a `nedo_solver_settings` node.

> **Tips:**
> - Set Maya's Time Slider playback speed to **Play every frame** for accurate sequential simulation.
> - Use `make_nedo_cloth` / `make_nedo_tet` **Material** sliders and **Weight Maps** (or `Simulation::Common::vary_source_property`) for per-vertex material variation, and animate `weights` on constraint nodes to release pins, detach anchors, or unzip stitches dynamically inside CUDA Graph.
> - Use the top Maya **`NeDO`** menu to check GPU worker status or restart the GPU worker without restarting Maya.
> - Feed `cloth_mesh` or `tet_mesh` directly into Bifrost's native `file_cache` node to bake simulations to disk.

## Inputs

### `sources`

One or more cloth, soft-body, or strand source objects created by `make_nedo_cloth`, `make_nedo_tet`, or `make_nedo_strand`. Supports fan-in (connect multiple source nodes directly).

### `colliders`

One or more collision obstacle objects created by `make_nedo_collider`, native `Simulation::Common::collider`, or raw polygon meshes. Supports fan-in. Animated/deforming meshes are linearly interpolated across substeps automatically.

### `influences`

Optional native Bifrost influence nodes (such as `wind_influence`, `drag_influence`, `turbulence_influence`, `gravity_influence`). Supports fan-in.

### `constraints`

Optional constraint objects created by `nedo_pin_constraint`, `nedo_attach_constraint`, `nedo_stitch_constraint`, `nedo_glue_constraint`, `nedo_pressure_constraint`, `nedo_distance_constraint`, or `nedo_struts_constraint`. Supports fan-in.

### `settings`

A `nedo_solver_settings` object controlling global solver parameters such as substeps, iterations, gravity, damping, collisions, intersection prevention, and memory caching.

## Outputs

### `cloth_mesh`

An array of simulated polygon meshes corresponding to all active cloth sources, in connection order. Use `get_from_array` (or connect directly to `output` / `file_cache`) to display or bake.

### `tet_mesh`

An array of simulated volumetric meshes corresponding to all active tetrahedral soft-body sources, in connection order.

### `strand_geo`

An array of simulated Bifrost `strands` corresponding to all active `make_nedo_strand` sources (hair, cables, ropes), reconstructed directly from the solved ribbon or tube vertices. Connect to `output` or a Bifrost `terminal` node to render natively in Viewport 2.0.

### `diagnostic_geo`

Diagnostic output array emitted by the solver:
- **Visual Surface Heatmap (`nedo_solver_settings -> Diagnostics -> diagnostic_display != Off`):** Outputs the simulated cloth/tet meshes shaded with a smooth **Blue -> Cyan -> Green -> Yellow -> Red** heatmap (`Strain / Stretch`, `Contact Force`, `Bending / Creases`, `Constraint Tension`, or `Velocity / Speed`). Connect directly to `output` or a Bifrost **`terminal`** node's **`diagnostic`** (`D`) port to inspect live in Viewport 2.0. The corresponding per-vertex float property (`nedo_strain`, `nedo_contact_force`, `nedo_bending`, `nedo_constraint_tension`, or `nedo_speed`) is also written onto `cloth_mesh` / `tet_mesh` for use with Bifrost's **`point_scope`**.
- **Scalar Timing & Energy Metrics (`nedo_metrics` sub-object + top-level properties on `diagnostic_geo[0]`):** View directly inside Bifrost's **Data Browser** under `diagnostic_geo -> #0 -> nedo_metrics` (`step_ms`, `fps`, `cached_hit`, plus `energy_total`, `energy_elastic`, `energy_bending`, `energy_contact`, `energy_stitch` when `compute_energy` is enabled), or read with `get_from_array (0)` -> `get_property` (`nedo_step_ms`, `nedo_fps`, `nedo_energy_total`, etc.).
