# `make_nedo_collider`

Defines one or more polygon meshes as collision obstacles for the NeDO solver, exposing only the collision properties that NeDO actively uses.

Connect `collider` to `simulate_nedo.colliders`. You may also use native `Simulation::Common::collider` nodes interchangeably.

## Inputs

### `geometry`

One or more obstacle polygon meshes (characters, floors, props). Supports fan-in. Deforming/animated meshes are linearly interpolated across substeps automatically.

### `enable`

Enables or disables this collider.

### `start_frame`

First frame on which this collider is active. Before `start_frame`, the collider is ignored by the solver.

### `use_end_frame`

When enabled, deactivates this collider after `end_frame`.

### `end_frame`

Last frame on which this collider is active (only used when `use_end_frame` is `true`).

### `offset`

Surface collision offset in **scene units (cm in Maya)** added on top of `nedo_solver_settings.collision_thickness`. Increase slightly (e.g. `0.2 - 0.5` cm) if fast-moving character limbs poke through tight garments.

### `friction`

Surface friction coefficient for cloth/soft bodies sliding against this collider (`0.0` = ice/frictionless, `0.6` = default fabric-on-skin/floor, `1.0` = high grip).

### `initial_velocity`

Optional constant velocity vector (`cm/s`, default `(0, 0, 0)`) for conveyor-belt or moving-surface collision effects on static collider meshes.

## Outputs

### `collider`

The packaged NeDO collider object. Connect directly to `simulate_nedo.colliders`.
