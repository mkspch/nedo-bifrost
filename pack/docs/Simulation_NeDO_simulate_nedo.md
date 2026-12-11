# `simulate_nedo`

Runs the **NeDO (Neural Deformable Optimizer)** GPU physics solver for cloth, stitched garment panels, and tetrahedral volumetric soft bodies (including coupled cloth + soft-body hybrid scenes).

Connect one or more sources (`make_nedo_cloth`, `make_nedo_tet`), colliders (`make_nedo_collider` or native `Simulation::Common::collider`), optional Bifrost influences, constraints (`nedo_pin_constraint`, `nedo_attach_constraint`, `nedo_stitch_constraint`, `nedo_glue_constraint`), and a `nedo_solver_settings` node.

> **Tips:**
> - Set Maya's Time Slider playback speed to **Play every frame** for accurate sequential simulation.
> - Use `make_nedo_cloth` / `make_nedo_tet` **Material** sliders and **Weight Maps** (or `Simulation::Common::vary_source_property`) for per-vertex material variation, and animate `weights` on constraint nodes to release pins, detach anchors, or unzip stitches dynamically inside CUDA Graph.
> - Use the top Maya **`NeDO`** menu to check GPU worker status or restart the GPU worker without restarting Maya.
> - Feed `cloth_mesh` or `tet_mesh` directly into Bifrost's native `file_cache` node to bake simulations to disk.

## Inputs

### `sources`

One or more cloth or soft-body source objects created by `make_nedo_cloth` or `make_nedo_tet`. Supports fan-in (connect multiple source nodes directly).

### `colliders`

One or more collision obstacle objects created by `make_nedo_collider`, native `Simulation::Common::collider`, or raw polygon meshes. Supports fan-in. Animated/deforming meshes are linearly interpolated across substeps automatically.

### `influences`

Optional native Bifrost influence nodes (such as `wind_influence`, `drag_influence`, `turbulence_influence`, `gravity_influence`). Supports fan-in.

### `constraints`

Optional constraint objects created by `nedo_pin_constraint`, `nedo_attach_constraint`, `nedo_stitch_constraint`, or `nedo_glue_constraint`. Supports fan-in.

### `settings`

A `nedo_solver_settings` object controlling global solver parameters such as substeps, iterations, gravity, damping, collisions, intersection prevention, and memory caching.

## Outputs

### `cloth_mesh`

An array of simulated polygon meshes corresponding to all active cloth sources, in connection order. Use `get_from_array` (or connect directly to `output` / `file_cache`) to display or bake.

### `tet_mesh`

An array of simulated volumetric meshes corresponding to all active tetrahedral soft-body sources, in connection order.

### `diagnostic_geo`

Optional diagnostic geometry emitted by the solver for debugging.
