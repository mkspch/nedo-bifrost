# `nedo_glue_constraint`

Automatically detects nearby vertex pairs across cloth or soft-body pieces on the start frame and glues them together with optional breakable springs (`break_distance`) and animated per-vertex peeling/release (`Weight Maps -> weights`) running inside CUDA Graph.

Enable `diagnostic_display = Constraint Tension` on `nedo_solver_settings` (and toggle the `D` diagnostic terminal switch) to visualize all intact glue bonds as live colored strands in the viewport, making it easy to tune `glue_radius` on frame 1 and watch bonds break during playback.

## Inputs

### `geometry`

Optional fan-in port accepting the meshes to glue together. Wiring pieces here makes the graph self-documenting, automatically detects `target_domain`, and limits auto-glue to the wired pieces. Leave empty in `All Sources (Auto)` mode to glue all touching sources and disconnected mesh islands in the domain.

### `enable`

Enables or disables this glue constraint.

### `glue_mode`

Controls which pieces are glued together on frame 1:

- **`All Sources (Auto)`** *(default)*: Automatically glues every touching pair of sources **and** any disconnected mesh islands/shards (such as a Voronoi-shattered wall merged into one mesh) within `glue_radius` using a single node. No manual `source_index_a` / `source_index_b` wiring required.
- **`Source Pair (A <-> B)`**: Glues only vertices between `source_index_a` and `source_index_b`.

### `glue_radius`

Maximum distance in **scene units (cm in Maya)** between vertices of different sources or islands on the start frame to create a glue bond (default `1.0` cm).

### `stiffness`

Spring stiffness holding glued vertex pairs together (default `5000.0`).

### `break_distance`

Distance in **scene units (cm in Maya)** beyond which a glue bond breaks permanently. Set to `0.0` (default) for unbreakable bonds.

### `source_index_a`

0-based index of the first source mesh to glue (only used when `glue_mode` is `Source Pair (A <-> B)`, default `0`).

### `source_index_b`

0-based index of the second source mesh to glue (only used when `glue_mode` is `Source Pair (A <-> B)`, default `1`).

### `weights`

Optional animated per-vertex weight array (`array<float>`, matching `source_index_a` vertex count) multiplying glue bond stiffness every frame inside CUDA Graph. Animate weights from `1.0` to `0.0` (e.g. via a moving Bifrost volume/field) to dynamically peel or break glue bonds.

### `target_domain`

Which simulation domain this constraint applies to: **`cloth`** (default) or **`tet`**. Automatically detected when `geometry` is wired.

## Outputs

### `constraint`

The packaged constraint array. Connect directly to `simulate_nedo.constraints`.
