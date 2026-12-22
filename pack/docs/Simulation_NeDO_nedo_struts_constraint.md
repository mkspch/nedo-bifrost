# `nedo_struts_constraint`

Automatically generates internal structural support struts across the interior of a closed cloth mesh (similar to Houdini Vellum Struts), turning hollow shells into lightweight, squishy soft bodies without tetrahedral meshing.

Enable `nedo_solver_settings -> Diagnostics -> Constraint Tension` to inspect the generated internal struts as live colored strands in Viewport 2.0.

## Inputs

### `geometry`

Optional visual reference to the closed cloth mesh to brace with internal struts. Automatically resolves `target_domain` and `source_index`.

### `enable`

Enables or disables this struts constraint.

### `strut_count`

Target number of internal cross-mesh struts generated along inward vertex normals on the start frame (default `256`). Higher counts produce firmer, more uniform structural support.

### `stiffness`

Axial stiffness of the internal struts (default `10.0`). Typical cloth range: `1 - 5` (soft plush cushion), `8 - 25` (bouncy squishy ball), `40 - 100` (firm rubber).

### `max_distance`

Optional maximum strut length in **scene units (cm in Maya)** (`0.0` = auto-detect from mesh bounding box).

### `break_distance`

Stretch threshold in **scene units (cm in Maya)** above which an internal strut permanently snaps (`0.0` = unbreakable). Useful for crushable cans or collapsible packaging.

### `target_domain`

Solver domain (`cloth` or `tet`). Automatically resolved when `geometry` is connected.

### `source_index`

0-based source index within the target domain. Automatically resolved when `geometry` is connected.

## Outputs

### `constraint`

The packaged NeDO struts constraint array. Connect directly to `simulate_nedo.constraints`.
