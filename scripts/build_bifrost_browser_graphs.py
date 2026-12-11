r"""Generate 10 self-contained pure-Bifrost Browser example graphs under pack/graphs/.

Every graph creates 100% of its geometry, animation, constraints, and shading INSIDE
Bifrost (zero Maya geometry required), so clicking Open or Import in Maya's Bifrost
Browser works immediately in any empty scene!

Run under Bifrost 3.2.0.8:
    $env:MAYA_MODULE_PATH = "C:\PIPELINE_local\ThirdParty\Maya\Bifrost\Maya2027\3.2.0.8"
    & "C:\Program Files\Autodesk\Maya2027\bin\mayapy.exe" scripts/build_bifrost_browser_graphs.py
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GRAPHS_DIR = ROOT / "pack" / "graphs"
GRAPHS_DIR.mkdir(parents=True, exist_ok=True)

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


# ---------------------------------------------------------------------------
# Thumbnail Renderer (Pure Qt QImage + QPainter -> 400x240 PNG)
# ---------------------------------------------------------------------------

def render_thumbnail(path: Path, title: str, subtitle: str, badge: str, accent_rgb: tuple[int, int, int]) -> None:
    from PySide6 import QtCore, QtGui

    img = QtGui.QImage(400, 240, QtGui.QImage.Format_ARGB32)
    img.fill(QtGui.QColor(26, 29, 36))
    p = QtGui.QPainter(img)
    p.setRenderHint(QtGui.QPainter.Antialiasing, True)
    p.setRenderHint(QtGui.QPainter.TextAntialiasing, True)

    # Subtle graph dot grid
    dot_pen = QtGui.QPen(QtGui.QColor(46, 52, 64))
    dot_pen.setWidth(2)
    p.setPen(dot_pen)
    for gx in range(20, 400, 24):
        for gy in range(20, 240, 24):
            p.drawPoint(gx, gy)

    # Accent header bar + corner glow
    ar, ag, ab = accent_rgb
    grad = QtGui.QLinearGradient(0, 0, 400, 0)
    grad.setColorAt(0.0, QtGui.QColor(ar, ag, ab, 230))
    grad.setColorAt(1.0, QtGui.QColor(ar, ag, ab, 40))
    p.fillRect(0, 0, 400, 6, grad)

    # Category pill
    p.setBrush(QtGui.QColor(ar, ag, ab, 45))
    p.setPen(QtGui.QPen(QtGui.QColor(ar, ag, ab, 180), 1.5))
    p.drawRoundedRect(QtCore.QRectF(24, 24, 150, 26), 6, 6)
    p.setPen(QtGui.QColor(235, 240, 248))
    p.setFont(QtGui.QFont("Segoe UI", 9, QtGui.QFont.Bold))
    p.drawText(QtCore.QRectF(24, 24, 150, 26), QtCore.Qt.AlignCenter, f"NeDO  •  {badge}")

    # Title
    p.setPen(QtGui.QColor(245, 248, 255))
    p.setFont(QtGui.QFont("Segoe UI", 16, QtGui.QFont.Bold))
    p.drawText(QtCore.QRectF(24, 68, 352, 64), QtCore.Qt.AlignLeft | QtCore.Qt.TextWordWrap, title)

    # Subtitle
    p.setPen(QtGui.QColor(175, 185, 202))
    p.setFont(QtGui.QFont("Segoe UI", 10))
    p.drawText(QtCore.QRectF(24, 138, 352, 68), QtCore.Qt.AlignLeft | QtCore.Qt.TextWordWrap, subtitle)

    # Footer
    p.setPen(QtGui.QColor(115, 125, 142))
    p.setFont(QtGui.QFont("Segoe UI", 8))
    p.drawText(QtCore.QRectF(24, 210, 352, 20), QtCore.Qt.AlignLeft, "Simulation::NeDO  |  GPU Neural Physics  |  Self-Contained Graph")

    p.end()
    img.save(str(path), "PNG")


# ---------------------------------------------------------------------------
# Graph Building & Export Helpers
# ---------------------------------------------------------------------------

def new_graph() -> str:
    cmds.file(new=True, force=True)
    cmds.currentUnit(linear="cm", time="film")
    bg_shape = cmds.createNode("bifrostGraphShape", name="nedo_browser_graphShape")
    return bg_shape


def connect_fanin(bg: str, src: str, dst_node: str, port_group: str, sub_name: str, sub_type: str) -> None:
    cmds.vnnNode(bg, f"/{dst_node}", createInputPort=(f"{port_group}.{sub_name}", sub_type))
    cmds.vnnConnect(bg, src, f"/{dst_node}.{port_group}.{sub_name}")


def connect_output(bg: str, src: str, port_name: str, port_type: str = "Object") -> None:
    cmds.vnnCompound(bg, "/", createOutputPort=(port_name, port_type))
    cmds.vnnConnect(bg, src, f"/.{port_name}")


def add_shaded(bg: str, src_port: str, color: tuple[float, float, float], spec: float = 0.5) -> str:
    norm = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Geometry::Mesh,update_mesh_normals")[0]
    mat = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Rendering::Materials,standard_surface_mat")[0]
    assign = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Rendering::Materials,assign_material")[0]
    cmds.vnnNode(bg, f"/{mat}", setPortDefaultValues=("base", "1.0"))
    cmds.vnnNode(bg, f"/{mat}", setPortDefaultValues=("base_color", f"{{{color[0]}, {color[1]}, {color[2]}}}"))
    cmds.vnnNode(bg, f"/{mat}", setPortDefaultValues=("specular", f"{spec:.2f}"))
    cmds.vnnNode(bg, f"/{mat}", setPortDefaultValues=("specular_roughness", f"{max(0.1, 1.0 - spec):.2f}"))
    cmds.vnnNode(bg, f"/{mat}", setPortDefaultValues=("emission", "0.0"))
    cmds.vnnNode(bg, f"/{assign}", setPortDefaultValues=("set_surface", "1"))
    cmds.vnnConnect(bg, src_port, f"/{norm}.mesh")
    cmds.vnnConnect(bg, f"/{norm}.out_mesh", f"/{assign}.geometry")
    cmds.vnnConnect(bg, f"/{mat}.standard_surface", f"/{assign}.surface_material")
    return f"/{assign}.out_geometry"


def add_frame1_tet(bg: str, mesh_port: str, mode: str = "fTetWild", ratio: float = 0.10, voxel: float = 0.0) -> str:
    tet = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,tetrahedralize_mesh")[0]
    cof = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::Common,compute_on_frame")[0]
    cmds.vnnNode(bg, f"/{tet}", setPortDefaultValues=("mode", mode))
    cmds.vnnNode(bg, f"/{tet}", setPortDefaultValues=("tet_size_ratio", str(ratio)))
    if voxel > 0.0:
        cmds.vnnNode(bg, f"/{tet}", setPortDefaultValues=("voxel_size", str(voxel)))
    cmds.vnnNode(bg, f"/{cof}", setPortDefaultValues=("frame_to_pull_on", "1"))
    cmds.vnnConnect(bg, mesh_port, f"/{tet}.mesh")
    cmds.vnnConnect(bg, f"/{tet}.out_mesh", f"/{cof}.value_to_pull")
    return f"/{cof}.cached_value"


def _classify_col(node_type: str) -> int:
    if "create_mesh_" in node_type or node_type in ("Core::Time::time",):
        return 0
    if any(k in node_type for k in ("tetrahedralize_mesh", "get_point_position", "set_point_position", "vector3_to_scalar", "scalar_to_vector3", "less", "to_float", "power", "multiply", "add", "sin", "cos", "clamp")):
        return 1
    if "compute_on_frame" in node_type:
        return 2
    if any(k in node_type for k in ("make_nedo_", "nedo_pin_", "nedo_attach_", "nedo_stitch_", "nedo_glue_", "nedo_solver_settings", "Influence::")):
        return 3
    if "simulate_nedo" in node_type:
        return 4
    if any(k in node_type for k in ("get_from_array", "merge_geometry", "update_mesh_normals")):
        return 5
    if any(k in node_type for k in ("assign_diagnostic_material", "standard_surface_mat", "assign_material")):
        return 6
    if "terminal" in node_type:
        return 7
    return 3


def export_browser_graph(
    bg: str,
    name: str,
    title: str,
    subtitle: str,
    badge: str,
    accent_rgb: tuple[int, int, int],
    doc_md: str,
    backdrop_note: str,
) -> Path:
    out_dir = GRAPHS_DIR / name
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / f"{name}.json"
    doc_path = out_dir / f"{name}_docs.md"
    thumb_path = out_dir / f"{name}_thumb.png"

    raw_sc = cmds.getAttr(f"{bg}.sc")
    data = json.loads(raw_sc)
    comp = data["compounds"][0]
    comp["name"] = f"Graphs::NeDO::{name}"

    # Clean left-to-right column layout
    col_x = {0: 0, 1: 340, 2: 680, 3: 1020, 4: 1440, 5: 1800, 6: 2140, 7: 2500}
    cols: dict[int, list[dict]] = {c: [] for c in range(8)}
    for nd in comp.get("compoundNodes", []):
        cols[_classify_col(nd.get("nodeType", ""))].append(nd)

    col_bounds: dict[int, tuple[float, float, float, float]] = {}
    for c, nodes in cols.items():
        if not nodes:
            continue
        y = 120.0
        for nd in nodes:
            md = [m for m in nd.get("metadata", []) if m.get("metaName") != "LayoutPos"]
            md.append({"metaName": "LayoutPos", "metaType": "string", "metaValue": f"{col_x[c]} {y:.0f}"})
            nd["metadata"] = md
            y += 175.0
        col_bounds[c] = (col_x[c] - 30.0, 65.0, 290.0, max(190.0, y - 80.0))

    # Metadata: mark as Bifrost Browser graph (hides from Tab search menu + registers in Browser), docs, thumbnail, backdrops
    comp_md = [
        m for m in comp.get("metadata", [])
        if m.get("metaName") not in ("compoundIsGraph", "author", "category", "description", "documentation", "thumbnail", "internal")
        and not m.get("metaName", "").startswith("backdrop")
    ]
    comp_md.insert(0, {"metaName": "compoundIsGraph", "metaValue": "true"})
    comp_md.insert(1, {"metaName": "author", "metaType": "string", "metaValue": "NeDO"})
    comp_md.insert(2, {"metaName": "category", "metaType": "string", "metaValue": "NeDO"})
    comp_md.insert(3, {"metaName": "description", "metaType": "string", "metaValue": backdrop_note})
    comp_md.append({"metaName": "documentation", "metaType": "string", "metaValue": f"{name}_docs.md"})
    comp_md.append({"metaName": "thumbnail", "metaType": "string", "metaValue": f"{name}_thumb.png"})

    def make_bd(bname: str, btitle: str, btext: str, x: float, y: float, w: float, h: float, color: str = "#283a4d6b") -> dict:
        return {
            "metaName": bname,
            "metadata": [
                {"metaName": "type", "metaType": "string", "metaValue": "backdrop"},
                {"metaName": "title", "metaType": "string", "metaValue": btitle},
                {"metaName": "text", "metaType": "string", "metaValue": btext},
                {"metaName": "color", "metaType": "string", "metaValue": color},
                {"metaName": "coords", "metaType": "string", "metaValue": f"{x:.0f} {y:.0f} {w:.0f} {h:.0f}"},
            ],
        }

    comp_md.append(make_bd("backdrop", f"NeDO: {title}", backdrop_note, 0, -200, 1280, 210, "#382c5c8a"))
    if 0 in col_bounds:
        x, y, w, h = col_bounds[0]
        comp_md.append(make_bd("backdrop1", "1. Procedural Geometry", "Self-contained Bifrost primitives (no Maya meshes needed).", x, 40, w, h + 30))
    if 3 in col_bounds:
        x, y, w, h = col_bounds[3]
        comp_md.append(make_bd("backdrop2", "2. NeDO Sources, Colliders & Constraints", "Tweak Material Sliders, Weight Maps & Constraints here.", x, 40, w + 40, h + 30))
    if 4 in col_bounds:
        x, y, w, h = col_bounds[4]
        comp_md.append(make_bd("backdrop3", "3. NeDO GPU Solver", "PyTorch + Warp CUDA Graph.", x, 40, w, 240, "#384e387a"))
    if 5 in col_bounds or 6 in col_bounds or 7 in col_bounds:
        xs = [col_bounds[c][0] for c in (5, 6, 7) if c in col_bounds]
        xe = [col_bounds[c][0] + col_bounds[c][2] for c in (5, 6, 7) if c in col_bounds]
        hs = [col_bounds[c][3] for c in (5, 6, 7) if c in col_bounds]
        comp_md.append(make_bd("backdrop4", "4. Viewport Shading & Output", "Renders directly via bifrostGraphShape (no bifrostGeoToMaya).", min(xs), 40, max(xe) - min(xs), max(hs) + 30))

    comp["metadata"] = comp_md
    json_path.write_text(json.dumps(data, indent=4), encoding="utf-8")
    doc_path.write_text(doc_md.strip() + "\n", encoding="utf-8")
    render_thumbnail(thumb_path, title, subtitle, badge, accent_rgb)
    return json_path


# ---------------------------------------------------------------------------
# 10 Self-Contained Pure-Bifrost Browser Graphs
# ---------------------------------------------------------------------------

def build_g01_multilayer_cloth() -> Path:
    bg = new_graph()
    cmds.vnnChangeBracket(bg, "/", open=True)
    p1 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Primitive,create_mesh_plane")[0]
    p2 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Primitive,create_mesh_plane")[0]
    sph = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Primitive,create_mesh_sphere")[0]
    gnd = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Primitive,create_mesh_plane")[0]

    cmds.vnnNode(bg, f"/{p1}", setPortDefaultValues=("length", "130"))
    cmds.vnnNode(bg, f"/{p1}", setPortDefaultValues=("width", "130"))
    cmds.vnnNode(bg, f"/{p1}", setPortDefaultValues=("length_segments", "26"))
    cmds.vnnNode(bg, f"/{p1}", setPortDefaultValues=("width_segments", "26"))
    cmds.vnnNode(bg, f"/{p1}", setPortDefaultValues=("position", "{0, 82, 0}"))

    cmds.vnnNode(bg, f"/{p2}", setPortDefaultValues=("length", "130"))
    cmds.vnnNode(bg, f"/{p2}", setPortDefaultValues=("width", "130"))
    cmds.vnnNode(bg, f"/{p2}", setPortDefaultValues=("length_segments", "26"))
    cmds.vnnNode(bg, f"/{p2}", setPortDefaultValues=("width_segments", "26"))
    cmds.vnnNode(bg, f"/{p2}", setPortDefaultValues=("position", "{0, 86, 0}"))

    cmds.vnnNode(bg, f"/{sph}", setPortDefaultValues=("radius", "30"))
    cmds.vnnNode(bg, f"/{sph}", setPortDefaultValues=("position", "{0, 36, 0}"))
    cmds.vnnNode(bg, f"/{gnd}", setPortDefaultValues=("length", "360"))
    cmds.vnnNode(bg, f"/{gnd}", setPortDefaultValues=("width", "360"))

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

    connect_fanin(bg, f"/{p1}.plane_mesh", mc1, "geometry", "m0", "Object")
    connect_fanin(bg, f"/{p2}.plane_mesh", mc2, "geometry", "m0", "Object")
    connect_fanin(bg, f"/{sph}.sphere_mesh", col, "geometry", "c0", "Object")
    connect_fanin(bg, f"/{gnd}.plane_mesh", col, "geometry", "c1", "Object")
    connect_fanin(bg, f"/{mc1}.cloth_source", sim, "sources", "s0", "array<Object>")
    connect_fanin(bg, f"/{mc2}.cloth_source", sim, "sources", "s1", "array<Object>")
    connect_fanin(bg, f"/{col}.collider", sim, "colliders", "k0", "Object")
    cmds.vnnConnect(bg, f"/{st}.solver_settings", f"/{sim}.settings")
    cmds.vnnConnect(bg, f"/{sim}.cloth_mesh", f"/{g0}.array")
    cmds.vnnConnect(bg, f"/{sim}.cloth_mesh", f"/{g1}.array")

    s0 = add_shaded(bg, f"/{g0}.value", (0.92, 0.36, 0.32), 0.6)
    s1 = add_shaded(bg, f"/{g1}.value", (0.20, 0.42, 0.72), 0.25)
    sc = add_shaded(bg, f"/{sph}.sphere_mesh", (0.30, 0.32, 0.36), 0.4)
    sg = add_shaded(bg, f"/{gnd}.plane_mesh", (0.24, 0.26, 0.30), 0.2)
    connect_output(bg, s0, "silk")
    connect_output(bg, s1, "denim")
    connect_output(bg, sc, "sphere")
    connect_output(bg, sg, "ground")
    cmds.vnnChangeBracket(bg, "/", close=True)

    return export_browser_graph(
        bg,
        "nedo_multilayer_cloth",
        "Multi-Layer Cloth Presets",
        "Stacked Silk & Denim cloth layers draping over a sphere with self-collision.",
        "CLOTH",
        (232, 92, 82),
        "# NeDO Multi-Layer Cloth Presets\n\nDemonstrates two stacked `make_nedo_cloth` sources using the **Silk** and **Denim** presets draping over a sphere and ground plane with automatic watertight collider detection (`collider_sign_mode = auto`).",
        "Two stacked cloth layers (Silk inner + Denim outer) drape over a sphere and ground.\nTry switching the `preset` dropdowns on `make_nedo_cloth` (Silk, Cotton, Denim, Leather, Flag).",
    )


def build_g02_flag_wind() -> Path:
    bg = new_graph()
    cmds.vnnChangeBracket(bg, "/", open=True)
    pl = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Primitive,create_mesh_plane")[0]
    cmds.vnnNode(bg, f"/{pl}", setPortDefaultValues=("length", "90"))
    cmds.vnnNode(bg, f"/{pl}", setPortDefaultValues=("width", "150"))
    cmds.vnnNode(bg, f"/{pl}", setPortDefaultValues=("length_segments", "16"))
    cmds.vnnNode(bg, f"/{pl}", setPortDefaultValues=("width_segments", "28"))
    cmds.vnnNode(bg, f"/{pl}", setPortDefaultValues=("up_axis", "{0, 0, 1}"))
    cmds.vnnNode(bg, f"/{pl}", setPortDefaultValues=("position", "{75, 110, 0}"))

    # Left mast edge vertices of a 28x16 grid: indices 0, 29, 58, ... (17 rows, stride 29)
    mast_ids = [str(r * 29) for r in range(17)]

    mc = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")[0]
    pin = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_pin_constraint")[0]
    wind = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::Influence,wind_influence")[0]
    turb = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::Influence,turbulence_influence")[0]
    st = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    sim = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]
    g0 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]

    set_material_values(bg, mc, "Flag")
    cmds.vnnNode(bg, f"/{pin}", setPortDefaultValues=("vertex_indices", "{" + ", ".join(mast_ids) + "}"))
    cmds.vnnNode(bg, f"/{wind}", setPortDefaultValues=("wind_speed", "18.0"))
    cmds.vnnNode(bg, f"/{wind}", setPortDefaultValues=("wind_direction", "{1, 0.1, 0.15}"))
    cmds.vnnNode(bg, f"/{turb}", setPortDefaultValues=("turbulence", "8.0"))
    cmds.vnnNode(bg, f"/{turb}", setPortDefaultValues=("frequency", "0.025"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("substeps", "8"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("iterations", "10"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("damping", "1.5"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("enable_self_collision", "0"))

    connect_fanin(bg, f"/{pl}.plane_mesh", mc, "geometry", "m0", "Object")
    connect_fanin(bg, f"/{mc}.cloth_source", sim, "sources", "s0", "array<Object>")
    connect_fanin(bg, f"/{wind}.out_influence", sim, "influences", "i0", "Object")
    connect_fanin(bg, f"/{turb}.out_influence", sim, "influences", "i1", "Object")
    connect_fanin(bg, f"/{pin}.constraint", sim, "constraints", "c0", "array<Object>")
    cmds.vnnConnect(bg, f"/{st}.solver_settings", f"/{sim}.settings")
    cmds.vnnConnect(bg, f"/{sim}.cloth_mesh", f"/{g0}.array")

    s0 = add_shaded(bg, f"/{g0}.value", (0.86, 0.22, 0.18), 0.45)
    connect_output(bg, s0, "flag")
    cmds.vnnChangeBracket(bg, "/", close=True)

    return export_browser_graph(
        bg,
        "nedo_flag_wind",
        "Flag, Pin & Bifrost Wind",
        "Flag preset pinned with nedo_pin_constraint and driven by wind & turbulence.",
        "PIN + WIND",
        (220, 62, 54),
        "# NeDO Flag with Pin Constraint & Native Bifrost Influences\n\nDemonstrates `nedo_pin_constraint` combined with native Bifrost `wind_influence` and `turbulence_influence` running inside CUDA Graph (~90 FPS).",
        "Pinned Flag driven by native Bifrost `wind_influence` + `turbulence_influence` inside CUDA Graph.",
    )


def build_g03_attach_goal_release() -> Path:
    bg = new_graph()
    cmds.vnnChangeBracket(bg, "/", open=True)
    # Static start cloth + procedurally animated goal plane moving along +X, released at frame 30!
    pl_start = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Primitive,create_mesh_plane")[0]
    pl_goal = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Primitive,create_mesh_plane")[0]
    gnd = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Primitive,create_mesh_plane")[0]
    t_node = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Time,time")[0]
    s2v = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Conversion,scalar_to_vector3")[0]
    mul_x = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Math,power")[0]

    # Animate goal_plane X = 3.5 * frame via Core::Math::multiply? Use Core::Math::add / scalar_to_vector3 with time.seconds * 80!
    # Simplest zero-fanin: use time.frame directly as X offset (1 cm/frame -> 60 cm in 60 frames) + Y=90!
    cmds.vnnCompound(bg, "/", removeNode=mul_x)
    cmds.vnnNode(bg, f"/{s2v}", setPortDefaultValues=("y", "90.0"))
    cmds.vnnConnect(bg, f"/{t_node}.frame", f"/{s2v}.x")

    for pn in (pl_start, pl_goal):
        cmds.vnnNode(bg, f"/{pn}", setPortDefaultValues=("length", "85"))
        cmds.vnnNode(bg, f"/{pn}", setPortDefaultValues=("width", "85"))
        cmds.vnnNode(bg, f"/{pn}", setPortDefaultValues=("length_segments", "20"))
        cmds.vnnNode(bg, f"/{pn}", setPortDefaultValues=("width_segments", "20"))
    cmds.vnnNode(bg, f"/{pl_start}", setPortDefaultValues=("position", "{1, 90, 0}"))
    cmds.vnnConnect(bg, f"/{s2v}.vector3", f"/{pl_goal}.position")
    cmds.vnnNode(bg, f"/{gnd}", setPortDefaultValues=("length", "450"))
    cmds.vnnNode(bg, f"/{gnd}", setPortDefaultValues=("width", "450"))

    # Release goal constraint at frame 30 via 1-element array<float> broadcast!
    lt = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Logic,less")[0]
    to_f = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Type_Conversion,to_float")[0]
    rel_arr = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,resize_array")[0]
    cmds.vnnConnect(bg, f"/{t_node}.frame", f"/{lt}.first")
    cmds.vnnNode(bg, f"/{lt}", setPortDataType=("second", "float"))
    cmds.vnnNode(bg, f"/{lt}", setPortDefaultValues=("second", "30.0"))
    cmds.vnnConnect(bg, f"/{lt}.output", f"/{to_f}.from")
    cmds.vnnNode(bg, f"/{rel_arr}", setPortDefaultValues=("new_size", "1"))
    cmds.vnnConnect(bg, f"/{to_f}.float", f"/{rel_arr}.default")

    mc = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")[0]
    att = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_attach_constraint")[0]
    col = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_collider")[0]
    st = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    sim = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]
    g0 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]

    set_material_values(bg, mc, "Silk")
    cmds.vnnNode(bg, f"/{att}", setPortDefaultValues=("binding_mode", "Match Vertex (Goal)"))
    cmds.vnnNode(bg, f"/{att}", setPortDefaultValues=("stiffness", "0.35"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("substeps", "10"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("iterations", "12"))

    cmds.vnnConnect(bg, f"/{pl_goal}.plane_mesh", f"/{att}.target_geometry")
    cmds.vnnConnect(bg, f"/{rel_arr}.resized", f"/{att}.weights")

    connect_fanin(bg, f"/{pl_start}.plane_mesh", mc, "geometry", "m0", "Object")
    connect_fanin(bg, f"/{gnd}.plane_mesh", col, "geometry", "c0", "Object")
    connect_fanin(bg, f"/{mc}.cloth_source", sim, "sources", "s0", "array<Object>")
    connect_fanin(bg, f"/{col}.collider", sim, "colliders", "k0", "Object")
    connect_fanin(bg, f"/{att}.constraint", sim, "constraints", "c0", "array<Object>")
    cmds.vnnConnect(bg, f"/{st}.solver_settings", f"/{sim}.settings")
    cmds.vnnConnect(bg, f"/{sim}.cloth_mesh", f"/{g0}.array")

    s0 = add_shaded(bg, f"/{g0}.value", (0.20, 0.76, 0.62), 0.55)
    sg = add_shaded(bg, f"/{gnd}.plane_mesh", (0.24, 0.26, 0.30), 0.2)
    connect_output(bg, s0, "cloth")
    connect_output(bg, sg, "ground")
    cmds.vnnChangeBracket(bg, "/", close=True)

    return export_browser_graph(
        bg,
        "nedo_attach_goal_release",
        "Attach Goal & Dynamic Release",
        "Match Vertex (Goal) mode tracks an animated mesh, then releases at frame 30.",
        "ATTACH GOAL",
        (52, 194, 158),
        "# NeDO Attach Constraint — Match Vertex (Goal) Release\n\nDemonstrates `nedo_attach_constraint` in **`Match Vertex (Goal)`** mode (Maya nCloth Input Mesh Attract) with animated `weights` releasing the cloth into free physics at frame 30 inside CUDA Graph.",
        "Silk cloth follows the animated goal mesh 1:1 (`Match Vertex (Goal)`), then releases at frame 30 (`weights: 1 -> 0`).",
    )


def build_g04_stitch_knife_slice() -> Path:
    bg = new_graph()
    cmds.vnnChangeBracket(bg, "/", open=True)
    pl_l = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Primitive,create_mesh_plane")[0]
    pl_r = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Primitive,create_mesh_plane")[0]
    knife = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Primitive,create_mesh_cube")[0]
    gnd = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Primitive,create_mesh_plane")[0]
    t_node = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Time,time")[0]
    s2v = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Conversion,scalar_to_vector3")[0]
    cr_y = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Math,change_range")[0]

    # Left & right vertical panels (10x16 segments -> 11x17 = 187 verts each)
    for pn, x_pos in ((pl_l, -27.5), (pl_r, 27.5)):
        cmds.vnnNode(bg, f"/{pn}", setPortDefaultValues=("length", "80"))
        cmds.vnnNode(bg, f"/{pn}", setPortDefaultValues=("width", "55"))
        cmds.vnnNode(bg, f"/{pn}", setPortDefaultValues=("length_segments", "16"))
        cmds.vnnNode(bg, f"/{pn}", setPortDefaultValues=("width_segments", "10"))
        cmds.vnnNode(bg, f"/{pn}", setPortDefaultValues=("up_axis", "{0, 0, 1}"))
        cmds.vnnNode(bg, f"/{pn}", setPortDefaultValues=("position", f"{{{x_pos}, 55, 0}}"))

    # Animated knife descending cleanly from Y=105 down to Y=10 over frames 1..55
    cmds.vnnConnect(bg, f"/{t_node}.frame", f"/{cr_y}.value")
    for pname, pval in (("from_start", "1.0"), ("from_end", "55.0"), ("to_start", "105.0"), ("to_end", "10.0")):
        cmds.vnnNode(bg, f"/{cr_y}", setPortDataType=(pname, "float"))
        cmds.vnnNode(bg, f"/{cr_y}", setPortDefaultValues=(pname, pval))
    cmds.vnnConnect(bg, f"/{cr_y}.result", f"/{s2v}.y")
    cmds.vnnNode(bg, f"/{knife}", setPortDefaultValues=("width", "4"))
    cmds.vnnNode(bg, f"/{knife}", setPortDefaultValues=("height", "16"))
    cmds.vnnNode(bg, f"/{knife}", setPortDefaultValues=("length", "46"))
    cmds.vnnConnect(bg, f"/{s2v}.vector3", f"/{knife}.position")

    cmds.vnnNode(bg, f"/{gnd}", setPortDefaultValues=("length", "300"))
    cmds.vnnNode(bg, f"/{gnd}", setPortDefaultValues=("width", "300"))

    # Pin outer edges + stitch inner center seam (stride=11, 17 rows -> 187 verts per panel)
    nv = 11 * 17
    l_outer = [str(r * 11) for r in range(17)]
    r_outer = [str(r * 11 + 10) for r in range(17)]
    stitch_pairs = []
    for r in range(17):
        stitch_pairs.extend([str(r * 11 + 10), str(nv + r * 11)])

    mc = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")[0]
    col = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_collider")[0]
    pin_l = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_pin_constraint")[0]
    pin_r = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_pin_constraint")[0]
    stitch = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_stitch_constraint")[0]
    st = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    sim = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]
    g0 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]
    g1 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]

    set_material_values(bg, mc, "Cotton")
    cmds.vnnNode(bg, f"/{pin_l}", setPortDefaultValues=("source_index", "0"))
    cmds.vnnNode(bg, f"/{pin_l}", setPortDefaultValues=("vertex_indices", "{" + ", ".join(l_outer) + "}"))
    cmds.vnnNode(bg, f"/{pin_r}", setPortDefaultValues=("source_index", "1"))
    cmds.vnnNode(bg, f"/{pin_r}", setPortDefaultValues=("vertex_indices", "{" + ", ".join(r_outer) + "}"))
    cmds.vnnNode(bg, f"/{stitch}", setPortDefaultValues=("vertex_indices", "{" + ", ".join(stitch_pairs) + "}"))
    cmds.vnnNode(bg, f"/{stitch}", setPortDefaultValues=("stiffness", "180"))
    cmds.vnnNode(bg, f"/{stitch}", setPortDefaultValues=("break_distance", "0.4"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("substeps", "10"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("iterations", "12"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("collision_thickness", "0.5"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("collision_stiffness", "4000"))
    cmds.vnnNode(bg, f"/{g0}", setPortDefaultValues=("index", "0"))
    cmds.vnnNode(bg, f"/{g1}", setPortDefaultValues=("index", "1"))

    connect_fanin(bg, f"/{pl_l}.plane_mesh", mc, "geometry", "m0", "Object")
    connect_fanin(bg, f"/{pl_r}.plane_mesh", mc, "geometry", "m1", "Object")
    connect_fanin(bg, f"/{knife}.cube_mesh", col, "geometry", "c0", "Object")
    connect_fanin(bg, f"/{gnd}.plane_mesh", col, "geometry", "c1", "Object")
    connect_fanin(bg, f"/{mc}.cloth_source", sim, "sources", "s0", "array<Object>")
    connect_fanin(bg, f"/{col}.collider", sim, "colliders", "k0", "Object")
    connect_fanin(bg, f"/{pin_l}.constraint", sim, "constraints", "c0", "array<Object>")
    connect_fanin(bg, f"/{pin_r}.constraint", sim, "constraints", "c1", "array<Object>")
    connect_fanin(bg, f"/{stitch}.constraint", sim, "constraints", "c2", "array<Object>")
    cmds.vnnConnect(bg, f"/{st}.solver_settings", f"/{sim}.settings")
    cmds.vnnConnect(bg, f"/{sim}.cloth_mesh", f"/{g0}.array")
    cmds.vnnConnect(bg, f"/{sim}.cloth_mesh", f"/{g1}.array")

    s0 = add_shaded(bg, f"/{g0}.value", (0.90, 0.35, 0.25), 0.5)
    s1 = add_shaded(bg, f"/{g1}.value", (0.25, 0.65, 0.85), 0.5)
    sk = add_shaded(bg, f"/{knife}.cube_mesh", (0.85, 0.88, 0.92), 0.9)
    sg = add_shaded(bg, f"/{gnd}.plane_mesh", (0.24, 0.26, 0.30), 0.2)
    connect_output(bg, s0, "left")
    connect_output(bg, s1, "right")
    connect_output(bg, sk, "knife")
    connect_output(bg, sg, "ground")
    cmds.vnnChangeBracket(bg, "/", close=True)

    return export_browser_graph(
        bg,
        "nedo_stitch_knife_slice",
        "Breakable Stitch Knife Slice",
        "Animated blade slices cleanly through a breakable nedo_stitch_constraint seam.",
        "STITCH SEAM",
        (230, 120, 48),
        "# NeDO Breakable Stitch Knife Slice\n\nTwo Cotton panels stitched together with `nedo_stitch_constraint` (`break_distance = 0.4 cm`) while a procedurally animated Bifrost blade slices down the seam inside CUDA Graph.",
        "Animated knife slices through the breakable center stitch seam (`break_distance = 0.4 cm`) inside CUDA Graph.",
    )


def build_g05_rest_pose_tailoring() -> Path:
    bg = new_graph()
    cmds.vnnChangeBracket(bg, "/", open=True)
    # Start-frame wide cloth plane (160x160) draping over a sphere, with a 35% SMALLER rest plane (104x104) fed into rest_positions!
    pl_start = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Primitive,create_mesh_plane")[0]
    pl_rest = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Primitive,create_mesh_plane")[0]
    sph = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Primitive,create_mesh_sphere")[0]
    gnd = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Primitive,create_mesh_plane")[0]
    gpp = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Geometry::Properties,get_point_position")[0]
    cof = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::Common,compute_on_frame")[0]

    cmds.vnnNode(bg, f"/{pl_start}", setPortDefaultValues=("length", "150"))
    cmds.vnnNode(bg, f"/{pl_start}", setPortDefaultValues=("width", "150"))
    cmds.vnnNode(bg, f"/{pl_start}", setPortDefaultValues=("length_segments", "24"))
    cmds.vnnNode(bg, f"/{pl_start}", setPortDefaultValues=("width_segments", "24"))
    cmds.vnnNode(bg, f"/{pl_start}", setPortDefaultValues=("position", "{0, 72, 0}"))

    # Same topology (24x24), 40% tighter rest dimensions (90x90) -> shrink-wraps onto the sphere!
    cmds.vnnNode(bg, f"/{pl_rest}", setPortDefaultValues=("length", "90"))
    cmds.vnnNode(bg, f"/{pl_rest}", setPortDefaultValues=("width", "90"))
    cmds.vnnNode(bg, f"/{pl_rest}", setPortDefaultValues=("length_segments", "24"))
    cmds.vnnNode(bg, f"/{pl_rest}", setPortDefaultValues=("width_segments", "24"))
    cmds.vnnNode(bg, f"/{pl_rest}", setPortDefaultValues=("position", "{0, 72, 0}"))

    cmds.vnnNode(bg, f"/{sph}", setPortDefaultValues=("radius", "30"))
    cmds.vnnNode(bg, f"/{sph}", setPortDefaultValues=("position", "{0, 34, 0}"))
    cmds.vnnNode(bg, f"/{gnd}", setPortDefaultValues=("length", "340"))
    cmds.vnnNode(bg, f"/{gnd}", setPortDefaultValues=("width", "340"))
    cmds.vnnNode(bg, f"/{cof}", setPortDefaultValues=("frame_to_pull_on", "1"))

    mc = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")[0]
    col = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_collider")[0]
    st = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    sim = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]
    g0 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]

    set_material_values(bg, mc, "Cotton")
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("substeps", "10"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("iterations", "14"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("damping", "1.5"))

    cmds.vnnConnect(bg, f"/{pl_rest}.plane_mesh", f"/{gpp}.geometry")
    cmds.vnnConnect(bg, f"/{gpp}.point_position", f"/{cof}.value_to_pull")
    cmds.vnnConnect(bg, f"/{cof}.cached_value", f"/{mc}.rest_positions")

    connect_fanin(bg, f"/{pl_start}.plane_mesh", mc, "geometry", "m0", "Object")
    connect_fanin(bg, f"/{sph}.sphere_mesh", col, "geometry", "c0", "Object")
    connect_fanin(bg, f"/{gnd}.plane_mesh", col, "geometry", "c1", "Object")
    connect_fanin(bg, f"/{mc}.cloth_source", sim, "sources", "s0", "array<Object>")
    connect_fanin(bg, f"/{col}.collider", sim, "colliders", "k0", "Object")
    cmds.vnnConnect(bg, f"/{st}.solver_settings", f"/{sim}.settings")
    cmds.vnnConnect(bg, f"/{sim}.cloth_mesh", f"/{g0}.array")

    s0 = add_shaded(bg, f"/{g0}.value", (0.62, 0.28, 0.78), 0.55)
    sc = add_shaded(bg, f"/{sph}.sphere_mesh", (0.30, 0.32, 0.36), 0.4)
    sg = add_shaded(bg, f"/{gnd}.plane_mesh", (0.24, 0.26, 0.30), 0.2)
    connect_output(bg, s0, "cloth")
    connect_output(bg, sc, "sphere")
    connect_output(bg, sg, "ground")
    cmds.vnnChangeBracket(bg, "/", close=True)

    return export_browser_graph(
        bg,
        "nedo_rest_pose_tailoring",
        "Rest-Pose Shrink & Tailoring",
        "Separate rest_positions (40% tighter) shrinks cloth snugly onto the form.",
        "REST POSE",
        (158, 72, 200),
        "# NeDO Rest-Pose Tailoring (`rest_positions`)\n\nShows how to decouple a cloth's start-frame mesh (`150×150 cm`) from its undeformed rest state (`90×90 cm` via `rest_positions` cached on frame 1) to shrink-fit or tailor garments cleanly with zero initial intersections.",
        "Start mesh is 150x150 cm while `rest_positions` is 90x90 cm -> fabric shrinks & cinches tightly onto the sphere!",
    )


def build_g06_weight_maps() -> Path:
    bg = new_graph()
    cmds.vnnChangeBracket(bg, "/", open=True)
    pl = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Primitive,create_mesh_plane")[0]
    cmds.vnnNode(bg, f"/{pl}", setPortDefaultValues=("length", "130"))
    cmds.vnnNode(bg, f"/{pl}", setPortDefaultValues=("width", "75"))
    cmds.vnnNode(bg, f"/{pl}", setPortDefaultValues=("length_segments", "24"))
    cmds.vnnNode(bg, f"/{pl}", setPortDefaultValues=("width_segments", "14"))
    cmds.vnnNode(bg, f"/{pl}", setPortDefaultValues=("up_axis", "{0, 0, 1}"))
    cmds.vnnNode(bg, f"/{pl}", setPortDefaultValues=("position", "{0, 85, 0}"))

    # 15 cols x 25 rows -> top row is last 15 vertices
    top_ids = [str(24 * 15 + c) for c in range(15)]
    bend_w, stretch_w, mass_w = [], [], []
    for r in range(25):
        t = r / 24.0
        stiff_top = 1.0 if t > 0.65 else 0.0
        for _c in range(15):
            stretch_w.append(f"{1.0 + 4.0 * stiff_top:.2f}")
            bend_w.append(f"{0.3 + 25.0 * stiff_top:.2f}")
            mass_w.append("2.5" if t < 0.1 else "1.0")

    mc = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")[0]
    pin = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_pin_constraint")[0]
    wind = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::Influence,wind_influence")[0]
    st = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    sim = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]
    g0 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]

    cmds.vnnNode(bg, f"/{mc}", setPortDefaultValues=("mass_density", "0.18"))
    cmds.vnnNode(bg, f"/{mc}", setPortDefaultValues=("stretch_stiffness", "15.0"))
    cmds.vnnNode(bg, f"/{mc}", setPortDefaultValues=("bend_stiffness", "0.002"))
    cmds.vnnNode(bg, f"/{mc}", setPortDefaultValues=("stretch_weights", "{" + ", ".join(stretch_w) + "}"))
    cmds.vnnNode(bg, f"/{mc}", setPortDefaultValues=("bend_weights", "{" + ", ".join(bend_w) + "}"))
    cmds.vnnNode(bg, f"/{mc}", setPortDefaultValues=("mass_weights", "{" + ", ".join(mass_w) + "}"))
    cmds.vnnNode(bg, f"/{pin}", setPortDefaultValues=("vertex_indices", "{" + ", ".join(top_ids) + "}"))
    cmds.vnnNode(bg, f"/{wind}", setPortDefaultValues=("wind_speed", "14.0"))
    cmds.vnnNode(bg, f"/{wind}", setPortDefaultValues=("wind_direction", "{0.15, 0, 1}"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("substeps", "8"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("iterations", "10"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("damping", "1.0"))

    connect_fanin(bg, f"/{pl}.plane_mesh", mc, "geometry", "m0", "Object")
    connect_fanin(bg, f"/{mc}.cloth_source", sim, "sources", "s0", "array<Object>")
    connect_fanin(bg, f"/{wind}.out_influence", sim, "influences", "i0", "Object")
    connect_fanin(bg, f"/{pin}.constraint", sim, "constraints", "c0", "array<Object>")
    cmds.vnnConnect(bg, f"/{st}.solver_settings", f"/{sim}.settings")
    cmds.vnnConnect(bg, f"/{sim}.cloth_mesh", f"/{g0}.array")

    s0 = add_shaded(bg, f"/{g0}.value", (0.82, 0.58, 0.20), 0.5)
    connect_output(bg, s0, "banner")
    cmds.vnnChangeBracket(bg, "/", close=True)

    return export_browser_graph(
        bg,
        "nedo_painted_weight_maps",
        "Per-Vertex Weight Maps",
        "Stiff upper armor plate + flowing silk lower hem via Weight Maps.",
        "WEIGHT MAPS",
        (210, 148, 52),
        "# NeDO Per-Vertex Weight Maps\n\nDemonstrates `stretch_weights`, `bend_weights`, and `mass_weights` on `make_nedo_cloth` (rigid top 35% plate vs soft flowing lower fabric with a 2.5× weighted hem). You can also right-click `geometry` → `vary_source_property` to drive these from any Bifrost `ScalarField`.",
        "Per-vertex `stretch_weights`, `bend_weights`, and `mass_weights` blend a stiff upper plate into a soft silk hem.",
    )


def build_g07_softbody_presets() -> Path:
    bg = new_graph()
    cmds.vnnChangeBracket(bg, "/", open=True)
    t1 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Primitive,create_mesh_torus")[0]
    t2 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Primitive,create_mesh_torus")[0]
    t3 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Primitive,create_mesh_torus")[0]
    gnd = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Primitive,create_mesh_plane")[0]

    for tn, pos in ((t1, "{-36, 70, 0}"), (t2, "{0, 92, 0}"), (t3, "{36, 114, 0}")):
        cmds.vnnNode(bg, f"/{tn}", setPortDefaultValues=("major_radius", "16"))
        cmds.vnnNode(bg, f"/{tn}", setPortDefaultValues=("minor_radius", "6.5"))
        cmds.vnnNode(bg, f"/{tn}", setPortDefaultValues=("major_segments", "18"))
        cmds.vnnNode(bg, f"/{tn}", setPortDefaultValues=("minor_segments", "12"))
        cmds.vnnNode(bg, f"/{tn}", setPortDefaultValues=("position", pos))
    cmds.vnnNode(bg, f"/{gnd}", setPortDefaultValues=("length", "340"))
    cmds.vnnNode(bg, f"/{gnd}", setPortDefaultValues=("width", "340"))

    tet1 = add_frame1_tet(bg, f"/{t1}.torus_mesh", "fTetWild", 0.11)
    tet2 = add_frame1_tet(bg, f"/{t2}.torus_mesh", "fTetWild", 0.11)
    tet3 = add_frame1_tet(bg, f"/{t3}.torus_mesh", "fTetWild", 0.11)

    mt1 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_tet")[0]
    mt2 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_tet")[0]
    mt3 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_tet")[0]
    col = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_collider")[0]
    st = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    sim = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]
    g0 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]
    g1 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]
    g2 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]

    set_material_values(bg, mt1, "Jelly")
    set_material_values(bg, mt2, "Soft Rubber")
    set_material_values(bg, mt3, "Firm Rubber")
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("substeps", "10"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("iterations", "12"))
    cmds.vnnNode(bg, f"/{g0}", setPortDefaultValues=("index", "0"))
    cmds.vnnNode(bg, f"/{g1}", setPortDefaultValues=("index", "1"))
    cmds.vnnNode(bg, f"/{g2}", setPortDefaultValues=("index", "2"))

    connect_fanin(bg, tet1, mt1, "geometry", "m0", "Object")
    connect_fanin(bg, tet2, mt2, "geometry", "m0", "Object")
    connect_fanin(bg, tet3, mt3, "geometry", "m0", "Object")
    connect_fanin(bg, f"/{gnd}.plane_mesh", col, "geometry", "c0", "Object")
    connect_fanin(bg, f"/{mt1}.tet_source", sim, "sources", "s0", "array<Object>")
    connect_fanin(bg, f"/{mt2}.tet_source", sim, "sources", "s1", "array<Object>")
    connect_fanin(bg, f"/{mt3}.tet_source", sim, "sources", "s2", "array<Object>")
    connect_fanin(bg, f"/{col}.collider", sim, "colliders", "k0", "Object")
    cmds.vnnConnect(bg, f"/{st}.solver_settings", f"/{sim}.settings")
    cmds.vnnConnect(bg, f"/{sim}.tet_mesh", f"/{g0}.array")
    cmds.vnnConnect(bg, f"/{sim}.tet_mesh", f"/{g1}.array")
    cmds.vnnConnect(bg, f"/{sim}.tet_mesh", f"/{g2}.array")

    s0 = add_shaded(bg, f"/{g0}.value", (0.95, 0.30, 0.55), 0.85)
    s1 = add_shaded(bg, f"/{g1}.value", (0.20, 0.78, 0.45), 0.6)
    s2 = add_shaded(bg, f"/{g2}.value", (0.25, 0.48, 0.90), 0.5)
    sg = add_shaded(bg, f"/{gnd}.plane_mesh", (0.24, 0.26, 0.30), 0.2)
    connect_output(bg, s0, "jelly")
    connect_output(bg, s1, "soft_rubber")
    connect_output(bg, s2, "firm_rubber")
    connect_output(bg, sg, "ground")
    cmds.vnnChangeBracket(bg, "/", close=True)

    return export_browser_graph(
        bg,
        "nedo_softbody_presets",
        "Soft-Body Tet Presets",
        "Frame-1 fTetWild tori with Jelly, Soft Rubber, and Firm Rubber presets.",
        "SOFT BODY",
        (56, 198, 118),
        "# NeDO Volumetric Soft-Body Presets\n\nConverts 3 Bifrost tori into tetrahedral meshes **once on frame 1** (`tetrahedralize_mesh` + `compute_on_frame`) and simulates them with independent `Jelly`, `Soft Rubber`, and `Firm Rubber` presets.",
        "`tetrahedralize_mesh` runs ONCE on frame 1 via `compute_on_frame` (0.0 ms/f after!).",
    )


def build_g08_tet_cannon() -> Path:
    bg = new_graph()
    cmds.vnnChangeBracket(bg, "/", open=True)
    proto = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Primitive,create_mesh_torus")[0]
    wall = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Primitive,create_mesh_cube")[0]
    gnd = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Primitive,create_mesh_plane")[0]

    cmds.vnnNode(bg, f"/{proto}", setPortDefaultValues=("major_radius", "14"))
    cmds.vnnNode(bg, f"/{proto}", setPortDefaultValues=("minor_radius", "5.5"))
    cmds.vnnNode(bg, f"/{proto}", setPortDefaultValues=("major_segments", "18"))
    cmds.vnnNode(bg, f"/{proto}", setPortDefaultValues=("minor_segments", "12"))
    cmds.vnnNode(bg, f"/{proto}", setPortDefaultValues=("position", "{-110, 62, 0}"))

    cmds.vnnNode(bg, f"/{wall}", setPortDefaultValues=("width", "14"))
    cmds.vnnNode(bg, f"/{wall}", setPortDefaultValues=("height", "140"))
    cmds.vnnNode(bg, f"/{wall}", setPortDefaultValues=("length", "180"))
    cmds.vnnNode(bg, f"/{wall}", setPortDefaultValues=("position", "{85, 70, 0}"))
    cmds.vnnNode(bg, f"/{gnd}", setPortDefaultValues=("length", "450"))
    cmds.vnnNode(bg, f"/{gnd}", setPortDefaultValues=("width", "450"))

    tet_once = add_frame1_tet(bg, f"/{proto}.torus_mesh", "fTetWild", 0.11)
    col = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_collider")[0]
    st = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    sim = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]
    merge = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Common,merge_geometry")[0]

    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("substeps", "10"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("iterations", "12"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("damping", "0.25"))

    shots = [
        (1, "Soft Rubber", "{430, 125, -20}"),
        (14, "Jelly", "{410, 145, 18}"),
        (28, "Firm Rubber", "{450, 115, -12}"),
        (42, "Soft Rubber", "{425, 138, 24}"),
        (56, "Jelly", "{440, 120, -24}"),
        (70, "Firm Rubber", "{435, 135, 8}"),
    ]
    for si, (sf, preset, vel) in enumerate(shots):
        mt = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_tet")[0]
        set_material_values(bg, mt, preset)
        cmds.vnnNode(bg, f"/{mt}", setPortDefaultValues=("start_frame", str(sf)))
        cmds.vnnNode(bg, f"/{mt}", setPortDefaultValues=("initial_velocity", vel))
        connect_fanin(bg, tet_once, mt, "geometry", "m0", "Object")
        connect_fanin(bg, f"/{mt}.tet_source", sim, "sources", f"s{si}", "array<Object>")

    connect_fanin(bg, f"/{wall}.cube_mesh", col, "geometry", "c0", "Object")
    connect_fanin(bg, f"/{gnd}.plane_mesh", col, "geometry", "c1", "Object")
    connect_fanin(bg, f"/{col}.collider", sim, "colliders", "k0", "Object")
    cmds.vnnConnect(bg, f"/{st}.solver_settings", f"/{sim}.settings")
    cmds.vnnConnect(bg, f"/{sim}.tet_mesh", f"/{merge}.geometry")

    st_sh = add_shaded(bg, f"/{merge}.merged", (0.94, 0.42, 0.16), 0.7)
    sw_sh = add_shaded(bg, f"/{wall}.cube_mesh", (0.30, 0.32, 0.36), 0.3)
    sg_sh = add_shaded(bg, f"/{gnd}.plane_mesh", (0.24, 0.26, 0.30), 0.2)
    connect_output(bg, st_sh, "tori")
    connect_output(bg, sw_sh, "wall")
    connect_output(bg, sg_sh, "ground")
    cmds.vnnChangeBracket(bg, "/", close=True)

    return export_browser_graph(
        bg,
        "nedo_tet_cannon",
        "Tet Cannon (Initial Velocity)",
        "1 frame-1 tet torus fired in 6 staggered shots into an impact wall.",
        "VELOCITY",
        (240, 108, 42),
        "# NeDO Tet Cannon (`start_frame` + `initial_velocity`)\n\nTetrahedralizes **one** torus on frame 1 and fires 6 staggered soft-body shots (`start_frame = 1..70`, mixed `Jelly`/`Soft`/`Firm Rubber` presets) with `initial_velocity` into a wall.",
        "All 6 staggered shots share ONE frame-1 `tetrahedralize_mesh` and launch via `start_frame` + `initial_velocity`.",
    )


def build_g09_hybrid_cloth_and_tet() -> Path:
    bg = new_graph()
    cmds.vnnChangeBracket(bg, "/", open=True)
    net = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Primitive,create_mesh_plane")[0]
    b1 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Primitive,create_mesh_sphere")[0]
    b2 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Primitive,create_mesh_sphere")[0]
    gnd = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Primitive,create_mesh_plane")[0]

    cmds.vnnNode(bg, f"/{net}", setPortDefaultValues=("length", "120"))
    cmds.vnnNode(bg, f"/{net}", setPortDefaultValues=("width", "120"))
    cmds.vnnNode(bg, f"/{net}", setPortDefaultValues=("length_segments", "22"))
    cmds.vnnNode(bg, f"/{net}", setPortDefaultValues=("width_segments", "22"))
    cmds.vnnNode(bg, f"/{net}", setPortDefaultValues=("position", "{0, 65, 0}"))

    cmds.vnnNode(bg, f"/{b1}", setPortDefaultValues=("radius", "14"))
    cmds.vnnNode(bg, f"/{b1}", setPortDefaultValues=("position", "{-10, 110, 0}"))
    cmds.vnnNode(bg, f"/{b2}", setPortDefaultValues=("radius", "14"))
    cmds.vnnNode(bg, f"/{b2}", setPortDefaultValues=("position", "{10, 125, 0}"))
    cmds.vnnNode(bg, f"/{gnd}", setPortDefaultValues=("length", "340"))
    cmds.vnnNode(bg, f"/{gnd}", setPortDefaultValues=("width", "340"))

    # Border pin indices of a 22x22 grid (23x23 verts)
    border_ids = [
        str(r * 23 + c)
        for r in range(23)
        for c in range(23)
        if r in (0, 22) or c in (0, 22)
    ]

    tet1 = add_frame1_tet(bg, f"/{b1}.sphere_mesh", "fTetWild", 0.13)
    tet2 = add_frame1_tet(bg, f"/{b2}.sphere_mesh", "fTetWild", 0.13)

    mc = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")[0]
    mt1 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_tet")[0]
    mt2 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_tet")[0]
    pin = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_pin_constraint")[0]
    col = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_collider")[0]
    st = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    sim = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]
    gc = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]
    gt0 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]
    gt1 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]

    set_material_values(bg, mc, "Cotton")
    cmds.vnnNode(bg, f"/{mc}", setPortDefaultValues=("enable_tearing", "1"))
    cmds.vnnNode(bg, f"/{mc}", setPortDefaultValues=("tear_stretch", "1.45"))
    set_material_values(bg, mt1, "Soft Rubber")
    set_material_values(bg, mt2, "Iron")
    cmds.vnnNode(bg, f"/{mt2}", setPortDefaultValues=("start_frame", "45"))
    cmds.vnnNode(bg, f"/{pin}", setPortDefaultValues=("vertex_indices", "{" + ", ".join(border_ids) + "}"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("substeps", "10"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("iterations", "12"))
    cmds.vnnNode(bg, f"/{gc}", setPortDefaultValues=("index", "0"))
    cmds.vnnNode(bg, f"/{gt0}", setPortDefaultValues=("index", "0"))
    cmds.vnnNode(bg, f"/{gt1}", setPortDefaultValues=("index", "1"))

    connect_fanin(bg, f"/{net}.plane_mesh", mc, "geometry", "m0", "Object")
    connect_fanin(bg, tet1, mt1, "geometry", "m0", "Object")
    connect_fanin(bg, tet2, mt2, "geometry", "m0", "Object")
    connect_fanin(bg, f"/{gnd}.plane_mesh", col, "geometry", "c0", "Object")
    connect_fanin(bg, f"/{mc}.cloth_source", sim, "sources", "s0", "array<Object>")
    connect_fanin(bg, f"/{mt1}.tet_source", sim, "sources", "s1", "array<Object>")
    connect_fanin(bg, f"/{mt2}.tet_source", sim, "sources", "s2", "array<Object>")
    connect_fanin(bg, f"/{col}.collider", sim, "colliders", "k0", "Object")
    connect_fanin(bg, f"/{pin}.constraint", sim, "constraints", "c0", "array<Object>")
    cmds.vnnConnect(bg, f"/{st}.solver_settings", f"/{sim}.settings")
    cmds.vnnConnect(bg, f"/{sim}.cloth_mesh", f"/{gc}.array")
    cmds.vnnConnect(bg, f"/{sim}.tet_mesh", f"/{gt0}.array")
    cmds.vnnConnect(bg, f"/{sim}.tet_mesh", f"/{gt1}.array")

    sc = add_shaded(bg, f"/{gc}.value", (0.20, 0.72, 0.68), 0.5)
    sb1 = add_shaded(bg, f"/{gt0}.value", (0.95, 0.65, 0.18), 0.65)
    sb2 = add_shaded(bg, f"/{gt1}.value", (0.38, 0.40, 0.46), 0.9)
    sg = add_shaded(bg, f"/{gnd}.plane_mesh", (0.24, 0.26, 0.30), 0.2)
    connect_output(bg, sc, "net")
    connect_output(bg, sb1, "soft_ball")
    connect_output(bg, sb2, "iron_ball")
    connect_output(bg, sg, "ground")
    cmds.vnnChangeBracket(bg, "/", close=True)

    return export_browser_graph(
        bg,
        "nedo_hybrid_cloth_and_tet",
        "Hybrid Cloth + Tet & Tearing",
        "Coupled cloth net catches Soft Rubber, then deferred Iron ball rips through.",
        "HYBRID + TEAR",
        (42, 184, 212),
        "# NeDO Hybrid Cloth + Soft/Rigid Tet & Dynamic Tearing\n\nSimulates a tearable Cotton cloth net (`enable_tearing = true`) coupled two-way with a `Soft Rubber` ball (frame 1) and a deferred heavy `Iron` ball (`start_frame = 45`) in ONE unified NeDO solver.",
        "Unified `cloth + tet` solver: Soft Rubber bounces on the net, then heavy Iron (`start_frame = 45`) rips through!",
    )


def build_g10_rigid_shatter_glue() -> Path:
    bg = new_graph()
    cmds.vnnChangeBracket(bg, "/", open=True)
    # Watertight ground slab (create_mesh_cube) + watertight sphere so auto selects exact volumetric ray_parity!
    gnd = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Primitive,create_mesh_cube")[0]
    ball = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Primitive,create_mesh_sphere")[0]
    t_node = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Time,time")[0]
    cr_z = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Math,change_range")[0]
    s2v = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Conversion,scalar_to_vector3")[0]

    # Animate wrecking ball Z = 55 -> -95 over frames 1..34 -> smashes DEAD CENTER through the pyramid wall!
    cmds.vnnConnect(bg, f"/{t_node}.frame", f"/{cr_z}.value")
    for pname, pval in (("from_start", "1.0"), ("from_end", "34.0"), ("to_start", "55.0"), ("to_end", "-95.0")):
        cmds.vnnNode(bg, f"/{cr_z}", setPortDataType=(pname, "float"))
        cmds.vnnNode(bg, f"/{cr_z}", setPortDefaultValues=(pname, pval))
    cmds.vnnNode(bg, f"/{s2v}", setPortDefaultValues=("y", "24.0"))
    cmds.vnnConnect(bg, f"/{cr_z}.result", f"/{s2v}.z")
    cmds.vnnNode(bg, f"/{ball}", setPortDefaultValues=("radius", "22"))
    cmds.vnnConnect(bg, f"/{s2v}.vector3", f"/{ball}.position")
    cmds.vnnNode(bg, f"/{gnd}", setPortDefaultValues=("width", "600"))
    cmds.vnnNode(bg, f"/{gnd}", setPortDefaultValues=("height", "60"))
    cmds.vnnNode(bg, f"/{gnd}", setPortDefaultValues=("length", "600"))
    cmds.vnnNode(bg, f"/{gnd}", setPortDefaultValues=("position", "{0, -30, 0}"))

    mt = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_tet")[0]
    col = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_collider")[0]
    st = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    sim = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]
    merge = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Common,merge_geometry")[0]

    cmds.vnnNode(bg, f"/{mt}", setPortDefaultValues=("mass_density", "120.0"))
    cmds.vnnNode(bg, f"/{mt}", setPortDefaultValues=("stiffness", "35000.0"))
    cmds.vnnNode(bg, f"/{mt}", setPortDefaultValues=("volume_preservation", "0.40"))
    cmds.vnnNode(bg, f"/{mt}", setPortDefaultValues=("friction", "0.05"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("substeps", "12"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("iterations", "14"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("damping", "0.02"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("collision_thickness", "0.6"))
    cmds.vnnNode(bg, f"/{st}", setPortDefaultValues=("collision_stiffness", "12000.0"))

    bw, bh, bd = 18.0, 12.0, 12.0
    layout = [
        (-bw - 3.0, 0), (0.0, 0), (bw + 3.0, 0),
        (-(bw + 3.0) * 0.5, 1), ((bw + 3.0) * 0.5, 1),
        (0.0, 2),
    ]
    for idx, (cx, row) in enumerate(layout):
        cb = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Modeling::Primitive,create_mesh_cube")[0]
        cy = (row + 0.5) * (bh + 3.5) + 3.5
        cmds.vnnNode(bg, f"/{cb}", setPortDefaultValues=("width", str(bw)))
        cmds.vnnNode(bg, f"/{cb}", setPortDefaultValues=("height", str(bh)))
        cmds.vnnNode(bg, f"/{cb}", setPortDefaultValues=("length", str(bd)))
        cmds.vnnNode(bg, f"/{cb}", setPortDefaultValues=("position", f"{{{cx}, {cy}, 0}}"))
        tet_out = add_frame1_tet(bg, f"/{cb}.cube_mesh", "VoxelCage", voxel=5.0)
        connect_fanin(bg, tet_out, mt, "geometry", f"m{idx}", "Object")

    for gi, (a, b) in enumerate([(0, 1), (1, 2), (0, 3), (1, 3), (1, 4), (2, 4), (3, 4), (3, 5), (4, 5)]):
        gl = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_glue_constraint")[0]
        cmds.vnnNode(bg, f"/{gl}", setPortDefaultValues=("target_domain", "tet"))
        cmds.vnnNode(bg, f"/{gl}", setPortDefaultValues=("source_index_a", str(a)))
        cmds.vnnNode(bg, f"/{gl}", setPortDefaultValues=("source_index_b", str(b)))
        cmds.vnnNode(bg, f"/{gl}", setPortDefaultValues=("glue_radius", "4.0"))
        cmds.vnnNode(bg, f"/{gl}", setPortDefaultValues=("stiffness", "250"))
        cmds.vnnNode(bg, f"/{gl}", setPortDefaultValues=("break_distance", "0.30"))
        connect_fanin(bg, f"/{gl}.constraint", sim, "constraints", f"g{gi}", "array<Object>")

    connect_fanin(bg, f"/{ball}.sphere_mesh", col, "geometry", "c0", "Object")
    connect_fanin(bg, f"/{gnd}.cube_mesh", col, "geometry", "c1", "Object")
    connect_fanin(bg, f"/{mt}.tet_source", sim, "sources", "s0", "array<Object>")
    connect_fanin(bg, f"/{col}.collider", sim, "colliders", "k0", "Object")
    cmds.vnnConnect(bg, f"/{st}.solver_settings", f"/{sim}.settings")
    cmds.vnnConnect(bg, f"/{sim}.tet_mesh", f"/{merge}.geometry")

    sb = add_shaded(bg, f"/{merge}.merged", (0.76, 0.36, 0.24), 0.45)
    sw = add_shaded(bg, f"/{ball}.sphere_mesh", (0.20, 0.22, 0.26), 0.85)
    sg = add_shaded(bg, f"/{gnd}.cube_mesh", (0.24, 0.26, 0.30), 0.2)
    connect_output(bg, sb, "bricks")
    connect_output(bg, sw, "ball")
    connect_output(bg, sg, "ground")
    cmds.vnnChangeBracket(bg, "/", close=True)

    return export_browser_graph(
        bg,
        "nedo_rigid_shatter_glue",
        "Glued Rigid Wall Shatter",
        "6 VoxelCage Plastic bricks glued with nedo_glue_constraint & smashed.",
        "GLUE SHATTER",
        (194, 92, 62),
        "# NeDO Glued Rigid Wall Shatter (`nedo_glue_constraint`)\n\nSix `Plastic` tetrahedral bricks (`VoxelCage` mode on frame 1) welded with breakable `nedo_glue_constraint` bonds (`glue_radius = 3 cm`, `break_distance = 1.5 cm`) and shattered by a procedurally animated wrecking ball.",
        "Six `Plastic` bricks glued with `nedo_glue_constraint` (`break_distance = 1.5 cm`) shatter on impact!",
    )


BUILDERS = [
    build_g01_multilayer_cloth,
    build_g02_flag_wind,
    build_g03_attach_goal_release,
    build_g04_stitch_knife_slice,
    build_g05_rest_pose_tailoring,
    build_g06_weight_maps,
    build_g07_softbody_presets,
    build_g08_tet_cannon,
    build_g09_hybrid_cloth_and_tet,
    build_g10_rigid_shatter_glue,
]


def main() -> None:
    for fn in BUILDERS:
        t0 = time.perf_counter()
        p = fn()
        dt = (time.perf_counter() - t0) * 1000.0
        print(f"[BROWSER] {p.parent.name:<30} ({p.stat().st_size / 1024:5.1f} KB, {dt:5.1f} ms)", flush=True)
    print(f"Generated {len(BUILDERS)} Bifrost Browser graphs under {GRAPHS_DIR}", flush=True)


if __name__ == "__main__":
    main()
