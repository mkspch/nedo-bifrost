# `make_nedo_strand`

Simulates Bifrost `strands` (hair, cables, ropes, wires, tassels) inside the NeDO neural physics solver by wrapping each strand into a thin ribbon strip or 3-sided prism tube on the GPU and reconstructing deformed Bifrost strands on `simulate_nedo.strand_geo`.

Connect `strand_source` directly to `simulate_nedo.sources`.

## Inputs

### `strands`

One or more Bifrost `strands` geometry objects (for example from `construct_strands` or Maya curves converted to strands). Supports fan-in.

### `enable`

Enables or disables this strand source.

### `start_frame`

The frame on which this strand source enters the simulation.

### `initial_velocity`

Initial launch velocity in **scene units per second** (`cm/s` in Maya).

### `ribbon_width`

Cross-sectional thickness of the internal collision ribbon or tube in **scene units (cm in Maya)** (default `0.5` cm). Larger values make cables stiffer and prevent thin strands from slipping through colliders.

### `profile`

Cross-section geometry used internally by the cloth solver:

- **`Ribbon Strip`** *(default)*: Lightweight 2-vertex-per-point flat strip (fastest, ideal for hair locks, ribbons, and dense fur guides).
- **`Cable Tube`**: 3-vertex-per-point triangular prism tube (adds torsional/twisting resistance for thick cables, hoses, and ropes).

### `pin_roots`

Automatically pins the first vertex (root) of every strand to its live per-frame world position (default `true`). Animating or deforming the scalp/emitter mesh automatically drives all hair roots inside CUDA Graph with zero extra constraint nodes. Disable for free-falling ropes or unpinned cables.

### `mass_density`

Areal mass density of the strand ribbon in **kg/m^2** (default `2.0`). Thin ribbons have much smaller surface area than cloth sheets, so values of `1.5 - 4.0` give hair and cables realistic weight.

### `stretch_stiffness`

Tensile stiffness along the strand length (default `25.0`). Increase for inextensible steel cables or ropes.

### `area_stiffness`

Cross-section preservation stiffness (default `25.0`).

### `bend_stiffness`

Out-of-plane bending stiffness controlling curl retention and cable stiffness (default `0.005`). Use `0.0005 - 0.002` for soft hair and `0.02 - 0.1` for stiff cables.

### `friction`

Coefficient of friction against colliders and other strands (`0.0` to `1.0`, default `0.4`).

### `damping`

Local air damping applied only to this strand source (`0.0` to `10.0`, default `1.5`). Calms hair and cables after collisions without affecting cloth or soft bodies simulated in the same `simulate_nedo` node.

> **Tip:** Enable any `diagnostic_display` mode on `nedo_solver_settings` and toggle **`D`** on your `terminal` node to visually inspect the exact simulated 3D **Ribbon Strip** or **Cable Tube** proxy mesh at your current `ribbon_width`.

## Outputs

### `strand_source`

The packaged NeDO strand source array. Connect directly to `simulate_nedo.sources`.
