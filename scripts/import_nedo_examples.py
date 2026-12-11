"""Import all 11 official NeDO example datasets (`nedo-examples/nedo-examples`) into
native Maya + Bifrost NeDO scenes under `scenes/examples/`.

Run with Maya 2027 `mayapy.exe`:
    $env:BIFROST_LIB_CONFIG_FILES = "c:/Users/markus.pchalek/Documents/_dev/NeDO/pack/nedo_pack_config.json"
    & "C:/Program Files/Autodesk/Maya2027/bin/mayapy.exe" scripts/import_nedo_examples.py [--only ballet,kick,...]
"""
from __future__ import annotations

import argparse
import math
import os
import sys
import time
from collections import Counter
from pathlib import Path

import imath
import numpy as np
from alembic.Abc import OArchive
from alembic.AbcCoreAbstract import TimeSampling
from alembic.AbcGeom import OPolyMesh, OPolyMeshSchemaSample, OXform

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES_DIR = ROOT / "nedo-examples" / "nedo-examples"
CONFIGS_DIR = ROOT / "third_party" / "nedo" / "examples" / "configs"
OUT_SCENES_DIR = ROOT / "scenes" / "examples"
OUT_CACHE_DIR = OUT_SCENES_DIR / "cache"
PACK_CONFIG = ROOT / "pack" / "nedo_pack_config.json"

os.environ["BIFROST_LIB_CONFIG_FILES"] = str(PACK_CONFIG)

import maya.standalone  # noqa: E402

maya.standalone.initialize()

import maya.api.OpenMaya as om2  # noqa: E402
import maya.cmds as cmds  # noqa: E402

cmds.loadPlugin("bifrostGraph", quiet=True)
cmds.loadPlugin("AbcImport", quiet=True)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _parse_scalar(val: str):
    v = val.strip()
    if v in ("true", "True"):
        return True
    if v in ("false", "False"):
        return False
    if v in ("null", "None", "~"):
        return None
    if v.startswith("[") and v.endswith("]"):
        inner = v[1:-1].strip()
        return [_parse_scalar(x) for x in inner.split(",")] if inner else []
    try:
        return int(v)
    except ValueError:
        pass
    try:
        return float(v)
    except ValueError:
        return v.strip('"').strip("'")


def load_example_yaml(name: str) -> dict:
    p = CONFIGS_DIR / f"{name}.yaml"
    if not p.exists():
        return {}
    root: dict = {}
    cur_section: dict | None = None
    for raw in p.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        indent = len(line) - len(line.lstrip())
        if ":" not in line:
            continue
        k, v = line.strip().split(":", 1)
        k, v = k.strip(), v.strip()
        if indent == 0:
            if not v:
                cur_section = {}
                root[k] = cur_section
            else:
                cur_section = None
                root[k] = _parse_scalar(v)
        elif cur_section is not None:
            cur_section[k] = _parse_scalar(v) if v else {}
    return root


def fps_to_maya_unit(fps: float) -> tuple[str, float]:
    if abs(fps - 30.0) < 1.5:
        return "ntsc", 30.0
    if abs(fps - 25.0) < 1.0:
        return "pal", 25.0
    return "film", 24.0


def write_animated_abc(
    abc_path: Path,
    vertices_cm: np.ndarray,  # (T, N, 3) float32
    triangles: np.ndarray,    # (F, 3) int32
    fps: float,
    mesh_name: str = "body",
) -> None:
    """Write a fast Ogawa Alembic animated mesh with frame 1 == sample 0."""
    abc_path.parent.mkdir(parents=True, exist_ok=True)
    archive = OArchive(str(abc_path))
    ts = TimeSampling(1.0 / fps, 1.0 / fps)  # sample 0 at t = 1/fps == Maya frame 1
    ts_idx = archive.addTimeSampling(ts)

    xform = OXform(archive.getTop(), mesh_name)
    mesh = OPolyMesh(xform, f"{mesh_name}Shape", ts_idx)
    schema = mesh.getSchema()

    n_frames, n_verts, _ = vertices_cm.shape
    n_faces = len(triangles)

    face_counts = imath.IntArray(n_faces)
    np.asarray(face_counts)[:] = 3
    face_indices = imath.IntArray(n_faces * 3)
    # Alembic OPolyMesh uses clockwise winding; reverse triangles so Maya AbcImport restores CCW outward normals
    np.asarray(face_indices)[:] = triangles[:, ::-1].astype(np.int32).ravel()

    pts = imath.V3fArray(n_verts)
    pts_view = np.asarray(pts)

    for fi in range(n_frames):
        pts_view[:] = vertices_cm[fi]
        if fi == 0:
            sample = OPolyMeshSchemaSample(pts, face_indices, face_counts)
        else:
            sample = OPolyMeshSchemaSample(pts)
        schema.set(sample)


def create_maya_mesh(
    name: str,
    vertices_cm: np.ndarray,   # (N, 3) float32/float64
    triangles: np.ndarray,     # (F, 3) int32
    visible: bool = True,
) -> tuple[str, str]:
    """Create a Maya polygon mesh via OpenMaya API2 (fast even for 30k+ verts)."""
    n_verts = len(vertices_cm)
    n_faces = len(triangles)
    pts = om2.MPointArray(
        [om2.MPoint(float(v[0]), float(v[1]), float(v[2])) for v in vertices_cm]
    )
    counts = om2.MIntArray([3] * n_faces)
    connects = om2.MIntArray(triangles.astype(np.int32).ravel().tolist())

    fn = om2.MFnMesh()
    mobj = fn.create(pts, counts, connects)
    xform_dag = om2.MFnDagNode(mobj)
    xform_name = cmds.rename(xform_dag.fullPathName(), name)
    shapes = cmds.listRelatives(xform_name, shapes=True, fullPath=True) or []
    shape_name = cmds.rename(shapes[0], f"{name}Shape")
    cmds.sets(xform_name, edit=True, forceElement="initialShadingGroup")
    if not visible:
        cmds.setAttr(f"{xform_name}.visibility", 0)
    return xform_name, shape_name


def extract_tet_boundary_triangles(tets: np.ndarray, verts: np.ndarray) -> np.ndarray:
    """Extract outward-oriented boundary triangles of a tetrahedral mesh."""
    # Each tet (a, b, c, d) has 4 faces: (a,b,c), (a,b,d), (a,c,d), (b,c,d)
    f0 = tets[:, [0, 2, 1]]
    f1 = tets[:, [0, 1, 3]]
    f2 = tets[:, [1, 2, 3]]
    f3 = tets[:, [2, 0, 3]]
    all_faces = np.vstack([f0, f1, f2, f3])
    sorted_faces = np.sort(all_faces, axis=1)
    # Count unique sorted faces
    uniq, idx, counts = np.unique(sorted_faces, axis=0, return_index=True, return_counts=True)
    bnd = all_faces[idx[counts == 1]].copy()
    # Ensure outward orientation relative to mesh centroid (or tet opposite vertex)
    center = verts.mean(axis=0)
    v0 = verts[bnd[:, 0]]
    v1 = verts[bnd[:, 1]]
    v2 = verts[bnd[:, 2]]
    nrm = np.cross(v1 - v0, v2 - v0)
    outward = np.sum(nrm * (v0 - center), axis=1) < 0
    bnd[outward] = bnd[outward][:, [0, 2, 1]]
    return bnd.astype(np.int32)


def set_bifrost_settings(bg: str, cfg: dict) -> None:
    """Apply NeDO YAML physics/solver parameters onto /nedo_solver_settings."""
    phys = cfg.get("physics", {})
    solv = cfg.get("solver", {})

    def set_val(port: str, val: str):
        cmds.vnnNode(bg, "/nedo_solver_settings", setPortDefaultValues=(port, val))

    set_val("start_frame", "1")
    set_val("scene_units_in_meters", "0.01")
    if "dt" in phys:
        substeps = max(1, round((1.0 / 30.0) / max(float(phys["dt"]), 1e-6)))
        set_val("substeps", str(substeps))
    if "gravity" in phys:
        g = float(phys["gravity"])
        if abs(g) < 1e-6:
            set_val("enable_gravity", "0")
            set_val("gravity", "{0, 0, 0}")
        else:
            set_val("enable_gravity", "1")
            set_val("gravity", f"{{0, {-abs(g)}, 0}}")
    if "damping_rate" in phys:
        set_val("damping", str(float(phys["damping_rate"])))
    if "body_contact_radius" in phys:
        set_val("collision_thickness", str(float(phys["body_contact_radius"]) * 100.0))
    if "body_contact_stiffness" in phys:
        set_val("collision_stiffness", str(float(phys["body_contact_stiffness"])))
    if "cloth_contact_radius" in phys:
        set_val("self_collision_thickness", str(float(phys["cloth_contact_radius"]) * 100.0))
    if "cloth_contact_stiffness" in phys:
        set_val("self_collision_stiffness", str(float(phys["cloth_contact_stiffness"])))

    if "iterations" in solv:
        set_val("iterations", str(int(solv["iterations"])))
    if "query_radius" in solv:
        set_val("collision_search_radius", str(float(solv["query_radius"]) * 100.0))
    if "dat" in solv:
        set_val("prevent_intersections", "1" if solv["dat"] else "0")
    if "dat_gamma" in solv:
        set_val("intersection_safety", str(float(solv["dat_gamma"])))
    if "cuda_graph" in solv:
        set_val("enable_cuda_graph", "1" if solv["cuda_graph"] else "0")


def format_int_array(arr: np.ndarray) -> str:
    return "{" + ",".join(str(int(x)) for x in arr.ravel()) + "}"


def format_float_array(arr: np.ndarray) -> str:
    return "{" + ",".join(f"{float(x):.6g}" for x in arr.ravel()) + "}"


def build_garment_example(name: str) -> Path:
    """Build one of the 8 animated garment + collider scenes."""
    t0 = time.perf_counter()
    ex_dir = EXAMPLES_DIR / name
    cfg = load_example_yaml(name)
    mat = cfg.get("material", {})

    body_npz = np.load(ex_dir / "body.npz")
    garm_npz = np.load(ex_dir / "garment.npz")

    body_verts_m = body_npz["vertices"].astype(np.float32)  # (T, Nb, 3)
    ts = body_npz["timestamps"]
    raw_fps = (len(ts) - 1) / (ts[-1] - ts[0]) if len(ts) > 1 and ts[-1] > ts[0] else 30.0
    maya_unit, fps = fps_to_maya_unit(raw_fps)
    n_frames = len(body_verts_m)

    if cfg.get("exclude_hand_contact", False) and "body_triangles_without_hands" in body_npz:
        body_tris = body_npz["body_triangles_without_hands"].astype(np.int32)
    else:
        body_tris = body_npz["body_triangles"].astype(np.int32)

    # Export animated body to Ogawa Alembic (cm)
    safe_name = name.replace("-", "_")
    abc_path = OUT_CACHE_DIR / f"{safe_name}_body.abc"
    write_animated_abc(abc_path, body_verts_m * 100.0, body_tris, fps=fps, mesh_name=f"{safe_name}_body")

    # Fresh Maya scene
    cmds.file(new=True, force=True)
    cmds.currentUnit(linear="cm", time=maya_unit)
    cmds.playbackOptions(minTime=1, maxTime=n_frames, animationStartTime=1, animationEndTime=n_frames, playbackSpeed=0)
    cmds.currentTime(1, edit=True)

    # Import animated collider Alembic
    cmds.AbcImport(str(abc_path).replace("\\", "/"), mode="import")
    body_shape = f"{safe_name}_bodyShape"
    if not cmds.objExists(body_shape):
        # Find imported mesh shape
        meshes = cmds.ls(type="mesh")
        body_shape = meshes[0]
    cmds.sets(cmds.listRelatives(body_shape, parent=True)[0], edit=True, forceElement="initialShadingGroup")

    # Create garment start-pose mesh (hidden; Bifrost renders the simulated output)
    cloth_pos_cm = garm_npz["cloth_positions"].astype(np.float32) * 100.0
    cloth_rest_cm = garm_npz["rest"].astype(np.float32) * 100.0
    cloth_tris = garm_npz["triangles"].astype(np.int32)

    garm_xform, garm_shape = create_maya_mesh(f"{safe_name}_garment_in", cloth_pos_cm, cloth_tris, visible=False)
    has_distinct_rest = bool(np.max(np.abs(cloth_rest_cm - cloth_pos_cm)) > 1e-3)
    rest_shape = None
    if has_distinct_rest:
        _, rest_shape = create_maya_mesh(f"{safe_name}_garment_rest", cloth_rest_cm, cloth_tris, visible=False)

    # Build Bifrost Graph
    bg = cmds.createNode("bifrostGraphShape", name=f"nedo_{safe_name}_graphShape")
    bg_xform = cmds.listRelatives(bg, parent=True)[0]
    cmds.rename(bg_xform, f"nedo_{safe_name}_graph")

    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_collider")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")

    cmds.vnnCompound(bg, "/", createInputPort=("garment_geo", "Object"))
    cmds.vnnCompound(bg, "/", createInputPort=("collider_geo", "Object"))
    cmds.vnnCompound(bg, "/", createOutputPort=("out_cloth", "Object"))

    cmds.vnnNode(bg, "/make_nedo_cloth", createInputPort=("geometry.m0", "Object"))
    cmds.vnnConnect(bg, ".garment_geo", "/make_nedo_cloth.geometry.m0")

    # Apply cloth material from YAML
    if "density" in mat:
        cmds.vnnNode(bg, "/make_nedo_cloth", setPortDefaultValues=("density", str(float(mat["density"]))))
    if "tri_ke" in mat:
        cmds.vnnNode(bg, "/make_nedo_cloth", setPortDefaultValues=("stretch_stiffness", str(float(mat["tri_ke"]))))
    if "tri_ka" in mat:
        cmds.vnnNode(bg, "/make_nedo_cloth", setPortDefaultValues=("area_stiffness", str(float(mat["tri_ka"]))))
    if "edge_ke" in mat:
        cmds.vnnNode(bg, "/make_nedo_cloth", setPortDefaultValues=("bend_stiffness", str(float(mat["edge_ke"]))))
    if "friction" in mat:
        cmds.vnnNode(bg, "/make_nedo_cloth", setPortDefaultValues=("friction", str(float(mat["friction"]))))

    if has_distinct_rest and rest_shape is not None:
        cmds.vnnCompound(bg, "/", createInputPort=("garment_rest_geo", "Object"))
        cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Geometry::Properties,get_point_position")
        cmds.vnnConnect(bg, ".garment_rest_geo", "/get_point_position.geometry")
        cmds.vnnConnect(bg, "/get_point_position.point_position", "/make_nedo_cloth.reference_point_position")
        cmds.connectAttr(f"{rest_shape}.worldMesh[0]", f"{bg}.garment_rest_geo")

    # Collider
    cmds.vnnNode(bg, "/make_nedo_collider", createInputPort=("geometry.c0", "Object"))
    cmds.vnnConnect(bg, ".collider_geo", "/make_nedo_collider.geometry.c0")
    if "friction" in mat:
        cmds.vnnNode(bg, "/make_nedo_collider", setPortDefaultValues=("friction", str(float(mat["friction"]))))

    # Solver settings
    set_bifrost_settings(bg, cfg)

    # Wire simulate_nedo
    cmds.vnnNode(bg, "/simulate_nedo", createInputPort=("sources.s0", "array<Object>"))
    cmds.vnnNode(bg, "/simulate_nedo", createInputPort=("colliders.k0", "Object"))
    cmds.vnnConnect(bg, "/make_nedo_cloth.cloth_source", "/simulate_nedo.sources.s0")
    cmds.vnnConnect(bg, "/make_nedo_collider.collider", "/simulate_nedo.colliders.k0")
    cmds.vnnConnect(bg, "/nedo_solver_settings.solver_settings", "/simulate_nedo.settings")

    # Constraints: body attachments & garment stitches
    c_idx = 0
    if "cloth_vertex_ids" in garm_npz and len(garm_npz["cloth_vertex_ids"]) > 0:
        att_ids = garm_npz["cloth_vertex_ids"].astype(np.int32)
        att_stiff = float(cfg.get("attachment_stiffness", 1000.0))
        cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_attach_constraint")
        cmds.vnnNode(bg, "/nedo_attach_constraint", setPortDefaultValues=("indices", format_int_array(att_ids)))
        cmds.vnnNode(bg, "/nedo_attach_constraint", setPortDefaultValues=("stiffness", str(att_stiff)))
        cmds.vnnNode(bg, "/simulate_nedo", createInputPort=(f"constraints.c{c_idx}", "array<Object>"))
        cmds.vnnConnect(bg, "/nedo_attach_constraint.constraint", f"/simulate_nedo.constraints.c{c_idx}")
        c_idx += 1

    if "stitch_indices" in garm_npz and len(garm_npz["stitch_indices"]) > 0:
        st_ids = garm_npz["stitch_indices"].astype(np.int32)
        st_ratios = garm_npz["stitch_ratio"].astype(np.float32)
        st_stiff = float(cfg.get("stitch_stiffness", 1000.0))
        cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_stitch_constraint")
        cmds.vnnNode(bg, "/nedo_stitch_constraint", setPortDefaultValues=("indices", format_int_array(st_ids)))
        cmds.vnnNode(bg, "/nedo_stitch_constraint", setPortDefaultValues=("ratios", format_float_array(st_ratios)))
        cmds.vnnNode(bg, "/nedo_stitch_constraint", setPortDefaultValues=("stiffness", str(st_stiff)))
        cmds.vnnNode(bg, "/simulate_nedo", createInputPort=(f"constraints.c{c_idx}", "array<Object>"))
        cmds.vnnConnect(bg, "/nedo_stitch_constraint.constraint", f"/simulate_nedo.constraints.c{c_idx}")
        c_idx += 1

    # Output first cloth mesh for clean viewport rendering
    cmds.vnnConnect(bg, "/simulate_nedo.cloth_mesh", "/get_from_array.array")
    cmds.vnnConnect(bg, "/get_from_array.value", ".out_cloth")

    cmds.connectAttr(f"{garm_shape}.worldMesh[0]", f"{bg}.garment_geo")
    cmds.connectAttr(f"{body_shape}.worldMesh[0]", f"{bg}.collider_geo")

    OUT_SCENES_DIR.mkdir(parents=True, exist_ok=True)
    out_ma = OUT_SCENES_DIR / f"nedo_example_{safe_name}.ma"
    cmds.file(rename=str(out_ma))
    cmds.file(save=True, type="mayaAscii", force=True)
    print(f"[OK] {out_ma.name} ({n_frames}f @ {fps:.0f}fps, {len(cloth_pos_cm)} cloth verts, {len(body_verts_m[0])} body verts) in {time.perf_counter()-t0:.1f}s")
    return out_ma


def build_twist_example() -> Path:
    """Build the `twist` example: cloth strip with top & bottom edges twisted ±3 turns."""
    t0 = time.perf_counter()
    ex_dir = EXAMPLES_DIR / "twist"
    cfg = load_example_yaml("twist")
    mat = cfg.get("material", {})
    sc = cfg.get("scene", {})

    garm_npz = np.load(ex_dir / "garment.npz")
    cloth_pos_cm = garm_npz["cloth_positions"].astype(np.float32) * 100.0
    cloth_tris = garm_npz["triangles"].astype(np.int32)

    # Pin top and bottom edge vertices
    ymin, ymax = cloth_pos_cm[:, 1].min(), cloth_pos_cm[:, 1].max()
    pin_mask = np.isclose(cloth_pos_cm[:, 1], ymin, atol=1e-2) | np.isclose(cloth_pos_cm[:, 1], ymax, atol=1e-2)
    pin_indices = np.nonzero(pin_mask)[0].astype(np.int32)
    initial_pins = cloth_pos_cm[pin_indices].copy()

    fps = 30.0
    turns = float(sc.get("turns_per_side", 3.0))
    ang_vel = float(sc.get("angular_velocity", math.pi / 3.0))
    duration = 2.0 * math.pi * turns / ang_vel
    n_frames = int(round(duration * fps)) + 1

    # Build animated target mesh (triangle strip of pinned vertices) in Alembic
    pin_frames = np.zeros((n_frames, len(pin_indices), 3), dtype=np.float32)
    signs = np.sign(initial_pins[:, 1])
    for fi in range(n_frames):
        elapsed = fi / fps
        ang = signs * elapsed * ang_vel
        c = np.cos(ang)
        s = np.sin(ang)
        pin_frames[fi, :, 0] = initial_pins[:, 0] * c + initial_pins[:, 2] * s
        pin_frames[fi, :, 1] = initial_pins[:, 1]
        pin_frames[fi, :, 2] = -initial_pins[:, 0] * s + initial_pins[:, 2] * c

    # Dummy triangles referencing the pin vertices so Alembic writes a valid OPolyMesh
    dummy_tris = np.array([[0, i, i + 1] for i in range(1, len(pin_indices) - 1)], dtype=np.int32)
    abc_path = OUT_CACHE_DIR / "twist_pin_target.abc"
    write_animated_abc(abc_path, pin_frames, dummy_tris, fps=fps, mesh_name="twist_pin_target")

    cmds.file(new=True, force=True)
    cmds.currentUnit(linear="cm", time="ntsc")
    cmds.playbackOptions(minTime=1, maxTime=n_frames, animationStartTime=1, animationEndTime=n_frames, playbackSpeed=0)
    cmds.currentTime(1, edit=True)

    cmds.AbcImport(str(abc_path).replace("\\", "/"), mode="import")
    target_shape = "twist_pin_targetShape"
    cmds.setAttr(f"{cmds.listRelatives(target_shape, parent=True)[0]}.visibility", 0)

    _, cloth_shape = create_maya_mesh("twist_cloth_in", cloth_pos_cm, cloth_tris, visible=False)

    bg = cmds.createNode("bifrostGraphShape", name="nedo_twist_graphShape")
    cmds.rename(cmds.listRelatives(bg, parent=True)[0], "nedo_twist_graph")

    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_cloth")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_pin_constraint")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")

    cmds.vnnCompound(bg, "/", createInputPort=("cloth_geo", "Object"))
    cmds.vnnCompound(bg, "/", createInputPort=("pin_target_geo", "Object"))
    cmds.vnnCompound(bg, "/", createOutputPort=("out_cloth", "Object"))

    cmds.vnnNode(bg, "/make_nedo_cloth", createInputPort=("geometry.m0", "Object"))
    cmds.vnnConnect(bg, ".cloth_geo", "/make_nedo_cloth.geometry.m0")
    cmds.vnnNode(bg, "/make_nedo_cloth", setPortDefaultValues=("density", str(float(mat.get("density", 0.4)))))
    cmds.vnnNode(bg, "/make_nedo_cloth", setPortDefaultValues=("stretch_stiffness", str(float(mat.get("tri_ke", 50.0)))))
    cmds.vnnNode(bg, "/make_nedo_cloth", setPortDefaultValues=("area_stiffness", str(float(mat.get("tri_ka", 50.0)))))
    cmds.vnnNode(bg, "/make_nedo_cloth", setPortDefaultValues=("bend_stiffness", str(float(mat.get("edge_ke", 0.005)))))
    cmds.vnnNode(bg, "/make_nedo_cloth", setPortDefaultValues=("friction", str(float(mat.get("friction", 0.2)))))

    cmds.vnnNode(bg, "/nedo_pin_constraint", setPortDefaultValues=("indices", format_int_array(pin_indices)))
    cmds.vnnConnect(bg, ".pin_target_geo", "/nedo_pin_constraint.target_geometry")

    set_bifrost_settings(bg, cfg)

    cmds.vnnNode(bg, "/simulate_nedo", createInputPort=("sources.s0", "array<Object>"))
    cmds.vnnNode(bg, "/simulate_nedo", createInputPort=("constraints.c0", "array<Object>"))
    cmds.vnnConnect(bg, "/make_nedo_cloth.cloth_source", "/simulate_nedo.sources.s0")
    cmds.vnnConnect(bg, "/nedo_pin_constraint.constraint", "/simulate_nedo.constraints.c0")
    cmds.vnnConnect(bg, "/nedo_solver_settings.solver_settings", "/simulate_nedo.settings")
    cmds.vnnConnect(bg, "/simulate_nedo.cloth_mesh", "/get_from_array.array")
    cmds.vnnConnect(bg, "/get_from_array.value", ".out_cloth")

    cmds.connectAttr(f"{cloth_shape}.worldMesh[0]", f"{bg}.cloth_geo")
    cmds.connectAttr(f"{target_shape}.worldMesh[0]", f"{bg}.pin_target_geo")

    OUT_SCENES_DIR.mkdir(parents=True, exist_ok=True)
    out_ma = OUT_SCENES_DIR / "nedo_example_twist.ma"
    cmds.file(rename=str(out_ma))
    cmds.file(save=True, type="mayaAscii", force=True)
    print(f"[OK] {out_ma.name} ({n_frames}f @ 30fps, {len(cloth_pos_cm)} verts, {len(pin_indices)} animated pins) in {time.perf_counter()-t0:.1f}s")
    return out_ma


def _write_mesh_bob(bob_path: Path, verts_cm: np.ndarray, bnd_tris: np.ndarray, tets: np.ndarray | None = None) -> None:
    """Save a Bifrost mesh with all vertices + boundary faces + optional `tet_indices` into a compact binary `.bob` file."""
    bob_path.parent.mkdir(parents=True, exist_ok=True)
    cmds.file(new=True, force=True)
    _, tmp_shape = create_maya_mesh("tmp_tet", verts_cm, bnd_tris, visible=False)
    bg = cmds.createNode("bifrostGraphShape", name="bobWriterShape")
    cmds.vnnCompound(bg, "/", createInputPort=("in_geo", "Object"))
    cmds.vnnCompound(bg, "/", createOutputPort=("ok", "bool"))
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,File::Geometry,write_Bifrost_object")
    cmds.vnnNode(bg, "/write_Bifrost_object", setPortDefaultValues=("filename", bob_path.name))
    cmds.vnnNode(bg, "/write_Bifrost_object", setPortDefaultValues=("directory", str(bob_path.parent).replace("\\", "/")))
    cmds.vnnNode(bg, "/write_Bifrost_object", setPortDefaultValues=("overwrite", "1"))
    cmds.vnnNode(bg, "/write_Bifrost_object", setPortDefaultValues=("create_directories", "1"))
    cmds.vnnNode(bg, "/write_Bifrost_object", createInputPort=("objects.o0", "Object"))
    if tets is not None and len(tets) > 0:
        # Pack `tet_indices` via a temporary make_nedo_tet -> get_property -> set_property onto the mesh
        cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_tet")
        cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")
        cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Object,get_property")
        cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Object,set_property")
        cmds.vnnNode(bg, "/make_nedo_tet", setPortDefaultValues=("tet_indices", format_int_array(tets)))
        cmds.vnnNode(bg, "/get_property", setPortDefaultValues=("key", "tet_indices"))
        cmds.vnnNode(bg, "/get_property", setPortDataType=("default_and_type", "array<int>"))
        cmds.vnnNode(bg, "/set_property", setPortDefaultValues=("key", "tet_indices"))
        cmds.vnnConnect(bg, "/make_nedo_tet.tet_source", "/get_from_array.array")
        cmds.vnnConnect(bg, "/get_from_array.value", "/get_property.object")
        cmds.vnnConnect(bg, ".in_geo", "/set_property.object")
        cmds.vnnConnect(bg, "/get_property.value", "/set_property.value")
        cmds.vnnConnect(bg, "/set_property.out_object", "/write_Bifrost_object.objects.o0")
    else:
        cmds.vnnConnect(bg, ".in_geo", "/write_Bifrost_object.objects.o0")
    cmds.vnnConnect(bg, "/write_Bifrost_object.success", ".ok")
    cmds.connectAttr(f"{tmp_shape}.worldMesh[0]", f"{bg}.in_geo")
    ok = cmds.getAttr(f"{bg}.ok")
    if not ok or not bob_path.exists():
        raise RuntimeError(f"Failed to write Bifrost .bob cache: {bob_path}")


def build_teapot_example() -> Path:
    """Build the `teapot` volumetric soft-body recovery example (`teapot-flat.yaml`)."""
    t0 = time.perf_counter()
    cfg = load_example_yaml("teapot-flat")
    mat = cfg.get("material", {})
    pot = np.load(EXAMPLES_DIR / "teapot" / "pot.npz")

    rest_cm = pot["rest"].astype(np.float32) * 100.0
    start_cm = rest_cm.copy()
    start_cm[:, 1] = 0.0  # flattened on frame 1!
    tets = pot["tets"].astype(np.int32)
    bnd_tris = extract_tet_boundary_triangles(tets, rest_cm)

    # Save binary `.bob` files for flat start pose (with `tet_indices` inside!) and 3D rest pose
    bob_path = OUT_CACHE_DIR / "teapot_flat_tet.bob"
    rest_bob_path = OUT_CACHE_DIR / "teapot_rest_tet.bob"
    _write_mesh_bob(bob_path, start_cm, bnd_tris, tets)
    _write_mesh_bob(rest_bob_path, rest_cm, bnd_tris, None)

    cmds.file(new=True, force=True)
    cmds.currentUnit(linear="cm", time="ntsc")
    cmds.playbackOptions(minTime=1, maxTime=120, animationStartTime=1, animationEndTime=120, playbackSpeed=0)
    cmds.currentTime(1, edit=True)

    bg = cmds.createNode("bifrostGraphShape", name="nedo_teapot_graphShape")
    cmds.rename(cmds.listRelatives(bg, parent=True)[0], "nedo_teapot_graph")

    cmds.vnnCompound(bg, "/", createOutputPort=("out_tet", "Object"))

    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,File::Geometry,read_Bifrost_object")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,File::Geometry,read_Bifrost_object")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Geometry::Properties,get_point_position")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_tet")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")

    cmds.vnnNode(bg, "/read_Bifrost_object", setPortDefaultValues=("filename", bob_path.name))
    cmds.vnnNode(bg, "/read_Bifrost_object", setPortDefaultValues=("directory", str(bob_path.parent).replace("\\", "/")))
    cmds.vnnConnect(bg, "/read_Bifrost_object.out_objects", "/get_from_array.array")
    cmds.vnnNode(bg, "/make_nedo_tet", createInputPort=("geometry.m0", "Object"))
    cmds.vnnConnect(bg, "/get_from_array.value", "/make_nedo_tet.geometry.m0")
    # Read `tet_indices` dynamically from the `.bob` object (zero hardcoded ints on make_nedo_tet!)
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Object,get_property")
    cmds.vnnNode(bg, "/get_property", setPortDefaultValues=("key", "tet_indices"))
    cmds.vnnNode(bg, "/get_property", setPortDataType=("default_and_type", "array<int>"))
    cmds.vnnConnect(bg, "/get_from_array.value", "/get_property.object")
    cmds.vnnConnect(bg, "/get_property.value", "/make_nedo_tet.tet_indices")

    cmds.vnnNode(bg, "/read_Bifrost_object1", setPortDefaultValues=("filename", rest_bob_path.name))
    cmds.vnnNode(bg, "/read_Bifrost_object1", setPortDefaultValues=("directory", str(rest_bob_path.parent).replace("\\", "/")))
    cmds.vnnConnect(bg, "/read_Bifrost_object1.out_objects", "/get_from_array1.array")
    cmds.vnnConnect(bg, "/get_from_array1.value", "/get_point_position.geometry")
    cmds.vnnConnect(bg, "/get_point_position.point_position", "/make_nedo_tet.reference_point_position")

    cmds.vnnNode(bg, "/make_nedo_tet", setPortDefaultValues=("density", str(float(mat.get("density", 1000.0)))))
    cmds.vnnNode(bg, "/make_nedo_tet", setPortDefaultValues=("young_modulus", str(float(mat.get("young_modulus", 10000.0)))))
    cmds.vnnNode(bg, "/make_nedo_tet", setPortDefaultValues=("poisson_ratio", str(float(mat.get("poisson_ratio", 0.3)))))

    set_bifrost_settings(bg, cfg)

    cmds.vnnNode(bg, "/simulate_nedo", createInputPort=("sources.s0", "array<Object>"))
    cmds.vnnConnect(bg, "/make_nedo_tet.tet_source", "/simulate_nedo.sources.s0")
    cmds.vnnConnect(bg, "/nedo_solver_settings.solver_settings", "/simulate_nedo.settings")
    cmds.vnnConnect(bg, "/simulate_nedo.tet_mesh", "/get_from_array2.array")
    cmds.vnnConnect(bg, "/get_from_array2.value", ".out_tet")

    OUT_SCENES_DIR.mkdir(parents=True, exist_ok=True)
    out_ma = OUT_SCENES_DIR / "nedo_example_teapot.ma"
    cmds.file(rename=str(out_ma))
    cmds.file(save=True, type="mayaAscii", force=True)
    print(f"[OK] {out_ma.name} (120f @ 30fps, {len(rest_cm)} verts, {len(tets)} tets) in {time.perf_counter()-t0:.1f}s")
    return out_ma


def build_squishy_ball_example() -> Path:
    """Build the `squishy-ball` volumetric soft-body bounce example (`squishy-ball.yaml`)."""
    t0 = time.perf_counter()
    cfg = load_example_yaml("squishy-ball")
    mat = cfg.get("material", {})
    sc = cfg.get("scene", {})

    ball = np.load(EXAMPLES_DIR / "squishy-ball" / "ball_e10.npz")
    verts = ball["vertices"].astype(np.float64)
    tets = ball["tets"].astype(np.int32)

    # Apply exact transform from upstream scenes.py
    center = (verts.min(0) + verts.max(0)) / 2.0
    diameter_m = float(sc.get("diameter", 0.3))
    verts = (verts - center) * (diameter_m / np.ptp(verts, axis=0).max())
    for axis, deg in enumerate(sc.get("tilt_degrees", [20.0, 0.0, 35.0])):
        rad = math.radians(float(deg))
        c, s = math.cos(rad), math.sin(rad)
        if axis == 0:
            R = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
        elif axis == 1:
            R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
        else:
            R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        verts = verts @ R.T
    verts[:, 1] += float(sc.get("drop_height", 0.5)) - verts[:, 1].min()
    verts_cm = (verts * 100.0).astype(np.float32)

    bnd_tris = extract_tet_boundary_triangles(tets, verts_cm)
    bob_path = OUT_CACHE_DIR / "squishy_ball_tet.bob"
    _write_mesh_bob(bob_path, verts_cm, bnd_tris, tets)

    cmds.file(new=True, force=True)
    cmds.currentUnit(linear="cm", time="ntsc")
    cmds.playbackOptions(minTime=1, maxTime=120, animationStartTime=1, animationEndTime=120, playbackSpeed=0)
    cmds.currentTime(1, edit=True)

    # Ground box collider (300 x 50 x 300 cm, top at y = 0)
    g_side = float(sc.get("ground_side", 3.0)) * 100.0
    g_thick = float(sc.get("ground_thickness", 0.5)) * 100.0
    ground = cmds.polyCube(name="ground_collider", w=g_side, h=g_thick, d=g_side, sx=4, sy=1, sz=4)[0]
    cmds.move(0, -g_thick / 2.0, 0, ground)
    cmds.makeIdentity(ground, apply=True, t=True, r=True, s=True)

    bg = cmds.createNode("bifrostGraphShape", name="nedo_squishy_ball_graphShape")
    cmds.rename(cmds.listRelatives(bg, parent=True)[0], "nedo_squishy_ball_graph")

    cmds.vnnCompound(bg, "/", createInputPort=("ground_geo", "Object"))
    cmds.vnnCompound(bg, "/", createOutputPort=("out_tet", "Object"))

    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,File::Geometry,read_Bifrost_object")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_tet")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,make_nedo_collider")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,nedo_solver_settings")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Simulation::NeDO,simulate_nedo")
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Array,get_from_array")

    cmds.vnnNode(bg, "/read_Bifrost_object", setPortDefaultValues=("filename", bob_path.name))
    cmds.vnnNode(bg, "/read_Bifrost_object", setPortDefaultValues=("directory", str(bob_path.parent).replace("\\", "/")))
    cmds.vnnConnect(bg, "/read_Bifrost_object.out_objects", "/get_from_array.array")
    cmds.vnnNode(bg, "/make_nedo_tet", createInputPort=("geometry.m0", "Object"))
    cmds.vnnConnect(bg, "/get_from_array.value", "/make_nedo_tet.geometry.m0")
    # Read `tet_indices` dynamically from the `.bob` object (zero hardcoded ints on make_nedo_tet!)
    cmds.vnnCompound(bg, "/", addNode="BifrostGraph,Core::Object,get_property")
    cmds.vnnNode(bg, "/get_property", setPortDefaultValues=("key", "tet_indices"))
    cmds.vnnNode(bg, "/get_property", setPortDataType=("default_and_type", "array<int>"))
    cmds.vnnConnect(bg, "/get_from_array.value", "/get_property.object")
    cmds.vnnConnect(bg, "/get_property.value", "/make_nedo_tet.tet_indices")
    cmds.vnnNode(bg, "/make_nedo_tet", setPortDefaultValues=("density", str(float(mat.get("density", 1000.0)))))
    cmds.vnnNode(bg, "/make_nedo_tet", setPortDefaultValues=("young_modulus", str(float(mat.get("young_modulus", 100000.0)))))
    cmds.vnnNode(bg, "/make_nedo_tet", setPortDefaultValues=("poisson_ratio", str(float(mat.get("poisson_ratio", 0.4)))))
    cmds.vnnNode(bg, "/make_nedo_tet", setPortDefaultValues=("friction", str(float(mat.get("friction", 0.6)))))

    cmds.vnnNode(bg, "/make_nedo_collider", createInputPort=("geometry.c0", "Object"))
    cmds.vnnConnect(bg, ".ground_geo", "/make_nedo_collider.geometry.c0")
    cmds.vnnNode(bg, "/make_nedo_collider", setPortDefaultValues=("friction", str(float(mat.get("friction", 0.6)))))

    set_bifrost_settings(bg, cfg)

    cmds.vnnNode(bg, "/simulate_nedo", createInputPort=("sources.s0", "array<Object>"))
    cmds.vnnNode(bg, "/simulate_nedo", createInputPort=("colliders.k0", "Object"))
    cmds.vnnConnect(bg, "/make_nedo_tet.tet_source", "/simulate_nedo.sources.s0")
    cmds.vnnConnect(bg, "/make_nedo_collider.collider", "/simulate_nedo.colliders.k0")
    cmds.vnnConnect(bg, "/nedo_solver_settings.solver_settings", "/simulate_nedo.settings")
    cmds.vnnConnect(bg, "/simulate_nedo.tet_mesh", "/get_from_array1.array")
    cmds.vnnConnect(bg, "/get_from_array1.value", ".out_tet")

    cmds.connectAttr(f"{ground}Shape.worldMesh[0]", f"{bg}.ground_geo")

    OUT_SCENES_DIR.mkdir(parents=True, exist_ok=True)
    out_ma = OUT_SCENES_DIR / "nedo_example_squishy_ball.ma"
    cmds.file(rename=str(out_ma))
    cmds.file(save=True, type="mayaAscii", force=True)
    print(f"[OK] {out_ma.name} (120f @ 30fps, {len(verts_cm)} verts, {len(tets)} tets) in {time.perf_counter()-t0:.1f}s")
    return out_ma


ALL_GARMENTS = [
    "ballet",
    "basketball",
    "breakdancing",
    "franka",
    "jump",
    "kick",
    "rumba",
    "two-layers",
]
ALL_EXAMPLES = ALL_GARMENTS + ["twist", "teapot", "squishy-ball"]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", type=str, default="", help="Comma-separated list of examples to build")
    args = parser.parse_args()

    selected = [s.strip() for s in args.only.split(",") if s.strip()] if args.only else ALL_EXAMPLES
    for name in selected:
        if name in ALL_GARMENTS:
            build_garment_example(name)
        elif name == "twist":
            build_twist_example()
        elif name == "teapot":
            build_teapot_example()
        elif name == "squishy-ball":
            build_squishy_ball_example()
        else:
            print(f"[WARN] Unknown example: {name}")


if __name__ == "__main__":
    main()
