# `nedo_distance_constraint`

Creates spring distance constraints between vertex pairs, either automatically by proximity on connected `geometry` meshes or explicitly from custom Bifrost `strands` (where each strand segment connects its nearest mesh vertices).

Enable `nedo_solver_settings -> Diagnostics -> Constraint Tension` to visualize all active distance springs as live colored strands in Viewport 2.0.

## Inputs

### `geometry`

One or more simulated meshes to bind with distance springs. Supports fan-in. When `strands` is empty, vertex pairs within `max_distance` are linked automatically.

### `strands`

Optional Bifrost `strands` object defining explicit spring connections. Each strand's start and end points snap to their nearest mesh vertices on frame 1.

### `enable`

Enables or disables this distance constraint.

### `max_distance`

Maximum search radius in **scene units (cm in Maya)** used to generate proximity pairs when `strands` is not connected (default `5.0` cm).

### `rest_scale`

Multiplier applied to each spring's start-frame rest length (`1.0` = hold rest distance, `0.7` = contract like bungee cords, `1.3` = expand).

### `stiffness`

Spring stiffness resisting stretch and compression (default `500.0`).

### `break_distance`

Stretch distance threshold in **scene units (cm in Maya)** above which an individual spring permanently snaps (`0.0` = unbreakable).

### `target_domain`

Solver domain (`cloth` or `tet`). Automatically resolved when `geometry` is connected.

### `source_index`

0-based source index within the target domain. Automatically resolved when `geometry` is connected.

## Outputs

### `constraint`

The packaged NeDO distance constraint array. Connect directly to `simulate_nedo.constraints`.
