# Changelog

All notable changes to **NeDO for Maya Bifrost** are documented in this file.

## [1.3.0] (2026-12-19)

### Added
- **Closed-Cloth Volume, Distance & Internal Strut Constraints:**
  - **`nedo_pressure_constraint`**: Volume-normalized closed-cloth pressure inside CUDA Graph with animated `pressure_scale`, Maya nCloth-style `pump_rate` inflation/deflation over time, and live pressure force visualization in the `Constraint Tension` diagnostic heatmap.
  - **`nedo_distance_constraint`**: Arbitrary point-pair distance springs built from proximity (`geometry` fan-in) or Bifrost `strands`, with `rest_scale`, `stiffness`, and `break_distance`.
  - **`nedo_struts_constraint`**: Automatic interior cross-bracing struts (`strut_count`, `stiffness`, `max_distance`, `break_distance`) for plush or pillow-like closed cloth, rendered as live diagnostic strands when `Constraint Tension` is enabled.
- **GPU Elastoplasticity (`make_nedo_cloth` & `make_nedo_tet` → `Plasticity`):**
  - Added `enable_plasticity`, `yield_threshold`, `plastic_rate`, and `max_plastic_strain` with in-place Warp GPU kernels updating tetrahedral rest shape, cloth in-plane rest strain, and shell crease hinge springs with zero CUDA Graph rebuilds.
- **Hair, Cables & Ropes (`make_nedo_strand` + `simulate_nedo.strand_geo`):**
  - Simulate native Bifrost `strands` as 3D `Ribbon Strip` or `Cable Tube` meshes with configurable `ribbon_width`, automatic animated root pinning (`pin_roots`), full Bifrost influence support, and 3D simulated profile visualization in `diagnostic_geo`.
- **Per-Source Local Damping (`make_nedo_cloth`, `make_nedo_tet`, `make_nedo_strand`):**
  - Added a local `damping` slider on every source node, injected into the GPU drag buffer inside CUDA Graph so individual objects can settle cleanly without slowing down the rest of the scene.
- **Maya Interactive Grab Brush (`NeDO → Interactive Grab Brush...`):**
  - Real-time 3D ray-projected viewport grab/push brush streaming impulses over Windows shared memory with zero CUDA Graph rebuilds, a 3D viewport brush ring, `Shift+Drag` radius control, and `Ctrl+Drag` strength control.
- **Live-State `modulate_influence` Support (`simulate_nedo`):**
  - Added a lightweight C++ previous-frame state cache (`nedo_prepare_influence_sources`) and switched `simulate_nedo` to single-pass live `apply_fields` evaluation using each source's live deformed `point_position` and `point_velocity` (converted to m/s). `modulate_influence` (e.g. `property = "point_velocity"` or world-space field masks) now responds live to the simulation with zero CUDA Graph rebuilds and zero overhead when no influences are connected.
  - Upgraded `scenes/02_flag_wind_component_tag.ma` with stronger directional wind, rolling turbulence waves, and a high-frequency trailing-edge flutter modulated by live `point_velocity` via `modulate_influence`.
- **Performance & Solver Controls (`nedo_solver_settings` → `Performance`):**
  - Exposed `use_tf32`, `use_torch_compile`, `deterministic_mode`, and `collision_search_mode` (`Standard (Spatial Hash)`, `Fast Dense (Meshlet)`, `Fast Coherent (BVH8)`).
  - Updated and pinned upstream `zhojyu/nedo` to commit `7fdfb8c0` in `scripts/setup_portable_runtime.ps1` for reproducible installs, wiring upstream's new two-stage GPU `counting` collision backend into `Fast Dense (Meshlet)` and `Fast Coherent (BVH8)`.
- **Four New Demo Scenes:**
  - `scenes/18_pressure_balloon_and_struts.ma`: Inflatable pressure balloon (`pump_rate`) + internal-strut squishy ball.
  - `scenes/19_elastoplastic_dent_crumple.ma`: Hydraulic press crushing an aluminum soda can + shrinking sphere crumpling a paper sheet into a ball.
  - `scenes/20_strands_hair_and_cables.ma`: Bifrost strands (`make_nedo_strand`) with root pinning and 3D profile diagnostics.
  - `scenes/21_interactive_sofa_grab.ma`: Interactive living-room sofa collider with a throw blanket, a pressurized down pillow (`nedo_pressure_constraint`), and a strut-stuffed foam pillow (`nedo_struts_constraint`) for real-time viewport grabbing and draping.

### Fixed
- **Collider `start_frame` / `use_end_frame` Sweep Bug:** Snapped collider interpolation on activation/deactivation park teleports in `session.py` so deactivating a collider mid-simulation never sweeps through geometry.
- **Self-Collision Friction Override:** Fixed `override_self_collision_friction = false` so cloth-on-cloth friction falls back to each source node's own `friction` value.
- **IPC `Esc` Interrupt Failsafe:** Replaced blocking named-pipe reads in `nedo_ipc_client.cpp` with interruptible polling so pressing `Esc` can abort a stalled worker step.

---

## [1.2.0] (2026-12-16)

### Added
- **Visual Per-Vertex Mesh Diagnostics, Live Bond Strands & Data Browser Metrics (`nedo_solver_settings` → `Diagnostics`):**
  - **`diagnostic_display`** dropdown (`Off`, `Strain / Stretch`, `Contact Force`, `Bending / Creases`, `Constraint Tension`, `Velocity / Speed`) renders a live 5-stop **Blue → Cyan → Green → Yellow → Red** heatmap directly onto `simulate_nedo.diagnostic_geo` via Bifrost's native `assign_diagnostic_material`, and writes per-point float properties (`nedo_strain`, `nedo_contact_force`, `nedo_bending`, `nedo_constraint_tension`, `nedo_speed`) onto `cloth_mesh` / `tet_mesh` for `point_scope`. In `Constraint Tension` mode, intact glue bonds, stitch seams, and attach springs are also emitted as live colored Bifrost strands that stretch and disappear as bonds break. Switching modes or `diagnostic_range` never resets the simulation.
  - **`compute_energy`** toggle evaluates scalar potential energy terms (`energy_total`, `energy_elastic`, `energy_bending`, `energy_contact`, `energy_stitch`), logs a 1-line convergence summary to Maya's Output Window, and exposes all timing & energy metrics directly inside Bifrost's **Data Browser** under `diagnostic_geo → #0 → nedo_metrics` (as well as top-level properties for `get_property`).
- **Streamlined Constraint UX (Visual `geometry` Wiring, Direct `component_tag`, Auto-Glue & Auto-Proximity Stitch):**
  - **`nedo_glue_constraint`**: Added `geometry` fan-in port and `glue_mode` (`All Sources (Auto)` default, `Source Pair (A <-> B)`). One node now glues all touching sources and disconnected mesh islands/shards (e.g. Voronoi fracture) within `glue_radius` on frame 1. Updated Demo 11 from 9 glue nodes down to 1.
  - **`nedo_stitch_constraint`**: Added `geometry` fan-in port, `stitch_mode` (`Manual Indices` | `Auto Proximity`), and `stitch_radius` so separate garment panels or mesh islands can be sewn by proximity in a single node.
  - **`nedo_pin_constraint` & `nedo_attach_constraint`**: Added optional `geometry` and `component_tag` ports that auto-resolve `target_domain`, `source_index`, and Maya/Bifrost component tag indices directly with no extra `get_component_tag` or `compute_on_frame` nodes required. Updated Demos 02 and 03 to showcase this workflow.
  - **Independent Per-Constraint Stiffness:** Multiple `nedo_attach_constraint`, `nedo_stitch_constraint`, and `nedo_glue_constraint` nodes in the same graph now each honor their own `stiffness` value independently.
- **Surface-Only Tet Output (`make_nedo_tet` → `Advanced` → `surface_only_output`):**
  - Strips interior tetrahedral vertices on output while still simulating the full volumetric tetrahedral mesh on the GPU. This cuts Maya/Bifrost viewport transfer, normal calculation, and cache size by **30-60%** with zero physics change. Enabled across all volumetric soft-body demos (`08`, `09`, `10`, `11`, `13`, `17`).
- **Self-Collision Friction Override & Rest Exclusion Radius (`nedo_solver_settings` → `Collisions`):**
  - **`override_self_collision_friction`** + **`self_collision_friction`**: Decouple cloth-on-cloth / layer-to-layer friction from collider/body friction.
  - **`rest_exclusion_radius`**: Exclude nearby rest-pose primitives from self-collision to eliminate start-frame jitter on dense features (spiky soft bodies, tight garment seams).
- **New Real-Time Softbody Demo Scene (`scenes/17_squishy_softbody_realtime.ma`):**
  - Spiky volumetric softbody tetrahedralized once on frame 1 (`fTetWild` + `compute_on_frame`) tumbling down angled ramps with full self-collision, `surface_only_output`, and `rest_exclusion_radius`.

### Performance
- **C++ Static-Topology Fast Path (`nedo_amino_ops.cpp`):** Replaced per-frame CPU fan triangulation and element-by-element vertex loops with zero-allocation raw topology hashing, lazy frame-1 triangulation, and `std::memcpy` vertex scatter for noticeably faster playback on dense meshes.

---

## [1.1.0] (2026-12-14)

### Architecture
The public upstream `zhojyu/nedo` repository is a simplified release containing the core neural optimizer, base elasticity, contact, and stitches. It does not include the experimental cloth-tearing or fracture scripts shown in the NeDO paper videos. Because NeDO's local graph neural network is topology-agnostic (no retraining needed for fracture), tearing is handled in the physics wrapper around the solver.

In **v1.0.0**, dynamic mesh resizing disabled CUDA Graph capture and triggered 300–800 ms solver rebuilds (~5–12 FPS). In **v1.1.0**, tearing operates **in-place on fixed-capacity GPU buffers** so CUDA Graph capture stays active across the entire simulation (**5×–10× speedup**, 0 recaptures, ~2 ms frame-1 reset).

### Added
- **Real-Time CUDA-Graph Cloth Tearing (`make_nedo_cloth` → `tear_mode`):**
  - **`Triangle Erosion`** *(default, fastest)*: Deactivates over-stretched triangles and adjacent bends in-place on GPU inside the captured CUDA Graph (**0 recaptures**, ~50–65 FPS on 2k-tri cloth, ~2 ms instant frame-1 reset).
  - **`Pre-Split Seams`** *(clean rip)*: Pre-splits tearable cloth edges on frame 1 into coincident triangle corners coupled by material-scaled weld bonds that snap directionally in-place on GPU (**0 recaptures**, **0 missing triangles**, ~40–55 FPS when masked via `tear_weights`).
  - **`Dynamic Edge Split`** *(optimized legacy)*: Keeps CUDA Graph active on all intact frames via a lightweight GPU stretch check and batches splits per frame.
- **Two New Real-Time Tearing Demo Scenes:**
  - `scenes/15_cloth_tear_ball_drop.ma`: Heavy sphere punching straight through a 2,048-triangle taut cloth net (`Triangle Erosion` default, with in-graph note to compare `Dynamic Edge Split`).
  - `scenes/16_cloth_tear_pull_apart.ma`: Pre-painted `Pre-Split Seams` demo (`nedo_tear_mask` color set): top-pinned hanging cloth ripped straight up the middle by two opposing bottom clamps with zero missing triangles.
- **Multi-Version Prebuilt Binaries:** Added prebuilt Windows x64 releases for **Maya 2027.2 + Bifrost 3.3.0.16**, **Maya 2027.2 + Bifrost 3.2.0.8**, and **Maya 2026 + Bifrost 3.3.0.16**.
- Updated `make_nedo_cloth` Info-tab documentation, `docs/NODES.md`, and refreshed Maya 2027 node screenshots.

### Performance
- Removed the CUDA Graph fallback when tearing is enabled, delivering a **5x-10x speedup** on cloth tearing simulations and eliminating 300-800 ms per-tear solver rebuild stalls.

---

## [1.0.0] (2026-12-11)

### Initial Public Release
- 10 native `Simulation::NeDO` Bifrost nodes with collapsible `UILayout` groups, `ComboBox` dropdowns, direct physical sliders, and built-in Info-tab documentation.
- Unified two-way cloth ↔ volumetric tetrahedral soft/rigid body solver with CUDA Graph capture, native Bifrost influences (`wind`, `turbulence`, `drag`), paintable per-vertex `Weight Maps`, `initial_velocity`, and zero-rebuild deferred `start_frame` activation.
- Mass-normalized implicit Kelvin-Voigt `damping_ratio` on `nedo_attach_constraint` (`Closest Surface` & `Match Vertex (Goal)` modes).
- Automatic watertight collider detection (`ray_parity` vs `normal_sign`), in-graph `tetrahedralize_mesh` (`fTetWild` / `VoxelCage`), and Maya `NeDO` top menu.
- 14 curated demo scenes with native `bifrostGraphShape` Viewport 2.0 shading and color-coded graph stage backdrops.
- Prebuilt Windows x64 binary for **Maya 2027.2 + Bifrost 3.2.0.8** and zero-admin PowerShell installer (`scripts/install.ps1`) with automatic build-from-source for Maya 2025/2026/2027.
