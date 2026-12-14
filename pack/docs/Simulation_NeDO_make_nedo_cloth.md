# `make_nedo_cloth`

Defines one or more polygon meshes as NeDO cloth sources and assigns their physical fabric material properties.

Connect `cloth_source` to the `sources` input of `simulate_nedo`. Multiple meshes can be fanned directly into `geometry` to share the same fabric material, or use separate `make_nedo_cloth` nodes for independent per-garment materials.

> **Tip — Paintable & Procedural Weight Maps (`vary_source_property`):**
> You can vary fabric properties per vertex in two ways:
> 1. Wire an `array<float>` directly into the **`Weight Maps`** ports (`mass_weights`, `stretch_weights`, `bend_weights`, `tear_weights`).
> 2. Right-click **`geometry`** → **Create `Simulation::Common::vary_source_property`** to drive any of these geo-property names from a Bifrost `ScalarField` or painted Maya vertex map: `mass_weights`, `stretch_weights`, `bend_weights`, or `tear_weights` *(animated per frame)*.

## Inputs

### `geometry`

One or more polygon meshes to simulate as cloth. Quads and n-gons are automatically triangulated internally. Supports fan-in. Sculpting or editing vertices on the `start_frame` automatically re-initializes the solver with the updated mesh.

### `enable`

Enables or disables this cloth source. When turned off, the source is excluded from the simulation.

### `start_frame`

The frame on which this cloth source enters the simulation. Sources with a `start_frame` later than the solver's `start_frame` remain frozen in their input pose until their activation frame.

### `initial_velocity`

Initial launch velocity in **scene units per second** (`cm/s` in Maya), added to any `point_velocity` geo-property already on the mesh. Useful for launching projectiles or inheriting emitter velocity on `start_frame`.

### `mass_density`

Areal mass density of the fabric in **kg/m^2**. Reference starting values (`mass_density` / `stretch` / `area` / `bend` / `friction`):
- **Silk:** `0.08` / `8` / `15` / `0.0002` / `0.3`
- **Cotton:** `0.2` / `12` / `22` / `0.001` / `0.6`
- **Denim:** `0.45` / `40` / `60` / `0.008` / `0.75`
- **Leather:** `0.85` / `80` / `100` / `0.03` / `0.8`
- **Flag:** `0.12` / `80` / `80` / `0.0005` / `0.4`

### `stretch_stiffness`

In-plane tensile (stretch) stiffness (`tri_ke`). Higher values resist stretching along warp/weft directions. Typical values: `5 - 15` (stretchy knit/jersey), `15 - 40` (woven cotton/hoodie), `50+` (stiff canvas/flag).

### `area_stiffness`

In-plane area/shear preservation stiffness (`tri_ka`). Higher values resist shearing and triangle area collapse. Usually set to `1.5x - 2x` `stretch_stiffness` (default `20.0`).

### `bend_stiffness`

Out-of-plane bending stiffness (`edge_ke`). Controls fold sharpness and drape softness. Typical values: `0.0002 - 0.001` (soft, fluid folds), `0.005 - 0.02` (thicker fleece/denim), `0.03+` (leather or stiff tarp).

### `friction`

Coefficient of friction between the cloth and colliders (and cloth-to-cloth self-contact). `0.0` is frictionless; `0.4 - 0.8` is typical for fabric on skin or floors.

### `enable_tearing`

Enables real-time GPU cloth tearing during simulation. When `true`, cloth edges or triangles stretched beyond `tear_stretch` tear live and continue simulating the ripped fabric inside CUDA Graph.

### `tear_mode`

Selects the GPU tearing algorithm when `enable_tearing` is enabled:

- **`Triangle Erosion`** *(default, fastest — ~60–75 FPS)* — Zeroes `face_area` and adjacent `bending_weight` in-place on GPU with **zero CUDA Graph recaptures** and zero extra vertices, then hides eroded triangles from the output mesh once per frame. Best for dense meshes and maximum framerate.
- **`Pre-Split Seams`** *(clean rip — ~35–60 FPS)* — On frame 1, un-welds tearable edges into coincident triangle corners coupled by high-stiffness breakable weld bonds. Snaps bonds in-place on GPU with **zero CUDA Graph recaptures** and **zero missing triangles**. Tip: paint `tear_weights > 5.0` outside the tear zone to keep vertex count minimal.
- **`Dynamic Edge Split`** *(legacy)* — Dynamically duplicates vertices on overstretched edges. Keeps CUDA Graph active on all non-tearing frames via a 0.05 ms GPU stretch gate.

### `tear_stretch`

Edge stretch ratio (`current_length / rest_length`) above which a cloth edge tears when `enable_tearing` is enabled (default `1.35`, meaning 35% stretch beyond rest length). Lower values (`1.15 - 1.25`) tear easily like paper; higher values (`1.5+`) require heavy impact.

### `mass_weights`

Optional per-vertex weight map (`array<float>`, one value per vertex) multiplying `mass_density`. Paint heavier hems (`2.0`) or lighter panels (`0.5`). Leave empty for uniform mass.

### `stretch_weights`

Optional per-vertex weight map (`array<float>`) multiplying `stretch_stiffness` and `area_stiffness` (averaged onto triangles). Paint stiff collars/cuffs (`3.0`) or stretchy seams (`0.3`). Leave empty for uniform stiffness.

### `bend_weights`

Optional per-vertex weight map (`array<float>`) multiplying `bend_stiffness` (averaged onto hinge edges). Paint crisp creases or stiff armor plates (`5.0`) next to soft drape (`0.2`). Leave empty for uniform bending.

### `tear_weights`

Optional per-vertex weight map (`array<float>`) multiplying `tear_stretch` (averaged onto edges; can be animated per frame!). Paint weak tear lines (`0.6` = tears 40% earlier) or reinforced seams (`3.0` = resists tearing). Leave empty for uniform tear threshold.

### `rest_positions`

Optional array of 3D rest-state vertex positions (in scene units) used to compute rest edge lengths and triangle areas. Leave empty to use the start-frame mesh pose as the rest state.

## Outputs

### `cloth_source`

The packaged NeDO cloth source array. Connect directly to `simulate_nedo.sources`.
