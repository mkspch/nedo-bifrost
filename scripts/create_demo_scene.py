"""Create a ready-to-play Maya 2027 NeDO Bifrost cloth drape demo scene.

Generates scenes/nedo_cloth_demo.ma using 100% native Bifrost fan-in conventions:
- Subdivided cloth sheet (100x100 cm at Y=75 cm) -> make_nedo_cloth (fan-in geometry)
- Sphere collider (radius 22 cm at Y=30 cm) + Ground plane collider (300x300 cm at Y=0)
  -> native Simulation::Common::collider (fan-in geometry)
- Wired straight into Simulation::NeDO::simulate_nedo (fan-in sources & colliders)
"""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACK_CFG = ROOT / "pack" / "nedo_pack_config.json"
OUT_SCENE = ROOT / "scenes" / "nedo_cloth_demo.ma"

os.environ["BIFROST_LIB_CONFIG_FILES"] = str(PACK_CFG)

import maya.standalone
maya.standalone.initialize(name="python")

import maya.cmds as cmds


def _connect_fanin(bg_shape: str, src_port: str, dst_node: str, fanin_port: str, sub_name: str, port_type: str = "Object"):
    cmds.vnnNode(bg_shape, f"/{dst_node}", createInputPort=(f"{fanin_port}.{sub_name}", port_type))
    cmds.vnnConnect(bg_shape, src_port, f"/{dst_node}.{fanin_port}.{sub_name}")


def main() -> int:
    cmds.loadPlugin("bifrostGraph")
    cmds.file(new=True, force=True)

    cmds.currentUnit(time="film")
    cmds.playbackOptions(minTime=1, maxTime=120, animationStartTime=1, animationEndTime=120)
    cmds.currentTime(1, edit=True)

    # 1. Input cloth mesh (100x100 cm, 20x20 subdivisions, raised to Y=75 cm)
    cloth_in = cmds.polyPlane(name="cloth_input", width=100, height=100, subdivisionsX=20, subdivisionsY=20)[0]
    cmds.move(0, 75, 0, cloth_in)
    cmds.makeIdentity(cloth_in, apply=True, translate=True)
    cloth_shape = cmds.listRelatives(cloth_in, shapes=True)[0]
    cmds.setAttr(f"{cloth_in}.visibility", 0)

    # 2. Sphere collider (radius 22 cm at Y=30 cm) + Ground plane collider (Y=0)
    sphere_col = cmds.polySphere(name="sphere_collider", radius=22, subdivisionsX=24, subdivisionsY=16)[0]
    cmds.move(0, 30, 0, sphere_col)
    cmds.makeIdentity(sphere_col, apply=True, translate=True)
    sphere_shape = cmds.listRelatives(sphere_col, shapes=True)[0]

    ground_col = cmds.polyPlane(name="ground_collider", width=300, height=300, subdivisionsX=4, subdivisionsY=4)[0]
    ground_shape = cmds.listRelatives(ground_col, shapes=True)[0]

    # 3. Build Bifrost Graph (native MPM/Nucleus fan-in style!)
    bg_xform = cmds.createNode("transform", name="nedoClothGraph")
    bg_shape = cmds.createNode("bifrostGraphShape", name="nedoClothGraphShape", parent=bg_xform)

    cmds.vnnChangeBracket(bg_shape, "/", open=True)
    cmds.vnnCompound(bg_shape, "/", addIONode=True)
    cmds.vnnCompound(bg_shape, "/", addIONode=False)
    cmds.vnnCompound(bg_shape, "/", createInputPort=("cloth_geo", "Object"))
    cmds.vnnCompound(bg_shape, "/", createInputPort=("sphere_geo", "Object"))
    cmds.vnnCompound(bg_shape, "/", createInputPort=("ground_geo", "Object"))
    cmds.vnnCompound(bg_shape, "/", createOutputPort=("out_cloth", "Object"))

    n_cloth = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")[0]
    n_col   = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Simulation::Common,collider")[0]
    n_set   = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")[0]
    n_sim   = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")[0]
    n_get   = cmds.vnnCompound(bg_shape, "/", addNode="BifrostGraph,Core::Array,get_from_array")[0]

    cmds.vnnNode(bg_shape, f"/{n_set}", setPortDefaultValues=("start_frame", "1"))
    cmds.vnnNode(bg_shape, f"/{n_set}", setPortDefaultValues=("scene_units_in_meters", "0.01"))
    cmds.vnnNode(bg_shape, f"/{n_set}", setPortDefaultValues=("iterations", "25"))
    cmds.vnnNode(bg_shape, f"/{n_set}", setPortDefaultValues=("prevent_intersections", "true"))
    cmds.vnnNode(bg_shape, f"/{n_set}", setPortDefaultValues=("enable_cuda_graph", "true"))
    cmds.vnnNode(bg_shape, f"/{n_set}", setPortDefaultValues=("enable_memory_cache", "true"))

    _connect_fanin(bg_shape, "/input.cloth_geo", n_cloth, "geometry", "cloth0", "Object")
    _connect_fanin(bg_shape, "/input.sphere_geo", n_col, "geometry", "sphere0", "Object")
    _connect_fanin(bg_shape, "/input.ground_geo", n_col, "geometry", "ground0", "Object")
    _connect_fanin(bg_shape, f"/{n_cloth}.cloth_source", n_sim, "sources", "src0", "array<Object>")
    _connect_fanin(bg_shape, f"/{n_col}.collider", n_sim, "colliders", "col0", "array<Object>")
    cmds.vnnConnect(bg_shape, f"/{n_set}.solver_settings", f"/{n_sim}.settings")
    cmds.vnnConnect(bg_shape, f"/{n_sim}.cloth_mesh", f"/{n_get}.array")
    cmds.vnnConnect(bg_shape, f"/{n_get}.value", "/output.out_cloth")
    cmds.vnnChangeBracket(bg_shape, "/", close=True)

    cmds.connectAttr(f"{cloth_shape}.worldMesh[0]", f"{bg_shape}.cloth_geo")
    cmds.connectAttr(f"{sphere_shape}.worldMesh[0]", f"{bg_shape}.sphere_geo")
    cmds.connectAttr(f"{ground_shape}.worldMesh[0]", f"{bg_shape}.ground_geo")
    if cmds.attributeQuery("time", node=bg_shape, exists=True):
        cmds.connectAttr("time1.outTime", f"{bg_shape}.time", force=True)

    geo_to_maya = cmds.createNode("bifrostGeoToMaya", name="nedoClothToMaya")
    cloth_out = cmds.createNode("transform", name="simulated_cloth")
    cloth_out_shape = cmds.createNode("mesh", name="simulated_clothShape", parent=cloth_out)
    cmds.connectAttr(f"{bg_shape}.out_cloth", f"{geo_to_maya}.bifrostGeo")
    cmds.connectAttr(f"{geo_to_maya}.mayaMesh[0]", f"{cloth_out_shape}.inMesh")
    cmds.sets(cloth_out_shape, edit=True, forceElement="initialShadingGroup")

    # Verify drape over the sphere across frames 1..15
    for f in range(1, 16):
        cmds.currentTime(f, edit=True)
        cmds.pointPosition(f"{cloth_out_shape}.vtx[0]", world=True)
    n_verts = cmds.polyEvaluate(cloth_out_shape, vertex=True)
    ys = [cmds.pointPosition(f"{cloth_out_shape}.vtx[{i}]", world=True)[1] for i in range(n_verts)]
    print(f"[VERIFY] Frame 15 cloth drape: verts={n_verts}, min_y={min(ys):.2f}cm, max_y={max(ys):.2f}cm (sphere top=52.0cm)")
    assert max(ys) > 48.0 and min(ys) < max(ys) - 5.0, "Cloth should drape over the sphere!"

    cmds.currentTime(1, edit=True)
    cmds.pointPosition(f"{cloth_out_shape}.vtx[0]", world=True)

    OUT_SCENE.parent.mkdir(parents=True, exist_ok=True)
    cmds.file(rename=str(OUT_SCENE))
    cmds.file(save=True, type="mayaAscii", force=True)
    print(f"[SAVED] Demo scene written to: {OUT_SCENE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
