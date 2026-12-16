# `nedo_pin_constraint`

Hard-pins selected vertices of a cloth or soft-body mesh so they cannot move freely.

Pins can lock vertices in place at their start-frame positions, follow an animated `target_geometry` mesh, or follow explicit per-frame `target_positions`.

> **Tip (Direct Component Tag Wiring):** Wire your source mesh into `geometry` and type a Maya Component Tag name (for example `pin_mast`) into `component_tag`. NeDO automatically resolves `target_domain`, `source_index`, and the tagged vertex indices with no extra `get_component_tag` nodes required.

> **Tip (Dynamic Pin Release):** Connect an animated `array<float>` (`1.0` = pinned, `0.0` = released) into **`Weight Maps -> weights`** to release pinned vertices mid-simulation without breaking CUDA Graph capture.

## Inputs

### `geometry`

Optional source mesh to pin. Wiring a mesh here visually shows which object is constrained, automatically resolves `target_domain` and `source_index`, and supplies the mesh for `component_tag` lookup.

### `enable`

Enables or disables this pin constraint.

### `component_tag`

Optional Maya Component Tag or Bifrost point tag name (for example `pin_mast` or `point_pin_mast_tag`). Used automatically when `vertex_indices` is empty.

### `vertex_indices`

Optional explicit array of 0-based vertex indices on the simulated mesh to pin. Overrides `component_tag` when non-empty.

### `target_geometry`

Optional animated polygon mesh whose vertex positions drive the pinned vertices each frame. If left empty, vertices are pinned to their start-frame positions (unless `target_positions` is supplied).

### `target_positions`

Optional explicit array of 3D target positions (in scene units, same length as `vertex_indices`) to drive the pinned vertices directly each frame.

### `weights`

Optional animated per-vertex weight array (`array<float>`, matching `vertex_indices` length or full mesh vertex count). `1.0` keeps the vertex pinned; animating a weight to `0.0` dynamically releases the vertex mid-simulation inside CUDA Graph. Leave empty for permanent hard pins.

### `target_domain`

Which simulation domain this constraint applies to: **`cloth`** (default) or **`tet`**. Automatically detected when `geometry` is wired.

### `source_index`

0-based index of the source mesh within the chosen domain (for multi-source scenes). Automatically detected when `geometry` is wired; leave at `0` for single-source scenes.

## Outputs

### `constraint`

The packaged constraint array. Connect directly to `simulate_nedo.constraints`.
