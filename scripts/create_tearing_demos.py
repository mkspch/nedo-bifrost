"""Generate two Maya 2027 Bifrost NeDO cloth-tearing demo scenes:

1. scenes/nedo_tear_pull_demo.ma
   - A cloth strip attached at its left and right ends to animated clamps
     (`nedo_attach_constraint.target_geometry`). As the clamps pull apart,
     the cloth stretches past `tear_threshold` and tears itself in two.

2. scenes/nedo_tear_knife_demo.ma
   - A taut vertical cloth sheet attached at its left and right edges,
     while an animated collider "knife" blade plunges through it and slices
     downward, dynamically tearing a gash along the blade's path.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCENES_DIR = ROOT / "scenes"


def _assign_lambert(obj: str, name: str, rgb: tuple[float, float, float]) -> None:
    import maya.cmds as cmds

    shd = cmds.shadingNode("lambert", asShader=True, name=name)
    cmds.setAttr(f"{shd}.color", rgb[0], rgb[1], rgb[2], type="double3")
    sg = cmds.sets(renderable=True, noSurfaceShader=True, empty=True, name=f"{name}SG")
    cmds.connectAttr(f"{shd}.outColor", f"{sg}.surfaceShader", force=True)
    cmds.sets(obj, edit=True, forceElement=sg)


def build_tear_pull_demo() -> Path:
    import maya.cmds as cmds

    cmds.file(new=True, force=True)
    cmds.currentUnit(linear="cm", time="film")
    cmds.playbackOptions(minTime=1, maxTime=60, animationStartTime=1, animationEndTime=60, playbackSpeed=0)
    cmds.currentTime(1, edit=True)

    # 1. Cloth strip: 80 x 40 cm, 20 x 10 quads (21 x 11 = 231 verts)
    sx, sy = 20, 10
    cloth_in = cmds.polyPlane(w=80, h=40, sx=sx, sy=sy, name="cloth_strip_in")[0]
    cmds.move(0, 50, 0, cloth_in)
    cmds.makeIdentity(cloth_in, apply=True, t=True, r=True, s=True)
    cmds.setAttr(f"{cloth_in}.visibility", 0)

    # Left & right edge vertex indices on (sx+1) x (sy+1) polyPlane
    left_ids = [str(r * (sx + 1) + 0) for r in range(sy + 1)]
    right_ids = [str(r * (sx + 1) + sx) for r in range(sy + 1)]

    # 2. Animated clamps pulling the two ends apart
    left_clamp = cmds.polyCube(w=4, h=6, d=44, name="left_clamp")[0]
    cmds.move(-42, 50, 0, left_clamp)
    cmds.setKeyframe(left_clamp, at="tx", t=1, v=-42)
    cmds.setKeyframe(left_clamp, at="tx", t=5, v=-42)
    cmds.setKeyframe(left_clamp, at="tx", t=40, v=-72)
    _assign_lambert(left_clamp, "clampMatL", (0.85, 0.25, 0.2))

    right_clamp = cmds.polyCube(w=4, h=6, d=44, name="right_clamp")[0]
    cmds.move(42, 50, 0, right_clamp)
    cmds.setKeyframe(right_clamp, at="tx", t=1, v=42)
    cmds.setKeyframe(right_clamp, at="tx", t=5, v=42)
    cmds.setKeyframe(right_clamp, at="tx", t=40, v=72)
    _assign_lambert(right_clamp, "clampMatR", (0.2, 0.45, 0.85))

    # Ground plane collider
    ground = cmds.polyPlane(w=300, h=300, sx=2, sy=2, name="ground_plane")[0]
    _assign_lambert(ground, "groundMat", (0.25, 0.25, 0.28))

    # 3. Bifrost Graph
    bg = cmds.createNode("bifrostGraphShape", name="nedoTearPullGraphShape")
    cmds.rename(cmds.listRelatives(bg, parent=True)[0], "nedoTearPullGraph")

    cmds.vnnCompound(bg, "/", createInputPort=("cloth_geo", "Object"))
    cmds.vnnCompound(bg, "/", createInputPort=("left_clamp_geo", "Object"))
    cmds.vnnCompound(bg, "/", createInputPort=("right_clamp_geo", "Object"))
    cmds.vnnCompound(bg, "/", createInputPort=("ground_geo", "Object"))
    cmds.vnnCompound(bg, "/", createOutputPort=("out_cloth", "Object"))

    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_collider")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_attach_constraint")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_attach_constraint")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")

    cmds.vnnNode(bg, "/make_nedo_cloth", createInputPort=("geometry.m0", "Object"))
    cmds.vnnNode(bg, "/make_nedo_cloth", setPortDefaultValues=("enable_tearing", "1"))
    cmds.vnnNode(bg, "/make_nedo_cloth", setPortDefaultValues=("tear_stretch", "1.16"))
    cmds.vnnNode(bg, "/make_nedo_cloth", setPortDefaultValues=("stretch_stiffness", "15"))
    cmds.vnnNode(bg, "/make_nedo_cloth", setPortDefaultValues=("area_stiffness", "15"))
    cmds.vnnNode(bg, "/make_nedo_cloth", setPortDefaultValues=("mass_density", "0.2"))
    cmds.vnnConnect(bg, ".cloth_geo", "/make_nedo_cloth.geometry.m0")

    cmds.vnnNode(bg, "/make_nedo_collider", createInputPort=("geometry.g0", "Object"))
    cmds.vnnConnect(bg, ".ground_geo", "/make_nedo_collider.geometry.g0")

    cmds.vnnNode(bg, "/nedo_attach_constraint", setPortDefaultValues=("vertex_indices", "{" + ", ".join(left_ids) + "}"))
    cmds.vnnNode(bg, "/nedo_attach_constraint", setPortDefaultValues=("stiffness", "5000"))
    cmds.vnnConnect(bg, ".left_clamp_geo", "/nedo_attach_constraint.target_geometry")

    cmds.vnnNode(bg, "/nedo_attach_constraint1", setPortDefaultValues=("vertex_indices", "{" + ", ".join(right_ids) + "}"))
    cmds.vnnNode(bg, "/nedo_attach_constraint1", setPortDefaultValues=("stiffness", "5000"))
    cmds.vnnConnect(bg, ".right_clamp_geo", "/nedo_attach_constraint1.target_geometry")

    cmds.vnnNode(bg, "/nedo_solver_settings", setPortDefaultValues=("iterations", "20"))
    cmds.vnnNode(bg, "/nedo_solver_settings", setPortDefaultValues=("damping", "1.5"))

    cmds.vnnNode(bg, "/simulate_nedo", createInputPort=("sources.s0", "array<Object>"))
    cmds.vnnNode(bg, "/simulate_nedo", createInputPort=("colliders.c0", "Object"))
    cmds.vnnNode(bg, "/simulate_nedo", createInputPort=("constraints.a0", "array<Object>"))
    cmds.vnnNode(bg, "/simulate_nedo", createInputPort=("constraints.a1", "array<Object>"))
    cmds.vnnConnect(bg, "/make_nedo_cloth.cloth_source", "/simulate_nedo.sources.s0")
    cmds.vnnConnect(bg, "/make_nedo_collider.collider", "/simulate_nedo.colliders.c0")
    cmds.vnnConnect(bg, "/nedo_attach_constraint.constraint", "/simulate_nedo.constraints.a0")
    cmds.vnnConnect(bg, "/nedo_attach_constraint1.constraint", "/simulate_nedo.constraints.a1")
    cmds.vnnConnect(bg, "/nedo_solver_settings.solver_settings", "/simulate_nedo.settings")
    cmds.vnnConnect(bg, "/simulate_nedo.cloth_mesh", "/get_from_array.array")
    cmds.vnnConnect(bg, "/get_from_array.value", ".out_cloth")

    cmds.connectAttr(f"{cloth_in}Shape.worldMesh[0]", f"{bg}.cloth_geo", force=True)
    cmds.connectAttr(f"{left_clamp}Shape.worldMesh[0]", f"{bg}.left_clamp_geo", force=True)
    cmds.connectAttr(f"{right_clamp}Shape.worldMesh[0]", f"{bg}.right_clamp_geo", force=True)
    cmds.connectAttr(f"{ground}Shape.worldMesh[0]", f"{bg}.ground_geo", force=True)

    # Maya mesh output
    g2m = cmds.createNode("bifrostGeoToMaya", name="tearPullGeoToMaya")
    cmds.connectAttr(f"{bg}.out_cloth", f"{g2m}.bifrostGeo", force=True)
    out_xform = cmds.createNode("transform", name="simulated_cloth_strip")
    out_shape = cmds.createNode("mesh", name="simulated_cloth_stripShape", parent=out_xform)
    cmds.connectAttr(f"{g2m}.mayaMesh[0]", f"{out_shape}.inMesh", force=True)
    _assign_lambert(out_xform, "clothMat", (0.88, 0.78, 0.62))

    # Verify tearing across frames 1..40
    print("\n=== VERIFY nedo_tear_pull_demo.ma (F1..F40) ===")
    for f in range(1, 41):
        cmds.currentTime(f, edit=True)
        nv = cmds.polyEvaluate(out_shape, vertex=True)
        nf = cmds.polyEvaluate(out_shape, face=True)
        bb = cmds.exactWorldBoundingBox(out_shape)
        if f in (1, 10, 15, 20, 25, 30, 35, 40):
            print(f"F{f:2d}: verts={nv:3d} faces={nf:3d} | X=[{bb[0]:6.1f},{bb[3]:6.1f}] Y=[{bb[1]:5.1f},{bb[4]:5.1f}]")

    cmds.currentTime(1, edit=True)
    out_path = SCENES_DIR / "nedo_tear_pull_demo.ma"
    cmds.file(rename=str(out_path))
    cmds.file(save=True, type="mayaAscii", force=True)
    print("SAVED:", out_path)
    return out_path


def build_tear_knife_demo() -> Path:
    import maya.cmds as cmds

    cmds.file(new=True, force=True)
    cmds.currentUnit(linear="cm", time="film")
    cmds.playbackOptions(minTime=1, maxTime=60, animationStartTime=1, animationEndTime=60, playbackSpeed=0)
    cmds.currentTime(1, edit=True)

    # 1. Two vertical cloth panels meeting at X=0:
    #    left:  X=[-40, 0], Y=[20, 100], Z=0  (10 x 20 quads -> 11 x 21 = 231 verts)
    #    right: X=[0, 40],  Y=[20, 100], Z=0  (10 x 20 quads -> 11 x 21 = 231 verts)
    sx, sy = 10, 20
    n_per_panel = (sx + 1) * (sy + 1)

    panel_l = cmds.polyPlane(w=40, h=80, sx=sx, sy=sy, name="curtain_left_in")[0]
    cmds.rotate(90, 0, 0, panel_l)
    cmds.move(-20, 60, 0, panel_l)
    cmds.makeIdentity(panel_l, apply=True, t=True, r=True, s=True)
    cmds.setAttr(f"{panel_l}.visibility", 0)

    panel_r = cmds.polyPlane(w=40, h=80, sx=sx, sy=sy, name="curtain_right_in")[0]
    cmds.rotate(90, 0, 0, panel_r)
    cmds.move(20, 60, 0, panel_r)
    cmds.makeIdentity(panel_r, apply=True, t=True, r=True, s=True)
    cmds.setAttr(f"{panel_r}.visibility", 0)

    # Outer edges attached to left_post (col=0 of panel_l) and right_post (col=sx of panel_r)
    left_outer_ids = [str(r * (sx + 1) + 0) for r in range(sy + 1)]
    right_outer_ids = [str(r * (sx + 1) + sx) for r in range(sy + 1)]

    # Center seam stitch pairs: right edge of panel_l (col=sx) <-> left edge of panel_r (col=0, offset by +n_per_panel)
    stitch_pairs: list[str] = []
    for r in range(sy + 1):
        vid_l = r * (sx + 1) + sx
        vid_r = n_per_panel + r * (sx + 1) + 0
        stitch_pairs.extend([str(vid_l), str(vid_r)])

    left_post = cmds.polyCube(w=4, h=84, d=4, name="left_post")[0]
    cmds.move(-42, 60, 0, left_post)
    cmds.setKeyframe(left_post, at="tx", t=1, v=-42)
    cmds.setKeyframe(left_post, at="tx", t=6, v=-43.0)
    _assign_lambert(left_post, "postMatL", (0.35, 0.35, 0.4))

    right_post = cmds.polyCube(w=4, h=84, d=4, name="right_post")[0]
    cmds.move(42, 60, 0, right_post)
    cmds.setKeyframe(right_post, at="tx", t=1, v=42)
    cmds.setKeyframe(right_post, at="tx", t=6, v=43.0)
    _assign_lambert(right_post, "postMatR", (0.35, 0.35, 0.4))

    # 2. Animated collider "knife" blade that plunges through X=0, Z=0 and slices down Y=98 -> 10
    knife = cmds.polyCube(w=6.0, h=14, d=42, sx=2, sy=3, sz=4, name="knife_collider")[0]
    cmds.setKeyframe(knife, at="tx", t=1, v=0)
    cmds.setKeyframe(knife, at="ty", t=1, v=98)
    cmds.setKeyframe(knife, at="tz", t=1, v=-26)
    cmds.setKeyframe(knife, at="ty", t=8, v=92)
    cmds.setKeyframe(knife, at="tz", t=8, v=4)
    cmds.setKeyframe(knife, at="ty", t=36, v=10)
    cmds.setKeyframe(knife, at="tz", t=36, v=4)
    _assign_lambert(knife, "knifeMat", (0.85, 0.15, 0.15))

    ground = cmds.polyPlane(w=300, h=300, sx=2, sy=2, name="ground_plane")[0]
    _assign_lambert(ground, "groundMat", (0.25, 0.25, 0.28))

    # 3. Bifrost Graph
    bg = cmds.createNode("bifrostGraphShape", name="nedoTearKnifeGraphShape")
    cmds.rename(cmds.listRelatives(bg, parent=True)[0], "nedoTearKnifeGraph")

    cmds.vnnCompound(bg, "/", createInputPort=("panel_left_geo", "Object"))
    cmds.vnnCompound(bg, "/", createInputPort=("panel_right_geo", "Object"))
    cmds.vnnCompound(bg, "/", createInputPort=("left_post_geo", "Object"))
    cmds.vnnCompound(bg, "/", createInputPort=("right_post_geo", "Object"))
    cmds.vnnCompound(bg, "/", createInputPort=("knife_geo", "Object"))
    cmds.vnnCompound(bg, "/", createInputPort=("ground_geo", "Object"))
    cmds.vnnCompound(bg, "/", createOutputPort=("out_left", "Object"))
    cmds.vnnCompound(bg, "/", createOutputPort=("out_right", "Object"))

    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_collider")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_attach_constraint")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_attach_constraint")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_stitch_constraint")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")

    # Both cloth panels in one make_nedo_cloth node (source 0 = left, source 1 = right)
    cmds.vnnNode(bg, "/make_nedo_cloth", createInputPort=("geometry.m0", "Object"))
    cmds.vnnNode(bg, "/make_nedo_cloth", createInputPort=("geometry.m1", "Object"))
    cmds.vnnNode(bg, "/make_nedo_cloth", setPortDefaultValues=("stretch_stiffness", "60"))
    cmds.vnnNode(bg, "/make_nedo_cloth", setPortDefaultValues=("area_stiffness", "60"))
    cmds.vnnNode(bg, "/make_nedo_cloth", setPortDefaultValues=("mass_density", "0.2"))
    cmds.vnnConnect(bg, ".panel_left_geo", "/make_nedo_cloth.geometry.m0")
    cmds.vnnConnect(bg, ".panel_right_geo", "/make_nedo_cloth.geometry.m1")

    cmds.vnnNode(bg, "/make_nedo_collider", createInputPort=("geometry.c0", "Object"))
    cmds.vnnNode(bg, "/make_nedo_collider", createInputPort=("geometry.c1", "Object"))
    cmds.vnnConnect(bg, ".knife_geo", "/make_nedo_collider.geometry.c0")
    cmds.vnnConnect(bg, ".ground_geo", "/make_nedo_collider.geometry.c1")

    # Attach left outer edge (source_index=0) to left_post
    cmds.vnnNode(bg, "/nedo_attach_constraint", setPortDefaultValues=("source_index", "0"))
    cmds.vnnNode(bg, "/nedo_attach_constraint", setPortDefaultValues=("vertex_indices", "{" + ", ".join(left_outer_ids) + "}"))
    cmds.vnnNode(bg, "/nedo_attach_constraint", setPortDefaultValues=("stiffness", "4000"))
    cmds.vnnConnect(bg, ".left_post_geo", "/nedo_attach_constraint.target_geometry")

    # Attach right outer edge (source_index=1) to right_post
    cmds.vnnNode(bg, "/nedo_attach_constraint1", setPortDefaultValues=("source_index", "1"))
    cmds.vnnNode(bg, "/nedo_attach_constraint1", setPortDefaultValues=("vertex_indices", "{" + ", ".join(right_outer_ids) + "}"))
    cmds.vnnNode(bg, "/nedo_attach_constraint1", setPortDefaultValues=("stiffness", "4000"))
    cmds.vnnConnect(bg, ".right_post_geo", "/nedo_attach_constraint1.target_geometry")

    # Breakable center stitch seam! Holds tightly under light tension, snaps wide open where the knife cuts.
    cmds.vnnNode(bg, "/nedo_stitch_constraint", setPortDefaultValues=("source_index", "0"))
    cmds.vnnNode(bg, "/nedo_stitch_constraint", setPortDefaultValues=("vertex_indices", "{" + ", ".join(stitch_pairs) + "}"))
    cmds.vnnNode(bg, "/nedo_stitch_constraint", setPortDefaultValues=("stiffness", "150"))
    cmds.vnnNode(bg, "/nedo_stitch_constraint", setPortDefaultValues=("break_distance", "0.35"))

    cmds.vnnNode(bg, "/nedo_solver_settings", setPortDefaultValues=("iterations", "25"))
    cmds.vnnNode(bg, "/nedo_solver_settings", setPortDefaultValues=("damping", "2.0"))
    cmds.vnnNode(bg, "/nedo_solver_settings", setPortDefaultValues=("collision_stiffness", "5000"))
    cmds.vnnNode(bg, "/nedo_solver_settings", setPortDefaultValues=("collision_thickness", "0.5"))

    cmds.vnnNode(bg, "/simulate_nedo", createInputPort=("sources.s0", "array<Object>"))
    cmds.vnnNode(bg, "/simulate_nedo", createInputPort=("colliders.c0", "Object"))
    cmds.vnnNode(bg, "/simulate_nedo", createInputPort=("constraints.a0", "array<Object>"))
    cmds.vnnNode(bg, "/simulate_nedo", createInputPort=("constraints.a1", "array<Object>"))
    cmds.vnnNode(bg, "/simulate_nedo", createInputPort=("constraints.st0", "array<Object>"))
    cmds.vnnConnect(bg, "/make_nedo_cloth.cloth_source", "/simulate_nedo.sources.s0")
    cmds.vnnConnect(bg, "/make_nedo_collider.collider", "/simulate_nedo.colliders.c0")
    cmds.vnnConnect(bg, "/nedo_attach_constraint.constraint", "/simulate_nedo.constraints.a0")
    cmds.vnnConnect(bg, "/nedo_attach_constraint1.constraint", "/simulate_nedo.constraints.a1")
    cmds.vnnConnect(bg, "/nedo_stitch_constraint.constraint", "/simulate_nedo.constraints.st0")
    cmds.vnnConnect(bg, "/nedo_solver_settings.solver_settings", "/simulate_nedo.settings")

    cmds.vnnConnect(bg, "/simulate_nedo.cloth_mesh", "/get_from_array.array")
    cmds.vnnNode(bg, "/get_from_array", setPortDefaultValues=("index", "0"))
    cmds.vnnConnect(bg, "/get_from_array.value", ".out_left")

    cmds.vnnConnect(bg, "/simulate_nedo.cloth_mesh", "/get_from_array1.array")
    cmds.vnnNode(bg, "/get_from_array1", setPortDefaultValues=("index", "1"))
    cmds.vnnConnect(bg, "/get_from_array1.value", ".out_right")

    cmds.connectAttr(f"{panel_l}Shape.worldMesh[0]", f"{bg}.panel_left_geo", force=True)
    cmds.connectAttr(f"{panel_r}Shape.worldMesh[0]", f"{bg}.panel_right_geo", force=True)
    cmds.connectAttr(f"{left_post}Shape.worldMesh[0]", f"{bg}.left_post_geo", force=True)
    cmds.connectAttr(f"{right_post}Shape.worldMesh[0]", f"{bg}.right_post_geo", force=True)
    cmds.connectAttr(f"{knife}Shape.worldMesh[0]", f"{bg}.knife_geo", force=True)
    cmds.connectAttr(f"{ground}Shape.worldMesh[0]", f"{bg}.ground_geo", force=True)

    g2m_l = cmds.createNode("bifrostGeoToMaya", name="curtainLeftGeoToMaya")
    cmds.connectAttr(f"{bg}.out_left", f"{g2m_l}.bifrostGeo", force=True)
    out_l_xf = cmds.createNode("transform", name="simulated_curtain_left")
    out_l_sh = cmds.createNode("mesh", name="simulated_curtain_leftShape", parent=out_l_xf)
    cmds.connectAttr(f"{g2m_l}.mayaMesh[0]", f"{out_l_sh}.inMesh", force=True)
    _assign_lambert(out_l_xf, "curtainMatL", (0.28, 0.62, 0.78))

    g2m_r = cmds.createNode("bifrostGeoToMaya", name="curtainRightGeoToMaya")
    cmds.connectAttr(f"{bg}.out_right", f"{g2m_r}.bifrostGeo", force=True)
    out_r_xf = cmds.createNode("transform", name="simulated_curtain_right")
    out_r_sh = cmds.createNode("mesh", name="simulated_curtain_rightShape", parent=out_r_xf)
    cmds.connectAttr(f"{g2m_r}.mayaMesh[0]", f"{out_r_sh}.inMesh", force=True)
    _assign_lambert(out_r_xf, "curtainMatR", (0.35, 0.72, 0.68))

    print("\n=== VERIFY BREAKABLE-STITCH nedo_tear_knife_demo.ma (F1..F40) ===")
    for f in range(1, 41):
        cmds.currentTime(f, edit=True)
        # Measure gap at top seam (row=sy), mid seam (row=sy//2), bottom seam (row=0)
        p_tl = cmds.pointPosition(f"{out_l_sh}.vtx[{sy * (sx + 1) + sx}]", w=True)
        p_tr = cmds.pointPosition(f"{out_r_sh}.vtx[{sy * (sx + 1) + 0}]", w=True)
        p_ml = cmds.pointPosition(f"{out_l_sh}.vtx[{(sy // 2) * (sx + 1) + sx}]", w=True)
        p_mr = cmds.pointPosition(f"{out_r_sh}.vtx[{(sy // 2) * (sx + 1) + 0}]", w=True)
        p_bl = cmds.pointPosition(f"{out_l_sh}.vtx[{0 * (sx + 1) + sx}]", w=True)
        p_br = cmds.pointPosition(f"{out_r_sh}.vtx[{0 * (sx + 1) + 0}]", w=True)
        d_top = ((p_tl[0]-p_tr[0])**2 + (p_tl[1]-p_tr[1])**2 + (p_tl[2]-p_tr[2])**2) ** 0.5
        d_mid = ((p_ml[0]-p_mr[0])**2 + (p_ml[1]-p_mr[1])**2 + (p_ml[2]-p_mr[2])**2) ** 0.5
        d_bot = ((p_bl[0]-p_br[0])**2 + (p_bl[1]-p_br[1])**2 + (p_bl[2]-p_br[2])**2) ** 0.5
        ky = cmds.getAttr(f"{knife}.ty")
        kz = cmds.getAttr(f"{knife}.tz")
        if f in (1, 6, 10, 15, 20, 25, 30, 35, 40):
            print(f"F{f:2d}: knife=({ky:4.1f},{kz:5.1f}) | seam_gap top={d_top:5.2f} mid={d_mid:5.2f} bot={d_bot:5.2f} cm")

    cmds.currentTime(1, edit=True)
    out_path = SCENES_DIR / "nedo_tear_knife_demo.ma"
    cmds.file(rename=str(out_path))
    cmds.file(save=True, type="mayaAscii", force=True)
    print("SAVED:", out_path)
    return out_path


def main() -> None:
    import sys
    import maya.standalone

    maya.standalone.initialize()
    import maya.cmds as cmds

    cmds.loadPlugin("bifrostGraph")
    if "--knife-only" not in sys.argv:
        build_tear_pull_demo()
    build_tear_knife_demo()


if __name__ == "__main__":
    main()
