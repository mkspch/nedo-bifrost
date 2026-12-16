# `nedo_attach_constraint`

Softly attaches selected vertices of a cloth or soft-body mesh to their closest points on an animated `target_geometry` (or to their start-frame positions if no target is connected) using spring energy.

Unlike `nedo_pin_constraint` (which overrides positions rigidly), `nedo_attach_constraint` allows elastic compliance controlled by `stiffness`. Enable `diagnostic_display = Constraint Tension` on `nedo_solver_settings` to visualize live attach spring strands colored by tension in the viewport.

> **Tip (Direct Component Tag Wiring):** Wire your simulated mesh into `geometry` and type a Maya Component Tag name (for example `left_clamp`) into `component_tag`. NeDO automatically resolves `target_domain`, `source_index`, and the tagged vertex indices with no extra `get_component_tag` nodes required.

> **Tip (Dynamic Detach / Falloff):** Connect an animated `array<float>` (`0.0` to `1.0`) into **`Weight Maps -> weights`** to soften or detach vertices procedurally every frame inside CUDA Graph.

## Inputs

### `geometry`

Optional simulated source mesh to attach. Wiring a mesh here makes the graph self-documenting, automatically resolves `target_domain` and `source_index`, and supplies the mesh for `component_tag` lookup.

### `enable`

Enables or disables this attachment constraint.

### `binding_mode`

Controls how source vertices bind to `target_geometry`:

- **`Closest Surface`** *(default)*: On `start_frame`, each vertex binds to its closest triangle (barycentric coordinates + local offset) on `target_geometry` (or collider if no target is wired). Ideal for attaching cloth to character bodies or clamps.
- **`Match Vertex (Goal)`**: 1:1 Maya nCloth *Input Mesh Attract* / Vellum *Pin to Target* mode where vertex `i` tracks vertex `i` of an animated `target_geometry` mesh directly. Leave `vertex_indices` and `component_tag` empty to track the entire mesh, and animate `Weight Maps -> weights` (`1.0 -> 0.0`) to hand off smoothly from keyframed animation into full NeDO physics.

### `component_tag`

Optional Maya Component Tag or Bifrost point tag name (for example `left_clamp` or `point_left_clamp_tag`). Used automatically when `vertex_indices` is empty.

### `vertex_indices`

Optional explicit array of 0-based vertex indices on the simulated mesh to attach. Overrides `component_tag` when non-empty.

### `target_geometry`

Optional animated polygon mesh to attach vertices to. On the start frame, each vertex binds to its closest triangle (barycentric coordinates) on `target_geometry` and follows it smoothly as the target moves or deforms. Leave empty to attach to start-frame world positions.

### `stiffness`

Spring stiffness pulling the attached vertices toward their target positions (default `1000.0`). Higher values (`5000 - 50000`) create tighter, near-rigid tracking.

### `damping_ratio`

Critical velocity damping ratio (`0.0` to `2.0`, default `0.0`) opposing relative velocity between each attached vertex and its moving target. Values around `0.5 - 1.0` smoothly settle `Match Vertex (Goal)` handoffs without elastic overshoot or ringing.

### `max_distance`

Maximum search radius (in scene units) when binding vertices to `target_geometry`. `0.0` means unlimited search distance.

### `weights`

Optional animated per-vertex weight array (`array<float>`, matching `vertex_indices` length or full mesh vertex count) multiplying `stiffness` every frame inside CUDA Graph. Animate from `1.0` to `0.0` (e.g. with a Bifrost field or animated distance volume) to dynamically detach or soften attachments mid-simulation.

### `target_domain`

Which simulation domain this constraint applies to: **`cloth`** (default) or **`tet`**. Automatically detected when `geometry` is wired.

### `source_index`

0-based index of the source mesh within the chosen domain. Automatically detected when `geometry` is wired; leave at `0` for single-source scenes.

## Outputs

### `constraint`

The packaged constraint array. Connect directly to `simulate_nedo.constraints`.
