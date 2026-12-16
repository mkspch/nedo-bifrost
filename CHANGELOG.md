# Changelog

All notable changes to **NeDO for Maya Bifrost** are documented in this file.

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
