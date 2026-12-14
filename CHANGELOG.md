# Changelog

All notable changes to **NeDO for Maya Bifrost** are documented in this file.

## [1.1.0] — 2026-12-14

### Why This Architecture?
The public upstream `zhojyu/nedo` repository is a simplified release containing the core neural optimizer, base elasticity, contact, and stitches — it does not include the experimental cloth-tearing or fracture scripts shown in the NeDO paper videos. Because NeDO's local graph neural network is topology-agnostic (no retraining needed for fracture), tearing is handled in the physics wrapper around the solver.

In **v1.0.0**, dynamic mesh resizing disabled CUDA Graph capture and triggered 300–800 ms solver rebuilds (~5–12 FPS). In **v1.1.0**, tearing operates **in-place on fixed-capacity GPU buffers** so CUDA Graph capture stays active across the entire simulation (**5×–10× speedup**, 0 recaptures, ~2 ms frame-1 reset).

### Added
- **Real-Time CUDA-Graph Cloth Tearing (`make_nedo_cloth` → `tear_mode`):**
  - **`Triangle Erosion`** *(default, fastest)*: Deactivates over-stretched triangles and adjacent bends in-place on GPU inside the captured CUDA Graph (**0 recaptures**, ~50–65 FPS on 2k-tri cloth, ~2 ms instant frame-1 reset).
  - **`Pre-Split Seams`** *(clean rip)*: Pre-splits tearable cloth edges on frame 1 into coincident triangle corners coupled by material-scaled weld bonds that snap directionally in-place on GPU (**0 recaptures**, **0 missing triangles**, ~40–55 FPS when masked via `tear_weights`).
  - **`Dynamic Edge Split`** *(optimized legacy)*: Keeps CUDA Graph active on all intact frames via a lightweight GPU stretch check and batches splits per frame.
- **Two New Real-Time Tearing Demo Scenes:**
  - `scenes/15_cloth_tear_ball_drop.ma` — Heavy sphere punching straight through a 2,048-triangle taut cloth net (`Triangle Erosion` default, with in-graph note to compare `Dynamic Edge Split`).
  - `scenes/16_cloth_tear_pull_apart.ma` — Pre-painted `Pre-Split Seams` demo (`nedo_tear_mask` color set): top-pinned hanging cloth ripped straight up the middle by two opposing bottom clamps with zero missing triangles.
- **Multi-Version Prebuilt Binaries:** Added prebuilt Windows x64 releases for **Maya 2027.2 + Bifrost 3.3.0.16**, **Maya 2027.2 + Bifrost 3.2.0.8**, and **Maya 2026 + Bifrost 3.3.0.16**.
- Updated `make_nedo_cloth` Info-tab documentation, `docs/NODES.md`, and refreshed Maya 2027 node screenshots.

### Performance
- Removed the CUDA Graph fallback when tearing is enabled — delivering a **5×–10× speedup** on cloth tearing simulations and eliminating 300–800 ms per-tear solver rebuild stalls.

---

## [1.0.0] — 2026-12-11

### Initial Public Release
- 10 native `Simulation::NeDO` Bifrost nodes with collapsible `UILayout` groups, `ComboBox` dropdowns, direct physical sliders, and built-in Info-tab documentation.
- Unified two-way cloth ↔ volumetric tetrahedral soft/rigid body solver with CUDA Graph capture, native Bifrost influences (`wind`, `turbulence`, `drag`), paintable per-vertex `Weight Maps`, `initial_velocity`, and zero-rebuild deferred `start_frame` activation.
- Mass-normalized implicit Kelvin-Voigt `damping_ratio` on `nedo_attach_constraint` (`Closest Surface` & `Match Vertex (Goal)` modes).
- Automatic watertight collider detection (`ray_parity` vs `normal_sign`), in-graph `tetrahedralize_mesh` (`fTetWild` / `VoxelCage`), and Maya `NeDO` top menu.
- 14 curated demo scenes with native `bifrostGraphShape` Viewport 2.0 shading and color-coded graph stage backdrops.
- Prebuilt Windows x64 binary for **Maya 2027.2 + Bifrost 3.2.0.8** and zero-admin PowerShell installer (`scripts/install.ps1`) with automatic build-from-source for Maya 2025/2026/2027.
