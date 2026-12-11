# `nedo_stitch_constraint`

Stitches pairs of vertices (or vertex-to-edge pairs) together across cloth panels to form seams, with optional breakable tearing (`break_distance`) and animated procedural unzipping (`Weight Maps -> weights`, `1.0` = stitched, `0.0` = open) running inside CUDA Graph.

## Inputs

### `enable`

Enables or disables this stitch constraint.

### `vertex_indices`

Flat array of vertex indices defining the stitches:
- **2-index pairs** (`[a0, b0, a1, b1, ...]`): vertex-to-vertex stitches (e.g. via Bifrost `interleave_array` of two seam edge lists).
- **3-index triplets** (`[v0, e0a, e0b, ...]`): vertex-to-edge stitches weighted by `edge_ratios`.

### `stiffness`

Seam stiffness holding the stitched vertices together (default `1000.0`).

### `break_distance`

Distance in **scene units (cm in Maya)** beyond which a stitch seam snaps permanently. Set to `0.0` (default) for unbreakable stitches. Useful for ripping garments along seams or slicing panels with an animated collider.

### `edge_ratios`

Optional barycentric interpolation weights (`0.0` to `1.0`) for 3-index vertex-to-edge stitches. Leave empty for standard 2-index vertex-to-vertex seams.

### `weights`

Optional animated per-stitch weight array (`array<float>`, one per stitch pair/triplet) multiplying `stiffness` every frame inside CUDA Graph. Animate weights from `1.0` to `0.0` to procedurally unzip or release seams over time (combines with `break_distance`).

### `target_domain`

Which simulation domain this constraint applies to: **`cloth`** (default) or **`tet`**.

### `source_index`

0-based index of the source mesh within the chosen domain. Leave at `0` for single-source scenes.

## Outputs

### `constraint`

The packaged constraint array. Connect directly to `simulate_nedo.constraints`.
