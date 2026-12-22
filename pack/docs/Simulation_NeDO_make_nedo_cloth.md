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

### `damping`

Local air damping applied only to this cloth source (`0.0` to `10.0`, default `0.0`). Added on top of `nedo_solver_settings.damping`, allowing heavy damping on crumpled paper or crushed metal without slowing down other objects in the same solver.

### `enable_tearing`

Enables dynamic edge-splitting cloth tearing during simulation. When `true`, any cloth edge stretched beyond `tear_stretch` splits the mesh topology live and continues simulating the ripped fabric.

### `tear_stretch`

Edge stretch ratio (`current_length / rest_length`) above which a cloth edge tears when `enable_tearing` is enabled (default `1.35`, meaning 35% stretch beyond rest length). Lower values (`1.15 - 1.25`) tear easily like paper; higher values (`1.5+`) require heavy impact.

### `enable_plasticity`

Enables GPU elastoplastic permanent deformation (crumpled paper, dented foil, creased leather). When triangle strain exceeds `yield_threshold`, the cloth's rest shape updates in-place on the GPU without breaking CUDA Graph capture. Rewinding to the start frame restores the original undeformed rest shape instantly.

### `yield_threshold`

Minimum strain ratio above which permanent plastic deformation begins (default `0.15`, or 15% strain). Lower values dent or crease easily; higher values stay elastic under light folding.

### `plastic_rate`

Blending rate controlling how quickly excess strain converts into permanent rest-shape deformation per frame (`0.01` to `1.0`, default `0.2`).

### `max_plastic_strain`

Maximum allowed cumulative plastic deformation ratio (`0.05` to `2.0`, default `0.5`). Prevents runaway shrinking or ballooning under extreme impacts.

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
