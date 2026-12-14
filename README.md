# NeDO for Maya Bifrost

A native-feeling **Autodesk Maya / Bifrost** integration of **[NeDO (Neural Deformable Optimizer)](https://zhoujingyu.com/nedo/)** — a GPU-accelerated neural physics solver for cloth and tetrahedral soft/rigid bodies — designed around Bifrost's standard simulation graph workflow (`sources`, `colliders`, `influences`, `constraints`, `settings`).

## Features
- **Two-Way Cloth ↔ Soft/Rigid Body Coupling:** Simulate cloth and multiple volumetric tetrahedral objects with independent per-source materials, paintable per-vertex `Weight Maps` (`vary_source_property`), `initial_velocity`, and **zero-rebuild deferred `start_frame` activation** inside one pre-allocated CUDA Graph.
- **Artist-Friendly Bifrost UX:** Direct physical material sliders, native Bifrost dropdowns (`ComboBox`), collapsible parameter groups (`UILayout`), unified Maya scene units (`cm`), `substeps` stepping, and built-in Info-tab docs + hover tooltips on every port.
- **Critically Damped Goal & Attach Constraints:** `nedo_attach_constraint` supports both `Closest Surface` and 1:1 `Match Vertex (Goal)` (Maya nCloth *Input Mesh Attract* / Vellum *Pin to Target*) with mass-normalized implicit Kelvin-Voigt `damping_ratio` (`1.0` = zero-overshoot critical damping) and animated `weights` inside CUDA Graph.
- **Native Bifrost Influences:** Directly supports Bifrost's built-in `wind_influence`, `turbulence_influence`, `drag_influence`, and field influences inside CUDA Graph capture.
- **Automatic Watertight Collider Detection:** Automatically uses fast ray-parity inside/outside testing for closed meshes (SMPL bodies, props) and normal-sign testing for open/single-sided meshes (ground planes, open shells), with a manual `collider_sign_mode` override.
- **Real-Time CUDA-Graph Cloth Tearing & Breakable Seams:** Three GPU-accelerated `tear_mode` options on `make_nedo_cloth` — **`Triangle Erosion`** (~50–65 FPS, 0 CUDA Graph recaptures), **`Pre-Split Seams`** (~35–40 FPS, razor-sharp zero-missing-triangle rips, 0 recaptures), and GPU-gated **`Dynamic Edge Split`** — plus distance-based breakable stitch/glue seams (`break_distance`) inside CUDA Graph.
- **In-Graph Volumetric Meshing:** Built-in `tetrahedralize_mesh` node (`fTetWild` / `VoxelCage` dropdown) converts any closed Maya/Bifrost surface mesh into a simulation-ready tetrahedral mesh.
- **Zero-Overhead Native Viewport 2.0 Shading:** All demos render directly via `bifrostGraphShape` (`standard_surface_mat` + `assign_material` linked to `initialShadingGroup`), skipping `bifrostGeoToMaya` for maximum FPS.
- **Maya `NeDO` Menu & Live GPU Worker Reload:** Check worker status, restart the GPU worker without restarting Maya, and open demo scenes directly from the top Maya menu bar.
- **Zero Admin Rights Required:** Self-contained portable Python 3.12 + PyTorch CUDA + NVIDIA Warp runtime and Maya `.mod` module registration.

## Custom Bifrost Nodes (`Simulation::NeDO`)
> 📖 **Full illustrated Node Reference (with Maya 2027 / Bifrost 3.2.0.8 screenshots & parameter docs):** **[docs/NODES.md](docs/NODES.md)**

| Category | Nodes |
|---|---|
| **Solver** | [`simulate_nedo`](docs/NODES.md#simulate_nedo), [`nedo_solver_settings`](docs/NODES.md#nedo_solver_settings) |
| **Sources & Geometry** | [`make_nedo_cloth`](docs/NODES.md#make_nedo_cloth), [`make_nedo_tet`](docs/NODES.md#make_nedo_tet), [`make_nedo_collider`](docs/NODES.md#make_nedo_collider) *(also accepts native `Simulation::Common::collider`)*, [`tetrahedralize_mesh`](docs/NODES.md#tetrahedralize_mesh) |
| **Constraints** | [`nedo_pin_constraint`](docs/NODES.md#nedo_pin_constraint), [`nedo_attach_constraint`](docs/NODES.md#nedo_attach_constraint) *(supports `Closest Surface`, `Match Vertex (Goal)`, & Kelvin-Voigt `damping_ratio`)*, [`nedo_stitch_constraint`](docs/NODES.md#nedo_stitch_constraint), [`nedo_glue_constraint`](docs/NODES.md#nedo_glue_constraint) |

---

## Requirements
- **Windows 10 / 11 (x64)**
- **Autodesk Maya** with **Bifrost** installed:
  - **Prebuilt binary releases (`v1.1.0`):**
    - **Maya 2027.2 + Bifrost 3.3.0.16**
    - **Maya 2027.2 + Bifrost 3.2.0.8**
    - **Maya 2026 + Bifrost 3.3.0.16**
  - **Building from source:** Supported on **Maya 2025 / 2026 / 2027** (any installed Bifrost SDK)
- **NVIDIA GPU** with CUDA 12.x driver (RTX 30/40/50 series recommended)
- **Git** (for cloning upstream `zhojyu/nedo` during runtime setup)

---

## Installation

### Option A — Prebuilt Binary Releases (Maya 2027.2 & Maya 2026)
If you are running one of the supported Maya + Bifrost combinations below, no C++ compiler is needed:

1. Download the matching archive from the **[GitHub Releases](../../releases)** page and extract it anywhere (e.g. `C:\Tools\NeDO-Bifrost`):
   - **`NeDO-Bifrost-v1.1.0-Maya2027.2-Bifrost3.3.0.16-win64.zip`** *(Maya 2027.2 + Bifrost 3.3.0.16)*
   - **`NeDO-Bifrost-v1.1.0-Maya2027.2-Bifrost3.2.0.8-win64.zip`** *(Maya 2027.2 + Bifrost 3.2.0.8)*
   - **`NeDO-Bifrost-v1.1.0-Maya2026-Bifrost3.3.0.16-win64.zip`** *(Maya 2026 + Bifrost 3.3.0.16)*
2. Open PowerShell in the extracted folder and run:
   ```powershell
   .\scripts\install.ps1
   ```
   This automatically:
   - Bootstraps an isolated Python 3.12 + PyTorch CUDA + NVIDIA Warp + fTetWild runtime inside `pack/runtime/`
   - Downloads the pretrained NeDO checkpoints into `pack/weights/`
   - Registers a Maya module file (`%USERPROFILE%\Documents\maya\modules\nedo_bifrost.mod`) so Maya loads `Simulation::NeDO` and the `NeDO` menu automatically on startup — no manual environment variables or Admin rights required.
3. Launch Maya and open any demo scene in `scenes/`.

---

### Option B — Clone & Build from Source (Maya 2025 / 2026 / 2027 or Other Bifrost Versions)
Because Bifrost's C++ Amino SDK ABI is tied to each Maya/Bifrost version, users on **Maya 2025, Maya 2026, or a different Bifrost release** should clone this repository and compile `nedo_amino_ops.dll` against their locally installed Bifrost SDK.

**No Administrator rights or pre-installed Visual Studio are required** — if system Visual Studio / CMake is not found, the installer automatically downloads a self-contained portable MSVC + CMake + Ninja toolchain into `tools/`.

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

#### Rebuilding Only the C++ Operator (Developers)
After editing `src/cpp/` or `src/worker/`, recompile the DLL and sync worker files in ~5 seconds:
```powershell
.\scripts\build_pack.ps1
# Or for a specific Maya version:
.\scripts\build_pack.ps1 -MayaVersion 2026
```
To regenerate Bifrost JSON compounds and Info-tab docs after editing `scripts/generate_nedo_compounds.py` or `scripts/generate_nedo_docs.py`:
```powershell
.\pack\runtime\python\python.exe .\scripts\generate_nedo_compounds.py
```

---

### Uninstall
```powershell
.\scripts\uninstall.ps1
```
Removes the Maya `.mod` registration cleanly (your repository / extracted folder is untouched).

---

## Demo Scenes (`scenes/`)
All 16 curated demos use native `bifrostGraphShape` Viewport 2.0 shading (`standard_surface_mat` + `assign_material`, no `bifrostGeoToMaya`), `compute_on_frame` caching for frame-1 tags/tetrahedralization, and color-coded in-graph Bifrost stage backdrops. Open any scene directly via Maya's **`NeDO → Open Demo Scene`** menu:

| # | Scene | Demonstrates |
|---|---|---|
| 01 | `01_multilayer_cloth_presets.ma` | Procedural 6-layer Silk cloth stack (`for_each` + per-layer shading) draping over an animated twisting pedestal |
| 02 | `02_flag_wind_component_tag.ma` | Outdoor flag pinned via Maya Component Tag (`point_pin_mast_tag` + `compute_on_frame`) + `wind_influence` & `turbulence_influence` |
| 03 | `03_attach_twist_animated.ma` | Cloth clamped via Component Tags & twisted 360° by animated `target_geometry` (`nedo_attach_constraint`) |
| 04 | `04_animated_weights_release.ma` | Procedural animated `weights` (`1 → 0`) unzipping a stitch seam & releasing top pins inside CUDA Graph |
| 05 | `05_painted_weight_maps.ma` | Maya Paint Vertex Color map (`nedo_weight_map`: R=Stretch, G=Bend, B=Mass) blending stiff light Canvas (Yellow) into heavy stretchy Silk (Blue) |
| 06 | `06_rest_pose_tailoring.ma` | Tailored shrink-fit garment using `rest_positions` (40% tighter hourglass rest pose) |
| 07 | `07_cloth_tear_and_knife_slice.ma` | Two stitched Cotton panels sliced cleanly open by an animated knife collider (`break_distance`) |
| 08 | `08_softbody_tet_presets.ma` | In-graph `tetrahedralize_mesh` (`fTetWild` on frame 1) comparing extreme stiffness: Jelly (`600`), Rubber (`8,000`), and Rigid (`350,000`) |
| 09 | `09_extreme_rubber_stretch.ma` | Soft Rubber tet bar stretched >2.6× its rest length and dynamically released (`weights` `1 → 0`) to snap back |
| 10 | `10_hybrid_cloth_and_tet_trampoline.ma` | Coupled `cloth + tet` solver (~65 FPS): elastic cloth trampoline catches a squishy Jelly ball (f=1) + deferred Firm Rubber ball (`start_frame=35`) |
| 11 | `11_rigid_shatter_glue.ma` | 3-2-1 staggered brick pyramid (`VoxelCage` tets) glued via `nedo_glue_constraint` (`break_distance`) and shattered by a watertight wrecking ball |
| 12 | `12_character_two_layers_optimized.ma` | 45k-tri 2-layer character garment benchmark (~30 FPS with `memory_cache` on `scenes/cache/two_layers_body.abc` + native VP2 shading) |
| 13 | `13_tet_cannon_inherited_velocity.ma` | One frame-1 tetrahedralized torus fired in 6 staggered shots (`start_frame` + `initial_velocity`) with zero-rebuild GPU activation (~55 FPS) |
| 14 | `14_anim_to_sim_goal_release.ma` | Hand-animated goal mesh (`Match Vertex (Goal)`) releasing into free cloth sim, then gliding smoothly back onto the goal via `damping_ratio = 1.2` (zero overshoot, ~66 FPS) |
| 15 | `15_cloth_tear_ball_drop.ma` | Real-time CUDA-Graph cloth tearing: heavy sphere punches through a 2,048-tri taut cloth net (`Triangle Erosion` default ~50–65 FPS, or switch to `Dynamic Edge Split` to compare) |
| 16 | `16_cloth_tear_pull_apart.ma` | Pre-painted `Pre-Split Seams` tearing (`nedo_tear_mask`): top-pinned hanging cloth ripped up the middle by two opposing clamps with zero missing triangles & 0 CUDA Graph recaptures |

---

## Architecture
- **C++ Amino SDK Operator (`src/cpp/`):** Thin Bifrost Amino library (`nedo_amino_ops.dll`) that extracts mesh/constraint/influence data (including unit-velocity drag extraction), converts scene units, hashes topology + settings into a deterministic session ID, and transfers arrays over Windows shared memory + Named Pipe IPC.
- **Persistent GPU Worker (`src/worker/`):** Background PyTorch CUDA + NVIDIA Warp process with CUDA Graph capture (fixed-address GPU buffers for Bifrost influences, animated/breakable stitch & attach weights, mass-normalized Kelvin-Voigt damping, and zero-rebuild deferred `start_frame` activation), automatic watertight collider analysis, and an in-memory frame cache for timeline scrubbing.
- **Bifrost Compounds & Docs (`pack/json/`, `pack/docs/`):** Native Bifrost JSON compound definitions (`ComboBox` dropdowns, `UILayout` groups) and Info-tab Markdown documentation.

## Packaging a GitHub Release
```powershell
.\scripts\package_release.ps1 -Version "1.1.0" -MayaTag "Maya2027.2-Bifrost3.3.0.16"
```
Creates a lightweight `dist/NeDO-Bifrost-v1.1.0-Maya2027.2-Bifrost3.3.0.16-win64.zip` ready to upload to GitHub Releases.

---

## Credits & License
- Built on **[NeDO (Neural Deformable Optimizer)](https://github.com/zhojyu/nedo)** by Jingyu Zhou et al.
- Volumetric tetrahedralization powered by **[fTetWild / pytetwild](https://github.com/wildmeshing/fTetWild)**.
- GPU kernels powered by **[PyTorch](https://pytorch.org/)** and **[NVIDIA Warp](https://github.com/NVIDIA/warp)**.
- Integration code licensed under the **MIT License** — see [LICENSE](LICENSE).
