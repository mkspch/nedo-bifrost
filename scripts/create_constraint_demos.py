"""Generate and physically verify 4 Maya 2027 NeDO constraint demo scenes using
100% native Bifrost fan-in solver conventions (no manual build_array/merge nodes):
  1. scenes/nedo_pin_demo.ma    - nedo_pin_constraint
  2. scenes/nedo_attach_demo.ma - nedo_attach_constraint (animated collider body)
  3. scenes/nedo_stitch_demo.ma - nedo_stitch_constraint (2 panels -> 1 make_nedo_cloth)
  4. scenes/nedo_glue_demo.ma   - nedo_glue_constraint (2 layers -> 2 make_nedo_cloth -> fan-in sources)
"""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACK_CFG = ROOT / "pack" / "nedo_pack_config.json"
SCENES_DIR = ROOT / "scenes"

os.environ["BIFROST_LIB_CONFIG_FILES"] = str(PACK_CFG)

import maya.standalone
maya.standalone.initialize(name="python")

import maya.cmds as cmds


def _reset_scene():
    cmds.file(new=True, force=True)
    cmds.currentUnit(time="film")
    cmds.playbackOptions(minTime=1, maxTime=120, animationStartTime=1, animationEndTime=120)
    cmds.currentTime(1, edit=True)


def _connect_fanin(bg_shape: str, src_port: str, dst_node: str, fanin_port: str, sub_name: str, port_type: str = "Object"):
    cmds.vnnNode(bg_shape, f"/{dst_node}", createInputPort=(f"{fanin_port}.{sub_name}", port_type))
    cmds.vnnConnect(bg_shape, src_port, f"/{dst_node}.{fanin_port}.{sub_name}")


def _create_tag(mesh_xform: str, tag_name: str, vtx_indices: list[int]):
    comps = [f"{mesh_xform}.vtx[{i}]" for i in vtx_indices]
    cmds.componentTag(comps, create=True, newTagName=tag_name)


def _wire_output_mesh(bg_shape: str, out_port: str, out_name: str):
    geo_to_maya = cmds.createNode("bifrostGeoToMaya", name=f"{out_name}ToMaya")
    xform = cmds.createNode("transform", name=out_name)
    shape = cmds.createNode("mesh", name=f"{out_name}Shape", parent=xform)
    cmds.connectAttr(f"{bg_shape}.{out_port}", f"{geo_to_maya}.bifrostGeo")
    cmds.connectAttr(f"{geo_to_maya}.mayaMesh[0]", f"{shape}.inMesh")
    cmds.sets(shape, edit=True, forceElement="initialShadingGroup")
    return xform, shape


def _save_scene(filename: str):
    SCENES_DIR.mkdir(parents=True, exist_ok=True)
    path = SCENES_DIR / filename
    cmds.currentTime(1, edit=True)
    cmds.file(rename=str(path))
    cmds.file(save=True, type="mayaAscii", force=True)
    print(f"[SAVED] {path}")


# 1. PIN CONSTRAINT DEMO
def build_pin_demo():
    print("\n=== Building scenes/nedo_pin_demo.ma ===")
    _reset_scene()

    cloth = cmds.polyPlane(name="banner_input", width=100, height=80, subdivisionsX=16, subdivisionsY=12)[0]
    cmds.rotate(45, 0, 0, cloth)
    cmds.move(0, 100, 0, cloth)
    cmds.makeIdentity(cloth, apply=True, translate=True, rotate=True)
    cloth_shape = cmds.listRelatives(cloth, shapes=True)[0]
    cmds.setAttr(f"{cloth}.visibility", 0)

    n_verts = cmds.polyEvaluate(cloth, vertex=True)
    pts = [(i, cmds.pointPosition(f"{cloth}.vtx[{i}]", world=True)) for i in range(n_verts)]
    max_y = max(p[1] for _, p in pts)
    top_row = [i for i, p in pts if p[1] > max_y - 1.0]
    top_row_sorted = sorted(top_row, key=lambda i: pts[i][1][0])
    pin_verts = top_row_sorted[:3] + top_row_sorted[-3:]
    _create_tag(cloth, "pin_corners", pin_verts)

    ground = cmds.polyPlane(name="ground_collider", width=300, height=300, subdivisionsX=2, subdivisionsY=2)[0]
    ground_shape = cmds.listRelatives(ground, shapes=True)[0]

    bg_xform = cmds.createNode("transform", name="nedoPinGraph")
    bg_shape = cmds.createNode("bifrostGraphShape", name="nedoPinGraphShape", parent=bg_xform)

    cmds.vnnChangeBracket(bg_shape, "/", open=True)
    cmds.vnnCompound(bg_shape, "/", addIONode=True)
    cmds.vnnCompound(bg_shape, "/", addIONode=False)
    cmds.vnnCompound(bg_shape, "/", createInputPort=("cloth_geo", "Object"))
    cmds.vnnCompound(bg_shape, "/", createInputPort=("ground_geo", "Object"))
    cmds.vnnCompound(bg_shape, "/", createOutputPort=("out_cloth", "Object"))

    n_cloth = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")[0]
    n_col   = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Simulation::Common,collider")[0]
    n_pin   = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_pin_constraint")[0]
    n_set   = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    n_sim   = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]
    n_get   = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]

    pin_str = "{" + ", ".join(str(x) for x in pin_verts) + "}"
    cmds.vnnNode(bg_shape, f"/{n_pin}", setPortDefaultValues=("indices", pin_str))
    cmds.vnnNode(bg_shape, f"/{n_set}", setPortDefaultValues=("iterations", "25"))

    _connect_fanin(bg_shape, "/input.cloth_geo", n_cloth, "geometry", "cloth0", "Object")
    _connect_fanin(bg_shape, "/input.ground_geo", n_col, "geometry", "ground0", "Object")
    _connect_fanin(bg_shape, f"/{n_cloth}.cloth_source", n_sim, "sources", "src0", "array<Object>")
    _connect_fanin(bg_shape, f"/{n_col}.collider", n_sim, "colliders", "col0", "array<Object>")
    _connect_fanin(bg_shape, f"/{n_pin}.constraint", n_sim, "constraints", "con0", "array<Object>")
    cmds.vnnConnect(bg_shape, f"/{n_set}.solver_settings", f"/{n_sim}.settings")
    cmds.vnnConnect(bg_shape, f"/{n_sim}.cloth_mesh", f"/{n_get}.array")
    cmds.vnnConnect(bg_shape, f"/{n_get}.value", "/output.out_cloth")
    cmds.vnnChangeBracket(bg_shape, "/", close=True)

    cmds.connectAttr(f"{cloth_shape}.worldMesh[0]", f"{bg_shape}.cloth_geo")
    cmds.connectAttr(f"{ground_shape}.worldMesh[0]", f"{bg_shape}.ground_geo")
    if cmds.attributeQuery("time", node=bg_shape, exists=True):
        cmds.connectAttr("time1.outTime", f"{bg_shape}.time", force=True)

    _, out_shape = _wire_output_mesh(bg_shape, "out_cloth", "simulated_banner")

    for f in range(1, 12):
        cmds.currentTime(f, edit=True)
        cmds.pointPosition(f"{out_shape}.vtx[0]", world=True)
    pin_y = sum(cmds.pointPosition(f"{out_shape}.vtx[{i}]", world=True)[1] for i in pin_verts) / len(pin_verts)
    mid_top = top_row_sorted[len(top_row_sorted) // 2]
    mid_y = cmds.pointPosition(f"{out_shape}.vtx[{mid_top}]", world=True)[1]
    print(f"[VERIFY PIN] Frame 11: pinned_corners_y={pin_y:.2f}cm (rest={max_y:.2f}cm), mid_top_sag_y={mid_y:.2f}cm")
    assert abs(pin_y - max_y) < 0.2 and mid_y < max_y - 1.0

    cmds.currentTime(1, edit=True)
    cmds.pointPosition(f"{out_shape}.vtx[0]", world=True)
    _save_scene("nedo_pin_demo.ma")


# 2. ATTACH CONSTRAINT DEMO
def build_attach_demo():
    print("\n=== Building scenes/nedo_attach_demo.ma ===")
    _reset_scene()

    body = cmds.polySphere(name="animated_body", radius=18, subdivisionsX=20, subdivisionsY=14)[0]
    cmds.move(0, 80, 0, body)
    cmds.setKeyframe(body, attribute="translateX", time=1, value=0)
    cmds.setKeyframe(body, attribute="translateX", time=60, value=110)
    cmds.setKeyframe(body, attribute="translateX", time=120, value=0)
    cmds.setKeyframe(body, attribute="rotateY", time=1, value=0)
    cmds.setKeyframe(body, attribute="rotateY", time=120, value=360)
    body_shape = cmds.listRelatives(body, shapes=True)[0]

    cape = cmds.polyPlane(name="cape_input", width=40, height=70, subdivisionsX=10, subdivisionsY=16)[0]
    cmds.rotate(90, 0, 0, cape)
    cmds.move(0, 62, -19, cape)
    cmds.makeIdentity(cape, apply=True, translate=True, rotate=True)
    cape_shape = cmds.listRelatives(cape, shapes=True)[0]
    cmds.setAttr(f"{cape}.visibility", 0)

    n_verts = cmds.polyEvaluate(cape, vertex=True)
    pts = [(i, cmds.pointPosition(f"{cape}.vtx[{i}]", world=True)) for i in range(n_verts)]
    max_y = max(p[1] for _, p in pts)
    attach_verts = [i for i, p in pts if p[1] > max_y - 1.0]
    _create_tag(cape, "attach_collar", attach_verts)

    bg_xform = cmds.createNode("transform", name="nedoAttachGraph")
    bg_shape = cmds.createNode("bifrostGraphShape", name="nedoAttachGraphShape", parent=bg_xform)

    cmds.vnnChangeBracket(bg_shape, "/", open=True)
    cmds.vnnCompound(bg_shape, "/", addIONode=True)
    cmds.vnnCompound(bg_shape, "/", addIONode=False)
    cmds.vnnCompound(bg_shape, "/", createInputPort=("cloth_geo", "Object"))
    cmds.vnnCompound(bg_shape, "/", createInputPort=("body_geo", "Object"))
    cmds.vnnCompound(bg_shape, "/", createOutputPort=("out_cloth", "Object"))

    n_cloth  = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")[0]
    n_col    = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Simulation::Common,collider")[0]
    n_attach = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_attach_constraint")[0]
    n_set    = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    n_sim    = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]
    n_get    = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]

    att_str = "{" + ", ".join(str(x) for x in attach_verts) + "}"
    cmds.vnnNode(bg_shape, f"/{n_attach}", setPortDefaultValues=("indices", att_str))
    cmds.vnnNode(bg_shape, f"/{n_attach}", setPortDefaultValues=("stiffness", "3000"))
    cmds.vnnNode(bg_shape, f"/{n_set}", setPortDefaultValues=("iterations", "25"))

    _connect_fanin(bg_shape, "/input.cloth_geo", n_cloth, "geometry", "cloth0", "Object")
    _connect_fanin(bg_shape, "/input.body_geo", n_col, "geometry", "body0", "Object")
    _connect_fanin(bg_shape, f"/{n_cloth}.cloth_source", n_sim, "sources", "src0", "array<Object>")
    _connect_fanin(bg_shape, f"/{n_col}.collider", n_sim, "colliders", "col0", "array<Object>")
    _connect_fanin(bg_shape, f"/{n_attach}.constraint", n_sim, "constraints", "con0", "array<Object>")
    cmds.vnnConnect(bg_shape, f"/{n_set}.solver_settings", f"/{n_sim}.settings")
    cmds.vnnConnect(bg_shape, f"/{n_sim}.cloth_mesh", f"/{n_get}.array")
    cmds.vnnConnect(bg_shape, f"/{n_get}.value", "/output.out_cloth")
    cmds.vnnChangeBracket(bg_shape, "/", close=True)

    cmds.connectAttr(f"{cape_shape}.worldMesh[0]", f"{bg_shape}.cloth_geo")
    cmds.connectAttr(f"{body_shape}.worldMesh[0]", f"{bg_shape}.body_geo")
    if cmds.attributeQuery("time", node=bg_shape, exists=True):
        cmds.connectAttr("time1.outTime", f"{bg_shape}.time", force=True)

    _, out_shape = _wire_output_mesh(bg_shape, "out_cloth", "simulated_cape")

    for f in range(1, 16):
        cmds.currentTime(f, edit=True)
        cmds.pointPosition(f"{out_shape}.vtx[0]", world=True)
    collar_x = sum(cmds.pointPosition(f"{out_shape}.vtx[{i}]", world=True)[0] for i in attach_verts) / len(attach_verts)
    body_x = cmds.getAttr(f"{body}.translateX")
    print(f"[VERIFY ATTACH] Frame 15: animated_body_x={body_x:.2f}cm, attached_collar_x={collar_x:.2f}cm")
    assert collar_x > 5.0

    cmds.currentTime(1, edit=True)
    cmds.pointPosition(f"{out_shape}.vtx[0]", world=True)
    _save_scene("nedo_attach_demo.ma")


# 3. STITCH CONSTRAINT DEMO (Two panels wired directly into ONE make_nedo_cloth!)
def build_stitch_demo():
    print("\n=== Building scenes/nedo_stitch_demo.ma ===")
    _reset_scene()

    p_left = cmds.polyPlane(name="panel_left_input", width=45, height=80, subdivisionsX=8, subdivisionsY=12)[0]
    cmds.move(-29.5, 72, 0, p_left)
    cmds.makeIdentity(p_left, apply=True, translate=True)
    left_shape = cmds.listRelatives(p_left, shapes=True)[0]
    cmds.setAttr(f"{p_left}.visibility", 0)

    p_right = cmds.polyPlane(name="panel_right_input", width=45, height=80, subdivisionsX=8, subdivisionsY=12)[0]
    cmds.move(29.5, 72, 0, p_right)
    cmds.makeIdentity(p_right, apply=True, translate=True)
    right_shape = cmds.listRelatives(p_right, shapes=True)[0]
    cmds.setAttr(f"{p_right}.visibility", 0)

    n_left = cmds.polyEvaluate(p_left, vertex=True)
    n_right = cmds.polyEvaluate(p_right, vertex=True)
    l_pts = [(i, cmds.pointPosition(f"{p_left}.vtx[{i}]", world=True)) for i in range(n_left)]
    r_pts = [(i, cmds.pointPosition(f"{p_right}.vtx[{i}]", world=True)) for i in range(n_right)]
    l_max_x = max(p[0] for _, p in l_pts)
    r_min_x = min(p[0] for _, p in r_pts)
    l_seam = sorted([i for i, p in l_pts if p[0] > l_max_x - 0.5], key=lambda i: l_pts[i][1][2])
    r_seam = sorted([i for i, p in r_pts if p[0] < r_min_x + 0.5], key=lambda i: r_pts[i][1][2])
    stitch_flat = []
    for li, ri in zip(l_seam, r_seam):
        stitch_flat.extend([li, n_left + ri])
    stitch_str = "{" + ", ".join(str(x) for x in stitch_flat) + "}"

    sphere = cmds.polySphere(name="sphere_collider", radius=22, subdivisionsX=24, subdivisionsY=16)[0]
    cmds.move(0, 30, 0, sphere)
    cmds.makeIdentity(sphere, apply=True, translate=True)
    sphere_shape = cmds.listRelatives(sphere, shapes=True)[0]

    ground = cmds.polyPlane(name="ground_collider", width=300, height=300, subdivisionsX=2, subdivisionsY=2)[0]
    ground_shape = cmds.listRelatives(ground, shapes=True)[0]

    bg_xform = cmds.createNode("transform", name="nedoStitchGraph")
    bg_shape = cmds.createNode("bifrostGraphShape", name="nedoStitchGraphShape", parent=bg_xform)

    cmds.vnnChangeBracket(bg_shape, "/", open=True)
    cmds.vnnCompound(bg_shape, "/", addIONode=True)
    cmds.vnnCompound(bg_shape, "/", addIONode=False)
    cmds.vnnCompound(bg_shape, "/", createInputPort=("panel_left", "Object"))
    cmds.vnnCompound(bg_shape, "/", createInputPort=("panel_right", "Object"))
    cmds.vnnCompound(bg_shape, "/", createInputPort=("sphere_geo", "Object"))
    cmds.vnnCompound(bg_shape, "/", createInputPort=("ground_geo", "Object"))
    cmds.vnnCompound(bg_shape, "/", createOutputPort=("out_left", "Object"))
    cmds.vnnCompound(bg_shape, "/", createOutputPort=("out_right", "Object"))

    n_cloth  = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")[0]
    n_col    = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Simulation::Common,collider")[0]
    n_stitch = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_stitch_constraint")[0]
    n_set    = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    n_sim    = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]
    n_out0   = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]
    n_out1   = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]

    cmds.vnnNode(bg_shape, f"/{n_stitch}", setPortDefaultValues=("indices", stitch_str))
    cmds.vnnNode(bg_shape, f"/{n_stitch}", setPortDefaultValues=("stiffness", "2500"))
    cmds.vnnNode(bg_shape, f"/{n_set}", setPortDefaultValues=("iterations", "25"))
    cmds.vnnNode(bg_shape, f"/{n_out1}", setPortDefaultValues=("index", "1"))

    # Both panels plugged straight into ONE make_nedo_cloth!
    _connect_fanin(bg_shape, "/input.panel_left", n_cloth, "geometry", "left", "Object")
    _connect_fanin(bg_shape, "/input.panel_right", n_cloth, "geometry", "right", "Object")
    _connect_fanin(bg_shape, "/input.sphere_geo", n_col, "geometry", "sphere", "Object")
    _connect_fanin(bg_shape, "/input.ground_geo", n_col, "geometry", "ground", "Object")
    _connect_fanin(bg_shape, f"/{n_cloth}.cloth_source", n_sim, "sources", "src0", "array<Object>")
    _connect_fanin(bg_shape, f"/{n_col}.collider", n_sim, "colliders", "col0", "array<Object>")
    _connect_fanin(bg_shape, f"/{n_stitch}.constraint", n_sim, "constraints", "con0", "array<Object>")
    cmds.vnnConnect(bg_shape, f"/{n_set}.solver_settings", f"/{n_sim}.settings")
    cmds.vnnConnect(bg_shape, f"/{n_sim}.cloth_mesh", f"/{n_out0}.array")
    cmds.vnnConnect(bg_shape, f"/{n_sim}.cloth_mesh", f"/{n_out1}.array")
    cmds.vnnConnect(bg_shape, f"/{n_out0}.value", "/output.out_left")
    cmds.vnnConnect(bg_shape, f"/{n_out1}.value", "/output.out_right")
    cmds.vnnChangeBracket(bg_shape, "/", close=True)

    cmds.connectAttr(f"{left_shape}.worldMesh[0]", f"{bg_shape}.panel_left")
    cmds.connectAttr(f"{right_shape}.worldMesh[0]", f"{bg_shape}.panel_right")
    cmds.connectAttr(f"{sphere_shape}.worldMesh[0]", f"{bg_shape}.sphere_geo")
    cmds.connectAttr(f"{ground_shape}.worldMesh[0]", f"{bg_shape}.ground_geo")
    if cmds.attributeQuery("time", node=bg_shape, exists=True):
        cmds.connectAttr("time1.outTime", f"{bg_shape}.time", force=True)

    _, out_l = _wire_output_mesh(bg_shape, "out_left", "simulated_panel_left")
    _, out_r = _wire_output_mesh(bg_shape, "out_right", "simulated_panel_right")

    for f in range(1, 10):
        cmds.currentTime(f, edit=True)
        cmds.pointPosition(f"{out_l}.vtx[0]", world=True)
        cmds.pointPosition(f"{out_r}.vtx[0]", world=True)
    gap = sum(
        abs(cmds.pointPosition(f"{out_l}.vtx[{li}]", world=True)[0] - cmds.pointPosition(f"{out_r}.vtx[{ri}]", world=True)[0])
        for li, ri in zip(l_seam, r_seam)
    ) / len(l_seam)
    print(f"[VERIFY STITCH] Frame 9: seam X-gap closed 14.00cm -> {gap:.2f}cm")
    assert gap < 2.0

    cmds.currentTime(1, edit=True)
    cmds.pointPosition(f"{out_l}.vtx[0]", world=True)
    cmds.pointPosition(f"{out_r}.vtx[0]", world=True)
    _save_scene("nedo_stitch_demo.ma")


# 4. GLUE CONSTRAINT DEMO (Two separate make_nedo_cloth nodes both plugged straight into simulate_nedo.sources!)
def build_glue_demo():
    print("\n=== Building scenes/nedo_glue_demo.ma ===")
    _reset_scene()

    bot = cmds.polyPlane(name="layer_bottom_input", width=90, height=90, subdivisionsX=14, subdivisionsY=14)[0]
    cmds.move(0, 75, 0, bot)
    cmds.makeIdentity(bot, apply=True, translate=True)
    bot_shape = cmds.listRelatives(bot, shapes=True)[0]
    cmds.setAttr(f"{bot}.visibility", 0)

    top = cmds.polyPlane(name="layer_top_input", width=50, height=50, subdivisionsX=10, subdivisionsY=10)[0]
    cmds.move(0, 77, 0, top)
    cmds.makeIdentity(top, apply=True, translate=True)
    top_shape = cmds.listRelatives(top, shapes=True)[0]
    cmds.setAttr(f"{top}.visibility", 0)

    sphere = cmds.polySphere(name="sphere_collider", radius=22, subdivisionsX=24, subdivisionsY=16)[0]
    cmds.move(0, 30, 0, sphere)
    cmds.makeIdentity(sphere, apply=True, translate=True)
    sphere_shape = cmds.listRelatives(sphere, shapes=True)[0]

    ground = cmds.polyPlane(name="ground_collider", width=300, height=300, subdivisionsX=2, subdivisionsY=2)[0]
    ground_shape = cmds.listRelatives(ground, shapes=True)[0]

    bg_xform = cmds.createNode("transform", name="nedoGlueGraph")
    bg_shape = cmds.createNode("bifrostGraphShape", name="nedoGlueGraphShape", parent=bg_xform)

    cmds.vnnChangeBracket(bg_shape, "/", open=True)
    cmds.vnnCompound(bg_shape, "/", addIONode=True)
    cmds.vnnCompound(bg_shape, "/", addIONode=False)
    cmds.vnnCompound(bg_shape, "/", createInputPort=("layer_bottom", "Object"))
    cmds.vnnCompound(bg_shape, "/", createInputPort=("layer_top", "Object"))
    cmds.vnnCompound(bg_shape, "/", createInputPort=("sphere_geo", "Object"))
    cmds.vnnCompound(bg_shape, "/", createInputPort=("ground_geo", "Object"))
    cmds.vnnCompound(bg_shape, "/", createOutputPort=("out_bottom", "Object"))
    cmds.vnnCompound(bg_shape, "/", createOutputPort=("out_top", "Object"))

    n_c0   = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")[0]
    n_c1   = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")[0]
    n_col  = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Simulation::Common,collider")[0]
    n_glue = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_glue_constraint")[0]
    n_set  = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    n_sim  = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]
    n_out0 = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]
    n_out1 = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]

    cmds.vnnNode(bg_shape, f"/{n_glue}", setPortDefaultValues=("source_index_a", "1"))
    cmds.vnnNode(bg_shape, f"/{n_glue}", setPortDefaultValues=("source_index_b", "0"))
    cmds.vnnNode(bg_shape, f"/{n_glue}", setPortDefaultValues=("max_distance", "4.0"))
    cmds.vnnNode(bg_shape, f"/{n_glue}", setPortDefaultValues=("stiffness", "5000"))
    cmds.vnnNode(bg_shape, f"/{n_set}", setPortDefaultValues=("iterations", "25"))
    cmds.vnnNode(bg_shape, f"/{n_out1}", setPortDefaultValues=("index", "1"))

    # Two separate make_nedo_cloth nodes both plugged straight into simulate_nedo.sources!
    _connect_fanin(bg_shape, "/input.layer_bottom", n_c0, "geometry", "bot", "Object")
    _connect_fanin(bg_shape, "/input.layer_top", n_c1, "geometry", "top", "Object")
    _connect_fanin(bg_shape, "/input.sphere_geo", n_col, "geometry", "sphere", "Object")
    _connect_fanin(bg_shape, "/input.ground_geo", n_col, "geometry", "ground", "Object")
    _connect_fanin(bg_shape, f"/{n_c0}.cloth_source", n_sim, "sources", "src0", "array<Object>")
    _connect_fanin(bg_shape, f"/{n_c1}.cloth_source", n_sim, "sources", "src1", "array<Object>")
    _connect_fanin(bg_shape, f"/{n_col}.collider", n_sim, "colliders", "col0", "array<Object>")
    _connect_fanin(bg_shape, f"/{n_glue}.constraint", n_sim, "constraints", "con0", "array<Object>")
    cmds.vnnConnect(bg_shape, f"/{n_set}.solver_settings", f"/{n_sim}.settings")
    cmds.vnnConnect(bg_shape, f"/{n_sim}.cloth_mesh", f"/{n_out0}.array")
    cmds.vnnConnect(bg_shape, f"/{n_sim}.cloth_mesh", f"/{n_out1}.array")
    cmds.vnnConnect(bg_shape, f"/{n_out0}.value", "/output.out_bottom")
    cmds.vnnConnect(bg_shape, f"/{n_out1}.value", "/output.out_top")
    cmds.vnnChangeBracket(bg_shape, "/", close=True)

    cmds.connectAttr(f"{bot_shape}.worldMesh[0]", f"{bg_shape}.layer_bottom")
    cmds.connectAttr(f"{top_shape}.worldMesh[0]", f"{bg_shape}.layer_top")
    cmds.connectAttr(f"{sphere_shape}.worldMesh[0]", f"{bg_shape}.sphere_geo")
    cmds.connectAttr(f"{ground_shape}.worldMesh[0]", f"{bg_shape}.ground_geo")
    if cmds.attributeQuery("time", node=bg_shape, exists=True):
        cmds.connectAttr("time1.outTime", f"{bg_shape}.time", force=True)

    _, out_b = _wire_output_mesh(bg_shape, "out_bottom", "simulated_layer_bottom")
    _, out_t = _wire_output_mesh(bg_shape, "out_top", "simulated_layer_top")

    for f in range(1, 15):
        cmds.currentTime(f, edit=True)
        cmds.pointPosition(f"{out_b}.vtx[0]", world=True)
        cmds.pointPosition(f"{out_t}.vtx[0]", world=True)
    nt = cmds.polyEvaluate(out_t, vertex=True)
    nb = cmds.polyEvaluate(out_b, vertex=True)
    yt = cmds.pointPosition(f"{out_t}.vtx[{nt // 2}]", world=True)[1]
    yb = cmds.pointPosition(f"{out_b}.vtx[{nb // 2}]", world=True)[1]
    print(f"[VERIFY GLUE] Frame 14: center bottom_y={yb:.2f}cm, top_patch_y={yt:.2f}cm (diff={abs(yt-yb):.2f}cm)")
    assert abs(yt - yb) < 2.5

    cmds.currentTime(1, edit=True)
    cmds.pointPosition(f"{out_b}.vtx[0]", world=True)
    cmds.pointPosition(f"{out_t}.vtx[0]", world=True)
    _save_scene("nedo_glue_demo.ma")


def main() -> int:
    cmds.loadPlugin("bifrostGraph")
    build_pin_demo()
    build_attach_demo()
    build_stitch_demo()
    build_glue_demo()
    print("\n[PASS] All 4 NeDO constraint demo scenes built and verified with native fan-in ports!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
