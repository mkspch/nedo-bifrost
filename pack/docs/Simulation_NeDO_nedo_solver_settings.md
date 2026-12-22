# `nedo_solver_settings`

Global configuration node for the NeDO neural physics solver. Connect `solver_settings` to `simulate_nedo.settings`.

All distance and thickness parameters are in **Maya scene units (cm by default)** and are converted to meters internally via `scene_units_in_meters`.

## Inputs

### `enable_solver`

Master on/off switch for the simulation. When `false`, the input source meshes are passed through unmodified.

### `start_frame`

Global start/reset frame of the simulation (default `1.0`). Returning to or scrubbing at `start_frame` resets the solver state and re-reads any edits made to the input geometry.

### `substeps`

Number of physics substeps per animation frame (default `10`, which equals `dt = 1/240 s` at 24 FPS or `1/300 s` at 30 FPS). Increase to `12 - 20` for very fast character motion or high-speed impacts; decrease to `4 - 8` for faster previews.

### `iterations`

Number of neural optimizer iterations per substep (default `10`). Higher values (`15 - 30`) produce stiffer, more inextensible fabric and sharper contacts at a linear speed cost; `8 - 10` runs near-realtime on modern GPUs.

### `enable_gravity`

Enables or disables global gravity.

### `gravity`

Gravity acceleration vector in **m/s^2** (default `(0, -9.81, 0)`).

### `damping`

Global velocity damping rate (`0.0` = undamped, default). Small values (`0.5 - 3.0`) calm excessive flutter or high-frequency jitter; larger values (`5.0+`) create heavy underwater-like drag.

### `collision_thickness`

Collision standoff thickness between simulated cloth/soft bodies and collider meshes in **scene units (cm in Maya)** (default `0.2` cm = 2 mm). Increase to `0.4 - 0.8` cm for thicker garments or fast character motion.

### `collision_stiffness`

Penalty stiffness pushing cloth/soft bodies out of collider meshes (default `1000.0`).

### `enable_self_collision`

Enables or disables cloth-to-cloth / soft-body self-collision (default `true`). Turning this off speeds up simple single-layer previews that don't fold onto themselves.

### `self_collision_thickness`

Self-collision standoff thickness between cloth layers or soft bodies in **scene units (cm in Maya)** (default `0.2` cm = 2 mm).

### `self_collision_stiffness`

Penalty stiffness separating self-colliding cloth or soft-body layers (default `1000.0`).

### `override_self_collision_friction`

When enabled, overrides cloth-to-cloth / layer-to-layer self-collision friction independently from body/collider friction using `self_collision_friction`. Useful for letting multi-layer garments slide smoothly over each other while still gripping the character's skin.

### `self_collision_friction`

Friction coefficient applied specifically to self-collision contacts when `override_self_collision_friction` is enabled (`0.0` = slippery silk-on-silk, `0.2` = default, `1.0` = high grip).

### `rest_exclusion_radius`

Rest-pose distance threshold in **scene units (cm in Maya)** below which nearby vertices/primitives in the undeformed start pose are excluded from self-collision (`0.0` = disabled). Set to `0.2 - 0.5` cm on densely packed features (such as soft-body spikes or tightly stacked garment seams) to prevent false self-collision jitter on frame 1.

### `collider_sign_mode`

Controls how the GPU collider determines whether a simulated vertex is inside or outside a collider mesh:

- **`auto`** *(default, recommended)* — Automatically inspects every collider mesh on reset (`< 1 ms`). Closed/watertight meshes (like SMPL bodies, spheres, boxes) use fast **`parity`** ray-casting; open/single-sided meshes (ground planes, open tubes, non-manifold characters) automatically switch to **`normal`** sign testing so vertices never get sucked through open shells.
- **`parity`** — Always uses NeDO's native ray-parity inside/outside test (fastest; requires closed, watertight colliders).
- **`normal`** — Always uses nearest-triangle face-normal sign testing (safe for open/non-manifold colliders).

### `prevent_intersections`

Enables NeDO's **Divide-and-Truncate (DAT)** continuous collision safety projection (default `true`). Strongly recommended to prevent fast-moving cloth from tunneling through colliders.

### `intersection_safety`

Step-truncation safety factor for `prevent_intersections` (`0.1` to `1.0`, default `0.85`). Slightly lower values (`0.7 - 0.8`) are more conservative against tunneling.

### `collision_search_radius`

Broadphase spatial-hash search radius for contact detection in **scene units (cm in Maya)** (default `2.0` cm). Increase if fast-moving objects travel more than `2.0` cm within a single substep.

### `scene_units_in_meters`

Scale factor converting Maya scene units to SI meters (default `0.01` for Maya's centimeter default). Set to `1.0` if your scene is modeled in meters.

### `weights_path`

Optional path to a custom NeDO `.pt` neural optimizer checkpoint. Leave empty to use the bundled pretrained weights automatically.

### `diagnostic_display`

Selects a live per-vertex visual diagnostic heatmap rendered directly onto `simulate_nedo.diagnostic_geo` (**Blue -> Cyan -> Green -> Yellow -> Red**) and written as a per-point property onto `cloth_mesh` / `tet_mesh` (for `point_scope`):

- **`Off`** *(default)* — Zero overhead; `diagnostic_geo` emits only the lightweight scalar timing/energy metadata object.
- **`Strain / Stretch`** — Visualizes per-vertex max edge stretch/compression (`nedo_strain`, `0.0` = rest, `0.35` = 35% stretched). Ideal for tuning `tear_stretch` and spotting over-stretched panels.
- **`Contact Force`** — Visualizes per-vertex body and self-collision contact penalty force (`nedo_contact_force`). Pinpoints exact collision and pinching hotspots.
- **`Bending / Creases`** — Visualizes per-vertex fold/crease curvature across adjacent cloth triangles (`nedo_bending`, `0.0` = flat, `1.0` = 90° fold, `2.0` = 180° crease). Ideal for tuning `bend_stiffness`.
- **`Constraint Tension`** — Visualizes per-vertex pull force from stitches, glue bonds, `Pre-Split Seams` welds, and attach constraints (`nedo_constraint_tension`). Ideal for tuning `break_distance` and attach stiffness.
- **`Velocity / Speed`** — Visualizes per-vertex speed in scene units/sec (`nedo_speed`).

Changing `diagnostic_display` or `diagnostic_range` never resets the simulation.

### `diagnostic_range`

Maximum value mapped to full **Red** on the visual diagnostic heatmap (`0.0` = auto-scale per frame with a sensible floor, or enter a fixed threshold such as `0.35` for 35% strain).

### `compute_energy`

When enabled, evaluates the solver's scalar potential energy terms at the end of each frame (`nedo_energy_total`, `nedo_energy_elastic`, `nedo_energy_bending`, `nedo_energy_contact`, `nedo_energy_stitch`), attaches them to `diagnostic_geo[0]`, and logs a 1-line summary to Maya's Output Window. Leave disabled during normal playback for maximum speed.

### `enable_cuda_graph`

Captures the GPU solver step into a CUDA Graph for minimal CPU launch overhead (default `true`). Only disable when debugging custom Python worker modifications.

### `enable_memory_cache`

Caches simulated frames in RAM inside the solver session so scrubbing backward or replaying already-computed frames is instant (default `true`). Automatically invalidates when input geometry or parameters change.

### `use_tf32`

Enables TensorFloat-32 (`TF32`) acceleration for PyTorch matrix multiplications on RTX 30/40/50 GPUs (default `true`). Provides faster neural optimizer steps while keeping all physics positions and forces in full FP32. Disable when strict bit-for-bit FP32 reproducibility is required.

### `use_torch_compile`

Optionally compiles the NeDO neural optimizer MLP with `torch.compile(mode="reduce-overhead")` (default `false`). Adds a one-time warmup compile delay on the first frame; falls back cleanly to eager mode if Triton/Inductor is unavailable.

### `deterministic_mode`

Enforces deterministic PyTorch/CUDA algorithms and fixed random seeds (`default: false`). Useful for reproducible render-farm caches; disables TF32 and may slightly reduce frame rate.

### `collision_search_mode`

Selects the broadphase collision acceleration structure used by the GPU solver:

- **`Standard (Spatial Hash)`** *(default)*: Classic Warp spatial hash grid. Most general and predictable across all scene types.
- **`Fast Dense (Meshlet)`**: Triangle-meshlet broadphase tuned for high-resolution garments and dense self-colliding meshes.
- **`Fast Coherent (BVH8)`**: 8-wide BVH broadphase tuned for spatially coherent rigid/tet clusters and open scenes.

## Outputs

### `solver_settings`

The packaged solver settings object. Connect directly to `simulate_nedo.settings`.
