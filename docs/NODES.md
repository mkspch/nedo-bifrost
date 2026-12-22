# NeDO for Maya Bifrost: Node Reference

Complete reference for all **14 `Simulation::NeDO` Bifrost nodes**, including native Maya 2027 screenshots, reference material tables, collapsible UI groups, and parameter documentation.

![NeDO Nodes Overview](images/nedo_nodes_overview.png)

## Quick Index

### Solver & Global Settings
- [`simulate_nedo`](#simulate_nedo): Main NeDO neural physics solver node (`sources`, `colliders`, `influences`, `constraints`, `settings`).
- [`nedo_solver_settings`](#nedo_solver_settings): Global stepping (`substeps`, `iterations`), forces, unified cm collisions, and `collider_sign_mode`.

### Sources, Colliders & Volumetric Meshing
- [`make_nedo_cloth`](#make_nedo_cloth): Cloth source with direct physical sliders (`mass_density`, `stretch_stiffness`, `area_stiffness`, `bend_stiffness`, `friction`), tearing, GPU elastoplasticity, `initial_velocity`, `start_frame`, and paintable `Weight Maps`.
- [`make_nedo_tet`](#make_nedo_tet): Volumetric tetrahedral soft/rigid body source with direct stiffness/density sliders, `volume_preservation`, GPU elastoplasticity, `surface_only_output`, `initial_velocity`, `start_frame`, and paintable `Weight Maps`.
- [`make_nedo_strand`](#make_nedo_strand): Hair, cable, and rope source wrapping Bifrost `strands` into thin ribbon strips or 3-sided prism tubes with automatic root pinning.
- [`make_nedo_collider`](#make_nedo_collider): NeDO-focused collision obstacle node (`offset`, `friction`, `start_frame` / `end_frame`).
- [`tetrahedralize_mesh`](#tetrahedralize_mesh): In-graph surface-to-volume tetrahedralizer (`fTetWild` / `VoxelCage` dropdown). Wrap in `compute_on_frame` for 0.0 ms/f after frame 1.

### Constraints
- [`nedo_pin_constraint`](#nedo_pin_constraint): Hard vertex pins with optional animated `target_geometry`, `target_positions`, and animated CUDA-Graph `weights` release.
- [`nedo_attach_constraint`](#nedo_attach_constraint): Soft spring attachment supporting `Closest Surface` and `Match Vertex (Goal)` (Input Mesh Attract) modes with mass-normalized Kelvin-Voigt `damping_ratio` and animated `weights`.
- [`nedo_stitch_constraint`](#nedo_stitch_constraint): Garment seam stitching with `Auto Proximity` and `Manual Indices` modes, `break_distance` tearing, and animated procedural unzipping (`weights`).
- [`nedo_glue_constraint`](#nedo_glue_constraint): Proximity vertex welding across sources (`All Sources (Auto)` or `Source Pair`) with `glue_radius`, `break_distance`, and animated peeling (`weights`).
- [`nedo_pressure_constraint`](#nedo_pressure_constraint): Closed-mesh internal air pressure and volume inflation/deflation (`pressure_scale`, `stiffness`) for balloons and inflatables.
- [`nedo_distance_constraint`](#nedo_distance_constraint): Spring distance constraints built from proximity on `geometry` or explicit Bifrost `strands`, with `rest_scale` and `break_distance`.
- [`nedo_struts_constraint`](#nedo_struts_constraint): Internal structural struts across closed cloth meshes (`strut_count`, `stiffness`, `break_distance`) for lightweight squishy shells.

---

## Solver & Global Settings

<a id="simulate_nedo"></a>
### `simulate_nedo`

![simulate_nedo in Bifrost Graph Editor](images/simulate_nedo.png)

Runs the **NeDO (Neural Deformable Optimizer)** GPU physics solver for cloth, stitched garment panels, and tetrahedral volumetric soft bodies (including coupled cloth + soft-body hybrid scenes).

Connect one or more sources (`make_nedo_cloth`, `make_nedo_tet`, `make_nedo_strand`), colliders (`make_nedo_collider` or native `Simulation::Common::collider`), optional Bifrost influences, constraints (`nedo_pin_constraint`, `nedo_attach_constraint`, `nedo_stitch_constraint`, `nedo_glue_constraint`, `nedo_pressure_constraint`, `nedo_distance_constraint`, `nedo_struts_constraint`), and a `nedo_solver_settings` node.

> **Tips:**
> - Set Maya's Time Slider playback speed to **Play every frame** for accurate sequential simulation.
> - Use `make_nedo_cloth` / `make_nedo_tet` **Material** sliders and **Weight Maps** (or `Simulation::Common::vary_source_property`) for per-vertex material variation, and animate `weights` on constraint nodes to release pins, detach anchors, or unzip stitches dynamically inside CUDA Graph.
> - Use the top Maya **`NeDO`** menu to check GPU worker status or restart the GPU worker without restarting Maya.
> - Feed `cloth_mesh` or `tet_mesh` directly into Bifrost's native `file_cache` node to bake simulations to disk.

#### Inputs

##### `sources`

One or more cloth, soft-body, or strand source objects created by `make_nedo_cloth`, `make_nedo_tet`, or `make_nedo_strand`. Supports fan-in (connect multiple source nodes directly).

##### `colliders`

One or more collision obstacle objects created by `make_nedo_collider`, native `Simulation::Common::collider`, or raw polygon meshes. Supports fan-in. Animated/deforming meshes are linearly interpolated across substeps automatically.

##### `influences`

Optional native Bifrost influence nodes (such as `wind_influence`, `drag_influence`, `turbulence_influence`, `gravity_influence`). Supports fan-in.

##### `constraints`

Optional constraint objects created by `nedo_pin_constraint`, `nedo_attach_constraint`, `nedo_stitch_constraint`, `nedo_glue_constraint`, `nedo_pressure_constraint`, `nedo_distance_constraint`, or `nedo_struts_constraint`. Supports fan-in.

##### `settings`

A `nedo_solver_settings` object controlling global solver parameters such as substeps, iterations, gravity, damping, collisions, intersection prevention, and memory caching.

#### Outputs

##### `cloth_mesh`

An array of simulated polygon meshes corresponding to all active cloth sources, in connection order. Use `get_from_array` (or connect directly to `output` / `file_cache`) to display or bake.

##### `tet_mesh`

An array of simulated volumetric meshes corresponding to all active tetrahedral soft-body sources, in connection order.

##### `strand_geo`

An array of simulated Bifrost `strands` corresponding to all active `make_nedo_strand` sources (hair, cables, ropes), reconstructed directly from the solved ribbon or tube vertices. Connect to `output` or a Bifrost `terminal` node to render natively in Viewport 2.0.

##### `diagnostic_geo`

Diagnostic output array emitted by the solver:
- **Visual Surface Heatmap (`nedo_solver_settings -> Diagnostics -> diagnostic_display != Off`):** Outputs the simulated cloth/tet meshes shaded with a smooth **Blue -> Cyan -> Green -> Yellow -> Red** heatmap (`Strain / Stretch`, `Contact Force`, `Bending / Creases`, `Constraint Tension`, or `Velocity / Speed`). Connect directly to `output` or a Bifrost **`terminal`** node's **`diagnostic`** (`D`) port to inspect live in Viewport 2.0. The corresponding per-vertex float property (`nedo_strain`, `nedo_contact_force`, `nedo_bending`, `nedo_constraint_tension`, or `nedo_speed`) is also written onto `cloth_mesh` / `tet_mesh` for use with Bifrost's **`point_scope`**.
- **Scalar Timing & Energy Metrics (`nedo_metrics` sub-object + top-level properties on `diagnostic_geo[0]`):** View directly inside Bifrost's **Data Browser** under `diagnostic_geo -> #0 -> nedo_metrics` (`step_ms`, `fps`, `cached_hit`, plus `energy_total`, `energy_elastic`, `energy_bending`, `energy_contact`, `energy_stitch` when `compute_energy` is enabled), or read with `get_from_array (0)` -> `get_property` (`nedo_step_ms`, `nedo_fps`, `nedo_energy_total`, etc.).

---

<a id="nedo_solver_settings"></a>
### `nedo_solver_settings`

![nedo_solver_settings in Bifrost Graph Editor](images/nedo_solver_settings.png)

Global configuration node for the NeDO neural physics solver. Connect `solver_settings` to `simulate_nedo.settings`.

All distance and thickness parameters are in **Maya scene units (cm by default)** and are converted to meters internally via `scene_units_in_meters`.

#### Inputs

##### `enable_solver`

Master on/off switch for the simulation. When `false`, the input source meshes are passed through unmodified.

##### `start_frame`

Global start/reset frame of the simulation (default `1.0`). Returning to or scrubbing at `start_frame` resets the solver state and re-reads any edits made to the input geometry.

##### `substeps`

Number of physics substeps per animation frame (default `10`, which equals `dt = 1/240 s` at 24 FPS or `1/300 s` at 30 FPS). Increase to `12 - 20` for very fast character motion or high-speed impacts; decrease to `4 - 8` for faster previews.

##### `iterations`

Number of neural optimizer iterations per substep (default `10`). Higher values (`15 - 30`) produce stiffer, more inextensible fabric and sharper contacts at a linear speed cost; `8 - 10` runs near-realtime on modern GPUs.

##### `enable_gravity`

Enables or disables global gravity.

##### `gravity`

Gravity acceleration vector in **m/s^2** (default `(0, -9.81, 0)`).

##### `damping`

Global velocity damping rate (`0.0` = undamped, default). Small values (`0.5 - 3.0`) calm excessive flutter or high-frequency jitter; larger values (`5.0+`) create heavy underwater-like drag.

##### `collision_thickness`

Collision standoff thickness between simulated cloth/soft bodies and collider meshes in **scene units (cm in Maya)** (default `0.2` cm = 2 mm). Increase to `0.4 - 0.8` cm for thicker garments or fast character motion.

##### `collision_stiffness`

Penalty stiffness pushing cloth/soft bodies out of collider meshes (default `1000.0`).

##### `enable_self_collision`

Enables or disables cloth-to-cloth / soft-body self-collision (default `true`). Turning this off speeds up simple single-layer previews that don't fold onto themselves.

##### `self_collision_thickness`

Self-collision standoff thickness between cloth layers or soft bodies in **scene units (cm in Maya)** (default `0.2` cm = 2 mm).

##### `self_collision_stiffness`

Penalty stiffness separating self-colliding cloth or soft-body layers (default `1000.0`).

##### `override_self_collision_friction`

When enabled, overrides cloth-to-cloth / layer-to-layer self-collision friction independently from body/collider friction using `self_collision_friction`. Useful for letting multi-layer garments slide smoothly over each other while still gripping the character's skin.

##### `self_collision_friction`

Friction coefficient applied specifically to self-collision contacts when `override_self_collision_friction` is enabled (`0.0` = slippery silk-on-silk, `0.2` = default, `1.0` = high grip).

##### `rest_exclusion_radius`

Rest-pose distance threshold in **scene units (cm in Maya)** below which nearby vertices/primitives in the undeformed start pose are excluded from self-collision (`0.0` = disabled). Set to `0.2 - 0.5` cm on densely packed features (such as soft-body spikes or tightly stacked garment seams) to prevent false self-collision jitter on frame 1.

##### `collider_sign_mode`

Controls how the GPU collider determines whether a simulated vertex is inside or outside a collider mesh:

- **`auto`** *(default, recommended)* — Automatically inspects every collider mesh on reset (`< 1 ms`). Closed/watertight meshes (like SMPL bodies, spheres, boxes) use fast **`parity`** ray-casting; open/single-sided meshes (ground planes, open tubes, non-manifold characters) automatically switch to **`normal`** sign testing so vertices never get sucked through open shells.
- **`parity`** — Always uses NeDO's native ray-parity inside/outside test (fastest; requires closed, watertight colliders).
- **`normal`** — Always uses nearest-triangle face-normal sign testing (safe for open/non-manifold colliders).

##### `prevent_intersections`

Enables NeDO's **Divide-and-Truncate (DAT)** continuous collision safety projection (default `true`). Strongly recommended to prevent fast-moving cloth from tunneling through colliders.

##### `intersection_safety`

Step-truncation safety factor for `prevent_intersections` (`0.1` to `1.0`, default `0.85`). Slightly lower values (`0.7 - 0.8`) are more conservative against tunneling.

##### `collision_search_radius`

Broadphase spatial-hash search radius for contact detection in **scene units (cm in Maya)** (default `2.0` cm). Increase if fast-moving objects travel more than `2.0` cm within a single substep.

##### `scene_units_in_meters`

Scale factor converting Maya scene units to SI meters (default `0.01` for Maya's centimeter default). Set to `1.0` if your scene is modeled in meters.

##### `weights_path`

Optional path to a custom NeDO `.pt` neural optimizer checkpoint. Leave empty to use the bundled pretrained weights automatically.

##### `diagnostic_display`

Selects a live per-vertex visual diagnostic heatmap rendered directly onto `simulate_nedo.diagnostic_geo` (**Blue -> Cyan -> Green -> Yellow -> Red**) and written as a per-point property onto `cloth_mesh` / `tet_mesh` (for `point_scope`):

- **`Off`** *(default)* — Zero overhead; `diagnostic_geo` emits only the lightweight scalar timing/energy metadata object.
- **`Strain / Stretch`** — Visualizes per-vertex max edge stretch/compression (`nedo_strain`, `0.0` = rest, `0.35` = 35% stretched). Ideal for tuning `tear_stretch` and spotting over-stretched panels.
- **`Contact Force`** — Visualizes per-vertex body and self-collision contact penalty force (`nedo_contact_force`). Pinpoints exact collision and pinching hotspots.
- **`Bending / Creases`** — Visualizes per-vertex fold/crease curvature across adjacent cloth triangles (`nedo_bending`, `0.0` = flat, `1.0` = 90° fold, `2.0` = 180° crease). Ideal for tuning `bend_stiffness`.
- **`Constraint Tension`** — Visualizes per-vertex pull force from stitches, glue bonds, `Pre-Split Seams` welds, and attach constraints (`nedo_constraint_tension`). Ideal for tuning `break_distance` and attach stiffness.
- **`Velocity / Speed`** — Visualizes per-vertex speed in scene units/sec (`nedo_speed`).

Changing `diagnostic_display` or `diagnostic_range` never resets the simulation.

##### `diagnostic_range`

Maximum value mapped to full **Red** on the visual diagnostic heatmap (`0.0` = auto-scale per frame with a sensible floor, or enter a fixed threshold such as `0.35` for 35% strain).

##### `compute_energy`

When enabled, evaluates the solver's scalar potential energy terms at the end of each frame (`nedo_energy_total`, `nedo_energy_elastic`, `nedo_energy_bending`, `nedo_energy_contact`, `nedo_energy_stitch`), attaches them to `diagnostic_geo[0]`, and logs a 1-line summary to Maya's Output Window. Leave disabled during normal playback for maximum speed.

##### `enable_cuda_graph`

Captures the GPU solver step into a CUDA Graph for minimal CPU launch overhead (default `true`). Only disable when debugging custom Python worker modifications.

##### `enable_memory_cache`

Caches simulated frames in RAM inside the solver session so scrubbing backward or replaying already-computed frames is instant (default `true`). Automatically invalidates when input geometry or parameters change.

##### `use_tf32`

Enables TensorFloat-32 (`TF32`) acceleration for PyTorch matrix multiplications on RTX 30/40/50 GPUs (default `true`). Provides faster neural optimizer steps while keeping all physics positions and forces in full FP32. Disable when strict bit-for-bit FP32 reproducibility is required.

##### `use_torch_compile`

Optionally compiles the NeDO neural optimizer MLP with `torch.compile(mode="reduce-overhead")` (default `false`). Adds a one-time warmup compile delay on the first frame; falls back cleanly to eager mode if Triton/Inductor is unavailable.

##### `deterministic_mode`

Enforces deterministic PyTorch/CUDA algorithms and fixed random seeds (`default: false`). Useful for reproducible render-farm caches; disables TF32 and may slightly reduce frame rate.

##### `collision_search_mode`

Selects the broadphase collision acceleration structure used by the GPU solver:

- **`Standard (Spatial Hash)`** *(default)*: Classic Warp spatial hash grid. Most general and predictable across all scene types.
- **`Fast Dense (Meshlet)`**: Triangle-meshlet broadphase tuned for high-resolution garments and dense self-colliding meshes.
- **`Fast Coherent (BVH8)`**: 8-wide BVH broadphase tuned for spatially coherent rigid/tet clusters and open scenes.

#### Outputs

##### `solver_settings`

The packaged solver settings object. Connect directly to `simulate_nedo.settings`.

---

## Sources, Colliders & Volumetric Meshing

<a id="make_nedo_cloth"></a>
### `make_nedo_cloth`

![make_nedo_cloth in Bifrost Graph Editor](images/make_nedo_cloth.png)

Defines one or more polygon meshes as NeDO cloth sources and assigns their physical fabric material properties.

Connect `cloth_source` to the `sources` input of `simulate_nedo`. Multiple meshes can be fanned directly into `geometry` to share the same fabric material, or use separate `make_nedo_cloth` nodes for independent per-garment materials.

> **Tip — Paintable & Procedural Weight Maps (`vary_source_property`):**
> You can vary fabric properties per vertex in two ways:
> 1. Wire an `array<float>` directly into the **`Weight Maps`** ports (`mass_weights`, `stretch_weights`, `bend_weights`, `tear_weights`).
> 2. Right-click **`geometry`** → **Create `Simulation::Common::vary_source_property`** to drive any of these geo-property names from a Bifrost `ScalarField` or painted Maya vertex map: `mass_weights`, `stretch_weights`, `bend_weights`, or `tear_weights` *(animated per frame)*.

#### Inputs

##### `geometry`

One or more polygon meshes to simulate as cloth. Quads and n-gons are automatically triangulated internally. Supports fan-in. Sculpting or editing vertices on the `start_frame` automatically re-initializes the solver with the updated mesh.

##### `enable`

Enables or disables this cloth source. When turned off, the source is excluded from the simulation.

##### `start_frame`

The frame on which this cloth source enters the simulation. Sources with a `start_frame` later than the solver's `start_frame` remain frozen in their input pose until their activation frame.

##### `initial_velocity`

Initial launch velocity in **scene units per second** (`cm/s` in Maya), added to any `point_velocity` geo-property already on the mesh. Useful for launching projectiles or inheriting emitter velocity on `start_frame`.

##### `mass_density`

Areal mass density of the fabric in **kg/m^2**. Reference starting values (`mass_density` / `stretch` / `area` / `bend` / `friction`):
- **Silk:** `0.08` / `8` / `15` / `0.0002` / `0.3`
- **Cotton:** `0.2` / `12` / `22` / `0.001` / `0.6`
- **Denim:** `0.45` / `40` / `60` / `0.008` / `0.75`
- **Leather:** `0.85` / `80` / `100` / `0.03` / `0.8`
- **Flag:** `0.12` / `80` / `80` / `0.0005` / `0.4`

##### `stretch_stiffness`

In-plane tensile (stretch) stiffness (`tri_ke`). Higher values resist stretching along warp/weft directions. Typical values: `5 - 15` (stretchy knit/jersey), `15 - 40` (woven cotton/hoodie), `50+` (stiff canvas/flag).

##### `area_stiffness`

In-plane area/shear preservation stiffness (`tri_ka`). Higher values resist shearing and triangle area collapse. Usually set to `1.5x - 2x` `stretch_stiffness` (default `20.0`).

##### `bend_stiffness`

Out-of-plane bending stiffness (`edge_ke`). Controls fold sharpness and drape softness. Typical values: `0.0002 - 0.001` (soft, fluid folds), `0.005 - 0.02` (thicker fleece/denim), `0.03+` (leather or stiff tarp).

##### `friction`

Coefficient of friction between the cloth and colliders (and cloth-to-cloth self-contact). `0.0` is frictionless; `0.4 - 0.8` is typical for fabric on skin or floors.

##### `damping`

Local air damping applied only to this cloth source (`0.0` to `10.0`, default `0.0`). Added on top of `nedo_solver_settings.damping`, allowing heavy damping on crumpled paper or crushed metal without slowing down other objects in the same solver.

##### `enable_tearing`

Enables dynamic edge-splitting cloth tearing during simulation. When `true`, any cloth edge stretched beyond `tear_stretch` splits the mesh topology live and continues simulating the ripped fabric.

##### `tear_stretch`

Edge stretch ratio (`current_length / rest_length`) above which a cloth edge tears when `enable_tearing` is enabled (default `1.35`, meaning 35% stretch beyond rest length). Lower values (`1.15 - 1.25`) tear easily like paper; higher values (`1.5+`) require heavy impact.

##### `enable_plasticity`

Enables GPU elastoplastic permanent deformation (crumpled paper, dented foil, creased leather). When triangle strain exceeds `yield_threshold`, the cloth's rest shape updates in-place on the GPU without breaking CUDA Graph capture. Rewinding to the start frame restores the original undeformed rest shape instantly.

##### `yield_threshold`

Minimum strain ratio above which permanent plastic deformation begins (default `0.15`, or 15% strain). Lower values dent or crease easily; higher values stay elastic under light folding.

##### `plastic_rate`

Blending rate controlling how quickly excess strain converts into permanent rest-shape deformation per frame (`0.01` to `1.0`, default `0.2`).

##### `max_plastic_strain`

Maximum allowed cumulative plastic deformation ratio (`0.05` to `2.0`, default `0.5`). Prevents runaway shrinking or ballooning under extreme impacts.

##### `mass_weights`

Optional per-vertex weight map (`array<float>`, one value per vertex) multiplying `mass_density`. Paint heavier hems (`2.0`) or lighter panels (`0.5`). Leave empty for uniform mass.

##### `stretch_weights`

Optional per-vertex weight map (`array<float>`) multiplying `stretch_stiffness` and `area_stiffness` (averaged onto triangles). Paint stiff collars/cuffs (`3.0`) or stretchy seams (`0.3`). Leave empty for uniform stiffness.

##### `bend_weights`

Optional per-vertex weight map (`array<float>`) multiplying `bend_stiffness` (averaged onto hinge edges). Paint crisp creases or stiff armor plates (`5.0`) next to soft drape (`0.2`). Leave empty for uniform bending.

##### `tear_weights`

Optional per-vertex weight map (`array<float>`) multiplying `tear_stretch` (averaged onto edges; can be animated per frame!). Paint weak tear lines (`0.6` = tears 40% earlier) or reinforced seams (`3.0` = resists tearing). Leave empty for uniform tear threshold.

##### `rest_positions`

Optional array of 3D rest-state vertex positions (in scene units) used to compute rest edge lengths and triangle areas. Leave empty to use the start-frame mesh pose as the rest state.

#### Outputs

##### `cloth_source`

The packaged NeDO cloth source array. Connect directly to `simulate_nedo.sources`.

---

<a id="make_nedo_tet"></a>
### `make_nedo_tet`

![make_nedo_tet in Bifrost Graph Editor](images/make_nedo_tet.png)

Defines one or more tetrahedral meshes as NeDO volumetric soft-body sources (Neo-Hookean finite element elasticity).

Connect `tet_source` to `simulate_nedo.sources`. You can pair this with `tetrahedralize_mesh` (which automatically embeds `tet_indices` into `out_mesh`), and mix multiple `make_nedo_tet` nodes with different material settings or `start_frame` values in the same solver.

> **Tip — Paintable & Procedural Weight Maps (`vary_source_property`):**
> You can vary volumetric properties per vertex in two ways:
> 1. Wire an `array<float>` directly into the **`Weight Maps`** ports (`mass_weights`, `stiffness_weights`).
> 2. Right-click **`geometry`** → **Create `Simulation::Common::vary_source_property`** to drive `mass_weights` or `stiffness_weights` directly from a Bifrost `ScalarField` or painted Maya vertex map.

#### Inputs

##### `geometry`

One or more meshes representing volumetric soft bodies. Supports fan-in. If generated by `tetrahedralize_mesh`, the tetrahedral connectivity is read automatically from the mesh.

##### `tet_indices`

Optional flat array of 4-vertex tetrahedral indices (`4 * num_tets` integers). Leave empty when feeding a mesh from `tetrahedralize_mesh` (which embeds `tet_indices` automatically).

##### `enable`

Enables or disables this tetrahedral soft-body source.

##### `start_frame`

The frame on which this soft-body source enters the simulation. Sources with a later `start_frame` remain frozen in their input pose until their activation frame.

##### `initial_velocity`

Initial launch velocity in **scene units per second** (`cm/s` in Maya), added to any `point_velocity` geo-property already on the mesh. Pair with staggered `start_frame` values to fire soft bodies from a cannon or particle emitter!

##### `mass_density`

Volumetric mass density in **kg/m^3**. Reference starting values (`mass_density` / `stiffness` / `volume_preservation` / `friction`):
- **Jelly:** `100` / `500` / `0.35` / `0.4`
- **Soft Rubber:** `500` / `10000` / `0.40` / `0.7`
- **Firm Rubber:** `1100` / `100000` / `0.42` / `0.7`
- **Plastic:** `1200` / `1000000` / `0.44` / `0.5`
- **Iron:** `7800` / `5000000` / `0.45` / `0.5`

##### `stiffness`

Material stiffness (Young's modulus in **Pascals**). Controls resistance to deformation: `500 - 2000` (very soft jelly), `10000 - 100000` (rubber), `1000000 - 5000000+` (stiff plastic / near-rigid iron).

##### `volume_preservation`

Incompressibility (Poisson's ratio, `0.0` to `0.49`). `0.0` allows sponge-like volume compression; `0.35 - 0.45` preserves volume like rubber, flesh, or metal. Avoid values `>= 0.495` to prevent numerical locking.

##### `friction`

Coefficient of friction against colliders and other simulated bodies (`0.0` = frictionless, `0.6` = default).

##### `damping`

Local velocity damping applied only to this soft-body source (`0.0` to `10.0`, default `0.0`). Added on top of `nedo_solver_settings.damping` so you can calm one soft body without damping bouncy objects in the same solver.

##### `enable_plasticity`

Enables GPU elastoplastic permanent deformation for volumetric soft bodies (clay, dented metal, crushed foam, mud). When tetrahedral Green-Lagrange strain exceeds `yield_threshold`, each tetrahedron's rest matrix blends in-place on the GPU with zero CUDA Graph rebuilds. Rewinding to the start frame restores the original undeformed shape.

##### `yield_threshold`

Minimum volumetric strain above which permanent plastic yielding begins (default `0.15`).

##### `plastic_rate`

Fraction of excess strain absorbed into permanent deformation per frame (`0.01` to `1.0`, default `0.2`).

##### `max_plastic_strain`

Safety cap on total cumulative plastic strain (`0.05` to `2.0`, default `0.5`) to prevent degenerate tetrahedra under heavy crushing.

##### `mass_weights`

Optional per-vertex weight map (`array<float>`) multiplying `mass_density` (averaged onto tetrahedra). Useful for weighted bottoms or uneven density distributions. Leave empty for uniform mass.

##### `stiffness_weights`

Optional per-vertex weight map (`array<float>`) multiplying `stiffness` (averaged onto tetrahedra). Paint rigid cores (`5.0`) next to squishy exteriors (`0.2`). Leave empty for uniform stiffness.

##### `rest_positions`

Optional array of 3D rest-state vertex positions (in scene units) for the undeformed reference tetrahedra. Leave empty to use the start-frame mesh pose.

##### `surface_only_output`

When enabled, strips all interior tetrahedral vertices on output and returns **only the exterior boundary surface mesh** (while still simulating the full volumetric tetrahedral mesh on the GPU). Cuts Maya/Bifrost viewport geometry transfer, normal calculation, and disk cache size by **30-60%** with zero change to the physics.

#### Outputs

##### `tet_source`

The packaged NeDO tetrahedral source array. Connect directly to `simulate_nedo.sources`.

---

<a id="make_nedo_strand"></a>
### `make_nedo_strand`

![make_nedo_strand in Bifrost Graph Editor](images/make_nedo_strand.png)

Simulates Bifrost `strands` (hair, cables, ropes, wires, tassels) inside the NeDO neural physics solver by wrapping each strand into a thin ribbon strip or 3-sided prism tube on the GPU and reconstructing deformed Bifrost strands on `simulate_nedo.strand_geo`.

Connect `strand_source` directly to `simulate_nedo.sources`.

#### Inputs

##### `strands`

One or more Bifrost `strands` geometry objects (for example from `construct_strands` or Maya curves converted to strands). Supports fan-in.

##### `enable`

Enables or disables this strand source.

##### `start_frame`

The frame on which this strand source enters the simulation.

##### `initial_velocity`

Initial launch velocity in **scene units per second** (`cm/s` in Maya).

##### `ribbon_width`

Cross-sectional thickness of the internal collision ribbon or tube in **scene units (cm in Maya)** (default `0.5` cm). Larger values make cables stiffer and prevent thin strands from slipping through colliders.

##### `profile`

Cross-section geometry used internally by the cloth solver:

- **`Ribbon Strip`** *(default)*: Lightweight 2-vertex-per-point flat strip (fastest, ideal for hair locks, ribbons, and dense fur guides).
- **`Cable Tube`**: 3-vertex-per-point triangular prism tube (adds torsional/twisting resistance for thick cables, hoses, and ropes).

##### `pin_roots`

Automatically pins the first vertex (root) of every strand to its live per-frame world position (default `true`). Animating or deforming the scalp/emitter mesh automatically drives all hair roots inside CUDA Graph with zero extra constraint nodes. Disable for free-falling ropes or unpinned cables.

##### `mass_density`

Areal mass density of the strand ribbon in **kg/m^2** (default `2.0`). Thin ribbons have much smaller surface area than cloth sheets, so values of `1.5 - 4.0` give hair and cables realistic weight.

##### `stretch_stiffness`

Tensile stiffness along the strand length (default `25.0`). Increase for inextensible steel cables or ropes.

##### `area_stiffness`

Cross-section preservation stiffness (default `25.0`).

##### `bend_stiffness`

Out-of-plane bending stiffness controlling curl retention and cable stiffness (default `0.005`). Use `0.0005 - 0.002` for soft hair and `0.02 - 0.1` for stiff cables.

##### `friction`

Coefficient of friction against colliders and other strands (`0.0` to `1.0`, default `0.4`).

##### `damping`

Local air damping applied only to this strand source (`0.0` to `10.0`, default `1.5`). Calms hair and cables after collisions without affecting cloth or soft bodies simulated in the same `simulate_nedo` node.

> **Tip:** Enable any `diagnostic_display` mode on `nedo_solver_settings` and toggle **`D`** on your `terminal` node to visually inspect the exact simulated 3D **Ribbon Strip** or **Cable Tube** proxy mesh at your current `ribbon_width`.

#### Outputs

##### `strand_source`

The packaged NeDO strand source array. Connect directly to `simulate_nedo.sources`.

---

<a id="make_nedo_collider"></a>
### `make_nedo_collider`

![make_nedo_collider in Bifrost Graph Editor](images/make_nedo_collider.png)

Defines one or more polygon meshes as collision obstacles for the NeDO solver, exposing only the collision properties that NeDO actively uses.

Connect `collider` to `simulate_nedo.colliders`. You may also use native `Simulation::Common::collider` nodes interchangeably.

#### Inputs

##### `geometry`

One or more obstacle polygon meshes (characters, floors, props). Supports fan-in. Deforming/animated meshes are linearly interpolated across substeps automatically.

##### `enable`

Enables or disables this collider.

##### `start_frame`

First frame on which this collider is active. Before `start_frame`, the collider is ignored by the solver.

##### `use_end_frame`

When enabled, deactivates this collider after `end_frame`.

##### `end_frame`

Last frame on which this collider is active (only used when `use_end_frame` is `true`).

##### `offset`

Surface collision offset in **scene units (cm in Maya)** added on top of `nedo_solver_settings.collision_thickness`. Increase slightly (e.g. `0.2 - 0.5` cm) if fast-moving character limbs poke through tight garments.

##### `friction`

Surface friction coefficient for cloth/soft bodies sliding against this collider (`0.0` = ice/frictionless, `0.6` = default fabric-on-skin/floor, `1.0` = high grip).

#### Outputs

##### `collider`

The packaged NeDO collider object. Connect directly to `simulate_nedo.colliders`.

---

<a id="tetrahedralize_mesh"></a>
### `tetrahedralize_mesh`

![tetrahedralize_mesh in Bifrost Graph Editor](images/tetrahedralize_mesh.png)

Converts any surface polygon mesh into a volumetric tetrahedral mesh ready for `make_nedo_tet`.

The resulting `tet_indices` are embedded directly into `out_mesh` so you can wire `out_mesh` straight into `make_nedo_tet.geometry` without wiring `tet_indices` manually.

#### Inputs

##### `mesh`

Input surface polygon mesh to tetrahedralize (closed watertight meshes work best; `fTetWild` also handles slightly imperfect or self-intersecting meshes).

##### `mode`

Tetrahedralization algorithm dropdown:

- **`fTetWild`** *(default)* — High-quality boundary-conforming tetrahedral mesher (`pytetwild`). Preserves sharp surface detail and produces well-shaped interior tetrahedra.
- **`VoxelCage`** — Fast regular BCC voxel-lattice tetrahedralizer. Ideal for ultra-fast prototyping or uniform squishy grids.

##### `tet_size_ratio`

Target tetrahedron edge length as a fraction of the mesh bounding-box diagonal (default `0.05` = 5% of bbox diagonal). Smaller values (`0.02 - 0.03`) produce finer, higher-resolution soft bodies; larger values (`0.08 - 0.12`) are coarser and faster.

##### `voxel_size`

Explicit voxel cell size in **scene units (cm in Maya)** when `mode` is set to `VoxelCage`. Leave at `0.0` to compute automatically from `tet_size_ratio`.

##### `optimize_quality`

Runs `fTetWild` mesh quality optimization passes (default `true`). Disable for faster meshing when visual quality is less critical.

##### `surface_tolerance`

Relative surface envelope tolerance for `fTetWild` (default `0.001`). Controls how tightly the tetrahedralized surface conforms to the input mesh.

#### Outputs

##### `out_mesh`

The volumetric surface mesh with `tet_indices` embedded as an object property. Connect directly to `make_nedo_tet.geometry`.

##### `tet_indices`

Flat array of 0-based tetrahedral vertex indices (`4 * num_tets` integers), also exposed for inspection or custom wiring.

---

## Constraints

<a id="nedo_pin_constraint"></a>
### `nedo_pin_constraint`

![nedo_pin_constraint in Bifrost Graph Editor](images/nedo_pin_constraint.png)

Hard-pins selected vertices of a cloth or soft-body mesh so they cannot move freely.

Pins can lock vertices in place at their start-frame positions, follow an animated `target_geometry` mesh, or follow explicit per-frame `target_positions`.

> **Tip (Direct Component Tag Wiring):** Wire your source mesh into `geometry` and type a Maya Component Tag name (for example `pin_mast`) into `component_tag`. NeDO automatically resolves `target_domain`, `source_index`, and the tagged vertex indices with no extra `get_component_tag` nodes required.

> **Tip (Dynamic Pin Release):** Connect an animated `array<float>` (`1.0` = pinned, `0.0` = released) into **`Weight Maps -> weights`** to release pinned vertices mid-simulation without breaking CUDA Graph capture.

#### Inputs

##### `geometry`

Optional source mesh to pin. Wiring a mesh here visually shows which object is constrained, automatically resolves `target_domain` and `source_index`, and supplies the mesh for `component_tag` lookup.

##### `enable`

Enables or disables this pin constraint.

##### `component_tag`

Optional Maya Component Tag or Bifrost point tag name (for example `pin_mast` or `point_pin_mast_tag`). Used automatically when `vertex_indices` is empty.

##### `vertex_indices`

Optional explicit array of 0-based vertex indices on the simulated mesh to pin. Overrides `component_tag` when non-empty.

##### `target_geometry`

Optional animated polygon mesh whose vertex positions drive the pinned vertices each frame. If left empty, vertices are pinned to their start-frame positions (unless `target_positions` is supplied).

##### `target_positions`

Optional explicit array of 3D target positions (in scene units, same length as `vertex_indices`) to drive the pinned vertices directly each frame.

##### `weights`

Optional animated per-vertex weight array (`array<float>`, matching `vertex_indices` length or full mesh vertex count). `1.0` keeps the vertex pinned; animating a weight to `0.0` dynamically releases the vertex mid-simulation inside CUDA Graph. Leave empty for permanent hard pins.

##### `target_domain`

Which simulation domain this constraint applies to: **`cloth`** (default) or **`tet`**. Automatically detected when `geometry` is wired.

##### `source_index`

0-based index of the source mesh within the chosen domain (for multi-source scenes). Automatically detected when `geometry` is wired; leave at `0` for single-source scenes.

#### Outputs

##### `constraint`

The packaged constraint array. Connect directly to `simulate_nedo.constraints`.

---

<a id="nedo_attach_constraint"></a>
### `nedo_attach_constraint`

![nedo_attach_constraint in Bifrost Graph Editor](images/nedo_attach_constraint.png)

Softly attaches selected vertices of a cloth or soft-body mesh to their closest points on an animated `target_geometry` (or to their start-frame positions if no target is connected) using spring energy.

Unlike `nedo_pin_constraint` (which overrides positions rigidly), `nedo_attach_constraint` allows elastic compliance controlled by `stiffness`. Enable `diagnostic_display = Constraint Tension` on `nedo_solver_settings` to visualize live attach spring strands colored by tension in the viewport.

> **Tip (Direct Component Tag Wiring):** Wire your simulated mesh into `geometry` and type a Maya Component Tag name (for example `left_clamp`) into `component_tag`. NeDO automatically resolves `target_domain`, `source_index`, and the tagged vertex indices with no extra `get_component_tag` nodes required.

> **Tip (Dynamic Detach / Falloff):** Connect an animated `array<float>` (`0.0` to `1.0`) into **`Weight Maps -> weights`** to soften or detach vertices procedurally every frame inside CUDA Graph.

#### Inputs

##### `geometry`

Optional simulated source mesh to attach. Wiring a mesh here makes the graph self-documenting, automatically resolves `target_domain` and `source_index`, and supplies the mesh for `component_tag` lookup.

##### `enable`

Enables or disables this attachment constraint.

##### `binding_mode`

Controls how source vertices bind to `target_geometry`:

- **`Closest Surface`** *(default)*: On `start_frame`, each vertex binds to its closest triangle (barycentric coordinates + local offset) on `target_geometry` (or collider if no target is wired). Ideal for attaching cloth to character bodies or clamps.
- **`Match Vertex (Goal)`**: 1:1 Maya nCloth *Input Mesh Attract* / Vellum *Pin to Target* mode where vertex `i` tracks vertex `i` of an animated `target_geometry` mesh directly. Leave `vertex_indices` and `component_tag` empty to track the entire mesh, and animate `Weight Maps -> weights` (`1.0 -> 0.0`) to hand off smoothly from keyframed animation into full NeDO physics.

##### `component_tag`

Optional Maya Component Tag or Bifrost point tag name (for example `left_clamp` or `point_left_clamp_tag`). Used automatically when `vertex_indices` is empty.

##### `vertex_indices`

Optional explicit array of 0-based vertex indices on the simulated mesh to attach. Overrides `component_tag` when non-empty.

##### `target_geometry`

Optional animated polygon mesh to attach vertices to. On the start frame, each vertex binds to its closest triangle (barycentric coordinates) on `target_geometry` and follows it smoothly as the target moves or deforms. Leave empty to attach to start-frame world positions.

##### `stiffness`

Spring stiffness pulling the attached vertices toward their target positions (default `1000.0`). Higher values (`5000 - 50000`) create tighter, near-rigid tracking.

##### `damping_ratio`

Critical velocity damping ratio (`0.0` to `2.0`, default `0.0`) opposing relative velocity between each attached vertex and its moving target. Values around `0.5 - 1.0` smoothly settle `Match Vertex (Goal)` handoffs without elastic overshoot or ringing.

##### `max_distance`

Maximum search radius (in scene units) when binding vertices to `target_geometry`. `0.0` means unlimited search distance.

##### `weights`

Optional animated per-vertex weight array (`array<float>`, matching `vertex_indices` length or full mesh vertex count) multiplying `stiffness` every frame inside CUDA Graph. Animate from `1.0` to `0.0` (e.g. with a Bifrost field or animated distance volume) to dynamically detach or soften attachments mid-simulation.

##### `target_domain`

Which simulation domain this constraint applies to: **`cloth`** (default) or **`tet`**. Automatically detected when `geometry` is wired.

##### `source_index`

0-based index of the source mesh within the chosen domain. Automatically detected when `geometry` is wired; leave at `0` for single-source scenes.

#### Outputs

##### `constraint`

The packaged constraint array. Connect directly to `simulate_nedo.constraints`.

---

<a id="nedo_stitch_constraint"></a>
### `nedo_stitch_constraint`

![nedo_stitch_constraint in Bifrost Graph Editor](images/nedo_stitch_constraint.png)

Stitches pairs of vertices (or vertex-to-edge pairs) together across cloth panels to form seams, with optional breakable tearing (`break_distance`) and animated procedural unzipping (`Weight Maps -> weights`, `1.0` = stitched, `0.0` = open) running inside CUDA Graph.

Enable `diagnostic_display = Constraint Tension` on `nedo_solver_settings` to visualize live stitch seams as colored strands in the viewport as they stretch and break.

#### Inputs

##### `geometry`

Optional fan-in port accepting the cloth or soft-body meshes to sew in `Auto Proximity` mode. Wiring meshes here visually shows which panels are stitched and limits proximity search to those sources. Leave empty in `Auto Proximity` mode to sew all sources/islands in the domain.

##### `enable`

Enables or disables this stitch constraint.

##### `stitch_mode`

Controls how stitch pairs are defined:

- **`Manual Indices`** *(default)*: Uses the explicit `vertex_indices` array (2-index vertex pairs or 3-index vertex-to-edge triplets).
- **`Auto Proximity`**: Automatically finds and stitches nearby vertices across separate sources or disconnected cloth panels within `stitch_radius` on frame 1 using a single node.

##### `stitch_radius`

Maximum search distance in **scene units (cm in Maya)** for `Auto Proximity` mode (default `1.0` cm). Ignored in `Manual Indices` mode.

##### `vertex_indices`

Flat array of vertex indices defining the stitches in `Manual Indices` mode:
- **2-index pairs** (`[a0, b0, a1, b1, ...]`): vertex-to-vertex stitches (e.g. via Bifrost `interleave_array` of two seam edge lists).
- **3-index triplets** (`[v0, e0a, e0b, ...]`): vertex-to-edge stitches weighted by `edge_ratios`.

##### `stiffness`

Seam stiffness holding the stitched vertices together (default `1000.0`).

##### `break_distance`

Distance in **scene units (cm in Maya)** beyond which a stitch seam snaps permanently. Set to `0.0` (default) for unbreakable stitches. Useful for ripping garments along seams or slicing panels with an animated collider.

##### `edge_ratios`

Optional barycentric interpolation weights (`0.0` to `1.0`) for 3-index vertex-to-edge stitches. Leave empty for standard 2-index vertex-to-vertex seams.

##### `weights`

Optional animated per-stitch weight array (`array<float>`, one per stitch pair/triplet) multiplying `stiffness` every frame inside CUDA Graph. Animate weights from `1.0` to `0.0` to procedurally unzip or release seams over time (combines with `break_distance`).

##### `target_domain`

Which simulation domain this constraint applies to: **`cloth`** (default) or **`tet`**. Automatically detected when `geometry` is wired.

##### `source_index`

0-based index of the source mesh within the chosen domain (used in `Manual Indices` mode). Leave at `0` for single-source scenes.

#### Outputs

##### `constraint`

The packaged constraint array. Connect directly to `simulate_nedo.constraints`.

---

<a id="nedo_glue_constraint"></a>
### `nedo_glue_constraint`

![nedo_glue_constraint in Bifrost Graph Editor](images/nedo_glue_constraint.png)

Automatically detects nearby vertex pairs across cloth or soft-body pieces on the start frame and glues them together with optional breakable springs (`break_distance`) and animated per-vertex peeling/release (`Weight Maps -> weights`) running inside CUDA Graph.

Enable `diagnostic_display = Constraint Tension` on `nedo_solver_settings` (and toggle the `D` diagnostic terminal switch) to visualize all intact glue bonds as live colored strands in the viewport, making it easy to tune `glue_radius` on frame 1 and watch bonds break during playback.

#### Inputs

##### `geometry`

Optional fan-in port accepting the meshes to glue together. Wiring pieces here makes the graph self-documenting, automatically detects `target_domain`, and limits auto-glue to the wired pieces. Leave empty in `All Sources (Auto)` mode to glue all touching sources and disconnected mesh islands in the domain.

##### `enable`

Enables or disables this glue constraint.

##### `glue_mode`

Controls which pieces are glued together on frame 1:

- **`All Sources (Auto)`** *(default)*: Automatically glues every touching pair of sources **and** any disconnected mesh islands/shards (such as a Voronoi-shattered wall merged into one mesh) within `glue_radius` using a single node. No manual `source_index_a` / `source_index_b` wiring required.
- **`Source Pair (A <-> B)`**: Glues only vertices between `source_index_a` and `source_index_b`.

##### `glue_radius`

Maximum distance in **scene units (cm in Maya)** between vertices of different sources or islands on the start frame to create a glue bond (default `1.0` cm).

##### `stiffness`

Spring stiffness holding glued vertex pairs together (default `5000.0`).

##### `break_distance`

Distance in **scene units (cm in Maya)** beyond which a glue bond breaks permanently. Set to `0.0` (default) for unbreakable bonds.

##### `source_index_a`

0-based index of the first source mesh to glue (only used when `glue_mode` is `Source Pair (A <-> B)`, default `0`).

##### `source_index_b`

0-based index of the second source mesh to glue (only used when `glue_mode` is `Source Pair (A <-> B)`, default `1`).

##### `weights`

Optional animated per-vertex weight array (`array<float>`, matching `source_index_a` vertex count) multiplying glue bond stiffness every frame inside CUDA Graph. Animate weights from `1.0` to `0.0` (e.g. via a moving Bifrost volume/field) to dynamically peel or break glue bonds.

##### `target_domain`

Which simulation domain this constraint applies to: **`cloth`** (default) or **`tet`**. Automatically detected when `geometry` is wired.

#### Outputs

##### `constraint`

The packaged constraint array. Connect directly to `simulate_nedo.constraints`.

---

<a id="nedo_pressure_constraint"></a>
### `nedo_pressure_constraint`

![nedo_pressure_constraint in Bifrost Graph Editor](images/nedo_pressure_constraint.png)

Adds closed-mesh internal air pressure (volume preservation and inflation) to a NeDO cloth source, ideal for balloons, inflatable cushions, tires, and soft air-filled props.

Connect `constraint` to `simulate_nedo.constraints`. Optionally wire the target cloth mesh into `geometry` to auto-resolve `target_domain` and `source_index` visually.

#### Inputs

##### `geometry`

Optional visual reference to the closed cloth mesh this pressure constraint acts on. Automatically resolves `target_domain` and `source_index`.

##### `enable`

Enables or disables this pressure constraint.

##### `pressure_scale`

Target volume multiplier relative to the start-frame enclosed volume (`1.0` = hold original rest volume, `1.5` = inflate to 150% volume, `0.5` = deflate to 50% volume). Can be keyframed live over time without resetting the simulation.

##### `pump_rate`

Continuous inflation or deflation rate in rest-volume fraction per second, similar to Maya nCloth Pump Rate (`0.0` = steady pressure, `+0.5` = inflates by +50% of rest volume per second, `-0.5` = deflates by -50% per second). Runs live inside CUDA Graph with zero rebuilds.

##### `stiffness`

Bulk pressure stiffness resisting volume change (default `15.0`). Typical cloth range: `2 - 8` (soft, easily squashed pouch), `10 - 30` (firm inflated balloon), `50 - 100` (taut high-pressure tire).

##### `target_domain`

Solver domain (`cloth` or `tet`). Automatically resolved when `geometry` is connected.

##### `source_index`

0-based source index within the target domain. Automatically resolved when `geometry` is connected.

#### Outputs

##### `constraint`

The packaged NeDO pressure constraint array. Connect directly to `simulate_nedo.constraints`.

---

<a id="nedo_distance_constraint"></a>
### `nedo_distance_constraint`

![nedo_distance_constraint in Bifrost Graph Editor](images/nedo_distance_constraint.png)

Creates spring distance constraints between vertex pairs, either automatically by proximity on connected `geometry` meshes or explicitly from custom Bifrost `strands` (where each strand segment connects its nearest mesh vertices).

Enable `nedo_solver_settings -> Diagnostics -> Constraint Tension` to visualize all active distance springs as live colored strands in Viewport 2.0.

#### Inputs

##### `geometry`

One or more simulated meshes to bind with distance springs. Supports fan-in. When `strands` is empty, vertex pairs within `max_distance` are linked automatically.

##### `strands`

Optional Bifrost `strands` object defining explicit spring connections. Each strand's start and end points snap to their nearest mesh vertices on frame 1.

##### `enable`

Enables or disables this distance constraint.

##### `max_distance`

Maximum search radius in **scene units (cm in Maya)** used to generate proximity pairs when `strands` is not connected (default `5.0` cm).

##### `rest_scale`

Multiplier applied to each spring's start-frame rest length (`1.0` = hold rest distance, `0.7` = contract like bungee cords, `1.3` = expand).

##### `stiffness`

Spring stiffness resisting stretch and compression (default `500.0`).

##### `break_distance`

Stretch distance threshold in **scene units (cm in Maya)** above which an individual spring permanently snaps (`0.0` = unbreakable).

##### `target_domain`

Solver domain (`cloth` or `tet`). Automatically resolved when `geometry` is connected.

##### `source_index`

0-based source index within the target domain. Automatically resolved when `geometry` is connected.

#### Outputs

##### `constraint`

The packaged NeDO distance constraint array. Connect directly to `simulate_nedo.constraints`.

---

<a id="nedo_struts_constraint"></a>
### `nedo_struts_constraint`

![nedo_struts_constraint in Bifrost Graph Editor](images/nedo_struts_constraint.png)

Automatically generates internal structural support struts across the interior of a closed cloth mesh (similar to Houdini Vellum Struts), turning hollow shells into lightweight, squishy soft bodies without tetrahedral meshing.

Enable `nedo_solver_settings -> Diagnostics -> Constraint Tension` to inspect the generated internal struts as live colored strands in Viewport 2.0.

#### Inputs

##### `geometry`

Optional visual reference to the closed cloth mesh to brace with internal struts. Automatically resolves `target_domain` and `source_index`.

##### `enable`

Enables or disables this struts constraint.

##### `strut_count`

Target number of internal cross-mesh struts generated along inward vertex normals on the start frame (default `256`). Higher counts produce firmer, more uniform structural support.

##### `stiffness`

Axial stiffness of the internal struts (default `10.0`). Typical cloth range: `1 - 5` (soft plush cushion), `8 - 25` (bouncy squishy ball), `40 - 100` (firm rubber).

##### `max_distance`

Optional maximum strut length in **scene units (cm in Maya)** (`0.0` = auto-detect from mesh bounding box).

##### `break_distance`

Stretch threshold in **scene units (cm in Maya)** above which an internal strut permanently snaps (`0.0` = unbreakable). Useful for crushable cans or collapsible packaging.

##### `target_domain`

Solver domain (`cloth` or `tet`). Automatically resolved when `geometry` is connected.

##### `source_index`

0-based source index within the target domain. Automatically resolved when `geometry` is connected.

#### Outputs

##### `constraint`

The packaged NeDO struts constraint array. Connect directly to `simulate_nedo.constraints`.

---
