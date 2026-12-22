# `nedo_pressure_constraint`

Adds closed-mesh internal air pressure (volume preservation and inflation) to a NeDO cloth source, ideal for balloons, inflatable cushions, tires, and soft air-filled props.

Connect `constraint` to `simulate_nedo.constraints`. Optionally wire the target cloth mesh into `geometry` to auto-resolve `target_domain` and `source_index` visually.

## Inputs

### `geometry`

Optional visual reference to the closed cloth mesh this pressure constraint acts on. Automatically resolves `target_domain` and `source_index`.

### `enable`

Enables or disables this pressure constraint.

### `pressure_scale`

Target volume multiplier relative to the start-frame enclosed volume (`1.0` = hold original rest volume, `1.5` = inflate to 150% volume, `0.5` = deflate to 50% volume). Can be keyframed live over time without resetting the simulation.

### `pump_rate`

Continuous inflation or deflation rate in rest-volume fraction per second, similar to Maya nCloth Pump Rate (`0.0` = steady pressure, `+0.5` = inflates by +50% of rest volume per second, `-0.5` = deflates by -50% per second). Runs live inside CUDA Graph with zero rebuilds.

### `stiffness`

Bulk pressure stiffness resisting volume change (default `15.0`). Typical cloth range: `2 - 8` (soft, easily squashed pouch), `10 - 30` (firm inflated balloon), `50 - 100` (taut high-pressure tire).

### `target_domain`

Solver domain (`cloth` or `tet`). Automatically resolved when `geometry` is connected.

### `source_index`

0-based source index within the target domain. Automatically resolved when `geometry` is connected.

## Outputs

### `constraint`

The packaged NeDO pressure constraint array. Connect directly to `simulate_nedo.constraints`.
