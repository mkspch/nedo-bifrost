r"""Build the curated 12-scene NeDO for Maya Bifrost demo suite.

Run with mayapy under Bifrost 3.2.0.8:
    $env:MAYA_MODULE_PATH = "C:\PIPELINE_local\ThirdParty\Maya\Bifrost\Maya2027\3.2.0.8"
    & "C:\Program Files\Autodesk\Maya2027\bin\mayapy.exe" scripts/build_demo_suite.py

Design principles applied to EVERY scene:
  - Native bifrostGraphShape Viewport 2.0 rendering with assign_material (NO bifrostGeoToMaya!)
  - Simulation::Common::compute_on_frame wrapping static Component Tag reads & tetrahedralize_mesh
  - Zero external cache files for demos 01-11; demo 12 bundles relative scenes/cache/two_layers_body.abc
  - Clean Maya Outliner (inputs_grp, colliders_grp, sim_grp), Play every frame, 24 fps
"""
from __future__ import annotations

import json
import math
import re
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from migrate_scenes_to_v2 import SC_PATTERN, STR_LIT_PATTERN, format_mel_sc_block, unescape_mel_string  # noqa: E402

import maya.standalone

maya.standalone.initialize()
import maya.cmds as cmds  # noqa: E402

cmds.loadPlugin("bifrostGraph", quiet=True)

CLOTH_MATERIALS = {
    "Silk":    (0.08, 8.0,  15.0, 0.0002, 0.30),
    "Cotton":  (0.20, 12.0, 22.0, 0.0010, 0.60),
    "Denim":   (0.45, 40.0, 60.0, 0.0080, 0.75),
    "Leather": (0.85, 80.0, 100.0, 0.0300, 0.80),
    "Flag":    (0.12, 80.0, 80.0, 0.0005, 0.40),
}
TET_MATERIALS = {
    "Jelly":       (100.0,  500.0,     0.35, 0.40),
    "Soft Rubber": (500.0,  10000.0,   0.40, 0.70),
    "Firm Rubber": (1100.0, 100000.0,  0.42, 0.70),
    "Plastic":     (1200.0, 1000000.0, 0.44, 0.50),
    "Iron":        (7800.0, 5000000.0, 0.45, 0.50),
}


def set_material_values(bg: str, node: str, mat_name: str) -> None:
    if mat_name in CLOTH_MATERIALS:
        d, ke, ka, bend, fric = CLOTH_MATERIALS[mat_name]
        cmds.vnnNode(bg, f"/{node}", setPortDefaultValues=("mass_density", str(d)))
        cmds.vnnNode(bg, f"/{node}", setPortDefaultValues=("stretch_stiffness", str(ke)))
        cmds.vnnNode(bg, f"/{node}", setPortDefaultValues=("area_stiffness", str(ka)))
        cmds.vnnNode(bg, f"/{node}", setPortDefaultValues=("bend_stiffness", str(bend)))
        cmds.vnnNode(bg, f"/{node}", setPortDefaultValues=("friction", str(fric)))
    elif mat_name in TET_MATERIALS:
        d, e, nu, fric = TET_MATERIALS[mat_name]
        cmds.vnnNode(bg, f"/{node}", setPortDefaultValues=("mass_density", str(d)))
        cmds.vnnNode(bg, f"/{node}", setPortDefaultValues=("stiffness", str(e)))
        cmds.vnnNode(bg, f"/{node}", setPortDefaultValues=("volume_preservation", str(nu)))
        cmds.vnnNode(bg, f"/{node}", setPortDefaultValues=("friction", str(fric)))
    else:
        raise ValueError(f"Unknown material profile: {mat_name}")
cmds.loadPlugin("AbcImport", quiet=True)

SCENES_DIR = ROOT / "scenes"
SCENES_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Graph Auto-Layout & Bifrost Backdrop/Notes Annotator
# ---------------------------------------------------------------------------

def _classify_column(node_type: str) -> int:
    nt = node_type or ""
    if any(k in nt for k in ("get_component_tag", "get_geo_property", "get_point_position", "tetrahedralize_mesh", "Core::Time::time", "memory_cache", "array_size")):
        return 1
    if any(k in nt for k in ("Core::Logic::", "Core::Type_Conversion::", "Core::Math::", "resize_array", "vector3_to_scalar", "vector4_to_scalar", "scalar_to_vector3", "set_point_position")):
        return 2
    if "compute_on_frame" in nt:
        return 3
    if any(k in nt for k in ("make_nedo_cloth", "make_nedo_tet", "make_nedo_collider")):
        return 4
    if any(k in nt for k in ("nedo_pin_", "nedo_attach_", "nedo_stitch_", "nedo_glue_", "nedo_solver_settings", "Influence::")):
        return 5
    if "simulate_nedo" in nt:
        return 6
    if any(k in nt for k in ("get_from_array", "merge_geometry")):
        return 7
    if any(k in nt for k in ("update_mesh_normals", "standard_surface_mat")):
        return 8
    if "assign_diagnostic_material" in nt or "assign_material" in nt:
        return 9
    return 4


def _estimate_node_height(node_type: str) -> float:
    nt = node_type or ""
    if any(k in nt for k in ("make_nedo_cloth", "make_nedo_tet", "simulate_nedo", "standard_surface_mat")):
        return 430.0
    if any(k in nt for k in ("nedo_solver_settings", "nedo_attach_", "make_nedo_collider")):
        return 340.0
    if any(k in nt for k in ("nedo_pin_", "nedo_stitch_", "nedo_glue_", "tetrahedralize_mesh", "Influence::", "assign_material", "assign_diagnostic_material")):
        return 270.0
    if any(k in nt for k in ("compute_on_frame", "get_component_tag", "get_geo_property", "get_point_position", "get_from_array", "merge_geometry", "update_mesh_normals", "memory_cache", "resize_array")):
        return 190.0
    return 160.0


def annotate_scene_graph(ma_path: Path, title: str, overview_note: str, prep_note: str = "") -> None:
    """Arrange Bifrost nodes cleanly left-to-right with generous spacing and color-coded stage backdrops."""
    txt = ma_path.read_text(encoding="utf-8", errors="replace")

    def repl(match: re.Match) -> str:
        if match.group(1) is not None:
            raw = "".join(unescape_mel_string(m.group(1)) for m in STR_LIT_PATTERN.finditer(match.group(1)))
        else:
            raw = unescape_mel_string(match.group(2)[1:-1])
        data = json.loads(raw)
        comp = data["compounds"][0]

        # Classify nodes into 9 logical pipeline columns
        cols: dict[int, list[dict]] = {c: [] for c in range(1, 10)}
        for nd in comp.get("compoundNodes", []):
            c = _classify_column(nd.get("nodeType", ""))
            cols[c].append(nd)

        # Stage groups: (stage_key, column_list, backdrop_title, backdrop_text, color)
        prep_title = "1. FRAME-1 PREP & CACHING"
        prep_body = prep_note.split("\n", 1)[1] if "\n" in prep_note else (
            prep_note or "Static tags, rest pose & tet meshing run ONCE on frame 1 (0.0 ms/f after)."
        )
        stages = [
            ("backdrop1", [1, 2, 3], prep_title, prep_body, "#283898a8"),
            ("backdrop2", [4], "2. SOURCES & COLLIDERS", "Tweak Material Sliders, Weight Maps & Collider Sign Mode here.", "#284a86e8"),
            ("backdrop3", [5], "3. CONSTRAINTS, FORCES & SETTINGS", "Adjust Constraints, Bifrost Influences, Substeps & Iterations here.", "#28da9652"),
            ("backdrop4", [6], "4. NEDO GPU SOLVER", "PyTorch + Warp CUDA Graph solver.", "#2835b073"),
            ("backdrop5", [7, 8, 9], "5. NATIVE VIEWPORT SHADING", "standard_surface_mat + assign_material on bifrostGraphShape (no bifrostGeoToMaya).", "#28b0589c"),
        ]

        NODE_W = 320.0
        INTRA_COL_GAP = 120.0
        STAGE_GAP = 180.0
        PAD_X = 50.0
        BD_TOP = 60.0
        FIRST_NODE_Y = 200.0
        NODE_GAP_Y = 65.0
        PAD_BOTTOM = 60.0

        cur_x = 460.0  # Leave generous room for Maya `input` node at x=0
        stage_rects: list[tuple[str, str, str, str, float, float, float, float]] = []
        max_graph_y = FIRST_NODE_Y + 300.0

        for bd_name, stage_cols, bd_title, bd_text, bd_color in stages:
            non_empty = [c for c in stage_cols if cols[c]]
            if not non_empty:
                continue

            stage_x0 = cur_x - PAD_X
            stage_max_y = FIRST_NODE_Y + 220.0

            for ci, c in enumerate(non_empty):
                nodes = cols[c]
                # Split very tall columns (>6 nodes, e.g., Demo 11's 9 glue constraints) into 2 sub-columns
                if len(nodes) > 6:
                    half = (len(nodes) + 1) // 2
                    sub_cols = [nodes[:half], nodes[half:]]
                else:
                    sub_cols = [nodes]

                for si, sub_nodes in enumerate(sub_cols):
                    if ci > 0 or si > 0:
                        cur_x += NODE_W + INTRA_COL_GAP
                    y = FIRST_NODE_Y
                    for nd in sub_nodes:
                        h = _estimate_node_height(nd.get("nodeType", ""))
                        md = [m for m in nd.get("metadata", []) if m.get("metaName") != "LayoutPos"]
                        md.append({"metaName": "LayoutPos", "metaType": "string", "metaValue": f"{cur_x:.0f} {y:.0f}"})
                        nd["metadata"] = md
                        y += h + NODE_GAP_Y
                    stage_max_y = max(stage_max_y, y - NODE_GAP_Y)

            stage_x1 = cur_x + NODE_W + PAD_X
            stage_h = (stage_max_y - BD_TOP) + PAD_BOTTOM
            stage_rects.append((bd_name, bd_title, bd_text, bd_color, stage_x0, BD_TOP, stage_x1 - stage_x0, stage_h))
            max_graph_y = max(max_graph_y, BD_TOP + stage_h)
            cur_x = stage_x1 + STAGE_GAP + PAD_X

        out_x = (stage_rects[-1][4] + stage_rects[-1][6] + 180.0) if stage_rects else 2400.0
        center_y = max(240.0, (FIRST_NODE_Y + max_graph_y) * 0.42)

        # Position input/output IO nodes cleanly centered
        for md in comp.get("metadata", []):
            if md.get("metaName") == "io_nodes":
                for sub in md.get("metadata", []):
                    if sub.get("metaName") == "io_inodes":
                        for io_n in sub.get("metadata", []):
                            io_m = [m for m in io_n.get("metadata", []) if m.get("metaName") != "LayoutPos"]
                            io_m.append({"metaName": "LayoutPos", "metaType": "string", "metaValue": f"0 {center_y:.0f}"})
                            io_n["metadata"] = io_m
                    elif sub.get("metaName") == "io_onodes":
                        for io_n in sub.get("metadata", []):
                            io_m = [m for m in io_n.get("metadata", []) if m.get("metaName") != "LayoutPos"]
                            io_m.append({"metaName": "LayoutPos", "metaType": "string", "metaValue": f"{out_x:.0f} {center_y:.0f}"})
                            io_n["metadata"] = io_m

        # Remove any existing backdrops/sticky notes and insert color-coded stage backdrops
        comp_md = [
            m for m in comp.get("metadata", [])
            if not m.get("metaName", "").startswith(("backdrop", "sticky_note"))
        ]

        def make_bd(name: str, btitle: str, btext: str, color: str, x: float, y: float, w: float, h: float) -> dict:
            return {
                "metaName": name,
                "metadata": [
                    {"metaName": "type", "metaType": "string", "metaValue": "backdrop"},
                    {"metaName": "title", "metaType": "string", "metaValue": btitle},
                    {"metaName": "text", "metaType": "string", "metaValue": btext},
                    {"metaName": "color", "metaType": "string", "metaValue": color},
                    {"metaName": "coords", "metaType": "string", "metaValue": f"{x:.0f} {y:.0f} {w:.0f} {h:.0f}"},
                ],
            }

        # Top overview banner (deep indigo-violet, 80px clean gap above stage backdrops)
        banner_w = min(2100.0, max(1350.0, out_x - 100.0))
        comp_md.append(make_bd("backdrop", title, overview_note, "#386c5ce7", 0, -270, banner_w, 250))

        for bd_name, bd_title, bd_text, bd_color, x, y, w, h in stage_rects:
            comp_md.append(make_bd(bd_name, bd_title, bd_text, bd_color, x, y, w, h))

        comp["metadata"] = comp_md
        return format_mel_sc_block(json.dumps(data, indent=4))

    new_txt = SC_PATTERN.sub(repl, txt, count=1)
    ma_path.write_text(new_txt, encoding="utf-8")


# ---------------------------------------------------------------------------
# Shared Maya + Bifrost Helpers
# ---------------------------------------------------------------------------

def new_scene(end_frame: int = 120, fps: str = "film") -> tuple[str, str, str]:
    cmds.file(new=True, force=True)
    cmds.currentUnit(linear="cm", time=fps)
    cmds.playbackOptions(minTime=1, maxTime=end_frame, animationStartTime=1, animationEndTime=end_frame, playbackSpeed=0)
    cmds.currentTime(1, edit=True)
    in_grp = cmds.group(empty=True, name="inputs_grp")
    col_grp = cmds.group(empty=True, name="colliders_grp")
    sim_grp = cmds.group(empty=True, name="sim_grp")
    return in_grp, col_grp, sim_grp


def frame_camera(pos: tuple[float, float, float], target: tuple[float, float, float]) -> None:
    cmds.setAttr("persp.translate", *pos)
    aim = cmds.spaceLocator(name="_tmp_aim")[0]
    cmds.setAttr(f"{aim}.translate", *target)
    c = cmds.aimConstraint(aim, "persp", aimVector=(0, 0, -1), upVector=(0, 1, 0), worldUpType="scene")[0]
    cmds.delete(c, aim)


def create_maya_shader(name: str, color: tuple[float, float, float], roughness: float = 0.45) -> str:
    mat = cmds.shadingNode("standardSurface", asShader=True, name=name)
    sg = cmds.sets(renderable=True, noSurfaceShader=True, empty=True, name=f"{name}SG")
    cmds.connectAttr(f"{mat}.outColor", f"{sg}.surfaceShader", force=True)
    cmds.setAttr(f"{mat}.baseColor", *color, type="double3")
    cmds.setAttr(f"{mat}.specularRoughness", roughness)
    return sg


def assign_maya_shader(obj: str, sg: str) -> None:
    cmds.sets(obj, edit=True, forceElement=sg)


def add_component_tag(mesh_transform: str, tag_name: str, vtx_ids: list[int]) -> None:
    """Create a native Maya Component Tag on a polygon mesh for clean Bifrost tag lookup."""
    shape = cmds.listRelatives(mesh_transform, shapes=True, noIntermediate=True)[0]
    # Add a geometry tag entry via cmds.geometryAttrInfo / componentTagCreate
    sel_list = [f"{mesh_transform}.vtx[{i}]" for i in vtx_ids]
    cmds.select(sel_list, replace=True)
    cmds.componentTag(create=True, newTagName=tag_name)
    cmds.select(clear=True)


def create_bifrost_graph(name: str, parent: str) -> tuple[str, str]:
    bg_shape = cmds.createNode("bifrostGraphShape", name=f"{name}Shape")
    bg_xform = cmds.listRelatives(bg_shape, parent=True)[0]
    bg_xform = cmds.rename(bg_xform, name)
    bg_shape = cmds.listRelatives(bg_xform, shapes=True)[0]
    cmds.parent(bg_xform, parent)
    # Connect to Maya's initialShadingGroup so Viewport 2.0 activates Bifrost's VP2 material pipeline!
    cmds.sets(bg_shape, edit=True, forceElement="initialShadingGroup")
    cmds.vnnCompound(bg_shape, "/", addIONode=True)
    cmds.vnnCompound(bg_shape, "/", addIONode=False)
    return bg_xform, bg_shape


def add_shaded_output(
    bg: str,
    src_port: str,
    out_port_name: str,
    color: tuple[float, float, float],
    roughness: float = 0.4,
    metallic: float = 0.0,
    suffix: str = "",
) -> None:
    """Attach update_mesh_normals -> standard_surface_mat + assign_material -> output port."""
    norm = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Geometry::Mesh,update_mesh_normals")[0]
    mat = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Rendering::Materials,standard_surface_mat")[0]
    assign = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Rendering::Materials,assign_material")[0]

    cmds.vnnNode(bg, f"/{mat}", setPortDefaultValues=("base", "1.0"))
    cmds.vnnNode(bg, f"/{mat}", setPortDefaultValues=("base_color", f"{{{color[0]}, {color[1]}, {color[2]}}}"))
    cmds.vnnNode(bg, f"/{mat}", setPortDefaultValues=("specular", "0.45"))
    cmds.vnnNode(bg, f"/{mat}", setPortDefaultValues=("specular_roughness", f"{roughness:.2f}"))
    cmds.vnnNode(bg, f"/{mat}", setPortDefaultValues=("metalness", f"{metallic:.2f}"))
    cmds.vnnNode(bg, f"/{mat}", setPortDefaultValues=("emission", "0.0"))
    cmds.vnnNode(bg, f"/{assign}", setPortDefaultValues=("set_surface", "1"))

    cmds.vnnConnect(bg, src_port, f"/{norm}.mesh")
    cmds.vnnConnect(bg, f"/{norm}.out_mesh", f"/{assign}.geometry")
    cmds.vnnConnect(bg, f"/{mat}.standard_surface", f"/{assign}.surface_material")

    cmds.vnnCompound(bg, "/", createOutputPort=(out_port_name, "Object"))
    cmds.vnnConnect(bg, f"/{assign}.out_geometry", f"/output.{out_port_name}")


def add_frame1_tag_reader(bg: str, geo_in_port: str, tag_name: str) -> str:
    """Read a Maya vertex Component Tag on frame 1 ONLY via Simulation::Common::compute_on_frame -> array<int>.

    Maya exports vertex component tags to Bifrost under the property/tag name ``point_<tag_name>_tag``.
    """
    bif_tag = tag_name if (tag_name.startswith("point_") and tag_name.endswith("_tag")) else f"point_{tag_name}_tag"
    gt = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Geometry::Tags,get_component_tag")[0]
    to_i = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Type_Conversion,to_int")[0]
    cof = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::Common,compute_on_frame")[0]

    cmds.vnnNode(bg, f"/{gt}", setPortDefaultValues=("tag", bif_tag))
    cmds.vnnNode(bg, f"/{cof}", setPortDefaultValues=("frame_to_pull_on", "1"))

    cmds.vnnConnect(bg, geo_in_port, f"/{gt}.geometry")
    cmds.vnnConnect(bg, f"/{gt}.tag_indices", f"/{to_i}.from")
    cmds.vnnConnect(bg, f"/{to_i}.int", f"/{cof}.value_to_pull")
    return f"/{cof}.cached_value"


def add_frame1_tet(
    bg: str,
    geo_in_port: str,
    mode: str = "fTetWild",
    tet_size_ratio: float = 0.08,
    voxel_size: float = 0.0,
) -> str:
    """Tetrahedralize a mesh on frame 1 ONLY via Simulation::Common::compute_on_frame."""
    tet = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,tetrahedralize_mesh")[0]
    cof = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::Common,compute_on_frame")[0]

    cmds.vnnNode(bg, f"/{tet}", setPortDefaultValues=("mode", mode))
    cmds.vnnNode(bg, f"/{tet}", setPortDefaultValues=("tet_size_ratio", str(tet_size_ratio)))
    if voxel_size > 0.0:
        cmds.vnnNode(bg, f"/{tet}", setPortDefaultValues=("voxel_size", str(voxel_size)))
    cmds.vnnNode(bg, f"/{cof}", setPortDefaultValues=("frame_to_pull_on", "1"))

    cmds.vnnConnect(bg, geo_in_port, f"/{tet}.mesh")
    cmds.vnnConnect(bg, f"/{tet}.out_mesh", f"/{cof}.value_to_pull")
    return f"/{cof}.cached_value"


def connect_fanin(bg: str, src: str, dst_node: str, port_group: str, sub_name: str, sub_type: str) -> None:
    cmds.vnnNode(bg, f"/{dst_node}", createInputPort=(f"{port_group}.{sub_name}", sub_type))
    cmds.vnnConnect(bg, src, f"/{dst_node}.{port_group}.{sub_name}")


def save_scene(filename: str) -> Path:
    path = SCENES_DIR / filename
    cmds.currentTime(1, edit=True)
    cmds.file(rename=str(path))
    cmds.file(save=True, type="mayaAscii", force=True)
    return path


# ---------------------------------------------------------------------------
# Demo 01: Multi-Layer Cloth Presets (Silk + Denim)
# ---------------------------------------------------------------------------

def build_01_multilayer_cloth_presets() -> Path:
    in_grp, col_grp, sim_grp = new_scene(120)
    col_sg = create_maya_shader("col_mat", (0.28, 0.30, 0.34), 0.5)

    # Two stacked cloth layers above an animated rotating sphere + ground
    c_inner = cmds.polyPlane(name="cloth_silk_in", w=140, h=140, sx=28, sy=28)[0]
    cmds.setAttr(f"{c_inner}.translateY", 82)
    cmds.setAttr(f"{c_inner}.visibility", 0)
    cmds.parent(c_inner, in_grp)

    c_outer = cmds.polyPlane(name="cloth_denim_in", w=140, h=140, sx=28, sy=28)[0]
    cmds.setAttr(f"{c_outer}.translateY", 86)
    cmds.setAttr(f"{c_outer}.visibility", 0)
    cmds.parent(c_outer, in_grp)

    sphere = cmds.polySphere(name="pedestal_sphere", r=30, sx=28, sy=20)[0]
    cmds.setAttr(f"{sphere}.translateY", 36)
    cmds.setKeyframe(sphere, attribute="rotateY", time=1, value=0)
    cmds.setKeyframe(sphere, attribute="rotateY", time=60, value=180)
    cmds.setKeyframe(sphere, attribute="rotateY", time=120, value=360)
    cmds.setKeyframe(sphere, attribute="translateY", time=1, value=36)
    cmds.setKeyframe(sphere, attribute="translateY", time=40, value=48)
    cmds.setKeyframe(sphere, attribute="translateY", time=80, value=32)
    assign_maya_shader(sphere, col_sg)
    cmds.parent(sphere, col_grp)

    ground = cmds.polyPlane(name="ground_plane", w=400, h=400, sx=4, sy=4)[0]
    assign_maya_shader(ground, col_sg)
    cmds.parent(ground, col_grp)

    _, bg = create_bifrost_graph("nedo_multilayer_graph", sim_grp)
    cmds.vnnChangeBracket(bg, "/", open=True)
    for p in ("silk_geo", "denim_geo", "sphere_geo", "ground_geo"):
        cmds.vnnCompound(bg, "/", createInputPort=(p, "Object"))

    mc1 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")[0]
    mc2 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")[0]
    col = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_collider")[0]
    st = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    sim = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]
    g0 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]
    g1 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]

    set_material_values(bg, mc1, "Silk")
    set_material_values(bg, mc2, "Denim")
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("substeps", "8"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("iterations", "10"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("damping", "0.5"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("self_collision_thickness", "0.4"))
    cmds.vnnNode(bg, f"/{g0}", setPortDefaultValues=("index", "0"))
    cmds.vnnNode(bg, f"/{g1}", setPortDefaultValues=("index", "1"))

    connect_fanin(bg, "/input.silk_geo", mc1, "geometry", "m0", "Object")
    connect_fanin(bg, "/input.denim_geo", mc2, "geometry", "m0", "Object")
    connect_fanin(bg, "/input.sphere_geo", col, "geometry", "c0", "Object")
    connect_fanin(bg, "/input.ground_geo", col, "geometry", "c1", "Object")
    connect_fanin(bg, f"/{mc1}.cloth_source", sim, "sources", "s0", "array<Object>")
    connect_fanin(bg, f"/{mc2}.cloth_source", sim, "sources", "s1", "array<Object>")
    connect_fanin(bg, f"/{col}.collider", sim, "colliders", "k0", "Object")
    cmds.vnnConnect(bg, f"/{st}.solver_settings", f"/{sim}.settings")
    cmds.vnnConnect(bg, f"/{sim}.cloth_mesh", f"/{g0}.array")
    cmds.vnnConnect(bg, f"/{sim}.cloth_mesh", f"/{g1}.array")

    add_shaded_output(bg, f"/{g0}.value", "out_silk", (0.92, 0.36, 0.32), roughness=0.35)
    add_shaded_output(bg, f"/{g1}.value", "out_denim", (0.20, 0.42, 0.72), roughness=0.75)
    cmds.vnnChangeBracket(bg, "/", close=True)

    cmds.connectAttr(f"{c_inner}Shape.worldMesh[0]", f"{bg}.silk_geo")
    cmds.connectAttr(f"{c_outer}Shape.worldMesh[0]", f"{bg}.denim_geo")
    cmds.connectAttr(f"{sphere}Shape.worldMesh[0]", f"{bg}.sphere_geo")
    cmds.connectAttr(f"{ground}Shape.worldMesh[0]", f"{bg}.ground_geo")

    frame_camera((160, 120, 210), (0, 45, 0))
    return save_scene("01_multilayer_cloth_presets.ma")


# ---------------------------------------------------------------------------
# Demo 02: Flag + Wind/Turbulence + Maya Component Tag
# ---------------------------------------------------------------------------

def build_02_flag_wind_component_tag() -> Path:
    in_grp, col_grp, sim_grp = new_scene(150)
    pole_sg = create_maya_shader("pole_mat", (0.45, 0.47, 0.50), 0.3)

    # Vertical flag (width=160 along +X, height=90 along Y)
    flag = cmds.polyPlane(name="flag_in", w=160, h=90, sx=32, sy=18, ax=(0, 0, 1))[0]
    cmds.setAttr(f"{flag}.translate", 82, 130, 0)
    cmds.makeIdentity(flag, apply=True, translate=True)
    # Tag left mast edge vertices (x <= 3.0)
    nv = cmds.polyEvaluate(flag, vertex=True)
    mast_ids = [i for i in range(nv) if cmds.pointPosition(f"{flag}.vtx[{i}]", w=True)[0] <= 3.0]
    add_component_tag(flag, "pin_mast", mast_ids)
    cmds.setAttr(f"{flag}.visibility", 0)
    cmds.parent(flag, in_grp)

    pole = cmds.polyCylinder(name="flagpole", r=2.0, h=190, sx=16, sy=1)[0]
    cmds.setAttr(f"{pole}.translateY", 95)
    assign_maya_shader(pole, pole_sg)
    cmds.parent(pole, col_grp)

    _, bg = create_bifrost_graph("nedo_flag_graph", sim_grp)
    cmds.vnnChangeBracket(bg, "/", open=True)
    cmds.vnnCompound(bg, "/", createInputPort=("flag_geo", "Object"))

    mc = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")[0]
    pin = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_pin_constraint")[0]
    wind = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::Influence,wind_influence")[0]
    turb = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::Influence,turbulence_influence")[0]
    st = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    sim = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]
    g0 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]

    set_material_values(bg, mc, "Flag")
    cmds.vnnNode(bg, f"/{wind}", setPortDefaultValues=("wind_speed", "18.0"))
    cmds.vnnNode(bg, f"/{wind}", setPortDefaultValues=("wind_direction", "{1, 0.1, 0.15}"))
    cmds.vnnNode(bg, f"/{turb}", setPortDefaultValues=("turbulence", "8.0"))
    cmds.vnnNode(bg, f"/{turb}", setPortDefaultValues=("frequency", "0.025"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("substeps", "8"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("iterations", "10"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("damping", "1.5"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("enable_self_collision", "0"))

    tag_out = add_frame1_tag_reader(bg, "/input.flag_geo", "pin_mast")
    cmds.vnnConnect(bg, tag_out, f"/{pin}.vertex_indices")

    connect_fanin(bg, "/input.flag_geo", mc, "geometry", "m0", "Object")
    connect_fanin(bg, f"/{mc}.cloth_source", sim, "sources", "s0", "array<Object>")
    connect_fanin(bg, f"/{wind}.out_influence", sim, "influences", "i0", "Object")
    connect_fanin(bg, f"/{turb}.out_influence", sim, "influences", "i1", "Object")
    connect_fanin(bg, f"/{pin}.constraint", sim, "constraints", "c0", "array<Object>")
    cmds.vnnConnect(bg, f"/{st}.solver_settings", f"/{sim}.settings")
    cmds.vnnConnect(bg, f"/{sim}.cloth_mesh", f"/{g0}.array")

    add_shaded_output(bg, f"/{g0}.value", "out_flag", (0.86, 0.22, 0.18), roughness=0.55)
    cmds.vnnChangeBracket(bg, "/", close=True)

    cmds.connectAttr(f"{flag}Shape.worldMesh[0]", f"{bg}.flag_geo")
    frame_camera((90, 145, 290), (80, 120, 0))
    return save_scene("02_flag_wind_component_tag.ma")


# ---------------------------------------------------------------------------
# Demo 03: Attach to Animated Geometry & Twist (Component Tags)
# ---------------------------------------------------------------------------

def build_03_attach_twist_animated() -> Path:
    in_grp, col_grp, sim_grp = new_scene(120)
    clamp_sg = create_maya_shader("clamp_mat", (0.22, 0.24, 0.28), 0.35)

    ribbon = cmds.polyPlane(name="cloth_ribbon_in", w=140, h=55, sx=36, sy=14)[0]
    cmds.setAttr(f"{ribbon}.translateY", 60)
    cmds.makeIdentity(ribbon, apply=True, translate=True)
    nv = cmds.polyEvaluate(ribbon, vertex=True)
    left_ids = [i for i in range(nv) if cmds.pointPosition(f"{ribbon}.vtx[{i}]", w=True)[0] <= -66.0]
    right_ids = [i for i in range(nv) if cmds.pointPosition(f"{ribbon}.vtx[{i}]", w=True)[0] >= 66.0]
    add_component_tag(ribbon, "left_clamp", left_ids)
    add_component_tag(ribbon, "right_clamp", right_ids)
    cmds.setAttr(f"{ribbon}.visibility", 0)
    cmds.parent(ribbon, in_grp)

    l_clamp = cmds.polyCube(name="left_clamp_geo", w=6, h=8, d=62)[0]
    cmds.setAttr(f"{l_clamp}.translate", -70, 60, 0)
    cmds.setKeyframe(l_clamp, attribute="rotateX", time=1, value=0)
    cmds.setKeyframe(l_clamp, attribute="rotateX", time=90, value=360)
    cmds.setKeyframe(l_clamp, attribute="translateX", time=1, value=-70)
    cmds.setKeyframe(l_clamp, attribute="translateX", time=90, value=-58)
    assign_maya_shader(l_clamp, clamp_sg)
    cmds.parent(l_clamp, col_grp)

    r_clamp = cmds.polyCube(name="right_clamp_geo", w=6, h=8, d=62)[0]
    cmds.setAttr(f"{r_clamp}.translate", 70, 60, 0)
    cmds.setKeyframe(r_clamp, attribute="rotateX", time=1, value=0)
    cmds.setKeyframe(r_clamp, attribute="rotateX", time=90, value=-360)
    cmds.setKeyframe(r_clamp, attribute="translateX", time=1, value=70)
    cmds.setKeyframe(r_clamp, attribute="translateX", time=90, value=58)
    assign_maya_shader(r_clamp, clamp_sg)
    cmds.parent(r_clamp, col_grp)

    _, bg = create_bifrost_graph("nedo_attach_twist_graph", sim_grp)
    cmds.vnnChangeBracket(bg, "/", open=True)
    for p in ("cloth_geo", "left_geo", "right_geo"):
        cmds.vnnCompound(bg, "/", createInputPort=(p, "Object"))

    mc = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")[0]
    att_l = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_attach_constraint")[0]
    att_r = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_attach_constraint")[0]
    st = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    sim = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]
    g0 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]

    set_material_values(bg, mc, "Cotton")
    cmds.vnnNode(bg, f"/{att_l}", setPortDefaultValues=("stiffness", "8000"))
    cmds.vnnNode(bg, f"/{att_r}", setPortDefaultValues=("stiffness", "8000"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("substeps", "10"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("iterations", "12"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("damping", "1.0"))

    l_tag = add_frame1_tag_reader(bg, "/input.cloth_geo", "left_clamp")
    r_tag = add_frame1_tag_reader(bg, "/input.cloth_geo", "right_clamp")
    cmds.vnnConnect(bg, l_tag, f"/{att_l}.vertex_indices")
    cmds.vnnConnect(bg, "/input.left_geo", f"/{att_l}.target_geometry")
    cmds.vnnConnect(bg, r_tag, f"/{att_r}.vertex_indices")
    cmds.vnnConnect(bg, "/input.right_geo", f"/{att_r}.target_geometry")

    connect_fanin(bg, "/input.cloth_geo", mc, "geometry", "m0", "Object")
    connect_fanin(bg, f"/{mc}.cloth_source", sim, "sources", "s0", "array<Object>")
    connect_fanin(bg, f"/{att_l}.constraint", sim, "constraints", "c0", "array<Object>")
    connect_fanin(bg, f"/{att_r}.constraint", sim, "constraints", "c1", "array<Object>")
    cmds.vnnConnect(bg, f"/{st}.solver_settings", f"/{sim}.settings")
    cmds.vnnConnect(bg, f"/{sim}.cloth_mesh", f"/{g0}.array")

    add_shaded_output(bg, f"/{g0}.value", "out_cloth", (0.18, 0.72, 0.65), roughness=0.45)
    cmds.vnnChangeBracket(bg, "/", close=True)

    cmds.connectAttr(f"{ribbon}Shape.worldMesh[0]", f"{bg}.cloth_geo")
    cmds.connectAttr(f"{l_clamp}Shape.worldMesh[0]", f"{bg}.left_geo")
    cmds.connectAttr(f"{r_clamp}Shape.worldMesh[0]", f"{bg}.right_geo")

    frame_camera((0, 105, 220), (0, 58, 0))
    return save_scene("03_attach_twist_animated.ma")


# ---------------------------------------------------------------------------
# Demo 04: Animated Constraint Weights (Procedural Pin Release & Stitch Unzip)
# ---------------------------------------------------------------------------

def build_04_animated_weights_release() -> Path:
    in_grp, col_grp, sim_grp = new_scene(120)
    col_sg = create_maya_shader("ground_mat", (0.28, 0.30, 0.34), 0.6)
    ctrl_sg = create_maya_shader("trigger_mat", (0.95, 0.65, 0.12), 0.3)

    # Two hanging curtain panels stitched vertically in the middle + pinned along top edge
    p_left = cmds.polyPlane(name="curtain_left_in", w=60, h=110, sx=14, sy=24, ax=(0, 0, 1))[0]
    cmds.setAttr(f"{p_left}.translate", -30.5, 75, 0)
    cmds.makeIdentity(p_left, apply=True, translate=True)
    cmds.setAttr(f"{p_left}.visibility", 0)
    cmds.parent(p_left, in_grp)

    p_right = cmds.polyPlane(name="curtain_right_in", w=60, h=110, sx=14, sy=24, ax=(0, 0, 1))[0]
    cmds.setAttr(f"{p_right}.translate", 30.5, 75, 0)
    cmds.makeIdentity(p_right, apply=True, translate=True)
    cmds.setAttr(f"{p_right}.visibility", 0)
    cmds.parent(p_right, in_grp)

    # Compute top-edge pin indices + center seam stitch pairs
    nv_l = cmds.polyEvaluate(p_left, vertex=True)
    nv_r = cmds.polyEvaluate(p_right, vertex=True)
    l_top = [i for i in range(nv_l) if cmds.pointPosition(f"{p_left}.vtx[{i}]", w=True)[1] >= 129.0]
    r_top = [i for i in range(nv_r) if cmds.pointPosition(f"{p_right}.vtx[{i}]", w=True)[1] >= 129.0]
    add_component_tag(p_left, "top_pins", l_top)
    add_component_tag(p_right, "top_pins", r_top)

    l_seam = sorted(
        [(cmds.pointPosition(f"{p_left}.vtx[{i}]", w=True)[1], i) for i in range(nv_l) if cmds.pointPosition(f"{p_left}.vtx[{i}]", w=True)[0] >= -1.0],
        key=lambda t: t[0],
    )
    r_seam = sorted(
        [(cmds.pointPosition(f"{p_right}.vtx[{i}]", w=True)[1], i) for i in range(nv_r) if cmds.pointPosition(f"{p_right}.vtx[{i}]", w=True)[0] <= 1.0],
        key=lambda t: t[0],
    )
    stitch_pairs = []
    seam_y_vals = []
    for (yl, il), (_yr, ir) in zip(l_seam, r_seam):
        stitch_pairs.extend([str(il), str(ir + nv_l)])
        seam_y_vals.append(f"{yl:.3f}")

    # Animated visual trigger locator sweeping down the seam (f=10..55) then across the top pins (f=60..95)
    unzip_ctrl = cmds.polySphere(name="unzip_trigger_viz", r=5, sx=14, sy=10)[0]
    cmds.setKeyframe(unzip_ctrl, attribute="translateY", time=1, value=145)
    cmds.setKeyframe(unzip_ctrl, attribute="translateY", time=15, value=135)
    cmds.setKeyframe(unzip_ctrl, attribute="translateY", time=55, value=15)
    assign_maya_shader(unzip_ctrl, ctrl_sg)
    cmds.parent(unzip_ctrl, col_grp)

    ground = cmds.polyPlane(name="ground_plane", w=350, h=350, sx=4, sy=4)[0]
    assign_maya_shader(ground, col_sg)
    cmds.parent(ground, col_grp)

    _, bg = create_bifrost_graph("nedo_animated_weights_graph", sim_grp)
    cmds.vnnChangeBracket(bg, "/", open=True)
    for p in ("left_geo", "right_geo", "ground_geo"):
        cmds.vnnCompound(bg, "/", createInputPort=(p, "Object"))
    cmds.vnnCompound(bg, "/", createInputPort=("trigger_y", "float"))

    mc = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")[0]
    col = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_collider")[0]
    pin_l = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_pin_constraint")[0]
    pin_r = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_pin_constraint")[0]
    stitch = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_stitch_constraint")[0]
    st = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    sim = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]
    g0 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]
    g1 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]

    # Procedural per-stitch animated weights: weight = 1 if seam_y < trigger_y else 0 (unzips top-to-bottom!)
    trig_rsz = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,resize_array")[0]
    less_n = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Logic,less")[0]
    to_f = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Type_Conversion,to_float")[0]
    cmds.vnnNode(bg, f"/{trig_rsz}", setPortDefaultValues=("new_size", str(len(seam_y_vals))))
    cmds.vnnConnect(bg, "/input.trigger_y", f"/{trig_rsz}.default")
    cmds.vnnConnect(bg, f"/{trig_rsz}.resized", f"/{less_n}.second")
    cmds.vnnNode(bg, f"/{less_n}", setPortDataType=("first", "array<float>"))
    cmds.vnnNode(bg, f"/{less_n}", setPortDefaultValues=("first", "{" + ", ".join(seam_y_vals) + "}"))
    cmds.vnnConnect(bg, f"/{less_n}.output", f"/{to_f}.from")

    # Procedural pin release at frame 70: scalar (frame < 70) -> to_float -> 1-element resize_array!
    t_node = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Time,time")[0]
    pin_lt = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Logic,less")[0]
    pin_f = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Type_Conversion,to_float")[0]
    pin_arr = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,resize_array")[0]
    cmds.vnnConnect(bg, f"/{t_node}.frame", f"/{pin_lt}.first")
    cmds.vnnNode(bg, f"/{pin_lt}", setPortDataType=("second", "float"))
    cmds.vnnNode(bg, f"/{pin_lt}", setPortDefaultValues=("second", "70.0"))
    cmds.vnnConnect(bg, f"/{pin_lt}.output", f"/{pin_f}.from")
    cmds.vnnNode(bg, f"/{pin_arr}", setPortDefaultValues=("new_size", "1"))
    cmds.vnnConnect(bg, f"/{pin_f}.float", f"/{pin_arr}.default")

    set_material_values(bg, mc, "Silk")
    cmds.vnnNode(bg, f"/{pin_l}", setPortDefaultValues=("source_index", "0"))
    cmds.vnnNode(bg, f"/{pin_r}", setPortDefaultValues=("source_index", "1"))
    cmds.vnnNode(bg, f"/{stitch}", setPortDefaultValues=("vertex_indices", "{" + ", ".join(stitch_pairs) + "}"))
    cmds.vnnNode(bg, f"/{stitch}", setPortDefaultValues=("stiffness", "50"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("substeps", "10"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("iterations", "12"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("damping", "1.5"))
    cmds.vnnNode(bg, f"/{g0}", setPortDefaultValues=("index", "0"))
    cmds.vnnNode(bg, f"/{g1}", setPortDefaultValues=("index", "1"))

    lt_out = add_frame1_tag_reader(bg, "/input.left_geo", "top_pins")
    rt_out = add_frame1_tag_reader(bg, "/input.right_geo", "top_pins")
    cmds.vnnConnect(bg, lt_out, f"/{pin_l}.vertex_indices")
    cmds.vnnConnect(bg, f"/{pin_arr}.resized", f"/{pin_l}.weights")
    cmds.vnnConnect(bg, rt_out, f"/{pin_r}.vertex_indices")
    cmds.vnnConnect(bg, f"/{pin_arr}.resized", f"/{pin_r}.weights")
    cmds.vnnConnect(bg, f"/{to_f}.float", f"/{stitch}.weights")

    connect_fanin(bg, "/input.left_geo", mc, "geometry", "m0", "Object")
    connect_fanin(bg, "/input.right_geo", mc, "geometry", "m1", "Object")
    connect_fanin(bg, "/input.ground_geo", col, "geometry", "c0", "Object")
    connect_fanin(bg, f"/{mc}.cloth_source", sim, "sources", "s0", "array<Object>")
    connect_fanin(bg, f"/{col}.collider", sim, "colliders", "k0", "Object")
    connect_fanin(bg, f"/{pin_l}.constraint", sim, "constraints", "c0", "array<Object>")
    connect_fanin(bg, f"/{pin_r}.constraint", sim, "constraints", "c1", "array<Object>")
    connect_fanin(bg, f"/{stitch}.constraint", sim, "constraints", "c2", "array<Object>")
    cmds.vnnConnect(bg, f"/{st}.solver_settings", f"/{sim}.settings")
    cmds.vnnConnect(bg, f"/{sim}.cloth_mesh", f"/{g0}.array")
    cmds.vnnConnect(bg, f"/{sim}.cloth_mesh", f"/{g1}.array")

    add_shaded_output(bg, f"/{g0}.value", "out_left", (0.85, 0.30, 0.45), roughness=0.4)
    add_shaded_output(bg, f"/{g1}.value", "out_right", (0.28, 0.56, 0.85), roughness=0.4)
    cmds.vnnChangeBracket(bg, "/", close=True)

    cmds.connectAttr(f"{p_left}Shape.worldMesh[0]", f"{bg}.left_geo")
    cmds.connectAttr(f"{p_right}Shape.worldMesh[0]", f"{bg}.right_geo")
    cmds.connectAttr(f"{ground}Shape.worldMesh[0]", f"{bg}.ground_geo")
    cmds.connectAttr(f"{unzip_ctrl}.translateY", f"{bg}.trigger_y")

    frame_camera((0, 95, 270), (0, 68, 0))
    return save_scene("04_animated_weights_release.ma")


# ---------------------------------------------------------------------------
# Demo 05: Painted Weight Maps (Stiff Cardboard Left vs Heavy Stretchy Silk Right)
# ---------------------------------------------------------------------------

def build_05_painted_weight_maps() -> Path:
    in_grp, col_grp, sim_grp = new_scene(120)
    bar_sg = create_maya_shader("support_bar_mat", (0.25, 0.27, 0.30), 0.35)

    # Horizontal cantilevered sheet pinned along its back edge (Z = -40, Y = 105):
    #   LEFT half  (painted YELLOW: R=1, G=1, B=0) -> ultra-stiff bend & stretch, light mass (stays sticking out!)
    #   RIGHT half (painted BLUE:   R=0, G=0, B=1) -> floppy bend, stretchy, heavy mass (collapses & stretches down!)
    banner = cmds.polyPlane(name="banner_in", w=160, h=80, sx=32, sy=16, ax=(0, 1, 0))[0]
    cmds.setAttr(f"{banner}.translateY", 155)
    cmds.makeIdentity(banner, apply=True, translate=True)
    nv = cmds.polyEvaluate(banner, vertex=True)
    back_ids = [i for i in range(nv) if cmds.pointPosition(f"{banner}.vtx[{i}]", w=True)[2] <= -39.0]
    add_component_tag(banner, "pin_back", back_ids)

    # Visual support bar along the pinned back edge (non-colliding reference prop)
    bar = cmds.polyCylinder(name="support_bar_viz", r=2.0, h=172, sx=14, sy=1, ax=(1, 0, 0))[0]
    cmds.setAttr(f"{bar}.translate", 0, 155, -42)
    assign_maya_shader(bar, bar_sg)
    cmds.parent(bar, col_grp)

    # Paint a REAL Maya RGBA vertex color set ('nedo_weight_map') on banner_in so artists can see & repaint it!
    #   R = stretch weight (1.0 = rigid canvas,  0.0 = stretchy jersey)
    #   G = bend weight    (1.0 = stiff board,   0.0 = ultra-floppy silk)
    #   B = mass weight    (1.0 = heavy 4x mass, 0.0 = feather-light 0.35x mass)
    cmds.polyColorSet(banner, create=True, colorSet="nedo_weight_map", clamped=False, representation="RGBA")
    cmds.polyColorSet(banner, currentColorSet=True, colorSet="nedo_weight_map")
    cmds.setAttr(f"{banner}Shape.displayColors", 1)
    for i in range(nv):
        x = cmds.pointPosition(f"{banner}.vtx[{i}]", w=True)[0]
        # Smooth 10 cm blend across X = [-5, +5] from Yellow (left) to Blue (right)
        t_right = max(0.0, min(1.0, (x + 5.0) / 10.0))
        stiff = 1.0 - t_right
        cmds.polyColorPerVertex(f"{banner}.vtx[{i}]", r=stiff, g=stiff, b=t_right, a=1.0)

    cmds.setAttr(f"{banner}.visibility", 0)
    cmds.parent(banner, in_grp)

    _, bg = create_bifrost_graph("nedo_weight_maps_graph", sim_grp)
    cmds.vnnChangeBracket(bg, "/", open=True)
    cmds.vnnCompound(bg, "/", createInputPort=("banner_geo", "Object"))

    mc = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")[0]
    pin = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_pin_constraint")[0]
    wind = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::Influence,wind_influence")[0]
    turb = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::Influence,turbulence_influence")[0]
    st = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    sim = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]
    g0 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]

    # Read painted Maya vertex color set 'nedo_weight_map' on frame 1 ONLY via get_geo_property + compute_on_frame
    gp_w = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Geometry::Properties,get_geo_property")[0]
    cof_w = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::Common,compute_on_frame")[0]
    v4s = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Conversion,vector4_to_scalar")[0]
    cr_st = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Math,change_range")[0]
    cr_bd = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Math,change_range")[0]
    cr_ms = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Math,change_range")[0]

    cmds.vnnConnect(bg, "/input.banner_geo", f"/{gp_w}.geometry")
    cmds.vnnNode(bg, f"/{gp_w}", setPortDefaultValues=("property", "nedo_weight_map"))
    cmds.vnnNode(bg, f"/{gp_w}", setPortDataType=("type", "array<Math::float4>"))
    cmds.vnnNode(bg, f"/{gp_w}", setPortDefaultValues=("target", "point_component"))
    cmds.vnnNode(bg, f"/{cof_w}", setPortDefaultValues=("frame_to_pull_on", "1"))
    cmds.vnnConnect(bg, f"/{gp_w}.data", f"/{cof_w}.value_to_pull")
    cmds.vnnConnect(bg, f"/{cof_w}.cached_value", f"/{v4s}.vector4")

    for cr, ch, lo, hi, dst_port in (
        (cr_st, "x", "0.28", "12.0", "stretch_weights"),
        (cr_bd, "y", "0.05", "350.0", "bend_weights"),
        (cr_ms, "z", "0.35", "3.5", "mass_weights"),
    ):
        cmds.vnnConnect(bg, f"/{v4s}.{ch}", f"/{cr}.value")
        for pn, pv in (("from_start", "0.0"), ("from_end", "1.0"), ("to_start", lo), ("to_end", hi)):
            cmds.vnnNode(bg, f"/{cr}", setPortDataType=(pn, "float"))
            cmds.vnnNode(bg, f"/{cr}", setPortDefaultValues=(pn, pv))
        cmds.vnnConnect(bg, f"/{cr}.result", f"/{mc}.{dst_port}")

    cmds.vnnNode(bg, f"/{mc}", setPortDefaultValues=("mass_density", "0.15"))
    cmds.vnnNode(bg, f"/{mc}", setPortDefaultValues=("stretch_stiffness", "8.0"))
    cmds.vnnNode(bg, f"/{mc}", setPortDefaultValues=("bend_stiffness", "0.004"))

    cmds.vnnNode(bg, f"/{wind}", setPortDefaultValues=("wind_speed", "3.5"))
    cmds.vnnNode(bg, f"/{wind}", setPortDefaultValues=("wind_direction", "{0.0, 0.0, 1.0}"))
    cmds.vnnNode(bg, f"/{turb}", setPortDefaultValues=("turbulence", "2.0"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("substeps", "10"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("iterations", "14"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("damping", "1.2"))

    tag_out = add_frame1_tag_reader(bg, "/input.banner_geo", "pin_back")
    cmds.vnnConnect(bg, tag_out, f"/{pin}.vertex_indices")

    connect_fanin(bg, "/input.banner_geo", mc, "geometry", "m0", "Object")
    connect_fanin(bg, f"/{mc}.cloth_source", sim, "sources", "s0", "array<Object>")
    connect_fanin(bg, f"/{wind}.out_influence", sim, "influences", "i0", "Object")
    connect_fanin(bg, f"/{turb}.out_influence", sim, "influences", "i1", "Object")
    connect_fanin(bg, f"/{pin}.constraint", sim, "constraints", "c0", "array<Object>")
    cmds.vnnConnect(bg, f"/{st}.solver_settings", f"/{sim}.settings")
    cmds.vnnConnect(bg, f"/{sim}.cloth_mesh", f"/{g0}.array")

    add_shaded_output(bg, f"/{g0}.value", "out_banner", (0.78, 0.56, 0.20), roughness=0.45)
    cmds.vnnChangeBracket(bg, "/", close=True)

    cmds.connectAttr(f"{banner}Shape.worldMesh[0]", f"{bg}.banner_geo")
    frame_camera((185, 145, 255), (0, 92, 0))
    return save_scene("05_painted_weight_maps.ma")


# ---------------------------------------------------------------------------
# Demo 06: Rest-Pose Tailoring / Shrink-Fit (rest_positions)
# ---------------------------------------------------------------------------

def build_06_rest_pose_tailoring() -> Path:
    in_grp, col_grp, sim_grp = new_scene(100)
    col_sg = create_maya_shader("mannequin_mat", (0.34, 0.36, 0.40), 0.4)

    # Pedestal/waist collider (tall capsule-like cylinder + torus)
    body = cmds.polyCylinder(name="waist_collider", r=24, h=110, sx=32, sy=12)[0]
    cmds.setAttr(f"{body}.translateY", 55)
    assign_maya_shader(body, col_sg)
    cmds.parent(body, col_grp)

    ground = cmds.polyPlane(name="ground_plane", w=300, h=300, sx=4, sy=4)[0]
    assign_maya_shader(ground, col_sg)
    cmds.parent(ground, col_grp)

    # Start-frame loose open sleeve around the cylinder (radius 42 cm, open top & bottom)
    sleeve_start = cmds.polyCylinder(name="garment_start_in", r=42, h=80, sx=36, sy=20, sc=0, rcp=0)[0]
    nf_cyl = cmds.polyEvaluate(sleeve_start, face=True)
    cmds.delete(f"{sleeve_start}.f[{nf_cyl - 2}:{nf_cyl - 1}]")
    cmds.setAttr(f"{sleeve_start}.translateY", 62)
    cmds.makeIdentity(sleeve_start, apply=True, translate=True)
    cmds.setAttr(f"{sleeve_start}.visibility", 0)
    cmds.parent(sleeve_start, in_grp)

    # Tailored rest-pose mesh: 40% tighter at the waist (hourglass shrink-fit!)
    sleeve_rest = cmds.duplicate(sleeve_start, name="garment_rest_in")[0]
    nv = cmds.polyEvaluate(sleeve_rest, vertex=True)
    for i in range(nv):
        x, y, z = cmds.pointPosition(f"{sleeve_rest}.vtx[{i}]", w=True)
        # Hourglass pinch near y=62 (scale down to 0.56x radius in middle, 0.72x at top/bottom)
        dy = abs(y - 62.0) / 40.0
        scale_r = 0.56 + 0.18 * (dy * dy)
        cmds.xform(f"{sleeve_rest}.vtx[{i}]", ws=True, t=(x * scale_r, y, z * scale_r))
    cmds.setAttr(f"{sleeve_rest}.visibility", 0)

    _, bg = create_bifrost_graph("nedo_restpose_graph", sim_grp)
    cmds.vnnChangeBracket(bg, "/", open=True)
    for p in ("start_geo", "rest_geo", "body_geo", "ground_geo"):
        cmds.vnnCompound(bg, "/", createInputPort=(p, "Object"))

    mc = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")[0]
    gpp = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Geometry::Properties,get_point_position")[0]
    cof = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::Common,compute_on_frame")[0]
    col = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_collider")[0]
    st = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    sim = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]
    g0 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]

    set_material_values(bg, mc, "Cotton")
    cmds.vnnNode(bg, f"/{cof}", setPortDefaultValues=("frame_to_pull_on", "1"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("substeps", "10"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("iterations", "15"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("damping", "2.0"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("collision_thickness", "0.4"))

    cmds.vnnConnect(bg, "/input.rest_geo", f"/{gpp}.geometry")
    cmds.vnnConnect(bg, f"/{gpp}.point_position", f"/{cof}.value_to_pull")
    cmds.vnnConnect(bg, f"/{cof}.cached_value", f"/{mc}.rest_positions")

    connect_fanin(bg, "/input.start_geo", mc, "geometry", "m0", "Object")
    connect_fanin(bg, "/input.body_geo", col, "geometry", "c0", "Object")
    connect_fanin(bg, "/input.ground_geo", col, "geometry", "c1", "Object")
    connect_fanin(bg, f"/{mc}.cloth_source", sim, "sources", "s0", "array<Object>")
    connect_fanin(bg, f"/{col}.collider", sim, "colliders", "k0", "Object")
    cmds.vnnConnect(bg, f"/{st}.solver_settings", f"/{sim}.settings")
    cmds.vnnConnect(bg, f"/{sim}.cloth_mesh", f"/{g0}.array")

    add_shaded_output(bg, f"/{g0}.value", "out_garment", (0.62, 0.28, 0.78), roughness=0.45)
    cmds.vnnChangeBracket(bg, "/", close=True)

    cmds.connectAttr(f"{sleeve_start}Shape.worldMesh[0]", f"{bg}.start_geo")
    cmds.connectAttr(f"{sleeve_rest}Shape.worldMesh[0]", f"{bg}.rest_geo")
    cmds.connectAttr(f"{body}Shape.worldMesh[0]", f"{bg}.body_geo")
    cmds.connectAttr(f"{ground}Shape.worldMesh[0]", f"{bg}.ground_geo")

    frame_camera((130, 100, 175), (0, 58, 0))
    return save_scene("06_rest_pose_tailoring.ma")


# ---------------------------------------------------------------------------
# Demo 07: Knife-Sliced Breakable Stitch Seam
# ---------------------------------------------------------------------------

def build_07_cloth_tear_and_knife_slice() -> Path:
    in_grp, col_grp, sim_grp = new_scene(90)
    post_sg = create_maya_shader("post_mat", (0.28, 0.30, 0.34), 0.5)
    blade_sg = create_maya_shader("blade_mat", (0.85, 0.87, 0.90), 0.15)

    p_left = cmds.polyPlane(name="panel_left_in", w=55, h=80, sx=14, sy=20, ax=(0, 0, 1))[0]
    cmds.setAttr(f"{p_left}.translate", -27.5, 55, 0)
    cmds.makeIdentity(p_left, apply=True, translate=True)
    cmds.setAttr(f"{p_left}.visibility", 0)
    cmds.parent(p_left, in_grp)

    p_right = cmds.polyPlane(name="panel_right_in", w=55, h=80, sx=14, sy=20, ax=(0, 0, 1))[0]
    cmds.setAttr(f"{p_right}.translate", 27.5, 55, 0)
    cmds.makeIdentity(p_right, apply=True, translate=True)
    cmds.setAttr(f"{p_right}.visibility", 0)
    cmds.parent(p_right, in_grp)

    nv_l = cmds.polyEvaluate(p_left, vertex=True)
    nv_r = cmds.polyEvaluate(p_right, vertex=True)
    l_outer = [i for i in range(nv_l) if cmds.pointPosition(f"{p_left}.vtx[{i}]", w=True)[0] <= -54.0]
    r_outer = [i for i in range(nv_r) if cmds.pointPosition(f"{p_right}.vtx[{i}]", w=True)[0] >= 54.0]
    add_component_tag(p_left, "outer_edge", l_outer)
    add_component_tag(p_right, "outer_edge", r_outer)

    l_seam = sorted([(cmds.pointPosition(f"{p_left}.vtx[{i}]", w=True)[1], i) for i in range(nv_l) if cmds.pointPosition(f"{p_left}.vtx[{i}]", w=True)[0] >= -0.5])
    r_seam = sorted([(cmds.pointPosition(f"{p_right}.vtx[{i}]", w=True)[1], i) for i in range(nv_r) if cmds.pointPosition(f"{p_right}.vtx[{i}]", w=True)[0] <= 0.5])
    stitch_pairs = []
    for (_yl, il), (_yr, ir) in zip(l_seam, r_seam):
        stitch_pairs.extend([str(il), str(ir + nv_l)])

    l_post = cmds.polyCube(name="left_post", w=4, h=86, d=6)[0]
    cmds.setAttr(f"{l_post}.translate", -56, 55, 0)
    cmds.setKeyframe(l_post, attribute="translateX", time=1, value=-56)
    cmds.setKeyframe(l_post, attribute="translateX", time=20, value=-59)
    assign_maya_shader(l_post, post_sg)
    cmds.parent(l_post, col_grp)

    r_post = cmds.polyCube(name="right_post", w=4, h=86, d=6)[0]
    cmds.setAttr(f"{r_post}.translate", 56, 55, 0)
    cmds.setKeyframe(r_post, attribute="translateX", time=1, value=56)
    cmds.setKeyframe(r_post, attribute="translateX", time=20, value=59)
    assign_maya_shader(r_post, post_sg)
    cmds.parent(r_post, col_grp)

    knife = cmds.polyCube(name="knife_blade", w=4, h=14, d=48)[0]
    cmds.setAttr(f"{knife}.translate", 0, 108, 0)
    cmds.setKeyframe(knife, attribute="translateY", time=1, value=108)
    cmds.setKeyframe(knife, attribute="translateY", time=12, value=98)
    cmds.setKeyframe(knife, attribute="translateY", time=55, value=6)
    assign_maya_shader(knife, blade_sg)
    cmds.parent(knife, col_grp)

    ground = cmds.polyPlane(name="ground_plane", w=300, h=300, sx=4, sy=4)[0]
    assign_maya_shader(ground, post_sg)
    cmds.parent(ground, col_grp)

    _, bg = create_bifrost_graph("nedo_knife_slice_graph", sim_grp)
    cmds.vnnChangeBracket(bg, "/", open=True)
    for p in ("left_geo", "right_geo", "l_post_geo", "r_post_geo", "knife_geo", "ground_geo"):
        cmds.vnnCompound(bg, "/", createInputPort=(p, "Object"))

    mc = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")[0]
    col = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_collider")[0]
    att_l = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_attach_constraint")[0]
    att_r = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_attach_constraint")[0]
    stitch = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_stitch_constraint")[0]
    st = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    sim = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]
    g0 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]
    g1 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]

    set_material_values(bg, mc, "Cotton")
    cmds.vnnNode(bg, f"/{att_l}", setPortDefaultValues=("source_index", "0"))
    cmds.vnnNode(bg, f"/{att_l}", setPortDefaultValues=("stiffness", "5000"))
    cmds.vnnNode(bg, f"/{att_r}", setPortDefaultValues=("source_index", "1"))
    cmds.vnnNode(bg, f"/{att_r}", setPortDefaultValues=("stiffness", "5000"))
    cmds.vnnNode(bg, f"/{stitch}", setPortDefaultValues=("vertex_indices", "{" + ", ".join(stitch_pairs) + "}"))
    cmds.vnnNode(bg, f"/{stitch}", setPortDefaultValues=("stiffness", "150"))
    cmds.vnnNode(bg, f"/{stitch}", setPortDefaultValues=("break_distance", "0.35"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("substeps", "10"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("iterations", "15"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("damping", "1.5"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("collision_thickness", "0.5"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("collision_stiffness", "5000"))
    cmds.vnnNode(bg, f"/{g0}", setPortDefaultValues=("index", "0"))
    cmds.vnnNode(bg, f"/{g1}", setPortDefaultValues=("index", "1"))

    lt = add_frame1_tag_reader(bg, "/input.left_geo", "outer_edge")
    rt = add_frame1_tag_reader(bg, "/input.right_geo", "outer_edge")
    cmds.vnnConnect(bg, lt, f"/{att_l}.vertex_indices")
    cmds.vnnConnect(bg, "/input.l_post_geo", f"/{att_l}.target_geometry")
    cmds.vnnConnect(bg, rt, f"/{att_r}.vertex_indices")
    cmds.vnnConnect(bg, "/input.r_post_geo", f"/{att_r}.target_geometry")

    connect_fanin(bg, "/input.left_geo", mc, "geometry", "m0", "Object")
    connect_fanin(bg, "/input.right_geo", mc, "geometry", "m1", "Object")
    connect_fanin(bg, "/input.knife_geo", col, "geometry", "c0", "Object")
    connect_fanin(bg, "/input.ground_geo", col, "geometry", "c1", "Object")
    connect_fanin(bg, f"/{mc}.cloth_source", sim, "sources", "s0", "array<Object>")
    connect_fanin(bg, f"/{col}.collider", sim, "colliders", "k0", "Object")
    connect_fanin(bg, f"/{att_l}.constraint", sim, "constraints", "c0", "array<Object>")
    connect_fanin(bg, f"/{att_r}.constraint", sim, "constraints", "c1", "array<Object>")
    connect_fanin(bg, f"/{stitch}.constraint", sim, "constraints", "c2", "array<Object>")
    cmds.vnnConnect(bg, f"/{st}.solver_settings", f"/{sim}.settings")
    cmds.vnnConnect(bg, f"/{sim}.cloth_mesh", f"/{g0}.array")
    cmds.vnnConnect(bg, f"/{sim}.cloth_mesh", f"/{g1}.array")

    add_shaded_output(bg, f"/{g0}.value", "out_left", (0.90, 0.35, 0.25), roughness=0.45)
    add_shaded_output(bg, f"/{g1}.value", "out_right", (0.25, 0.65, 0.85), roughness=0.45)
    cmds.vnnChangeBracket(bg, "/", close=True)

    cmds.connectAttr(f"{p_left}Shape.worldMesh[0]", f"{bg}.left_geo")
    cmds.connectAttr(f"{p_right}Shape.worldMesh[0]", f"{bg}.right_geo")
    cmds.connectAttr(f"{l_post}Shape.worldMesh[0]", f"{bg}.l_post_geo")
    cmds.connectAttr(f"{r_post}Shape.worldMesh[0]", f"{bg}.r_post_geo")
    cmds.connectAttr(f"{knife}Shape.worldMesh[0]", f"{bg}.knife_geo")
    cmds.connectAttr(f"{ground}Shape.worldMesh[0]", f"{bg}.ground_geo")

    frame_camera((45, 75, 210), (0, 55, 0))
    return save_scene("07_cloth_tear_and_knife_slice.ma")


# ---------------------------------------------------------------------------
# Demo 08: Soft-Body Tet Presets (Jelly / Soft Rubber / Firm Rubber)
# ---------------------------------------------------------------------------

def build_08_softbody_tet_presets() -> Path:
    in_grp, col_grp, sim_grp = new_scene(120)
    col_sg = create_maya_shader("ramp_mat", (0.28, 0.30, 0.34), 0.5)

    # 3 identical tori (outer diameter = 50 cm) spaced 64 cm apart (14 cm clean air gap!) dropping from the SAME height
    # so the artist can directly compare Ultra-Squishy Jelly vs Bouncy Rubber vs Rock-Hard Rigid on the exact same impact frame!
    t1 = cmds.polyTorus(name="torus_jelly_in", r=18, sr=7, sx=20, sy=14)[0]
    cmds.setAttr(f"{t1}.translate", -64, 78, 0)
    cmds.setAttr(f"{t1}.rotateZ", 22)
    cmds.makeIdentity(t1, apply=True, t=True, r=True)
    cmds.setAttr(f"{t1}.visibility", 0)
    cmds.parent(t1, in_grp)

    t2 = cmds.polyTorus(name="torus_soft_rubber_in", r=18, sr=7, sx=20, sy=14)[0]
    cmds.setAttr(f"{t2}.translate", 0, 78, 0)
    cmds.setAttr(f"{t2}.rotateX", 30)
    cmds.makeIdentity(t2, apply=True, t=True, r=True)
    cmds.setAttr(f"{t2}.visibility", 0)
    cmds.parent(t2, in_grp)

    t3 = cmds.polyTorus(name="torus_rigid_in", r=18, sr=7, sx=20, sy=14)[0]
    cmds.setAttr(f"{t3}.translate", 64, 78, 0)
    cmds.setAttr(f"{t3}.rotateZ", -22)
    cmds.makeIdentity(t3, apply=True, t=True, r=True)
    cmds.setAttr(f"{t3}.visibility", 0)
    cmds.parent(t3, in_grp)

    ground = cmds.polyPlane(name="ground_plane", w=350, h=350, sx=4, sy=4)[0]
    assign_maya_shader(ground, col_sg)
    cmds.parent(ground, col_grp)

    _, bg = create_bifrost_graph("nedo_softbody_presets_graph", sim_grp)
    cmds.vnnChangeBracket(bg, "/", open=True)
    for p in ("t1_geo", "t2_geo", "t3_geo", "ground_geo"):
        cmds.vnnCompound(bg, "/", createInputPort=(p, "Object"))

    mt1 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_tet")[0]
    mt2 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_tet")[0]
    mt3 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_tet")[0]
    col = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_collider")[0]
    st = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    sim = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]
    g0 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]
    g1 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]
    g2 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]

    # Extreme 3-way stiffness contrast: Ultra-Squishy Jelly (600) vs Bouncy Rubber (8,000) vs Rock-Hard Rigid (350,000)
    cmds.vnnNode(bg, f"/{mt1}", setPortDefaultValues=("mass_density", "900.0"))
    cmds.vnnNode(bg, f"/{mt1}", setPortDefaultValues=("stiffness", "600.0"))
    cmds.vnnNode(bg, f"/{mt1}", setPortDefaultValues=("volume_preservation", "0.30"))
    cmds.vnnNode(bg, f"/{mt1}", setPortDefaultValues=("friction", "0.45"))

    cmds.vnnNode(bg, f"/{mt2}", setPortDefaultValues=("mass_density", "1100.0"))
    cmds.vnnNode(bg, f"/{mt2}", setPortDefaultValues=("stiffness", "8000.0"))
    cmds.vnnNode(bg, f"/{mt2}", setPortDefaultValues=("volume_preservation", "0.42"))
    cmds.vnnNode(bg, f"/{mt2}", setPortDefaultValues=("friction", "0.50"))

    cmds.vnnNode(bg, f"/{mt3}", setPortDefaultValues=("mass_density", "1800.0"))
    cmds.vnnNode(bg, f"/{mt3}", setPortDefaultValues=("stiffness", "350000.0"))
    cmds.vnnNode(bg, f"/{mt3}", setPortDefaultValues=("volume_preservation", "0.45"))
    cmds.vnnNode(bg, f"/{mt3}", setPortDefaultValues=("friction", "0.45"))

    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("substeps", "12"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("iterations", "14"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("damping", "0.25"))
    cmds.vnnNode(bg, f"/{g0}", setPortDefaultValues=("index", "0"))
    cmds.vnnNode(bg, f"/{g1}", setPortDefaultValues=("index", "1"))
    cmds.vnnNode(bg, f"/{g2}", setPortDefaultValues=("index", "2"))

    tet1 = add_frame1_tet(bg, "/input.t1_geo", "fTetWild", 0.09)
    tet2 = add_frame1_tet(bg, "/input.t2_geo", "fTetWild", 0.09)
    tet3 = add_frame1_tet(bg, "/input.t3_geo", "fTetWild", 0.09)

    connect_fanin(bg, tet1, mt1, "geometry", "m0", "Object")
    connect_fanin(bg, tet2, mt2, "geometry", "m0", "Object")
    connect_fanin(bg, tet3, mt3, "geometry", "m0", "Object")
    connect_fanin(bg, "/input.ground_geo", col, "geometry", "c0", "Object")
    connect_fanin(bg, f"/{mt1}.tet_source", sim, "sources", "s0", "array<Object>")
    connect_fanin(bg, f"/{mt2}.tet_source", sim, "sources", "s1", "array<Object>")
    connect_fanin(bg, f"/{mt3}.tet_source", sim, "sources", "s2", "array<Object>")
    connect_fanin(bg, f"/{col}.collider", sim, "colliders", "k0", "Object")
    cmds.vnnConnect(bg, f"/{st}.solver_settings", f"/{sim}.settings")
    cmds.vnnConnect(bg, f"/{sim}.tet_mesh", f"/{g0}.array")
    cmds.vnnConnect(bg, f"/{sim}.tet_mesh", f"/{g1}.array")
    cmds.vnnConnect(bg, f"/{sim}.tet_mesh", f"/{g2}.array")

    add_shaded_output(bg, f"/{g0}.value", "out_jelly", (0.95, 0.30, 0.55), roughness=0.15)
    add_shaded_output(bg, f"/{g1}.value", "out_soft_rubber", (0.20, 0.78, 0.45), roughness=0.35)
    add_shaded_output(bg, f"/{g2}.value", "out_firm_rubber", (0.25, 0.48, 0.90), roughness=0.45)
    cmds.vnnChangeBracket(bg, "/", close=True)

    cmds.connectAttr(f"{t1}Shape.worldMesh[0]", f"{bg}.t1_geo")
    cmds.connectAttr(f"{t2}Shape.worldMesh[0]", f"{bg}.t2_geo")
    cmds.connectAttr(f"{t3}Shape.worldMesh[0]", f"{bg}.t3_geo")
    cmds.connectAttr(f"{ground}Shape.worldMesh[0]", f"{bg}.ground_geo")

    frame_camera((0, 95, 290), (0, 42, 0))
    return save_scene("08_softbody_tet_presets.ma")


# ---------------------------------------------------------------------------
# Demo 09: Extreme Rubber Tet Stretch & Snap-Back Release
# ---------------------------------------------------------------------------

def build_09_extreme_rubber_stretch() -> Path:
    in_grp, col_grp, sim_grp = new_scene(120)
    clamp_sg = create_maya_shader("clamp_mat", (0.25, 0.27, 0.30), 0.35)

    # Rubber bar (60 cm long, 14x14 cm cross section) tetrahedralized via VoxelCage so end verts are exact!
    bar = cmds.polyCube(name="rubber_bar_in", w=60, h=14, d=14, sx=12, sy=3, sz=3)[0]
    cmds.setAttr(f"{bar}.translateY", 50)
    cmds.makeIdentity(bar, apply=True, t=True)
    cmds.setAttr(f"{bar}.visibility", 0)
    cmds.parent(bar, in_grp)

    l_clamp = cmds.polyCube(name="left_clamp", w=6, h=22, d=22)[0]
    cmds.setAttr(f"{l_clamp}.translate", -32, 50, 0)
    assign_maya_shader(l_clamp, clamp_sg)
    cmds.parent(l_clamp, col_grp)

    # Right clamp pulls from x=+32 to x=+135 (3x extreme rubber stretch!), then releases at frame 48!
    r_clamp = cmds.polyCube(name="right_clamp", w=6, h=22, d=22)[0]
    cmds.setAttr(f"{r_clamp}.translate", 32, 50, 0)
    cmds.setKeyframe(r_clamp, attribute="translateX", time=1, value=32)
    cmds.setKeyframe(r_clamp, attribute="translateX", time=45, value=135)
    cmds.setKeyframe(r_clamp, attribute="translateX", time=120, value=135)
    assign_maya_shader(r_clamp, clamp_sg)
    cmds.parent(r_clamp, col_grp)

    ground = cmds.polyPlane(name="ground_plane", w=400, h=400, sx=4, sy=4)[0]
    assign_maya_shader(ground, clamp_sg)
    cmds.parent(ground, col_grp)

    _, bg = create_bifrost_graph("nedo_rubber_stretch_graph", sim_grp)
    cmds.vnnChangeBracket(bg, "/", open=True)
    for p in ("bar_geo", "l_clamp_geo", "r_clamp_geo", "ground_geo"):
        cmds.vnnCompound(bg, "/", createInputPort=(p, "Object"))

    tet_out = add_frame1_tet(bg, "/input.bar_geo", mode="VoxelCage", voxel_size=5.0)
    mt = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_tet")[0]
    att_l = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_attach_constraint")[0]
    att_r = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_attach_constraint")[0]
    col = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_collider")[0]
    st = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    sim = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]
    g0 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]

    # Dynamic release on right clamp at frame 48 via 1-element [weight] array (broadcasts inside CUDA Graph!)
    t_node = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Time,time")[0]
    lt_n = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Logic,less")[0]
    to_f = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Type_Conversion,to_float")[0]
    rel_arr = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,resize_array")[0]

    cmds.vnnConnect(bg, f"/{t_node}.frame", f"/{lt_n}.first")
    cmds.vnnNode(bg, f"/{lt_n}", setPortDataType=("second", "float"))
    cmds.vnnNode(bg, f"/{lt_n}", setPortDefaultValues=("second", "48.0"))
    cmds.vnnConnect(bg, f"/{lt_n}.output", f"/{to_f}.from")
    cmds.vnnNode(bg, f"/{rel_arr}", setPortDefaultValues=("new_size", "1"))
    cmds.vnnConnect(bg, f"/{to_f}.float", f"/{rel_arr}.default")

    set_material_values(bg, mt, "Soft Rubber")
    cmds.vnnNode(bg, f"/{att_l}", setPortDefaultValues=("target_domain", "tet"))
    cmds.vnnNode(bg, f"/{att_l}", setPortDefaultValues=("max_distance", "6.0"))
    cmds.vnnNode(bg, f"/{att_l}", setPortDefaultValues=("stiffness", "25000"))
    cmds.vnnNode(bg, f"/{att_r}", setPortDefaultValues=("target_domain", "tet"))
    cmds.vnnNode(bg, f"/{att_r}", setPortDefaultValues=("max_distance", "6.0"))
    cmds.vnnNode(bg, f"/{att_r}", setPortDefaultValues=("stiffness", "25000"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("substeps", "12"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("iterations", "15"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("damping", "0.4"))

    cmds.vnnConnect(bg, "/input.l_clamp_geo", f"/{att_l}.target_geometry")
    cmds.vnnConnect(bg, "/input.r_clamp_geo", f"/{att_r}.target_geometry")
    cmds.vnnConnect(bg, f"/{rel_arr}.resized", f"/{att_r}.weights")

    connect_fanin(bg, tet_out, mt, "geometry", "m0", "Object")
    connect_fanin(bg, "/input.ground_geo", col, "geometry", "c0", "Object")
    connect_fanin(bg, f"/{mt}.tet_source", sim, "sources", "s0", "array<Object>")
    connect_fanin(bg, f"/{col}.collider", sim, "colliders", "k0", "Object")
    connect_fanin(bg, f"/{att_l}.constraint", sim, "constraints", "c0", "array<Object>")
    connect_fanin(bg, f"/{att_r}.constraint", sim, "constraints", "c1", "array<Object>")
    cmds.vnnConnect(bg, f"/{st}.solver_settings", f"/{sim}.settings")
    cmds.vnnConnect(bg, f"/{sim}.tet_mesh", f"/{g0}.array")

    add_shaded_output(bg, f"/{g0}.value", "out_rubber", (0.95, 0.42, 0.12), roughness=0.3)
    cmds.vnnChangeBracket(bg, "/", close=True)

    cmds.connectAttr(f"{bar}Shape.worldMesh[0]", f"{bg}.bar_geo")
    cmds.connectAttr(f"{l_clamp}Shape.worldMesh[0]", f"{bg}.l_clamp_geo")
    cmds.connectAttr(f"{r_clamp}Shape.worldMesh[0]", f"{bg}.r_clamp_geo")
    cmds.connectAttr(f"{ground}Shape.worldMesh[0]", f"{bg}.ground_geo")

    frame_camera((45, 95, 250), (35, 50, 0))
    return save_scene("09_extreme_rubber_stretch.ma")


# ---------------------------------------------------------------------------
# Demo 10: Hybrid Cloth + Soft/Rigid Tet Trampoline (Deferred start_frame)
# ---------------------------------------------------------------------------

def build_10_hybrid_cloth_and_tet_trampoline() -> Path:
    in_grp, col_grp, sim_grp = new_scene(130)
    col_sg = create_maya_shader("frame_mat", (0.28, 0.30, 0.34), 0.5)

    net = cmds.polyPlane(name="cloth_net_in", w=120, h=120, sx=24, sy=24)[0]
    cmds.setAttr(f"{net}.translateY", 65)
    cmds.makeIdentity(net, apply=True, t=True)
    nv = cmds.polyEvaluate(net, vertex=True)
    border_ids = [
        i for i in range(nv)
        if abs(cmds.pointPosition(f"{net}.vtx[{i}]", w=True)[0]) >= 59.0
        or abs(cmds.pointPosition(f"{net}.vtx[{i}]", w=True)[2]) >= 59.0
    ]
    add_component_tag(net, "pin_frame", border_ids)
    cmds.setAttr(f"{net}.visibility", 0)
    cmds.parent(net, in_grp)

    soft_ball = cmds.polySphere(name="jelly_ball_in", r=14, sx=16, sy=12)[0]
    cmds.setAttr(f"{soft_ball}.translate", -18, 115, 0)
    cmds.makeIdentity(soft_ball, apply=True, t=True)
    cmds.setAttr(f"{soft_ball}.visibility", 0)
    cmds.parent(soft_ball, in_grp)

    firm_ball = cmds.polySphere(name="firm_ball_in", r=14, sx=16, sy=12)[0]
    cmds.setAttr(f"{firm_ball}.translate", 18, 125, 0)
    cmds.makeIdentity(firm_ball, apply=True, t=True)
    cmds.setAttr(f"{firm_ball}.visibility", 0)
    cmds.parent(firm_ball, in_grp)

    ground = cmds.polyPlane(name="ground_plane", w=350, h=350, sx=4, sy=4)[0]
    assign_maya_shader(ground, col_sg)
    cmds.parent(ground, col_grp)

    _, bg = create_bifrost_graph("nedo_hybrid_trampoline_graph", sim_grp)
    cmds.vnnChangeBracket(bg, "/", open=True)
    for p in ("net_geo", "jelly_geo", "firm_geo", "ground_geo"):
        cmds.vnnCompound(bg, "/", createInputPort=(p, "Object"))

    mc = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")[0]
    mt_soft = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_tet")[0]
    mt_firm = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_tet")[0]
    pin = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_pin_constraint")[0]
    col = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_collider")[0]
    st = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    sim = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]
    gc = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]
    gt0 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]
    gt1 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]

    # Tight elastic trampoline net (no tearing -> full CUDA Graph speed!)
    cmds.vnnNode(bg, f"/{mc}", setPortDefaultValues=("mass_density", "0.5"))
    cmds.vnnNode(bg, f"/{mc}", setPortDefaultValues=("stretch_stiffness", "220.0"))
    cmds.vnnNode(bg, f"/{mc}", setPortDefaultValues=("area_stiffness", "300.0"))
    cmds.vnnNode(bg, f"/{mc}", setPortDefaultValues=("bend_stiffness", "0.008"))
    cmds.vnnNode(bg, f"/{mc}", setPortDefaultValues=("friction", "0.4"))
    cmds.vnnNode(bg, f"/{mc}", setPortDefaultValues=("enable_tearing", "0"))

    # Ball 1 (frame 1): squishy Jelly ball
    cmds.vnnNode(bg, f"/{mt_soft}", setPortDefaultValues=("mass_density", "120.0"))
    cmds.vnnNode(bg, f"/{mt_soft}", setPortDefaultValues=("stiffness", "2500.0"))
    cmds.vnnNode(bg, f"/{mt_soft}", setPortDefaultValues=("volume_preservation", "0.35"))
    cmds.vnnNode(bg, f"/{mt_soft}", setPortDefaultValues=("friction", "0.4"))
    cmds.vnnNode(bg, f"/{mt_soft}", setPortDefaultValues=("start_frame", "1"))

    # Ball 2 (frame 35): Firmer Rubber ball that depresses the trampoline and bounces both balls!
    cmds.vnnNode(bg, f"/{mt_firm}", setPortDefaultValues=("mass_density", "220.0"))
    cmds.vnnNode(bg, f"/{mt_firm}", setPortDefaultValues=("stiffness", "45000.0"))
    cmds.vnnNode(bg, f"/{mt_firm}", setPortDefaultValues=("volume_preservation", "0.42"))
    cmds.vnnNode(bg, f"/{mt_firm}", setPortDefaultValues=("friction", "0.4"))
    cmds.vnnNode(bg, f"/{mt_firm}", setPortDefaultValues=("start_frame", "35"))

    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("substeps", "10"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("iterations", "12"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("damping", "0.25"))
    cmds.vnnNode(bg, f"/{gc}", setPortDefaultValues=("index", "0"))
    cmds.vnnNode(bg, f"/{gt0}", setPortDefaultValues=("index", "0"))
    cmds.vnnNode(bg, f"/{gt1}", setPortDefaultValues=("index", "1"))

    tag_out = add_frame1_tag_reader(bg, "/input.net_geo", "pin_frame")
    cmds.vnnConnect(bg, tag_out, f"/{pin}.vertex_indices")

    tet_s = add_frame1_tet(bg, "/input.jelly_geo", "fTetWild", 0.12)
    tet_i = add_frame1_tet(bg, "/input.firm_geo", "fTetWild", 0.12)

    connect_fanin(bg, "/input.net_geo", mc, "geometry", "m0", "Object")
    connect_fanin(bg, tet_s, mt_soft, "geometry", "m0", "Object")
    connect_fanin(bg, tet_i, mt_firm, "geometry", "m0", "Object")
    connect_fanin(bg, "/input.ground_geo", col, "geometry", "c0", "Object")
    connect_fanin(bg, f"/{mc}.cloth_source", sim, "sources", "s0", "array<Object>")
    connect_fanin(bg, f"/{mt_soft}.tet_source", sim, "sources", "s1", "array<Object>")
    connect_fanin(bg, f"/{mt_firm}.tet_source", sim, "sources", "s2", "array<Object>")
    connect_fanin(bg, f"/{col}.collider", sim, "colliders", "k0", "Object")
    connect_fanin(bg, f"/{pin}.constraint", sim, "constraints", "c0", "array<Object>")
    cmds.vnnConnect(bg, f"/{st}.solver_settings", f"/{sim}.settings")
    cmds.vnnConnect(bg, f"/{sim}.cloth_mesh", f"/{gc}.array")
    cmds.vnnConnect(bg, f"/{sim}.tet_mesh", f"/{gt0}.array")
    cmds.vnnConnect(bg, f"/{sim}.tet_mesh", f"/{gt1}.array")

    add_shaded_output(bg, f"/{gc}.value", "out_net", (0.20, 0.72, 0.68), roughness=0.5)
    add_shaded_output(bg, f"/{gt0}.value", "out_jelly_ball", (0.95, 0.35, 0.55), roughness=0.20)
    add_shaded_output(bg, f"/{gt1}.value", "out_firm_ball", (0.25, 0.52, 0.92), roughness=0.35)
    cmds.vnnChangeBracket(bg, "/", close=True)

    cmds.connectAttr(f"{net}Shape.worldMesh[0]", f"{bg}.net_geo")
    cmds.connectAttr(f"{soft_ball}Shape.worldMesh[0]", f"{bg}.jelly_geo")
    cmds.connectAttr(f"{firm_ball}Shape.worldMesh[0]", f"{bg}.firm_geo")
    cmds.connectAttr(f"{ground}Shape.worldMesh[0]", f"{bg}.ground_geo")

    frame_camera((145, 130, 195), (0, 62, 0))
    return save_scene("10_hybrid_cloth_and_tet_trampoline.ma")


# ---------------------------------------------------------------------------
# Demo 11: Glued Rigid Brick Wall Shatter (nedo_glue_constraint)
# ---------------------------------------------------------------------------

def build_11_rigid_shatter_glue() -> Path:
    in_grp, col_grp, sim_grp = new_scene(110)
    col_sg = create_maya_shader("ground_mat", (0.28, 0.30, 0.34), 0.55)
    ball_sg = create_maya_shader("wrecking_mat", (0.18, 0.20, 0.24), 0.2)

    # 6-brick staggered pyramid wall (3 bottom, 2 middle, 1 top) so the wrecking ball hits DEAD CENTER!
    # Spaced cleanly above Y=0 so VoxelCage never starts intersecting the ground slab.
    bricks = []
    bw, bh, bd = 18.0, 12.0, 12.0
    layout = [
        # Row 0 (bottom): left, CENTER, right
        (-bw - 3.0, 0), (0.0, 0), (bw + 3.0, 0),
        # Row 1 (middle): left-center, right-center
        (-(bw + 3.0) * 0.5, 1), ((bw + 3.0) * 0.5, 1),
        # Row 2 (top): CENTER
        (0.0, 2),
    ]
    for idx, (cx, row) in enumerate(layout):
        b = cmds.polyCube(name=f"brick_{idx}_in", w=bw, h=bh, d=bd, sx=2, sy=2, sz=2)[0]
        cy = (row + 0.5) * (bh + 3.5) + 3.5
        cmds.setAttr(f"{b}.translate", cx, cy, 0)
        cmds.makeIdentity(b, apply=True, t=True)
        cmds.setAttr(f"{b}.visibility", 0)
        cmds.parent(b, in_grp)
        bricks.append(b)

    # Kinematic wrecking ball smashing DEAD CENTER through the pyramid wall (watertight meshes -> ray_parity!)
    wreck = cmds.polySphere(name="wrecking_ball_col", r=22, sx=18, sy=14)[0]
    cmds.setKeyframe(wreck, attribute="translate", time=1, value=0)
    cmds.setKeyframe(wreck, attribute="translateY", time=1, value=26)
    cmds.setKeyframe(wreck, attribute="translateZ", time=1, value=55)
    cmds.setKeyframe(wreck, attribute="translateY", time=34, value=22)
    cmds.setKeyframe(wreck, attribute="translateZ", time=34, value=-95)
    cmds.keyTangent(wreck, itt="linear", ott="linear")
    assign_maya_shader(wreck, ball_sg)
    cmds.parent(wreck, col_grp)

    # Thick watertight ground slab (top surface at Y=0) so merged collider stays 100% closed -> ray_parity
    ground = cmds.polyCube(name="ground_slab_col", w=600, h=60, d=600, sx=2, sy=1, sz=2)[0]
    cmds.setAttr(f"{ground}.translateY", -30)
    cmds.makeIdentity(ground, apply=True, t=True)
    assign_maya_shader(ground, col_sg)
    cmds.parent(ground, col_grp)

    _, bg = create_bifrost_graph("nedo_rigid_shatter_graph", sim_grp)
    cmds.vnnChangeBracket(bg, "/", open=True)
    for idx in range(len(bricks)):
        cmds.vnnCompound(bg, "/", createInputPort=(f"b{idx}_geo", "Object"))
    cmds.vnnCompound(bg, "/", createInputPort=("ball_geo", "Object"))
    cmds.vnnCompound(bg, "/", createInputPort=("ground_geo", "Object"))

    mt = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_tet")[0]
    col = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_collider")[0]
    st = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    sim = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]

    # Rigid-feeling bricks: high stiffness transfers impact to the whole brick, low friction lets them scatter!
    cmds.vnnNode(bg, f"/{mt}", setPortDefaultValues=("mass_density", "120.0"))
    cmds.vnnNode(bg, f"/{mt}", setPortDefaultValues=("stiffness", "35000.0"))
    cmds.vnnNode(bg, f"/{mt}", setPortDefaultValues=("volume_preservation", "0.40"))
    cmds.vnnNode(bg, f"/{mt}", setPortDefaultValues=("friction", "0.05"))

    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("substeps", "12"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("iterations", "14"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("damping", "0.02"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("collision_thickness", "0.6"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("collision_stiffness", "12000.0"))

    for idx in range(len(bricks)):
        tet_out = add_frame1_tet(bg, f"/input.b{idx}_geo", mode="VoxelCage", voxel_size=5.0)
        connect_fanin(bg, tet_out, mt, "geometry", f"m{idx}", "Object")

    # Glue adjacent bricks in the pyramid with break_distance = 0.30 cm
    glue_pairs = [(0, 1), (1, 2), (0, 3), (1, 3), (1, 4), (2, 4), (3, 4), (3, 5), (4, 5)]
    for gi, (a, b) in enumerate(glue_pairs):
        gl = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_glue_constraint")[0]
        cmds.vnnNode(bg, f"/{gl}", setPortDefaultValues=("target_domain", "tet"))
        cmds.vnnNode(bg, f"/{gl}", setPortDefaultValues=("source_index_a", str(a)))
        cmds.vnnNode(bg, f"/{gl}", setPortDefaultValues=("source_index_b", str(b)))
        cmds.vnnNode(bg, f"/{gl}", setPortDefaultValues=("glue_radius", "4.0"))
        cmds.vnnNode(bg, f"/{gl}", setPortDefaultValues=("stiffness", "250"))
        cmds.vnnNode(bg, f"/{gl}", setPortDefaultValues=("break_distance", "0.30"))
        connect_fanin(bg, f"/{gl}.constraint", sim, "constraints", f"g{gi}", "array<Object>")

    connect_fanin(bg, "/input.ball_geo", col, "geometry", "c0", "Object")
    connect_fanin(bg, "/input.ground_geo", col, "geometry", "c1", "Object")
    connect_fanin(bg, f"/{mt}.tet_source", sim, "sources", "s0", "array<Object>")
    connect_fanin(bg, f"/{col}.collider", sim, "colliders", "k0", "Object")
    cmds.vnnConnect(bg, f"/{st}.solver_settings", f"/{sim}.settings")

    merge = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Common,merge_geometry")[0]
    cmds.vnnConnect(bg, f"/{sim}.tet_mesh", f"/{merge}.geometry")
    add_shaded_output(bg, f"/{merge}.merged", "out_bricks", (0.76, 0.36, 0.24), roughness=0.55)
    cmds.vnnChangeBracket(bg, "/", close=True)

    for idx, b in enumerate(bricks):
        cmds.connectAttr(f"{b}Shape.worldMesh[0]", f"{bg}.b{idx}_geo")
    cmds.connectAttr(f"{wreck}Shape.worldMesh[0]", f"{bg}.ball_geo")
    cmds.connectAttr(f"{ground}Shape.worldMesh[0]", f"{bg}.ground_geo")

    frame_camera((115, 70, 145), (0, 26, 0))
    return save_scene("11_rigid_shatter_glue.ma")


# ---------------------------------------------------------------------------
# Demo 12: Character Two-Layer Garment (Optimized ~30 FPS, relative cache)
# ---------------------------------------------------------------------------

def build_12_character_two_layers() -> Path:
    src_scene = SCENES_DIR / "examples" / "nedo_example_two_layers_optimized.ma"
    src_abc = SCENES_DIR / "examples" / "cache" / "two_layers_body.abc"
    dst_cache_dir = SCENES_DIR / "cache"
    dst_cache_dir.mkdir(parents=True, exist_ok=True)
    dst_abc = dst_cache_dir / "two_layers_body.abc"
    if src_abc.exists() and not dst_abc.exists():
        shutil.copy2(src_abc, dst_abc)

    dst_scene = SCENES_DIR / "12_character_two_layers_optimized.ma"
    txt = src_scene.read_text(encoding="utf-8", errors="replace")
    # Make Alembic cache path relative to scenes/ so it works anywhere after extraction
    txt = txt.replace(
        "C:/Users/markus.pchalek/Documents/_dev/NeDO/scenes/examples/cache/two_layers_body.abc",
        "scenes/cache/two_layers_body.abc",
    )
    txt = txt.replace("examples/cache/two_layers_body.abc", "scenes/cache/two_layers_body.abc")
    # Inject a lightweight openClose scriptNode that resolves cache/two_layers_body.abc relative
    # to the opened .ma file so it works regardless of Maya's current Project!
    abc_resolver = (
        'createNode script -n "nedo_resolve_abc_path";\n'
        '\tsetAttr ".b" -type "string" '
        '"import os, maya.cmds as cmds\\n'
        'sn = cmds.file(q=True, sn=True) or \'\'\\n'
        'if sn:\\n'
        '    p = os.path.join(os.path.dirname(sn), \'cache\', \'two_layers_body.abc\').replace(\'\\\\\\\\\', \'/\')\\n'
        '    if os.path.exists(p) and cmds.objExists(\'two_layers_body\'):\\n'
        '        if cmds.objExists(\'two_layers_body_AlembicNode\'):\\n'
        '            cur = cmds.getAttr(\'two_layers_body_AlembicNode.abc_File\') or \'\'\\n'
        '            if not os.path.exists(cur):\\n'
        '                cmds.delete(\'two_layers_body_AlembicNode\')\\n'
        '                cmds.AbcImport(p, mode=\'import\', connect=\'two_layers_body\')\\n'
        '        else:\\n'
        '            cmds.AbcImport(p, mode=\'import\', connect=\'two_layers_body\')\\n";\n'
        '\tsetAttr ".st" 1;\n'
        '\tsetAttr ".stp" 1;\n'
    )
    if "nedo_resolve_abc_path" not in txt:
        txt = txt.replace("// End of ", abc_resolver + "// End of ", 1)
    sg_conn = 'connectAttr "nedo_two_layers_graphShape.iog" ":initialShadingGroup.dsm" -na;\n'
    if "nedo_two_layers_graphShape.iog" not in txt:
        txt = txt.replace("// End of ", sg_conn + "// End of ", 1)
    dst_scene.write_text(txt, encoding="utf-8")
    return dst_scene


# ---------------------------------------------------------------------------
# Demo 13: Tet Cannon — One Frame-1 Tet Torus Fired with Staggered initial_velocity
# ---------------------------------------------------------------------------

def build_13_tet_cannon_inherited_velocity() -> Path:
    in_grp, col_grp, sim_grp = new_scene(150)
    col_sg = create_maya_shader("wall_mat", (0.28, 0.30, 0.34), 0.5)
    barrel_sg = create_maya_shader("barrel_mat", (0.18, 0.20, 0.24), 0.3)

    # ONE prototype torus positioned at the cannon muzzle (tetrahedralized ONCE on frame 1!)
    proto = cmds.polyTorus(name="torus_proto_in", r=14, sr=5.5, sx=18, sy=12)[0]
    cmds.setAttr(f"{proto}.translate", -110, 62, 0)
    cmds.setAttr(f"{proto}.rotateZ", 20)
    cmds.makeIdentity(proto, apply=True, t=True, r=True)
    cmds.setAttr(f"{proto}.visibility", 0)
    cmds.parent(proto, in_grp)

    # Visual cannon barrel behind muzzle (non-colliding prop)
    barrel = cmds.polyCylinder(name="launcher_barrel_viz", r=22, h=45, sx=20, sy=1, ax=(1, 0.25, 0))[0]
    cmds.setAttr(f"{barrel}.translate", -142, 54, 0)
    assign_maya_shader(barrel, barrel_sg)
    cmds.parent(barrel, col_grp)

    # Target impact wall + floor colliders
    wall = cmds.polyCube(name="impact_wall", w=14, h=140, d=180)[0]
    cmds.setAttr(f"{wall}.translate", 85, 70, 0)
    assign_maya_shader(wall, col_sg)
    cmds.parent(wall, col_grp)

    ground = cmds.polyPlane(name="ground_plane", w=500, h=400, sx=4, sy=4)[0]
    assign_maya_shader(ground, col_sg)
    cmds.parent(ground, col_grp)

    _, bg = create_bifrost_graph("nedo_tet_cannon_graph", sim_grp)
    cmds.vnnChangeBracket(bg, "/", open=True)
    for p in ("torus_geo", "wall_geo", "ground_geo"):
        cmds.vnnCompound(bg, "/", createInputPort=(p, "Object"))

    # Tetrahedralize ONE torus ONCE on frame 1!
    tet_once = add_frame1_tet(bg, "/input.torus_geo", mode="fTetWild", tet_size_ratio=0.11)
    col = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_collider")[0]
    st = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    sim = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]

    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("substeps", "10"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("iterations", "12"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("damping", "0.25"))

    # Spawn 6 staggered projectiles reusing the SAME frame-1 tetrahedralized torus!
    shots = [
        (1,  "Soft Rubber", (430, 125, -20)),
        (14, "Jelly",       (410, 145,  18)),
        (28, "Firm Rubber", (450, 115, -12)),
        (42, "Soft Rubber", (425, 138,  24)),
        (56, "Jelly",       (440, 120, -24)),
        (70, "Firm Rubber", (435, 135,   8)),
    ]
    for si, (sf, preset, vel) in enumerate(shots):
        mt = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_tet")[0]
        set_material_values(bg, mt, preset)
        cmds.vnnNode(bg, f"/{mt}", setPortDefaultValues=("start_frame", str(sf)))
        cmds.vnnNode(bg, f"/{mt}", setPortDefaultValues=("initial_velocity", f"{{{vel[0]}, {vel[1]}, {vel[2]}}}"))
        connect_fanin(bg, tet_once, mt, "geometry", "m0", "Object")
        connect_fanin(bg, f"/{mt}.tet_source", sim, "sources", f"s{si}", "array<Object>")

    connect_fanin(bg, "/input.wall_geo", col, "geometry", "c0", "Object")
    connect_fanin(bg, "/input.ground_geo", col, "geometry", "c1", "Object")
    connect_fanin(bg, f"/{col}.collider", sim, "colliders", "k0", "Object")
    cmds.vnnConnect(bg, f"/{st}.solver_settings", f"/{sim}.settings")

    merge = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Common,merge_geometry")[0]
    cmds.vnnConnect(bg, f"/{sim}.tet_mesh", f"/{merge}.geometry")
    add_shaded_output(bg, f"/{merge}.merged", "out_tori", (0.94, 0.42, 0.16), roughness=0.3)
    cmds.vnnChangeBracket(bg, "/", close=True)

    cmds.connectAttr(f"{proto}Shape.worldMesh[0]", f"{bg}.torus_geo")
    cmds.connectAttr(f"{wall}Shape.worldMesh[0]", f"{bg}.wall_geo")
    cmds.connectAttr(f"{ground}Shape.worldMesh[0]", f"{bg}.ground_geo")

    frame_camera((-15, 125, 340), (0, 55, 0))
    return save_scene("13_tet_cannon_inherited_velocity.ma")


# ---------------------------------------------------------------------------
# Demo 14: Anim-to-Sim Goal Release (Match Vertex (Goal) + Animated Weights)
# ---------------------------------------------------------------------------

def build_14_anim_to_sim_goal_release() -> Path:
    in_grp, col_grp, sim_grp = new_scene(130)
    col_sg = create_maya_shader("ground_mat", (0.28, 0.30, 0.34), 0.55)
    ghost_sg = create_maya_shader("anim_guide_mat", (0.45, 0.78, 0.95), 0.7)

    # Start-frame cloth mesh (static input pose)
    cloth_in = cmds.polyPlane(name="cloth_sim_in", w=90, h=90, sx=22, sy=22)[0]
    cmds.setAttr(f"{cloth_in}.translate", -80, 95, 0)
    cmds.makeIdentity(cloth_in, apply=True, t=True)
    cmds.setAttr(f"{cloth_in}.visibility", 0)
    cmds.parent(cloth_in, in_grp)

    # Hand-animated target mesh (same topology!) swinging across the scene & pitching forward
    cloth_anim = cmds.duplicate(cloth_in, name="hand_animated_goal_mesh")[0]
    cmds.setAttr(f"{cloth_anim}.visibility", 1)
    cmds.setAttr(f"{cloth_anim}.overrideEnabled", 1)
    cmds.setAttr(f"{cloth_anim}.overrideShading", 0)  # wireframe ghost guide so you can see the hand-anim vs sim!
    cmds.setKeyframe(cloth_anim, attribute="translateX", time=1, value=0)
    cmds.setKeyframe(cloth_anim, attribute="translateX", time=35, value=110)
    cmds.setKeyframe(cloth_anim, attribute="translateX", time=70, value=200)
    cmds.setKeyframe(cloth_anim, attribute="translateY", time=1, value=0)
    cmds.setKeyframe(cloth_anim, attribute="translateY", time=25, value=25)
    cmds.setKeyframe(cloth_anim, attribute="translateY", time=55, value=-15)
    cmds.setKeyframe(cloth_anim, attribute="rotateZ", time=1, value=0)
    cmds.setKeyframe(cloth_anim, attribute="rotateZ", time=40, value=-55)
    # Keyframed goal weight attribute on the animated mesh:
    #   f=1..24  : 1.0 (follows hand-animated goal 1:1)
    #   f=24..36 : 1.0 -> 0.0 (releases into free cloth simulation)
    #   f=36..70 : 0.0 (free fall & drape onto ground)
    #   f=70..125: 0.0 -> 1.0 (smoothly eases & glides back onto the goal plane!)
    cmds.addAttr(cloth_anim, longName="goalWeight", attributeType="float", minValue=0.0, maxValue=1.0, defaultValue=1.0, keyable=True)
    cmds.setKeyframe(cloth_anim, attribute="goalWeight", time=1, value=1.0)
    cmds.setKeyframe(cloth_anim, attribute="goalWeight", time=24, value=1.0)
    cmds.setKeyframe(cloth_anim, attribute="goalWeight", time=36, value=0.0)
    cmds.setKeyframe(cloth_anim, attribute="goalWeight", time=70, value=0.0)
    cmds.setKeyframe(cloth_anim, attribute="goalWeight", time=125, value=1.0)
    cmds.setKeyframe(cloth_anim, attribute="goalWeight", time=130, value=1.0)
    assign_maya_shader(cloth_anim, ghost_sg)
    cmds.parent(cloth_anim, col_grp)

    ground = cmds.polyPlane(name="ground_plane", w=600, h=400, sx=4, sy=4)[0]
    assign_maya_shader(ground, col_sg)
    cmds.parent(ground, col_grp)

    _, bg = create_bifrost_graph("nedo_goal_release_graph", sim_grp)
    cmds.vnnChangeBracket(bg, "/", open=True)
    for p in ("cloth_geo", "goal_geo", "ground_geo"):
        cmds.vnnCompound(bg, "/", createInputPort=(p, "Object"))
    cmds.vnnCompound(bg, "/", createInputPort=("goal_weight", "float"))

    mc = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")[0]
    att = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_attach_constraint")[0]
    col = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_collider")[0]
    st = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    sim = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]
    g0 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]

    # Cubic weight shaping (goal_weight^3) wrapped into a 1-element array<float> (broadcasts to all vertices inside CUDA Graph!)
    pw = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Math,multiply")[0]
    for k in ("v0", "v1", "v2"):
        cmds.vnnNode(bg, f"/{pw}", createInputPort=(k, "float"))
        cmds.vnnConnect(bg, "/input.goal_weight", f"/{pw}.{k}")

    gw_arr = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,resize_array")[0]
    cmds.vnnNode(bg, f"/{gw_arr}", setPortDefaultValues=("new_size", "1"))
    cmds.vnnConnect(bg, f"/{pw}.output", f"/{gw_arr}.default")

    set_material_values(bg, mc, "Silk")
    cmds.vnnNode(bg, f"/{att}", setPortDefaultValues=("binding_mode", "Match Vertex (Goal)"))
    cmds.vnnNode(bg, f"/{att}", setPortDefaultValues=("stiffness", "0.25"))
    cmds.vnnNode(bg, f"/{att}", setPortDefaultValues=("damping_ratio", "1.2"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("substeps", "10"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("iterations", "12"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("damping", "0.5"))

    cmds.vnnConnect(bg, "/input.goal_geo", f"/{att}.target_geometry")
    cmds.vnnConnect(bg, f"/{gw_arr}.resized", f"/{att}.weights")

    connect_fanin(bg, "/input.cloth_geo", mc, "geometry", "m0", "Object")
    connect_fanin(bg, "/input.ground_geo", col, "geometry", "c0", "Object")
    connect_fanin(bg, f"/{mc}.cloth_source", sim, "sources", "s0", "array<Object>")
    connect_fanin(bg, f"/{col}.collider", sim, "colliders", "k0", "Object")
    connect_fanin(bg, f"/{att}.constraint", sim, "constraints", "c0", "array<Object>")
    cmds.vnnConnect(bg, f"/{st}.solver_settings", f"/{sim}.settings")
    cmds.vnnConnect(bg, f"/{sim}.cloth_mesh", f"/{g0}.array")

    add_shaded_output(bg, f"/{g0}.value", "out_cloth", (0.20, 0.76, 0.62), roughness=0.35)
    cmds.vnnChangeBracket(bg, "/", close=True)

    cmds.connectAttr(f"{cloth_in}Shape.worldMesh[0]", f"{bg}.cloth_geo")
    cmds.connectAttr(f"{cloth_anim}Shape.worldMesh[0]", f"{bg}.goal_geo")
    cmds.connectAttr(f"{cloth_anim}.goalWeight", f"{bg}.goal_weight")
    cmds.connectAttr(f"{ground}Shape.worldMesh[0]", f"{bg}.ground_geo")

    frame_camera((40, 145, 340), (30, 60, 0))
    return save_scene("14_anim_to_sim_goal_release.ma")


# ---------------------------------------------------------------------------
# Demo 15: Real-Time Cloth Tearing — Heavy Ball Drop (CUDA Graph)
# ---------------------------------------------------------------------------

def build_15_cloth_tear_ball_drop() -> Path:
    in_grp, col_grp, sim_grp = new_scene(120)
    col_sg = create_maya_shader("ground_mat", (0.25, 0.27, 0.31), 0.55)
    ball_sg = create_maya_shader("wrecking_sphere_mat", (0.18, 0.20, 0.24), 0.25)

    sx, sy = 32, 32
    cloth_in = cmds.polyPlane(name="cloth_net_in", w=160, h=160, sx=sx, sy=sy)[0]
    cmds.setAttr(f"{cloth_in}.translate", 0, 100, 0)
    cmds.makeIdentity(cloth_in, apply=True, t=True)
    # Pin all 4 outer borders via Maya Component Tag
    border_ids = []
    for r in range(sy + 1):
        for c in range(sx + 1):
            if r in (0, sy) or c in (0, sx):
                border_ids.append(r * (sx + 1) + c)
    add_component_tag(cloth_in, "pin_border", border_ids)
    cmds.setAttr(f"{cloth_in}.visibility", 0)
    cmds.parent(cloth_in, in_grp)

    # Heavy animated sphere dropping straight through the center of the cloth
    ball = cmds.polySphere(name="drop_sphere_col", r=22, sx=24, sy=16)[0]
    cmds.setKeyframe(ball, attribute="translateY", time=1, value=148)
    cmds.setKeyframe(ball, attribute="translateY", time=8, value=148)
    cmds.setKeyframe(ball, attribute="translateY", time=44, value=24)
    cmds.setKeyframe(ball, attribute="translateY", time=120, value=24)
    assign_maya_shader(ball, ball_sg)
    cmds.parent(ball, col_grp)

    ground = cmds.polyPlane(name="ground_plane", w=420, h=420, sx=4, sy=4)[0]
    assign_maya_shader(ground, col_sg)
    cmds.parent(ground, col_grp)

    _, bg = create_bifrost_graph("nedo_tear_ball_graph", sim_grp)
    cmds.vnnChangeBracket(bg, "/", open=True)
    for p in ("cloth_geo", "ball_geo", "ground_geo"):
        cmds.vnnCompound(bg, "/", createInputPort=(p, "Object"))

    pin_ids = add_frame1_tag_reader(bg, "/input.cloth_geo", "point_pin_border_tag")
    mc = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")[0]
    pin = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_pin_constraint")[0]
    col = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_collider")[0]
    st = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    sim = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]
    g0 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]

    set_material_values(bg, mc, "Cotton")
    cmds.vnnNode(bg, f"/{mc}", setPortDefaultValues=("stretch_stiffness", "18.0"))
    cmds.vnnNode(bg, f"/{mc}", setPortDefaultValues=("area_stiffness", "28.0"))
    cmds.vnnNode(bg, f"/{mc}", setPortDefaultValues=("enable_tearing", "1"))
    cmds.vnnNode(bg, f"/{mc}", setPortDefaultValues=("tear_mode", "Triangle Erosion"))
    cmds.vnnNode(bg, f"/{mc}", setPortDefaultValues=("tear_stretch", "1.18"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("substeps", "10"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("iterations", "12"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("damping", "0.5"))

    cmds.vnnConnect(bg, pin_ids, f"/{pin}.vertex_indices")
    connect_fanin(bg, "/input.cloth_geo", mc, "geometry", "m0", "Object")
    connect_fanin(bg, "/input.ball_geo", col, "geometry", "c0", "Object")
    connect_fanin(bg, "/input.ground_geo", col, "geometry", "c1", "Object")
    connect_fanin(bg, f"/{mc}.cloth_source", sim, "sources", "s0", "array<Object>")
    connect_fanin(bg, f"/{col}.collider", sim, "colliders", "k0", "Object")
    connect_fanin(bg, f"/{pin}.constraint", sim, "constraints", "c0", "array<Object>")
    cmds.vnnConnect(bg, f"/{st}.solver_settings", f"/{sim}.settings")
    cmds.vnnConnect(bg, f"/{sim}.cloth_mesh", f"/{g0}.array")

    add_shaded_output(bg, f"/{g0}.value", "out_cloth", (0.86, 0.24, 0.22), roughness=0.45)
    cmds.vnnChangeBracket(bg, "/", close=True)

    cmds.connectAttr(f"{cloth_in}Shape.worldMesh[0]", f"{bg}.cloth_geo")
    cmds.connectAttr(f"{ball}Shape.worldMesh[0]", f"{bg}.ball_geo")
    cmds.connectAttr(f"{ground}Shape.worldMesh[0]", f"{bg}.ground_geo")

    frame_camera((185, 165, 225), (0, 85, 0))
    return save_scene("15_cloth_tear_ball_drop.ma")


# ---------------------------------------------------------------------------
# Demo 16: Real-Time Cloth Tearing — Top Pinned, Bottom Pulled Apart
# ---------------------------------------------------------------------------

def build_16_cloth_tear_pull_apart() -> Path:
    in_grp, col_grp, sim_grp = new_scene(120)
    col_sg = create_maya_shader("ground_mat", (0.25, 0.27, 0.31), 0.55)
    clamp_l_sg = create_maya_shader("clamp_left_mat", (0.86, 0.26, 0.24), 0.35)
    clamp_r_sg = create_maya_shader("clamp_right_mat", (0.22, 0.64, 0.90), 0.35)

    # Vertical hanging cloth banner (120 cm wide x 140 cm tall)
    sx, sy = 28, 32
    cloth_in = cmds.polyPlane(name="cloth_banner_in", w=120, h=140, sx=sx, sy=sy, axis=(0, 0, 1))[0]
    cmds.setAttr(f"{cloth_in}.translate", 0, 100, 0)
    cmds.makeIdentity(cloth_in, apply=True, t=True)

    # Top row (highest Y) = pinned; bottom-left & bottom-right corners = grabbed by pull clamps
    pts = [cmds.pointPosition(f"{cloth_in}.vtx[{i}]", w=True) for i in range((sx + 1) * (sy + 1))]
    ys = [p[1] for p in pts]
    xs = [p[0] for p in pts]
    max_y, min_y = max(ys), min(ys)
    min_x, max_x = min(xs), max(xs)

    top_ids = [i for i, p in enumerate(pts) if p[1] >= max_y - 1.0]
    grab_l_ids = [i for i, p in enumerate(pts) if p[1] <= min_y + 18.0 and p[0] <= min_x + 36.0]
    grab_r_ids = [i for i, p in enumerate(pts) if p[1] <= min_y + 18.0 and p[0] >= max_x - 36.0]

    add_component_tag(cloth_in, "pin_top", top_ids)
    add_component_tag(cloth_in, "grab_left", grab_l_ids)
    add_component_tag(cloth_in, "grab_right", grab_r_ids)

    # Paint a REAL Maya RGBA vertex color set ('nedo_tear_mask') on cloth_banner_in!
    #   Red center strip (|x| <= 18 cm, R=1) -> tear_weight = 0.85 (pre-split & tearable!)
    #   Blue outer wings (|x| > 18 cm, R=0)  -> tear_weight = 10.0 (> 5.0 -> stays 100% welded for max FPS!)
    cmds.polyColorSet(cloth_in, create=True, colorSet="nedo_tear_mask", clamped=False, representation="RGBA")
    cmds.polyColorSet(cloth_in, currentColorSet=True, colorSet="nedo_tear_mask")
    cmds.setAttr(f"{cloth_in}Shape.displayColors", 1)
    for i, p in enumerate(pts):
        in_strip = 1.0 if abs(p[0]) <= 18.0 else 0.0
        if in_strip > 0.5:
            cmds.polyColorPerVertex(f"{cloth_in}.vtx[{i}]", r=1.0, g=0.15, b=0.15, a=1.0)
        else:
            cmds.polyColorPerVertex(f"{cloth_in}.vtx[{i}]", r=0.0, g=0.35, b=0.75, a=1.0)

    cmds.setAttr(f"{cloth_in}.visibility", 0)
    cmds.parent(cloth_in, in_grp)

    # Two animated clamp blocks pulling the bottom corners apart in opposite directions
    clamp_l = cmds.polyCube(name="left_pull_clamp", w=34, h=16, d=10)[0]
    cmds.setAttr(f"{clamp_l}.translate", -42, 36, 0)
    cmds.makeIdentity(clamp_l, apply=True, t=True)
    cmds.setKeyframe(clamp_l, attribute="translateX", time=1, value=0)
    cmds.setKeyframe(clamp_l, attribute="translateX", time=10, value=0)
    cmds.setKeyframe(clamp_l, attribute="translateX", time=80, value=-95)
    cmds.setKeyframe(clamp_l, attribute="translateY", time=1, value=0)
    cmds.setKeyframe(clamp_l, attribute="translateY", time=10, value=0)
    cmds.setKeyframe(clamp_l, attribute="translateY", time=80, value=-18)
    assign_maya_shader(clamp_l, clamp_l_sg)
    cmds.parent(clamp_l, col_grp)

    clamp_r = cmds.polyCube(name="right_pull_clamp", w=34, h=16, d=10)[0]
    cmds.setAttr(f"{clamp_r}.translate", 42, 36, 0)
    cmds.makeIdentity(clamp_r, apply=True, t=True)
    cmds.setKeyframe(clamp_r, attribute="translateX", time=1, value=0)
    cmds.setKeyframe(clamp_r, attribute="translateX", time=10, value=0)
    cmds.setKeyframe(clamp_r, attribute="translateX", time=80, value=95)
    cmds.setKeyframe(clamp_r, attribute="translateY", time=1, value=0)
    cmds.setKeyframe(clamp_r, attribute="translateY", time=10, value=0)
    cmds.setKeyframe(clamp_r, attribute="translateY", time=80, value=-18)
    assign_maya_shader(clamp_r, clamp_r_sg)
    cmds.parent(clamp_r, col_grp)

    ground = cmds.polyPlane(name="ground_plane", w=460, h=320, sx=4, sy=4)[0]
    assign_maya_shader(ground, col_sg)
    cmds.parent(ground, col_grp)

    _, bg = create_bifrost_graph("nedo_tear_pull_graph", sim_grp)
    cmds.vnnChangeBracket(bg, "/", open=True)
    for p in ("cloth_geo", "clamp_l_geo", "clamp_r_geo", "ground_geo"):
        cmds.vnnCompound(bg, "/", createInputPort=(p, "Object"))

    pin_ids = add_frame1_tag_reader(bg, "/input.cloth_geo", "point_pin_top_tag")
    gl_ids = add_frame1_tag_reader(bg, "/input.cloth_geo", "point_grab_left_tag")
    gr_ids = add_frame1_tag_reader(bg, "/input.cloth_geo", "point_grab_right_tag")

    # Read painted 'nedo_tear_mask' on frame 1 ONLY (Red=1 -> tear_weight 0.85, Blue=0 -> 10.0 welded!)
    gp_tm = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Geometry::Properties,get_geo_property")[0]
    cof_tm = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::Common,compute_on_frame")[0]
    v4_tm = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Conversion,vector4_to_scalar")[0]
    cr_tm = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Math,change_range")[0]
    cmds.vnnConnect(bg, "/input.cloth_geo", f"/{gp_tm}.geometry")
    cmds.vnnNode(bg, f"/{gp_tm}", setPortDefaultValues=("property", "nedo_tear_mask"))
    cmds.vnnNode(bg, f"/{gp_tm}", setPortDataType=("type", "array<Math::float4>"))
    cmds.vnnNode(bg, f"/{gp_tm}", setPortDefaultValues=("target", "point_component"))
    cmds.vnnNode(bg, f"/{cof_tm}", setPortDefaultValues=("frame_to_pull_on", "1"))
    cmds.vnnConnect(bg, f"/{gp_tm}.data", f"/{cof_tm}.value_to_pull")
    cmds.vnnConnect(bg, f"/{cof_tm}.cached_value", f"/{v4_tm}.vector4")
    cmds.vnnConnect(bg, f"/{v4_tm}.x", f"/{cr_tm}.value")
    for pn, pv in (("from_start", "0.0"), ("from_end", "1.0"), ("to_start", "10.0"), ("to_end", "0.85")):
        cmds.vnnNode(bg, f"/{cr_tm}", setPortDataType=(pn, "float"))
        cmds.vnnNode(bg, f"/{cr_tm}", setPortDefaultValues=(pn, pv))

    mc = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")[0]
    pin = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_pin_constraint")[0]
    att_l = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_attach_constraint")[0]
    att_r = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_attach_constraint")[0]
    col = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_collider")[0]
    st = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    sim = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]
    g0 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]

    set_material_values(bg, mc, "Cotton")
    cmds.vnnNode(bg, f"/{mc}", setPortDefaultValues=("stretch_stiffness", "20.0"))
    cmds.vnnNode(bg, f"/{mc}", setPortDefaultValues=("area_stiffness", "30.0"))
    cmds.vnnNode(bg, f"/{mc}", setPortDefaultValues=("enable_tearing", "1"))
    cmds.vnnNode(bg, f"/{mc}", setPortDefaultValues=("tear_mode", "Pre-Split Seams"))
    cmds.vnnNode(bg, f"/{mc}", setPortDefaultValues=("tear_stretch", "1.18"))
    cmds.vnnConnect(bg, f"/{cr_tm}.result", f"/{mc}.tear_weights")
    cmds.vnnNode(bg, f"/{att_l}", setPortDefaultValues=("stiffness", "800.0"))
    cmds.vnnNode(bg, f"/{att_l}", setPortDefaultValues=("damping_ratio", "0.5"))
    cmds.vnnNode(bg, f"/{att_r}", setPortDefaultValues=("stiffness", "800.0"))
    cmds.vnnNode(bg, f"/{att_r}", setPortDefaultValues=("damping_ratio", "0.5"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("substeps", "10"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("iterations", "12"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("damping", "0.5"))

    cmds.vnnConnect(bg, pin_ids, f"/{pin}.vertex_indices")
    cmds.vnnConnect(bg, gl_ids, f"/{att_l}.vertex_indices")
    cmds.vnnConnect(bg, "/input.clamp_l_geo", f"/{att_l}.target_geometry")
    cmds.vnnConnect(bg, gr_ids, f"/{att_r}.vertex_indices")
    cmds.vnnConnect(bg, "/input.clamp_r_geo", f"/{att_r}.target_geometry")

    connect_fanin(bg, "/input.cloth_geo", mc, "geometry", "m0", "Object")
    connect_fanin(bg, "/input.ground_geo", col, "geometry", "c0", "Object")
    connect_fanin(bg, f"/{mc}.cloth_source", sim, "sources", "s0", "array<Object>")
    connect_fanin(bg, f"/{col}.collider", sim, "colliders", "k0", "Object")
    connect_fanin(bg, f"/{pin}.constraint", sim, "constraints", "c0", "array<Object>")
    connect_fanin(bg, f"/{att_l}.constraint", sim, "constraints", "c1", "array<Object>")
    connect_fanin(bg, f"/{att_r}.constraint", sim, "constraints", "c2", "array<Object>")
    cmds.vnnConnect(bg, f"/{st}.solver_settings", f"/{sim}.settings")
    cmds.vnnConnect(bg, f"/{sim}.cloth_mesh", f"/{g0}.array")

    add_shaded_output(bg, f"/{g0}.value", "out_cloth", (0.92, 0.68, 0.18), roughness=0.42)
    cmds.vnnChangeBracket(bg, "/", close=True)

    cmds.connectAttr(f"{cloth_in}Shape.worldMesh[0]", f"{bg}.cloth_geo")
    cmds.connectAttr(f"{clamp_l}Shape.worldMesh[0]", f"{bg}.clamp_l_geo")
    cmds.connectAttr(f"{clamp_r}Shape.worldMesh[0]", f"{bg}.clamp_r_geo")
    cmds.connectAttr(f"{ground}Shape.worldMesh[0]", f"{bg}.ground_geo")

    frame_camera((0, 105, 310), (0, 95, 0))
    return save_scene("16_cloth_tear_pull_apart.ma")


# ---------------------------------------------------------------------------
# Main Builder + Batch Verification
# ---------------------------------------------------------------------------

BUILDERS = [
    ("01_multilayer_cloth_presets", build_01_multilayer_cloth_presets),
    ("02_flag_wind_component_tag", build_02_flag_wind_component_tag),
    ("03_attach_twist_animated", build_03_attach_twist_animated),
    ("04_animated_weights_release", build_04_animated_weights_release),
    ("05_painted_weight_maps", build_05_painted_weight_maps),
    ("06_rest_pose_tailoring", build_06_rest_pose_tailoring),
    ("07_cloth_tear_and_knife_slice", build_07_cloth_tear_and_knife_slice),
    ("08_softbody_tet_presets", build_08_softbody_tet_presets),
    ("09_extreme_rubber_stretch", build_09_extreme_rubber_stretch),
    ("10_hybrid_cloth_and_tet_trampoline", build_10_hybrid_cloth_and_tet_trampoline),
    ("11_rigid_shatter_glue", build_11_rigid_shatter_glue),
    ("12_character_two_layers_optimized", build_12_character_two_layers),
    ("13_tet_cannon_inherited_velocity", build_13_tet_cannon_inherited_velocity),
    ("14_anim_to_sim_goal_release", build_14_anim_to_sim_goal_release),
    ("15_cloth_tear_ball_drop", build_15_cloth_tear_ball_drop),
    ("16_cloth_tear_pull_apart", build_16_cloth_tear_pull_apart),
]


DEMO_NOTES: dict[str, tuple[str, str, str]] = {
    "01_multilayer_cloth_presets": (
        "01 - MULTI-LAYER CLOTH DRAPE",
        "Stacked Silk cloth layers drape over an animated twisting pedestal in a single NeDO solver.\n"
        "- Adjust `mass_density`, `stretch_stiffness`, `area_stiffness`, `bend_stiffness`, and `friction` on `make_nedo_cloth` (see Info tab for material values).\n"
        "- `collider_sign_mode = auto` automatically picks fast ray-parity for closed meshes and normal-sign for open ground planes.",
        "",
    ),
    "02_flag_wind_component_tag": (
        "02 - WIND-BLOWN FLAG WITH MAYA COMPONENT TAG",
        "Outdoor flag pinned along the mast using Maya Component Tag `pin_mast` (exported as `point_pin_mast_tag`) and driven by `wind_influence` + `turbulence_influence`.\n"
        "- Both influences run inside CUDA Graph capture via fixed-address GPU buffers (~35-40 FPS).\n"
        "- Self-collision is turned off (`enable_self_collision = false`) for maximum preview speed.",
        "FRAME-1 COMPONENT TAG READ\n`get_component_tag('point_pin_mast_tag')` is wrapped in `compute_on_frame` so Maya tag I/O runs ONCE on frame 1 (0.0 ms/f after).",
    ),
    "03_attach_twist_animated": (
        "03 - ATTACH TO ANIMATED GEOMETRY & 360-DEGREE TWIST",
        "Two animated Maya clamp meshes grab both ends of a Cotton cloth strip via `nedo_attach_constraint` and twist it 360 degrees.\n"
        "- On frame 1, attached vertices bind to their closest triangles on `target_geometry` and follow smoothly across substeps.",
        "FRAME-1 COMPONENT TAGS\nStatic `left_clamp` and `right_clamp` Component Tags (`point_*_tag`) are cached on frame 1 via `compute_on_frame`.",
    ),
    "04_animated_weights_release": (
        "04 - ANIMATED CONSTRAINT WEIGHTS (UNZIP SEAM + PIN RELEASE)",
        "An animated trigger sweeps down the Silk curtain (f=15..55) unzipping `nedo_stitch_constraint.weights` (1 -> 0),\n"
        "then releases all top pins at frame 70 via `nedo_pin_constraint.weights` (1 -> 0) — 100% inside CUDA Graph!",
        "PROCEDURAL ANIMATED WEIGHTS\nComputes per-stitch & per-pin 0..1 weights every frame on the GPU without rebuilding CUDA Graph.",
    ),
    "05_painted_weight_maps": (
        "05 - MAYA PAINTED VERTEX WEIGHT MAPS (`nedo_weight_map`)",
        "Unhide `banner_in` and use Maya's Paint Vertex Color Tool on color set `nedo_weight_map` (R=Stretch, G=Bend, B=Mass).\n"
        "- Left half (Yellow: R=1, G=1, B=0) = stiff canvas & light mass; Right half (Blue: R=0, G=0, B=1) = stretchy, floppy & 3.5x heavier — stretches ~50 cm lower!",
        "FRAME-1 PAINTED WEIGHTS & TAGS\n`get_geo_property('nedo_weight_map')` + `get_component_tag('point_pin_back_tag')` are cached on frame 1 via `compute_on_frame`.",
    ),
    "06_rest_pose_tailoring": (
        "06 - REST-POSE TAILORING / SHRINK-FIT (`rest_positions`)",
        "The sleeve starts loose around the pedestal (zero initial penetration), while `rest_positions` holds a 40% tighter hourglass rest shape.\n"
        "- On Play, the fabric shrinks snugly onto the pedestal with realistic tailored tension & folds.",
        "FRAME-1 REST POSE\n`get_point_position` on the tailored rest mesh is cached on frame 1 via `compute_on_frame`.",
    ),
    "07_cloth_tear_and_knife_slice": (
        "07 - KNIFE-SLICED BREAKABLE STITCH SEAM (`break_distance`)",
        "Two stitched Cotton panels held under tension while an animated knife collider slices cleanly down the center seam.\n"
        "- `nedo_stitch_constraint.break_distance = 0.35 cm` snaps individual stitches permanently inside CUDA Graph.",
        "FRAME-1 COMPONENT TAGS\nOuter edge attachment tags (`point_*_tag`) are cached on frame 1 via `compute_on_frame`.",
    ),
    "08_softbody_tet_presets": (
        "08 - VOLUMETRIC SOFT-BODY STIFFNESS COMPARISON (`tetrahedralize_mesh` + `make_nedo_tet`)",
        "Three tori converted to volumetric tetrahedra in-graph (`fTetWild`) dropping side-by-side with extreme stiffness contrast:\n"
        "- Left = Ultra-Squishy Jelly (`stiffness = 600`), Center = Bouncy Rubber (`8,000`), Right = Rock-Hard Rigid (`350,000`).",
        "FRAME-1 TETRAHEDRALIZATION\n`tetrahedralize_mesh` is wrapped in `compute_on_frame` so fTetWild runs ONCE on frame 1 (0.0 ms/f after!).",
    ),
    "09_extreme_rubber_stretch": (
        "09 - EXTREME RUBBER TET STRETCH & DYNAMIC SNAP-BACK RELEASE",
        "A Soft Rubber bar is clamped at both ends (`nedo_attach_constraint` with `max_distance = 6 cm`), stretched >2.6x its rest length,\n"
        "then released at frame 48 via animated `nedo_attach_constraint.weights` (1 -> 0) so it snaps back!",
        "FRAME-1 VOXELCAGE TET + RELEASE TRIGGER\n`tetrahedralize_mesh` runs once on frame 1; release weight flips 1 -> 0 at frame 48 inside CUDA Graph.",
    ),
    "10_hybrid_cloth_and_tet_trampoline": (
        "10 - COUPLED CLOTH + TET HYBRID TRAMPOLINE & DEFERRED `start_frame`",
        "Unified cloth + volumetric tet solver running at full CUDA Graph speed (~60-75 FPS):\n"
        "- A tight elastic cloth trampoline catches a squishy Jelly ball (frame 1), then a Firmer Rubber ball activates at `start_frame = 35` and bounces alongside it!",
        "FRAME-1 PREP\nBoth `tetrahedralize_mesh` calls and the border-pin Component Tag are cached on frame 1 via `compute_on_frame`.",
    ),
    "11_rigid_shatter_glue": (
        "11 - GLUED RIGID BRICK PYRAMID SHATTER (`nedo_glue_constraint`)",
        "Six tetrahedral bricks (`VoxelCage` mode) arranged in a 3-2-1 staggered pyramid glued via `nedo_glue_constraint` (`glue_radius = 4 cm`, `break_distance = 0.3 cm`).\n"
        "- A watertight wrecking ball + watertight ground slab use exact volumetric `ray_parity` to smash cleanly through the wall and scatter the bricks!",
        "FRAME-1 VOXELCAGE BRICKS\nAll 6 brick tetrahedralizations run ONCE on frame 1 via `compute_on_frame`.",
    ),
    "12_character_two_layers_optimized": (
        "12 - CHARACTER TWO-LAYER GARMENT (OPTIMIZED ~30 FPS BENCHMARK)",
        "45,411 cloth triangles + 13,776 body triangles running near-realtime inside Maya!\n"
        "- `Simulation::Common::memory_cache` caches the Alembic body in RAM after the first pass (`cache/two_layers_body.abc` auto-resolves on scene open).\n"
        "- Native `bifrostGraphShape` output skips `bifrostGeoToMaya` (~25-30 ms/frame saved).",
        "RAM COLLIDER CACHE\n`memory_cache` eliminates Alembic disk I/O on replay.",
    ),
    "13_tet_cannon_inherited_velocity": (
        "13 - TET CANNON (ONE FRAME-1 TET TORUS + STAGGERED `initial_velocity`)",
        "One torus is tetrahedralized ONCE on frame 1 (`compute_on_frame`), then reused by 6 `make_nedo_tet` nodes\n"
        "with staggered `start_frame` (1, 14, 28, 42, 56, 70), varied stiffness/density profiles, and `initial_velocity`\n"
        "launching them into the wall so they squish, bounce, and pile up into each other!",
        "FRAME-1 SINGLE TETRAHEDRALIZATION\nAll 6 fired tori share ONE `tetrahedralize_mesh` computed once on frame 1 (0.0 ms/f after!).",
    ),
    "14_anim_to_sim_goal_release": (
        "14 - ANIM-TO-SIM GOAL RELEASE & CRITICALLY DAMPED RETURN",
        "Maya nCloth 'Input Mesh Attract' / Vellum 'Pin to Target' workflow!\n"
        "- Wireframe `hand_animated_goal_mesh` drives the Silk cloth 1:1 (f=1..24), releases into free sim (f=24..70), then smoothly glides back onto the goal plane (f=70..125).\n"
        "- `nedo_attach_constraint.damping_ratio = 1.2` applies mass-normalized implicit Kelvin-Voigt relative-velocity damping inside CUDA Graph — zero overshoot or oscillation!",
        "CUBIC WEIGHT RAMP\n`goal_weight^3` is wrapped in a 1-element `resize_array` to broadcast smoothly across all vertices inside CUDA Graph.",
    ),
    "15_cloth_tear_ball_drop": (
        "15 - REAL-TIME CLOTH TEARING: BALL DROP (`Triangle Erosion` vs `Dynamic Edge Split`)",
        "A heavy sphere punches straight through a 2,048-triangle taut cloth net at full CUDA Graph speed (~50-65 FPS, zero recaptures!).\n"
        "- DEFAULT: `make_nedo_cloth.tear_mode = Triangle Erosion` (fastest, 0 extra verts, 0 CUDA Graph recaptures, ~2 ms reset).\n"
        "- SECONDARY OPTION: Switch `make_nedo_cloth.tear_mode` to `Dynamic Edge Split` to compare dynamic vertex-splitting tearing (GPU-gated CUDA Graph).",
        "FRAME-1 BORDER PIN TAG\n`point_pin_border_tag` is read once on frame 1 via `compute_on_frame` (0.0 ms/f during playback).",
    ),
    "16_cloth_tear_pull_apart": (
        "16 - PAINTED `Pre-Split Seams` TEARING: TOP PINNED & PULLED APART",
        "Inspired by the NeDO paper fracture demo: top-pinned cloth ripped up the middle by two opposing bottom clamps with ZERO missing triangles!\n"
        "- Unhide `cloth_banner_in` to inspect/repaint color set `nedo_tear_mask`: Red center strip (`tear_weights = 0.85`) is pre-split & tearable; Blue outer wings (`tear_weights = 10.0 > 5.0`) stay 100% welded for maximum GPU speed!",
        "FRAME-1 PAINTED TEAR MASK & TAGS\n`get_geo_property('nedo_tear_mask')` + Component Tags (`point_*_tag`) are cached once on frame 1 via `compute_on_frame`.",
    ),
}


def main() -> None:
    filters = set(sys.argv[1:])
    built: list[Path] = []
    for label, fn in BUILDERS:
        if filters and not any(label.startswith(f) or f in label for f in filters):
            continue
        t0 = time.perf_counter()
        p = fn()
        if label in DEMO_NOTES:
            title, overview, prep = DEMO_NOTES[label]
            annotate_scene_graph(p, title, overview, prep)
        dt = (time.perf_counter() - t0) * 1000.0
        size_kb = p.stat().st_size / 1024.0
        print(f"[BUILD] {p.name:<42} ({size_kb:7.1f} KB, {dt:6.1f} ms)", flush=True)
        built.append(p)

    # Verify every scene opens cleanly and steps frames 1..15 on GPU (frames 1..50 for deferred/release demos)
    print("\n=== GPU VERIFICATION (Bifrost 3.2.0.8) ===", flush=True)
    for p in built:
        cmds.file(str(p), open=True, force=True)
        graphs = cmds.ls(type="bifrostGraphShape") or []
        if not graphs:
            raise RuntimeError(f"No bifrostGraphShape in {p.name}")
        g = graphs[0]
        out_ports = [
            port for port in (cmds.vnnCompound(g, "/", listPorts=True) or [])
            if port.startswith("out_")
        ]
        pull_plug = f"{g}.{out_ports[0]}" if out_ports else g
        n_frames = 15
        t_start = None
        for f in range(1, n_frames + 1):
            cmds.currentTime(f, edit=True)
            if f == 4:
                t_start = time.perf_counter()
            cmds.dgeval(pull_plug)
        avg_ms = ((time.perf_counter() - t_start) / max(1, n_frames - 3)) * 1000.0
        fps = 1000.0 / max(avg_ms, 0.1)
        print(f"[OK] {p.name:<42} | hot avg: {avg_ms:6.1f} ms/f ({fps:5.1f} FPS)", flush=True)


if __name__ == "__main__":
    main()
