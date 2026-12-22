# NeDO for Maya Bifrost

A native-feeling **Autodesk Maya / Bifrost** integration of **[NeDO (Neural Deformable Optimizer)](https://zhoujingyu.com/nedo/)**, a GPU-accelerated neural physics solver for cloth and tetrahedral soft/rigid bodies, designed around Bifrost's standard simulation graph workflow (`sources`, `colliders`, `influences`, `constraints`, `settings`).

## Features
- **Two-Way Cloth ↔ Soft/Rigid Body Coupling:** Simulate cloth and multiple volumetric tetrahedral objects with independent per-source materials, paintable per-vertex `Weight Maps` (`vary_source_property`), `initial_velocity`, and **zero-rebuild deferred `start_frame` activation** inside one pre-allocated CUDA Graph.
- **Artist-Friendly Bifrost UX:** Direct physical material sliders, native Bifrost dropdown menus, collapsible parameter groups, unified Maya scene units (`cm`), `substeps` stepping, and built-in Info-tab docs + hover tooltips on every port.
- **Critically Damped Goal & Attach Constraints:** `nedo_attach_constraint` supports both `Closest Surface` and 1:1 `Match Vertex (Goal)` (Maya nCloth *Input Mesh Attract* / Vellum *Pin to Target*) with mass-normalized implicit Kelvin-Voigt `damping_ratio` (`1.0` = zero-overshoot critical damping) and animated `weights` inside CUDA Graph.
- **Native Bifrost Influences & Live `modulate_influence`:** Directly supports Bifrost's built-in `wind_influence`, `turbulence_influence`, `drag_influence`, `modulate_influence`, `mask_influence`, and field influences inside CUDA Graph capture. Live previous-frame `point_position` and `point_velocity` (in m/s) are fed back into `apply_fields`, so `modulate_influence` works on live simulation velocities and deformed positions.
- **Automatic Watertight Collider Detection:** Automatically uses fast ray-parity inside/outside testing for closed meshes (SMPL bodies, props) and normal-sign testing for open/single-sided meshes (ground planes, open shells), with a manual `collider_sign_mode` override.
- **Real-Time CUDA-Graph Cloth Tearing & Breakable Seams:** Three GPU-accelerated `tear_mode` options on `make_nedo_cloth`: **`Triangle Erosion`** (~50-65 FPS, 0 CUDA Graph recaptures), **`Pre-Split Seams`** (~35-40 FPS, razor-sharp zero-missing-triangle rips, 0 recaptures), and GPU-gated **`Dynamic Edge Split`**, plus distance-based breakable stitch/glue seams (`break_distance`) inside CUDA Graph.
- **In-Graph Volumetric Meshing & Surface-Only Tet Output:** Built-in `tetrahedralize_mesh` node (`fTetWild` / `VoxelCage` dropdown) converts any closed Maya/Bifrost surface mesh into a simulation-ready tetrahedral mesh, and `make_nedo_tet` → `surface_only_output` strips interior tet vertices on output for **30–60% faster Maya/VP2 geometry I/O and smaller caches**.
- **Per-Layer Self-Collision Controls:** Independent `override_self_collision_friction` / `self_collision_friction` and rest-pose `rest_exclusion_radius` on `nedo_solver_settings` for clean multi-layer cloth sliding and jitter-free spiky soft bodies.
- **Visual Constraint Wiring & Auto-Proximity Glue/Stitch:** Wire meshes directly into `nedo_pin_constraint.geometry` and `nedo_attach_constraint.geometry` with a Maya `component_tag` name (auto-resolving domain, source index, and tagged vertices with no extra `get_component_tag` nodes). `nedo_glue_constraint` (`All Sources (Auto)`) and `nedo_stitch_constraint` (`Auto Proximity`) automatically connect touching sources and disconnected mesh islands/shards in a single node, with independent per-constraint `stiffness`.
- **Visual Per-Vertex Diagnostics, Live Bond Strands & Data Browser Metrics:** Live GPU heatmap overlay on `simulate_nedo.diagnostic_geo` (`Strain / Stretch`, `Contact Force`, `Bending / Creases`, `Constraint Tension`, `Velocity / Speed`) plus live colored Bifrost strands for intact glue, stitch, and attach springs, per-point properties for Bifrost's `point_scope`, and a `nedo_metrics` sub-object (`step_ms`, `fps`, and scalar energy convergence terms) viewable directly in the Data Browser.
- **C++ Static-Topology Fast Path:** Zero-allocation raw topology hashing, lazy frame-1 triangulation, and `memcpy` vertex scatter deliver **+34% faster Maya/Bifrost playback** on dense character garments.
- **Closed-Cloth Pressure, Distance & Internal Strut Constraints:** `nedo_pressure_constraint` adds live inflatable volume control with animated `pressure_scale` and Maya nCloth-style `pump_rate` inside CUDA Graph. `nedo_distance_constraint` and `nedo_struts_constraint` add arbitrary point-pair and cross-bracing internal springs with live diagnostic strand visualization.
- **GPU Elastoplasticity (Metal Denting & Paper Crumpling):** Collapsible `Plasticity` controls (`enable_plasticity`, `yield_threshold`, `plastic_rate`, `max_plastic_strain`) on `make_nedo_cloth` and `make_nedo_tet` update rest strain and shell hinge creases in-place on the GPU with zero CUDA Graph rebuilds.
- **Hair, Cables & Ropes (`make_nedo_strand`):** Simulate native Bifrost `strands` as 3D `Ribbon Strip` or `Cable Tube` meshes with automatic animated root pinning (`pin_roots`), full Bifrost influence support, diagnostic 3D profile preview, and clean strand output via `simulate_nedo.strand_geo`.
- **Per-Source Local Damping:** Independent `damping` sliders on `make_nedo_cloth`, `make_nedo_tet`, and `make_nedo_strand` let you calm individual objects without slowing down the rest of the simulation.
- **Interactive Viewport Grab Brush (`NeDO → Interactive Grab Brush...`):** Grab, pull, and push cloth, soft bodies, and strands directly in the Maya viewport in real time over lock-free shared memory (with a 3D brush ring, `Shift+Drag` radius, and `Ctrl+Drag` strength).
- **Performance & Solver Controls:** `nedo_solver_settings` → `Performance` exposes `use_tf32`, `use_torch_compile`, `deterministic_mode`, and `collision_search_mode` (`Standard (Spatial Hash)`, `Fast Dense (Meshlet)`, `Fast Coherent (BVH8)`), plus an `Esc` key failsafe in the C++ IPC bridge.
- **Maya `NeDO` Menu & Live GPU Worker Reload:** Check worker status, launch the Interactive Grab Brush, restart the GPU worker without restarting Maya, and open demo scenes directly from the top Maya menu bar.
- **Zero Admin Rights Required:** Self-contained portable Python 3.12 + PyTorch CUDA + NVIDIA Warp runtime and Maya `.mod` module registration.

## Custom Bifrost Nodes (`Simulation::NeDO`)
> 📖 **Full illustrated Node Reference (with Maya 2027 screenshots & parameter docs):** **[docs/NODES.md](docs/NODES.md)**

| Category | Nodes |
|---|---|
| **Solver** | [`simulate_nedo`](docs/NODES.md#simulate_nedo), [`nedo_solver_settings`](docs/NODES.md#nedo_solver_settings) |
| **Sources & Geometry** | [`make_nedo_cloth`](docs/NODES.md#make_nedo_cloth), [`make_nedo_tet`](docs/NODES.md#make_nedo_tet), [`make_nedo_strand`](docs/NODES.md#make_nedo_strand), [`make_nedo_collider`](docs/NODES.md#make_nedo_collider) *(also accepts native `Simulation::Common::collider`)*, [`tetrahedralize_mesh`](docs/NODES.md#tetrahedralize_mesh) |
| **Constraints** | [`nedo_pin_constraint`](docs/NODES.md#nedo_pin_constraint), [`nedo_attach_constraint`](docs/NODES.md#nedo_attach_constraint) *(supports `Closest Surface`, `Match Vertex (Goal)`, & Kelvin-Voigt `damping_ratio`)*, [`nedo_stitch_constraint`](docs/NODES.md#nedo_stitch_constraint), [`nedo_glue_constraint`](docs/NODES.md#nedo_glue_constraint), [`nedo_pressure_constraint`](docs/NODES.md#nedo_pressure_constraint), [`nedo_distance_constraint`](docs/NODES.md#nedo_distance_constraint), [`nedo_struts_constraint`](docs/NODES.md#nedo_struts_constraint) |

---

## Requirements
- **Windows 10 / 11 (x64)**
- **Autodesk Maya** with **Bifrost** installed:
  - **Prebuilt binary releases (`v1.3.0`):**
    - **Maya 2027 + Bifrost 3.3.0.16**
    - **Maya 2027 + Bifrost 3.2.0.8**
    - **Maya 2026 + Bifrost 3.3.0.16**
  - **Building from source:** Supported on **Maya 2025 / 2026 / 2027** (any installed Bifrost SDK)
- **NVIDIA GPU** with CUDA 12.x driver (RTX 30/40/50 series recommended)
- **Git** (for cloning upstream `zhojyu/nedo` during runtime setup)

---

## Installation

### Option A: Prebuilt Binary Releases (Maya 2027 & Maya 2026)
If you are running one of the supported Maya + Bifrost combinations below, no C++ compiler is needed:

1. Download the matching archive from the **[GitHub Releases](../../releases)** page and extract it anywhere (e.g. `C:\Tools\NeDO-Bifrost`):
   - **`NeDO-Bifrost-v1.3.0-Maya2027-Bifrost3.3.0.16-win64.zip`** *(Maya 2027 + Bifrost 3.3.0.16)*
   - **`NeDO-Bifrost-v1.3.0-Maya2027-Bifrost3.2.0.8-win64.zip`** *(Maya 2027 + Bifrost 3.2.0.8)*
   - **`NeDO-Bifrost-v1.3.0-Maya2026-Bifrost3.3.0.16-win64.zip`** *(Maya 2026 + Bifrost 3.3.0.16)*
2. Open PowerShell in the extracted folder and run:
   ```powershell
   .\scripts\install.ps1
   ```
   This automatically:
   - Bootstraps an isolated Python 3.12 + PyTorch CUDA + NVIDIA Warp + fTetWild runtime inside `pack/runtime/`
   - Downloads the pretrained NeDO checkpoints into `pack/weights/`
   - Registers a Maya module file (`%USERPROFILE%\Documents\maya\modules\nedo_bifrost.mod`) so Maya loads `Simulation::NeDO` and the `NeDO` menu automatically on startup. No manual environment variables or Admin rights are required.
3. Launch Maya and open any demo scene in `scenes/`.

---

### Option B: Clone & Build from Source (Maya 2025 / 2026 / 2027 or Other Bifrost Versions)
Because Bifrost's C++ Amino SDK ABI is tied to each Maya/Bifrost version, users on **Maya 2025, Maya 2026, or a different Bifrost release** should clone this repository and compile `nedo_amino_ops.dll` against their locally installed Bifrost SDK.

**No Administrator rights or pre-installed Visual Studio are required.** If system Visual Studio or CMake is not found, the installer automatically downloads a self-contained portable MSVC + CMake + Ninja toolchain into `tools/`.

```powershell
git clone https://github.com/mkspch/nedo-bifrost.git
cd nedo-bifrost
.\scripts\install.ps1 -BuildFromSource
```

#### Targeting a Specific Maya / Bifrost Installation
If you have multiple Maya versions installed, pick your target with `-MayaVersion` or pass `-BifrostLocation` explicitly:

```powershell
# Target Maya 2026 (auto-detects installed Bifrost SDK for Maya 2026)
.\scripts\install.ps1 -BuildFromSource -MayaVersion 2026

# Or point directly to any Bifrost SDK directory
.\scripts\install.ps1 -BuildFromSource -BifrostLocation "C:\Program Files\Autodesk\Bifrost\Maya2025\2.13.0.0\bifrost"
```

---

### Uninstall
```powershell
.\scripts\uninstall.ps1
```
Removes the Maya `.mod` registration cleanly (your repository / extracted folder is untouched).

---

## Demo Scenes (`scenes/`)
All 21 curated demos use native `bifrostGraphShape` Viewport 2.0 shading (`standard_surface_mat` + `assign_material`, no `bifrostGeoToMaya`), `compute_on_frame` caching for frame-1 tags/tetrahedralization, and color-coded in-graph Bifrost stage backdrops. Open any scene directly via Maya's **`NeDO → Open Demo Scene`** menu:

| # | Scene | Demonstrates |
|---|---|---|
| 01 | `01_multilayer_cloth_presets.ma` | Procedural 6-layer Silk cloth stack (`for_each` + per-layer shading + `override_self_collision_friction`) draping over an animated twisting pedestal |
| 02 | `02_flag_wind_component_tag.ma` | Outdoor flag pinned directly via `nedo_pin_constraint.geometry` + `component_tag` (`pin_mast`), driven by `wind_influence`, rolling `turbulence_influence`, and a high-frequency trailing-edge flutter modulated by live `point_velocity` via `modulate_influence` |
| 03 | `03_attach_twist_animated.ma` | Cloth clamped directly via `nedo_attach_constraint.geometry` + `component_tag` (`left_clamp`, `right_clamp`) & twisted 360° by animated `target_geometry` |
| 04 | `04_animated_weights_release.ma` | Procedural animated `weights` (`1 → 0`) unzipping a stitch seam & releasing top pins inside CUDA Graph |
| 05 | `05_painted_weight_maps.ma` | Maya Paint Vertex Color map (`nedo_weight_map`: R=Stretch, G=Bend, B=Mass) blending stiff light Canvas (Yellow) into heavy stretchy Silk (Blue) |
| 06 | `06_rest_pose_tailoring.ma` | Tailored shrink-fit garment using `rest_positions` (40% tighter hourglass rest pose) |
| 07 | `07_cloth_tear_and_knife_slice.ma` | Two stitched Cotton panels sliced progressively open by an animated V-wedge knife collider (`break_distance`) |
| 08 | `08_softbody_tet_presets.ma` | In-graph `tetrahedralize_mesh` (`fTetWild` on frame 1 + `surface_only_output`) comparing extreme stiffness: Jelly (`600`), Rubber (`8,000`), and Rigid (`350,000`) |
| 09 | `09_extreme_rubber_stretch.ma` | Soft Rubber tet bar (`surface_only_output`) stretched >2.6× its rest length and dynamically released (`weights` `1 → 0`) to snap back |
| 10 | `10_hybrid_cloth_and_tet_trampoline.ma` | Coupled `cloth + tet` solver (~65 FPS): elastic cloth trampoline catches a squishy Jelly ball (f=1) + deferred Firm Rubber ball (`start_frame=35`) |
| 11 | `11_rigid_shatter_glue.ma` | 3-2-1 staggered brick pyramid (`VoxelCage` tets + `surface_only_output`) glued by a single `nedo_glue_constraint` (`All Sources (Auto)` + `geometry` fan-in + live breaking bond strands) and shattered by a watertight wrecking ball |
| 12 | `12_character_two_layers_optimized.ma` | 45k-tri 2-layer character garment benchmark (+34% faster with v1.2 C++ fast path, `memory_cache` on `scenes/cache/two_layers_body.abc`, `rest_exclusion_radius`, & native VP2 shading) |
| 13 | `13_tet_cannon_inherited_velocity.ma` | One frame-1 tetrahedralized torus (`surface_only_output`) fired in 6 staggered shots (`start_frame` + `initial_velocity`) with zero-rebuild GPU activation (~55 FPS) |
| 14 | `14_anim_to_sim_goal_release.ma` | Hand-animated goal mesh (`Match Vertex (Goal)`) releasing into free cloth sim, then gliding smoothly back onto the goal via `damping_ratio = 1.2` (zero overshoot, ~66 FPS) |
| 15 | `15_cloth_tear_ball_drop.ma` | Real-time CUDA-Graph cloth tearing: heavy sphere punches through a 2,048-tri taut cloth net (`Triangle Erosion` default ~50–65 FPS, or switch to `Dynamic Edge Split` to compare) |
| 16 | `16_cloth_tear_pull_apart.ma` | Pre-painted `Pre-Split Seams` tearing (`nedo_tear_mask`): top-pinned hanging cloth ripped up the middle by two opposing clamps with zero missing triangles & 0 CUDA Graph recaptures |
| 17 | `17_squishy_softbody_realtime.ma` | Real-time spiky volumetric softbody (`fTetWild` + `compute_on_frame` + `surface_only_output` + `rest_exclusion_radius`) tumbling down angled ramps with full self-collision |
| 18 | `18_pressure_balloon_and_struts.ma` | Inflatable closed-cloth balloon (`nedo_pressure_constraint` starting deflated and inflating via `pump_rate`) alongside an internal-strut squishy ball (`nedo_struts_constraint`) |
| 19 | `19_elastoplastic_dent_crumple.ma` | GPU elastoplasticity: hydraulic press permanently crushing a hollow aluminum soda can + shrinking sphere crumpling a paper sheet into a ball, with independent per-source `damping` |
| 20 | `20_strands_hair_and_cables.ma` | Bifrost strands simulated via `make_nedo_strand` (`Ribbon Strip` / `Cable Tube`) with automatic root pinning (`pin_roots`), local strand damping, and 3D profile diagnostic preview |
| 21 | `21_interactive_sofa_grab.ma` | Interactive living-room sofa collider with a soft throw blanket, a pressurized pillow (`nedo_pressure_constraint`), and an internal-strut pillow (`nedo_struts_constraint`) ready to drag and drape in real time with `NeDO → Interactive Grab Brush...` |

---

## Credits & License
- Built on **[NeDO (Neural Deformable Optimizer)](https://github.com/zhojyu/nedo)** by Jingyu Zhou et al.
- Volumetric tetrahedralization powered by **[fTetWild / pytetwild](https://github.com/wildmeshing/fTetWild)**.
- GPU kernels powered by **[PyTorch](https://pytorch.org/)** and **[NVIDIA Warp](https://github.com/NVIDIA/warp)**.
- Integration code licensed under the **MIT License** (see [LICENSE](LICENSE)).
