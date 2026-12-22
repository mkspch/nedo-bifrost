"""Generate GitHub-ready Node Reference documentation (docs/NODES.md) from pack/docs + docs/images."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACK_DOCS = ROOT / "pack" / "docs"
OUT_MD = ROOT / "docs" / "NODES.md"

SECTIONS = [
    (
        "Solver & Global Settings",
        [
            ("simulate_nedo", "Main NeDO neural physics solver node (`sources`, `colliders`, `influences`, `constraints`, `settings`)."),
            ("nedo_solver_settings", "Global stepping (`substeps`, `iterations`), forces, unified cm collisions, and `collider_sign_mode`."),
        ],
    ),
    (
        "Sources, Colliders & Volumetric Meshing",
        [
            ("make_nedo_cloth", "Cloth source with direct physical sliders (`mass_density`, `stretch_stiffness`, `area_stiffness`, `bend_stiffness`, `friction`), tearing, GPU elastoplasticity, `initial_velocity`, `start_frame`, and paintable `Weight Maps`."),
            ("make_nedo_tet", "Volumetric tetrahedral soft/rigid body source with direct stiffness/density sliders, `volume_preservation`, GPU elastoplasticity, `surface_only_output`, `initial_velocity`, `start_frame`, and paintable `Weight Maps`."),
            ("make_nedo_strand", "Hair, cable, and rope source wrapping Bifrost `strands` into thin ribbon strips or 3-sided prism tubes with automatic root pinning."),
            ("make_nedo_collider", "NeDO-focused collision obstacle node (`offset`, `friction`, `start_frame` / `end_frame`)."),
            ("tetrahedralize_mesh", "In-graph surface-to-volume tetrahedralizer (`fTetWild` / `VoxelCage` dropdown). Wrap in `compute_on_frame` for 0.0 ms/f after frame 1."),
        ],
    ),
    (
        "Constraints",
        [
            ("nedo_pin_constraint", "Hard vertex pins with optional animated `target_geometry`, `target_positions`, and animated CUDA-Graph `weights` release."),
            ("nedo_attach_constraint", "Soft spring attachment supporting `Closest Surface` and `Match Vertex (Goal)` (Input Mesh Attract) modes with mass-normalized Kelvin-Voigt `damping_ratio` and animated `weights`."),
            ("nedo_stitch_constraint", "Garment seam stitching with `Auto Proximity` and `Manual Indices` modes, `break_distance` tearing, and animated procedural unzipping (`weights`)."),
            ("nedo_glue_constraint", "Proximity vertex welding across sources (`All Sources (Auto)` or `Source Pair`) with `glue_radius`, `break_distance`, and animated peeling (`weights`)."),
            ("nedo_pressure_constraint", "Closed-mesh internal air pressure and volume inflation/deflation (`pressure_scale`, `stiffness`) for balloons and inflatables."),
            ("nedo_distance_constraint", "Spring distance constraints built from proximity on `geometry` or explicit Bifrost `strands`, with `rest_scale` and `break_distance`."),
            ("nedo_struts_constraint", "Internal structural struts across closed cloth meshes (`strut_count`, `stiffness`, `break_distance`) for lightweight squishy shells."),
        ],
    ),
]


def main() -> None:
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    lines: list[str] = [
        "# NeDO for Maya Bifrost: Node Reference",
        "",
        "Complete reference for all **14 `Simulation::NeDO` Bifrost nodes**, including native Maya 2027 screenshots, reference material tables, collapsible UI groups, and parameter documentation.",
        "",
        "![NeDO Nodes Overview](images/nedo_nodes_overview.png)",
        "",
        "## Quick Index",
        "",
    ]

    for sec_title, items in SECTIONS:
        lines.append(f"### {sec_title}")
        for name, blurb in items:
            lines.append(f"- [`{name}`](#{name}): {blurb}")
        lines.append("")

    lines.append("---")
    lines.append("")

    for sec_title, items in SECTIONS:
        lines.append(f"## {sec_title}")
        lines.append("")
        for name, _blurb in items:
            lines.append(f'<a id="{name}"></a>')
            lines.append(f"### `{name}`")
            lines.append("")
            lines.append(f"![{name} in Bifrost Graph Editor](images/{name}.png)")
            lines.append("")
            doc_file = PACK_DOCS / f"Simulation_NeDO_{name}.md"
            if doc_file.exists():
                raw = doc_file.read_text(encoding="utf-8").strip()
                # Strip leading '# `name`' heading and demote ## -> ####, ### -> #####
                body_lines = []
                for ln in raw.splitlines():
                    if ln.startswith("# `"):
                        continue
                    elif ln.startswith("## "):
                        body_lines.append("#### " + ln[3:])
                    elif ln.startswith("### "):
                        body_lines.append("##### " + ln[4:])
                    else:
                        body_lines.append(ln)
                lines.append("\n".join(body_lines).strip())
                lines.append("")
            lines.append("---")
            lines.append("")

    OUT_MD.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
    print(f"Wrote {OUT_MD} ({OUT_MD.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
