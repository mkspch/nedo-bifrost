# `nedo_pin_constraint`

Hard-pins selected vertices of a cloth or soft-body mesh so they cannot move freely.

Pins can either lock vertices in place at their start-frame positions, follow an animated `target_geometry` mesh, or follow explicit per-frame `target_positions`.

> **Tip — Dynamic Pin Release:** Connect an animated `array<float>` (`1.0` = pinned, `0.0` = released) into **`Weight Maps -> weights`** to release pinned vertices mid-simulation without breaking CUDA Graph capture.

## Inputs

### `enable`

Enables or disables this pin constraint.

### `vertex_indices`

Array of 0-based vertex indices on the simulated mesh to pin. In Maya, you can create a Component Tag on your mesh, read its indices in Bifrost, and wire them directly here.

### `target_geometry`

Optional animated polygon mesh whose vertex positions drive the pinned vertices each frame. If left empty, vertices are pinned to their start-frame positions (unless `target_positions` is supplied).

### `target_positions`

Optional explicit array of 3D target positions (in scene units, same length as `vertex_indices`) to drive the pinned vertices directly each frame.

### `weights`

Optional animated per-vertex weight array (`array<float>`, matching `vertex_indices` length or full mesh vertex count). `1.0` keeps the vertex pinned; animating a weight to `0.0` dynamically releases the vertex mid-simulation inside CUDA Graph! Leave empty for permanent hard pins.

### `target_domain`

Which simulation domain this constraint applies to: **`cloth`** (default) or **`tet`**.

### `source_index`

0-based index of the source mesh within the chosen domain (for multi-source scenes). Leave at `0` when you have a single cloth or soft-body source.

## Outputs

### `constraint`

The packaged constraint array. Connect directly to `simulate_nedo.constraints`.
