r"""Build the 4 new v1.3.0 showcase demo scenes for NeDO for Maya Bifrost.

Run with mayapy:
    $env:MAYA_MODULE_PATH = "C:\PIPELINE_local\ThirdParty\Maya\Bifrost\Maya2027\3.3.0.16;C:\Users\markus.pchalek\Documents\maya\modules"
    & "C:\Program Files\Autodesk\Maya2027\bin\mayapy.exe" scripts/build_v130_demos.py
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_demo_suite as bds  # noqa: E402
import maya.cmds as cmds  # noqa: E402

SCENES_DIR = ROOT / "scenes"


def _fan_in(bg: str, dst_node: str, port_group: str, sub_name: str, src: str, sub_type: str = "Object") -> None:
    cmds.vnnNode(bg, f"/{dst_node}", createInputPort=(f"{port_group}.{sub_name}", sub_type))
    cmds.vnnConnect(bg, src, f"/{dst_node}.{port_group}.{sub_name}")


def _new_scene(end_frame: int = 120) -> None:
    cmds.file(new=True, force=True)
    cmds.currentUnit(time="film")  # 24 fps
    cmds.playbackOptions(minTime=1, maxTime=end_frame, animationStartTime=1, animationEndTime=end_frame, playbackSpeed=0, maxPlaybackSpeed=1)
    cmds.currentTime(1)
    cmds.group(empty=True, name="inputs_grp")
    cmds.group(empty=True, name="colliders_grp")
    cmds.group(empty=True, name="sim_grp")


def _make_bg(name: str = "nedo_sim") -> tuple[str, str]:
    tr = cmds.createNode("transform", name=name, parent="sim_grp")
    bg = cmds.createNode("bifrostGraphShape", name=f"{name}Shape", parent=tr)
    cmds.sets(bg, edit=True, forceElement="initialShadingGroup")
    return tr, bg


def _add_shading(bg: str, sim_port: str, rgb: tuple[float, float, float], suffix: str, roughness: float = 0.35, metalness: float = 0.0) -> str:
    """Create update_mesh_normals -> assign_material (standard_surface_mat) and return assigned port."""
    norm = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Geometry::Mesh,update_mesh_normals")[0]
    mat = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Rendering::Materials,standard_surface_mat")[0]
    asgn = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Rendering::Materials,assign_material")[0]
    cmds.vnnNode(bg, f"/{mat}", setPortDefaultValues=("base_color", f"{{{rgb[0]}, {rgb[1]}, {rgb[2]}}}"))
    cmds.vnnNode(bg, f"/{mat}", setPortDefaultValues=("specular_roughness", str(roughness)))
    cmds.vnnNode(bg, f"/{mat}", setPortDefaultValues=("metalness", str(metalness)))
    cmds.vnnConnect(bg, sim_port, f"/{norm}.mesh")
    cmds.vnnConnect(bg, f"/{norm}.out_mesh", f"/{asgn}.geometry")
    cmds.vnnConnect(bg, f"/{mat}.standard_surface", f"/{asgn}.surface_material")
    return f"/{asgn}.out_geometry"


def _add_terminal_and_output(bg: str, proxy_ports: list[str], diag_port: str) -> None:
    term = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Graph,terminal")[0]
    for idx, p in enumerate(proxy_ports):
        _fan_in(bg, term, "proxy", f"p{idx}", p, "Object")
        cmds.vnnCompound(bg, "/", createOutputPort=(f"out_geo_{idx}", "Object"))
        cmds.vnnConnect(bg, p, f"/output.out_geo_{idx}")
    _fan_in(bg, term, "diagnostic", "d0", diag_port, "array<Object>")


def _connect_mesh(bg: str, maya_mesh: str, port_name: str) -> str:
    shape = cmds.listRelatives(maya_mesh, shapes=True, fullPath=True)[0]
    cmds.vnnCompound(bg, "/", createInputPort=(port_name, "Object"))
    cmds.connectAttr(f"{shape}.worldMesh[0]", f"{bg}.{port_name}")
    cmds.setAttr(f"{maya_mesh}.visibility", 0)
    return f"/input.{port_name}"


def _connect_collider_mesh(bg: str, maya_mesh: str, port_name: str, visible: bool = True) -> str:
    shape = cmds.listRelatives(maya_mesh, shapes=True, fullPath=True)[0]
    cmds.vnnCompound(bg, "/", createInputPort=(port_name, "Object"))
    cmds.connectAttr(f"{shape}.worldMesh[0]", f"{bg}.{port_name}")
    cmds.setAttr(f"{maya_mesh}.visibility", 1 if visible else 0)
    return f"/input.{port_name}"


def _frame_camera(pos: tuple[float, float, float], target: tuple[float, float, float]) -> None:
    cmds.setAttr("persp.translate", *pos)
    dx, dy, dz = target[0] - pos[0], target[1] - pos[1], target[2] - pos[2]
    horiz = math.hypot(dx, dz)
    pitch = math.degrees(math.atan2(dy, max(horiz, 1e-6)))
    yaw = math.degrees(math.atan2(dx, dz)) + 180.0
    cmds.setAttr("persp.rotate", pitch, yaw, 0.0)


def _save_and_annotate(ma_path: Path, title: str, overview: str, prep: str = "") -> None:
    cmds.file(rename=str(ma_path))
    cmds.file(save=True, type="mayaAscii", force=True)
    bds.annotate_scene_graph(ma_path, title, overview, prep)
    print(f"Saved {ma_path.name}")


# ---------------------------------------------------------------------------
# Demo 18: Pressure Balloon & Internal Struts
# ---------------------------------------------------------------------------
def build_demo_18() -> Path:
    _new_scene(120)
    # Left balloon (pressure) and right squishy ball (struts)
    ball_p = cmds.polySphere(name="balloon_pressure", radius=16, subdivisionsX=20, subdivisionsY=16)[0]
    cmds.move(-26, 48, 0, ball_p)
    cmds.makeIdentity(ball_p, apply=True, translate=True, rotate=True, scale=True)
    cmds.parent(ball_p, "inputs_grp")

    ball_s = cmds.polySphere(name="ball_struts", radius=16, subdivisionsX=20, subdivisionsY=16)[0]
    cmds.move(26, 48, 0, ball_s)
    cmds.makeIdentity(ball_s, apply=True, translate=True, rotate=True, scale=True)
    cmds.parent(ball_s, "inputs_grp")

    floor = cmds.polyCube(name="floor_collider", width=180, height=4, depth=140)[0]
    cmds.move(0, -2, 0, floor)
    cmds.makeIdentity(floor, apply=True, translate=True)
    cmds.parent(floor, "colliders_grp")

    wedge = cmds.polyCube(name="center_bar", width=140, height=8, depth=10)[0]
    cmds.move(0, 12, 0, wedge)
    cmds.rotate(0, 0, 0, wedge)
    cmds.makeIdentity(wedge, apply=True, translate=True, rotate=True)
    cmds.parent(wedge, "colliders_grp")

    _, bg = _make_bg("nedo_pressure_struts")
    p_in = _connect_mesh(bg, ball_p, "balloon_geo")
    s_in = _connect_mesh(bg, ball_s, "struts_geo")
    f_in = _connect_collider_mesh(bg, floor, "floor_geo", True)
    w_in = _connect_collider_mesh(bg, wedge, "bar_geo", True)

    cloth_p = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")[0]
    _fan_in(bg, cloth_p, "geometry", "g0", p_in, "Object")
    cmds.vnnNode(bg, f"/{cloth_p}", setPortDefaultValues=("mass_density", "0.18"))
    cmds.vnnNode(bg, f"/{cloth_p}", setPortDefaultValues=("stretch_stiffness", "25.0"))
    cmds.vnnNode(bg, f"/{cloth_p}", setPortDefaultValues=("area_stiffness", "35.0"))
    cmds.vnnNode(bg, f"/{cloth_p}", setPortDefaultValues=("bend_stiffness", "0.002"))

    cloth_s = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")[0]
    _fan_in(bg, cloth_s, "geometry", "g0", s_in, "Object")
    cmds.vnnNode(bg, f"/{cloth_s}", setPortDefaultValues=("mass_density", "0.25"))
    cmds.vnnNode(bg, f"/{cloth_s}", setPortDefaultValues=("stretch_stiffness", "20.0"))
    cmds.vnnNode(bg, f"/{cloth_s}", setPortDefaultValues=("area_stiffness", "30.0"))
    cmds.vnnNode(bg, f"/{cloth_s}", setPortDefaultValues=("bend_stiffness", "0.003"))

    col = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_collider")[0]
    _fan_in(bg, col, "geometry", "g0", f_in, "Object")
    _fan_in(bg, col, "geometry", "g1", w_in, "Object")
    cmds.vnnNode(bg, f"/{col}", setPortDefaultValues=("friction", "0.4"))

    pres = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_pressure_constraint")[0]
    cmds.vnnConnect(bg, p_in, f"/{pres}.geometry")
    cmds.vnnNode(bg, f"/{pres}", setPortDefaultValues=("pressure_scale", "1.0"))
    cmds.vnnNode(bg, f"/{pres}", setPortDefaultValues=("pump_rate", "0.4"))
    cmds.vnnNode(bg, f"/{pres}", setPortDefaultValues=("stiffness", "18.0"))

    struts = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_struts_constraint")[0]
    cmds.vnnConnect(bg, s_in, f"/{struts}.geometry")
    cmds.vnnNode(bg, f"/{struts}", setPortDefaultValues=("strut_count", "256"))
    cmds.vnnNode(bg, f"/{struts}", setPortDefaultValues=("stiffness", "12.0"))

    sett = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    cmds.vnnNode(bg, f"/{sett}", setPortDefaultValues=("substeps", "8"))
    cmds.vnnNode(bg, f"/{sett}", setPortDefaultValues=("iterations", "10"))
    cmds.vnnNode(bg, f"/{sett}", setPortDefaultValues=("damping", "0.2"))

    sim = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]
    _fan_in(bg, sim, "sources", "s0", f"/{cloth_p}.cloth_source", "array<Object>")
    _fan_in(bg, sim, "sources", "s1", f"/{cloth_s}.cloth_source", "array<Object>")
    _fan_in(bg, sim, "colliders", "c0", f"/{col}.collider", "Object")
    _fan_in(bg, sim, "constraints", "k0", f"/{pres}.constraint", "array<Object>")
    _fan_in(bg, sim, "constraints", "k1", f"/{struts}.constraint", "array<Object>")
    cmds.vnnConnect(bg, f"/{sett}.solver_settings", f"/{sim}.settings")

    g0 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]
    cmds.vnnNode(bg, f"/{g0}", setPortDefaultValues=("index", "0"))
    cmds.vnnConnect(bg, f"/{sim}.cloth_mesh", f"/{g0}.array")
    g1 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]
    cmds.vnnNode(bg, f"/{g1}", setPortDefaultValues=("index", "1"))
    cmds.vnnConnect(bg, f"/{sim}.cloth_mesh", f"/{g1}.array")

    sh0 = _add_shading(bg, f"/{g0}.value", (0.92, 0.28, 0.24), "balloon", roughness=0.22)
    sh1 = _add_shading(bg, f"/{g1}.value", (0.22, 0.58, 0.92), "struts", roughness=0.45)
    _add_terminal_and_output(bg, [sh0, sh1], f"/{sim}.diagnostic_geo")

    _frame_camera((0, 48, 125), (0, 22, 0))
    out = SCENES_DIR / "18_pressure_balloon_and_struts.ma"
    _save_and_annotate(
        out,
        "Demo 18: Pressure Balloon & Internal Struts",
        "Left (Red): Closed cloth sphere with nedo_pressure_constraint (pressure_scale=1.25) acting like an inflated balloon.\n"
        "Right (Blue): Closed cloth sphere with nedo_struts_constraint (256 internal struts) acting like a plush squishy ball.\n"
        "TIP: Set diagnostic_display = Constraint Tension and toggle D on the terminal node to see live internal struts!",
    )
    return out


# ---------------------------------------------------------------------------
# Demo 19: Elastoplastic Soda Can Crush & Crumpled Paper Ball
# ---------------------------------------------------------------------------
def build_demo_19() -> Path:
    _new_scene(120)

    # Left (x = -30): Hollow aluminum soda can sitting on floor, crushed by descending press plate
    can = cmds.polyCylinder(
        name="soda_can", radius=10, height=28,
        subdivisionsX=24, subdivisionsY=14, subdivisionsCaps=2,
    )[0]
    cmds.move(-30, 14.3, 0, can)
    cmds.makeIdentity(can, apply=True, translate=True)
    cmds.parent(can, "inputs_grp")

    # Right (x = +30): Crisp paper sheet squeezed into a tight crumpled ball inside ONE shrinking hollow sphere!
    paper = cmds.polyPlane(name="paper_sheet", width=32, height=32, subdivisionsX=20, subdivisionsY=20)[0]
    cmds.rotate(18, 12, 8, paper)
    cmds.move(30, 25, 0, paper)
    cmds.makeIdentity(paper, apply=True, translate=True, rotate=True)
    cmds.parent(paper, "inputs_grp")

    floor = cmds.polyCube(name="floor_collider", width=180, height=4, depth=140)[0]
    cmds.move(0, -2, 0, floor)
    cmds.makeIdentity(floor, apply=True, translate=True)
    cmds.parent(floor, "colliders_grp")

    # Animated hydraulic press plate for the soda can (thick 12cm block so no vertex can ever poke through its top face!)
    press = cmds.polyCube(name="can_press", width=36, height=12, depth=36)[0]
    cmds.parent(press, "colliders_grp")
    pr_sh = cmds.listRelatives(press, shapes=True)[0]
    cmds.setAttr(f"{pr_sh}.overrideEnabled", 1)
    cmds.setAttr(f"{pr_sh}.overrideShading", 0)
    cmds.setAttr(f"{pr_sh}.overrideColor", 18)
    cmds.setKeyframe(press, attribute="translateX", time=1, value=-30)
    cmds.setKeyframe(press, attribute="translateZ", time=1, value=0)
    cmds.setKeyframe(press, attribute="translateY", time=1, value=34.5)
    cmds.setKeyframe(press, attribute="translateY", time=40, value=16.5)
    cmds.setKeyframe(press, attribute="translateY", time=46, value=16.5)
    cmds.setKeyframe(press, attribute="translateY", time=66, value=46.0)

    # Single-walled inward-facing sphere (normals point strictly INWARD -> works cleanly with collider_sign_mode="normal"!)
    crush_sph = cmds.polySphere(name="paper_crusher_sphere", radius=26, subdivisionsX=20, subdivisionsY=14)[0]
    cmds.polyNormal(crush_sph, normalMode=0, userNormalMode=0, ch=False)
    cmds.move(30, 25, 0, crush_sph)
    cmds.parent(crush_sph, "colliders_grp")
    cs_sh = cmds.listRelatives(crush_sph, shapes=True)[0]
    cmds.setAttr(f"{cs_sh}.overrideEnabled", 1)
    cmds.setAttr(f"{cs_sh}.overrideShading", 0)
    cmds.setAttr(f"{cs_sh}.overrideColor", 18)
    for attr in ("scaleX", "scaleY", "scaleZ"):
        cmds.setKeyframe(crush_sph, attribute=attr, time=1, value=1.0, inTangentType="linear", outTangentType="linear")
        cmds.setKeyframe(crush_sph, attribute=attr, time=40, value=0.32, inTangentType="linear", outTangentType="linear")
        cmds.setKeyframe(crush_sph, attribute=attr, time=46, value=0.32, inTangentType="linear", outTangentType="linear")
    cmds.setKeyframe(crush_sph, attribute="visibility", time=1, value=1)
    cmds.setKeyframe(crush_sph, attribute="visibility", time=47, value=0)

    _, bg = _make_bg("nedo_elastoplastic")
    can_in = _connect_mesh(bg, can, "can_geo")
    paper_in = _connect_mesh(bg, paper, "paper_geo")
    fl_in = _connect_collider_mesh(bg, floor, "floor_geo", True)
    pr_in = _connect_collider_mesh(bg, press, "press_geo", True)
    cs_in = _connect_collider_mesh(bg, crush_sph, "crusher_sphere_geo", True)

    cloth_can = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")[0]
    _fan_in(bg, cloth_can, "geometry", "g0", can_in, "Object")
    cmds.vnnNode(bg, f"/{cloth_can}", setPortDefaultValues=("mass_density", "0.25"))
    cmds.vnnNode(bg, f"/{cloth_can}", setPortDefaultValues=("stretch_stiffness", "120.0"))
    cmds.vnnNode(bg, f"/{cloth_can}", setPortDefaultValues=("area_stiffness", "150.0"))
    cmds.vnnNode(bg, f"/{cloth_can}", setPortDefaultValues=("bend_stiffness", "0.12"))
    cmds.vnnNode(bg, f"/{cloth_can}", setPortDefaultValues=("friction", "0.7"))
    cmds.vnnNode(bg, f"/{cloth_can}", setPortDefaultValues=("damping", "6.0"))
    cmds.vnnNode(bg, f"/{cloth_can}", setPortDefaultValues=("enable_plasticity", "1"))
    cmds.vnnNode(bg, f"/{cloth_can}", setPortDefaultValues=("yield_threshold", "0.10"))
    cmds.vnnNode(bg, f"/{cloth_can}", setPortDefaultValues=("plastic_rate", "0.55"))
    cmds.vnnNode(bg, f"/{cloth_can}", setPortDefaultValues=("max_plastic_strain", "0.85"))

    cloth_paper = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")[0]
    _fan_in(bg, cloth_paper, "geometry", "g0", paper_in, "Object")
    cmds.vnnNode(bg, f"/{cloth_paper}", setPortDefaultValues=("mass_density", "0.18"))
    cmds.vnnNode(bg, f"/{cloth_paper}", setPortDefaultValues=("stretch_stiffness", "140.0"))
    cmds.vnnNode(bg, f"/{cloth_paper}", setPortDefaultValues=("area_stiffness", "180.0"))
    cmds.vnnNode(bg, f"/{cloth_paper}", setPortDefaultValues=("bend_stiffness", "0.025"))
    cmds.vnnNode(bg, f"/{cloth_paper}", setPortDefaultValues=("friction", "0.85"))
    cmds.vnnNode(bg, f"/{cloth_paper}", setPortDefaultValues=("damping", "1.2"))
    cmds.vnnNode(bg, f"/{cloth_paper}", setPortDefaultValues=("enable_plasticity", "1"))
    cmds.vnnNode(bg, f"/{cloth_paper}", setPortDefaultValues=("yield_threshold", "0.015"))
    cmds.vnnNode(bg, f"/{cloth_paper}", setPortDefaultValues=("plastic_rate", "0.85"))
    cmds.vnnNode(bg, f"/{cloth_paper}", setPortDefaultValues=("max_plastic_strain", "0.9"))

    # Separate colliders: floor (always active), press (lifts cleanly), crusher sphere (deactivates cleanly at frame 46)
    col_floor = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_collider")[0]
    _fan_in(bg, col_floor, "geometry", "g0", fl_in, "Object")
    cmds.vnnNode(bg, f"/{col_floor}", setPortDefaultValues=("friction", "0.85"))

    col_press = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_collider")[0]
    _fan_in(bg, col_press, "geometry", "g0", pr_in, "Object")
    cmds.vnnNode(bg, f"/{col_press}", setPortDefaultValues=("friction", "0.02"))

    col_sphere = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_collider")[0]
    _fan_in(bg, col_sphere, "geometry", "g0", cs_in, "Object")
    cmds.vnnNode(bg, f"/{col_sphere}", setPortDefaultValues=("friction", "0.02"))
    cmds.vnnNode(bg, f"/{col_sphere}", setPortDefaultValues=("use_end_frame", "1"))
    cmds.vnnNode(bg, f"/{col_sphere}", setPortDefaultValues=("end_frame", "46"))

    sett = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    cmds.vnnNode(bg, f"/{sett}", setPortDefaultValues=("substeps", "10"))
    cmds.vnnNode(bg, f"/{sett}", setPortDefaultValues=("iterations", "10"))
    cmds.vnnNode(bg, f"/{sett}", setPortDefaultValues=("damping", "0.0"))
    cmds.vnnNode(bg, f"/{sett}", setPortDefaultValues=("collision_stiffness", "100.0"))
    cmds.vnnNode(bg, f"/{sett}", setPortDefaultValues=("self_collision_stiffness", "50.0"))
    cmds.vnnNode(bg, f"/{sett}", setPortDefaultValues=("collider_sign_mode", "normal"))

    sim = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]
    _fan_in(bg, sim, "sources", "s0", f"/{cloth_can}.cloth_source", "array<Object>")
    _fan_in(bg, sim, "sources", "s1", f"/{cloth_paper}.cloth_source", "array<Object>")
    _fan_in(bg, sim, "colliders", "c0", f"/{col_floor}.collider", "Object")
    _fan_in(bg, sim, "colliders", "c1", f"/{col_press}.collider", "Object")
    _fan_in(bg, sim, "colliders", "c2", f"/{col_sphere}.collider", "Object")
    cmds.vnnConnect(bg, f"/{sett}.solver_settings", f"/{sim}.settings")

    gc0 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]
    cmds.vnnNode(bg, f"/{gc0}", setPortDefaultValues=("index", "0"))
    cmds.vnnConnect(bg, f"/{sim}.cloth_mesh", f"/{gc0}.array")

    gc1 = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]
    cmds.vnnNode(bg, f"/{gc1}", setPortDefaultValues=("index", "1"))
    cmds.vnnConnect(bg, f"/{sim}.cloth_mesh", f"/{gc1}.array")

    sh_can = _add_shading(bg, f"/{gc0}.value", (0.82, 0.85, 0.90), "can", roughness=0.22, metalness=0.90)
    sh_pap = _add_shading(bg, f"/{gc1}.value", (0.94, 0.92, 0.88), "paper", roughness=0.78, metalness=0.0)
    _add_terminal_and_output(bg, [sh_can, sh_pap], f"/{sim}.diagnostic_geo")

    _frame_camera((0, 48, 130), (0, 16, 0))
    out = SCENES_DIR / "19_elastoplastic_dent_crumple.ma"
    _save_and_annotate(
        out,
        "Demo 19: Elastoplastic Soda Can Crush & Crumpled Paper",
        "GPU Warp elastoplasticity (in-plane strain + hinge crease yielding) with zero CUDA Graph rebuilds.\n"
        "Left (Aluminum Can): Crushed by the descending press and stays permanently buckled when the press lifts.\n"
        "Right (Paper Sheet): Squeezed into a crumpled ball inside a single shrinking hollow sphere, then released onto the floor.\n"
        "Rewind to Frame 1 to instantly restore both undeformed shapes.",
    )
    return out


# ---------------------------------------------------------------------------
# Demo 20: Strands (Hair & Cables)
# ---------------------------------------------------------------------------
def build_demo_20() -> Path:
    _new_scene(120)
    # Collider sphere swinging into hair strands + bar for cables
    ball = cmds.polySphere(name="swing_sphere", radius=10, subdivisionsX=16, subdivisionsY=12)[0]
    cmds.parent(ball, "colliders_grp")
    cmds.setKeyframe(ball, attribute="translateY", time=1, value=25)
    cmds.setKeyframe(ball, attribute="translateZ", time=1, value=-35)
    cmds.setKeyframe(ball, attribute="translateZ", time=40, value=30)
    cmds.setKeyframe(ball, attribute="translateZ", time=80, value=-30)
    cmds.setKeyframe(ball, attribute="translateX", time=1, value=0)

    floor = cmds.polyCube(name="floor_collider", width=160, height=4, depth=140)[0]
    cmds.move(0, -2, 0, floor)
    cmds.makeIdentity(floor, apply=True, translate=True)
    cmds.parent(floor, "colliders_grp")

    _, bg = _make_bg("nedo_strands")
    b_in = _connect_collider_mesh(bg, ball, "sphere_geo", True)
    f_in = _connect_collider_mesh(bg, floor, "floor_geo", True)

    # Create 12 Maya NURBS curves (auto-converted to Bifrost strands!)
    curves_grp = cmds.group(empty=True, name="hair_curves_grp", parent="inputs_grp")
    n_strands = 12
    pts_per_strand = 16
    cmds.vnnCompound(bg, "/", createInputPort=("hair_curves", "array<Object>"))
    for si in range(n_strands):
        x = -27.5 + si * 5.0
        cvs = [(x, 55.0 - pi * 2.8, 0.0) for pi in range(pts_per_strand)]
        crv = cmds.curve(name=f"hair_strand_{si:02d}", degree=1, p=cvs)
        cmds.parent(crv, curves_grp)
        crv_shape = cmds.listRelatives(crv, shapes=True, fullPath=True)[0]
        cmds.connectAttr(f"{crv_shape}.worldSpace[0]", f"{bg}.hair_curves[{si}]")
    cmds.setAttr(f"{curves_grp}.visibility", 0)

    strand_src = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_strand")[0]
    _fan_in(bg, strand_src, "strands", "st0", "/input.hair_curves", "array<Object>")
    cmds.vnnNode(bg, f"/{strand_src}", setPortDefaultValues=("ribbon_width", "0.8"))
    cmds.vnnNode(bg, f"/{strand_src}", setPortDefaultValues=("profile", "Ribbon Strip"))
    cmds.vnnNode(bg, f"/{strand_src}", setPortDefaultValues=("pin_roots", "1"))
    cmds.vnnNode(bg, f"/{strand_src}", setPortDefaultValues=("bend_stiffness", "0.008"))

    col = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_collider")[0]
    _fan_in(bg, col, "geometry", "g0", b_in, "Object")
    _fan_in(bg, col, "geometry", "g1", f_in, "Object")
    cmds.vnnNode(bg, f"/{col}", setPortDefaultValues=("friction", "0.3"))

    wind = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::Influence,wind_influence")[0]
    cmds.vnnNode(bg, f"/{wind}", setPortDefaultValues=("wind_speed", "8.0"))
    cmds.vnnNode(bg, f"/{wind}", setPortDefaultValues=("wind_direction", "{0.2, 0.0, 1.0}"))

    sett = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    cmds.vnnNode(bg, f"/{sett}", setPortDefaultValues=("substeps", "8"))
    cmds.vnnNode(bg, f"/{sett}", setPortDefaultValues=("iterations", "10"))
    cmds.vnnNode(bg, f"/{sett}", setPortDefaultValues=("damping", "0.3"))

    sim = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]
    _fan_in(bg, sim, "sources", "s0", f"/{strand_src}.strand_source", "array<Object>")
    _fan_in(bg, sim, "colliders", "c0", f"/{col}.collider", "Object")
    _fan_in(bg, sim, "influences", "i0", f"/{wind}.out_influence", "Object")
    cmds.vnnConnect(bg, f"/{sett}.solver_settings", f"/{sim}.settings")

    gs = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]
    cmds.vnnNode(bg, f"/{gs}", setPortDefaultValues=("index", "0"))
    cmds.vnnConnect(bg, f"/{sim}.strand_geo", f"/{gs}.array")

    term = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Graph,terminal")[0]
    _fan_in(bg, term, "proxy", "p0", f"/{gs}.value", "Object")
    _fan_in(bg, term, "diagnostic", "d0", f"/{sim}.diagnostic_geo", "array<Object>")
    cmds.vnnCompound(bg, "/", createOutputPort=("out_strands", "Object"))
    cmds.vnnConnect(bg, f"/{gs}.value", "/output.out_strands")

    _frame_camera((42, 42, 95), (0, 28, 0))
    out = SCENES_DIR / "20_strands_hair_and_cables.ma"
    _save_and_annotate(
        out,
        "Demo 20: Strands (Hair & Cables)",
        "Bifrost strands simulated through NeDO via make_nedo_strand (Ribbon Strip or Cable Tube profile) with auto root pinning.\n"
        "Switch profile to Cable Tube and increase bend_stiffness for thicker ropes/cables.",
    )
    return out


# ---------------------------------------------------------------------------
# Demo 21: Soft Tissue & Interactive Grab Brush Sandbox
# ---------------------------------------------------------------------------
def build_demo_21() -> Path:
    _new_scene(240)
    # Hanging silk curtain for interactive grab & drape
    curtain = cmds.polyPlane(name="silk_curtain", width=50, height=50, subdivisionsX=24, subdivisionsY=24)[0]
    cmds.rotate(90, 0, 0, curtain)
    cmds.move(-28, 35, 0, curtain)
    cmds.makeIdentity(curtain, apply=True, translate=True, rotate=True)
    cmds.parent(curtain, "inputs_grp")

    # Soft tissue: tetrahedral muscle core + outer skin cloth shell attached to it
    core = cmds.polySphere(name="tissue_core", radius=16, subdivisionsX=14, subdivisionsY=10)[0]
    cmds.move(28, 22, 0, core)
    cmds.makeIdentity(core, apply=True, translate=True)
    cmds.parent(core, "inputs_grp")

    floor = cmds.polyCube(name="floor_collider", width=180, height=4, depth=140)[0]
    cmds.move(0, -2, 0, floor)
    cmds.makeIdentity(floor, apply=True, translate=True)
    cmds.parent(floor, "colliders_grp")

    _, bg = _make_bg("nedo_tissue_grab")
    curt_in = _connect_mesh(bg, curtain, "curtain_geo")
    core_in = _connect_mesh(bg, core, "core_geo")
    fl_in = _connect_collider_mesh(bg, floor, "floor_geo", True)

    cloth = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")[0]
    _fan_in(bg, cloth, "geometry", "g0", curt_in, "Object")
    bds.set_material_values(bg, cloth, "Silk")

    tet_m = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,tetrahedralize_mesh")[0]
    cmds.vnnNode(bg, f"/{tet_m}", setPortDefaultValues=("mode", "VoxelCage"))
    cmds.vnnNode(bg, f"/{tet_m}", setPortDefaultValues=("tet_size_ratio", "0.14"))
    cmds.vnnConnect(bg, core_in, f"/{tet_m}.mesh")

    tet = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_tet")[0]
    _fan_in(bg, tet, "geometry", "g0", f"/{tet_m}.out_mesh", "Object")
    bds.set_material_values(bg, tet, "Soft Rubber")
    cmds.vnnNode(bg, f"/{tet}", setPortDefaultValues=("surface_only_output", "1"))

    # Pin top row of curtain (vertices 0..24)
    pin = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_pin_constraint")[0]
    cmds.vnnConnect(bg, curt_in, f"/{pin}.geometry")
    top_row = ", ".join(str(i) for i in range(25))
    cmds.vnnNode(bg, f"/{pin}", setPortDefaultValues=("vertex_indices", "{" + top_row + "}"))

    col = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_collider")[0]
    _fan_in(bg, col, "geometry", "g0", fl_in, "Object")

    sett = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    cmds.vnnNode(bg, f"/{sett}", setPortDefaultValues=("substeps", "6"))
    cmds.vnnNode(bg, f"/{sett}", setPortDefaultValues=("iterations", "8"))
    cmds.vnnNode(bg, f"/{sett}", setPortDefaultValues=("damping", "0.4"))

    sim = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]
    _fan_in(bg, sim, "sources", "s0", f"/{cloth}.cloth_source", "array<Object>")
    _fan_in(bg, sim, "sources", "s1", f"/{tet}.tet_source", "array<Object>")
    _fan_in(bg, sim, "colliders", "c0", f"/{col}.collider", "Object")
    _fan_in(bg, sim, "constraints", "k0", f"/{pin}.constraint", "array<Object>")
    cmds.vnnConnect(bg, f"/{sett}.solver_settings", f"/{sim}.settings")

    gc = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]
    cmds.vnnNode(bg, f"/{gc}", setPortDefaultValues=("index", "0"))
    cmds.vnnConnect(bg, f"/{sim}.cloth_mesh", f"/{gc}.array")

    gt = cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]
    cmds.vnnNode(bg, f"/{gt}", setPortDefaultValues=("index", "0"))
    cmds.vnnConnect(bg, f"/{sim}.tet_mesh", f"/{gt}.array")

    sh_c = _add_shading(bg, f"/{gc}.value", (0.20, 0.72, 0.68), "curtain", roughness=0.35)
    sh_t = _add_shading(bg, f"/{gt}.value", (0.90, 0.55, 0.45), "tissue", roughness=0.40)
    _add_terminal_and_output(bg, [sh_c, sh_t], f"/{sim}.diagnostic_geo")

    _frame_camera((0, 40, 120), (0, 26, 0))
    out = SCENES_DIR / "21_soft_tissue_and_grab.ma"
    _save_and_annotate(
        out,
        "Demo 21: Interactive Grab Brush & Soft Tissue",
        "Open NeDO -> Interactive Grab Brush..., press Play in Maya, and Left-Drag in the viewport\n"
        "to grab, pull, and poke the silk curtain and squishy soft body in real time (zero CUDA Graph rebuilds).",
    )
    return out


def main() -> None:
    build_demo_18()
    build_demo_19()
    build_demo_20()
    build_demo_21()
    print("All 4 v1.3.0 demos built successfully!")


if __name__ == "__main__":
    main()
