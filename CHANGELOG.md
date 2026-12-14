# Changelog

All notable changes to **NeDO for Maya Bifrost** are documented in this file.

## [1.1.0] — 2026-12-14

### Added
- **Real-Time CUDA-Graph Cloth Tearing (`make_nedo_cloth.tear_mode` ComboBox):**
  - **`Triangle Erosion`** *(default, fastest)*: Zeroes `model.face_area` and adjacent `model.bending_weight` in-place on GPU inside the captured CUDA Graph (**0 recaptures**, ~50–65 FPS on 2k-tri cloth, ~2 ms instant frame-1 reset).
  - **`Pre-Split Seams`** *(clean rip)*: Un-welds tearable cloth edges on frame 1 into coincident triangle corners coupled by high-stiffness `BreakableStitchEnergy` weld bonds that snap in-place on GPU (**0 recaptures**, **0 missing triangles**, ~35–40 FPS).
  - **`Dynamic Edge Split`** *(optimized legacy)*: Keeps CUDA Graph active on all non-tearing frames via a 0.05 ms GPU stretch gate and batches splits per frame.
- **Two New Real-Time Tearing Demo Scenes:**
  - `scenes/15_cloth_tear_ball_drop.ma` — Heavy sphere punching straight through a 2,048-triangle taut cloth net.
  - `scenes/16_cloth_tear_pull_apart.ma` — Hanging cloth pinned along the top and ripped straight up the middle by two opposing bottom clamps (inspired by the NeDO paper fracture demo).
- Updated `make_nedo_cloth` Info-tab documentation, `docs/NODES.md`, and refreshed Maya 2027 node screenshots.

### Performance
- Removed the hardcoded `cuda_graph=False` fallback when `enable_tearing` is enabled — delivering a **5×–10× speedup** on cloth tearing simulations and eliminating 300–800 ms per-tear solver rebuild stalls.

---

## [1.0.0] — 2026-12-11

### Initial Public Release
- 10 native `Simulation::NeDO` Bifrost nodes with collapsible `UILayout` groups, `ComboBox` dropdowns, direct physical sliders, and built-in Info-tab documentation.
- Unified two-way cloth ↔ volumetric tetrahedral soft/rigid body solver with CUDA Graph capture, native Bifrost influences (`wind`, `turbulence`, `drag`), paintable per-vertex `Weight Maps`, `initial_velocity`, and zero-rebuild deferred `start_frame` activation.
- Mass-normalized implicit Kelvin-Voigt `damping_ratio` on `nedo_attach_constraint` (`Closest Surface` & `Match Vertex (Goal)` modes).
- Automatic watertight collider detection (`ray_parity` vs `normal_sign`), in-graph `tetrahedralize_mesh` (`fTetWild` / `VoxelCage`), and Maya `NeDO` top menu.
- 14 curated demo scenes with native `bifrostGraphShape` Viewport 2.0 shading and color-coded graph stage backdrops.
- Prebuilt Windows x64 binary for **Maya 2027.2 + Bifrost 3.2.0.8** and zero-admin PowerShell installer (`scripts/install.ps1`) with automatic build-from-source for Maya 2025/2026/2027.
