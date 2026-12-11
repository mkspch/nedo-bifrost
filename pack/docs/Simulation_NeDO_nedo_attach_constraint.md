# `nedo_attach_constraint`

Softly attaches selected vertices of a cloth or soft-body mesh to their closest points on an animated `target_geometry` (or to their start-frame positions if no target is connected) using spring energy.

Unlike `nedo_pin_constraint` (which overrides positions rigidly), `nedo_attach_constraint` allows elastic compliance controlled by `stiffness`.

> **Tip — Dynamic Detach / Falloff:** Connect an animated `array<float>` (`0.0` to `1.0`) into **`Weight Maps -> weights`** to soften or detach vertices procedurally every frame inside CUDA Graph.

## Inputs

### `enable`

Enables or disables this attachment constraint.

### `binding_mode`

Controls how source vertices bind to `target_geometry`:

- **`Closest Surface`** *(default)* — On `start_frame`, each vertex binds to its closest triangle (barycentric coordinates + local offset) on `target_geometry` (or collider if no target is wired). Ideal for attaching cloth to character bodies or clamps.
- **`Match Vertex (Goal)`** — 1:1 Maya nCloth *Input Mesh Attract* / Vellum *Pin to Target* mode: vertex `i` tracks vertex `i` of an animated `target_geometry` mesh directly! Leave `vertex_indices` empty to track the entire mesh, and animate `Weight Maps -> weights` (`1.0 → 0.0`) to smoothly hand off from hand-keyframed animation into full NeDO physics.

### `vertex_indices`

Array of 0-based vertex indices on the simulated mesh to attach.

### `target_geometry`

Optional animated polygon mesh to attach vertices to. On the start frame, each vertex binds to its closest triangle (barycentric coordinates) on `target_geometry` and follows it smoothly as the target moves or deforms. Leave empty to attach to start-frame world positions.

### `stiffness`

Spring stiffness pulling the attached vertices toward their target positions (default `1000.0`). Higher values (`5000 - 50000`) create tighter, near-rigid tracking.

### `damping_ratio`

Mass-normalized relative-velocity damping ratio (Kelvin-Voigt / Vellum-style damping, default `0.0`). Damps motion **relative to the moving target** (`v_sim - v_goal`) inside CUDA Graph without causing moving targets to lag:
- `0.0` — Undamped spring (default, backward compatible).
- `0.5` — Light bounce, settles quickly.
- `1.0` — **Critically damped**: fastest convergence to the target with **zero overshoot**.
- `1.2 – 2.0` — Overdamped, silky ease-in glide into the goal.

### `max_distance`

Maximum search radius (in scene units) when binding vertices to `target_geometry`. `0.0` means unlimited search distance.

### `weights`

Optional animated per-vertex weight array (`array<float>`, matching `vertex_indices` length or full mesh vertex count) multiplying `stiffness` every frame inside CUDA Graph. Animate from `1.0` to `0.0` (e.g. with a Bifrost field or animated distance volume) to dynamically detach or soften attachments mid-simulation.

### `target_domain`

Which simulation domain this constraint applies to: **`cloth`** (default) or **`tet`**.

### `source_index`

0-based index of the source mesh within the chosen domain. Leave at `0` for single-source scenes.

## Outputs

### `constraint`

The packaged constraint array. Connect directly to `simulate_nedo.constraints`.
