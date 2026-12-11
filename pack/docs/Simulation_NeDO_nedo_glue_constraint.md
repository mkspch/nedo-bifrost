# `nedo_glue_constraint`

Automatically detects nearby vertex pairs between two cloth or soft-body sources on the start frame and glues them together with optional breakable springs (`break_distance`) and animated per-vertex peeling/release (`Weight Maps -> weights` on `source_index_a`) running inside CUDA Graph.

## Inputs

### `enable`

Enables or disables this glue constraint.

### `glue_radius`

Maximum distance in **scene units (cm in Maya)** between vertices of `source_index_a` and `source_index_b` on the start frame to create a glue bond (default `1.0` cm).

### `stiffness`

Spring stiffness holding glued vertex pairs together (default `5000.0`).

### `break_distance`

Distance in **scene units (cm in Maya)** beyond which a glue bond breaks permanently. Set to `0.0` (default) for unbreakable bonds.

### `source_index_a`

0-based index of the first source mesh to glue (default `0`).

### `source_index_b`

0-based index of the second source mesh to glue (default `1`).

### `weights`

Optional animated per-vertex weight array (`array<float>`, matching `source_index_a` vertex count) multiplying glue bond stiffness every frame inside CUDA Graph. Animate weights from `1.0` to `0.0` (e.g. via a moving Bifrost volume/field) to dynamically peel or break glue bonds!

### `target_domain`

Which simulation domain this constraint applies to: **`cloth`** (default) or **`tet`**.

## Outputs

### `constraint`

The packaged constraint array. Connect directly to `simulate_nedo.constraints`.
