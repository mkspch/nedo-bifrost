# `tetrahedralize_mesh`

Converts any surface polygon mesh into a volumetric tetrahedral mesh ready for `make_nedo_tet`.

The resulting `tet_indices` are embedded directly into `out_mesh` so you can wire `out_mesh` straight into `make_nedo_tet.geometry` without wiring `tet_indices` manually.

## Inputs

### `mesh`

Input surface polygon mesh to tetrahedralize (closed watertight meshes work best; `fTetWild` also handles slightly imperfect or self-intersecting meshes).

### `mode`

Tetrahedralization algorithm dropdown:

- **`fTetWild`** *(default)* — High-quality boundary-conforming tetrahedral mesher (`pytetwild`). Preserves sharp surface detail and produces well-shaped interior tetrahedra.
- **`VoxelCage`** — Fast regular BCC voxel-lattice tetrahedralizer. Ideal for ultra-fast prototyping or uniform squishy grids.

### `tet_size_ratio`

Target tetrahedron edge length as a fraction of the mesh bounding-box diagonal (default `0.05` = 5% of bbox diagonal). Smaller values (`0.02 - 0.03`) produce finer, higher-resolution soft bodies; larger values (`0.08 - 0.12`) are coarser and faster.

### `voxel_size`

Explicit voxel cell size in **scene units (cm in Maya)** when `mode` is set to `VoxelCage`. Leave at `0.0` to compute automatically from `tet_size_ratio`.

### `optimize_quality`

Runs `fTetWild` mesh quality optimization passes (default `true`). Disable for faster meshing when visual quality is less critical.

### `surface_tolerance`

Relative surface envelope tolerance for `fTetWild` (default `0.001`). Controls how tightly the tetrahedralized surface conforms to the input mesh.

## Outputs

### `out_mesh`

The volumetric surface mesh with `tet_indices` embedded as an object property. Connect directly to `make_nedo_tet.geometry`.

### `tet_indices`

Flat array of 0-based tetrahedral vertex indices (`4 * num_tets` integers), also exposed for inspection or custom wiring.
