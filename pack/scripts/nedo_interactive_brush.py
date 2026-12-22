"""Interactive Push/Pull/Grab Brush for NeDO for Bifrost in Maya.

Uses Maya's native `draggerContext` in screen space + `M3dView.viewToWorld`
to cast a live 3D camera ray under the cursor and write lock-free 44-byte
impulse packets into a Windows Named Shared Memory mailbox
(`Local\\nedo_bifrost_impulse_<maya_pid>`) read by the persistent NeDO GPU
worker on every simulation frame without rebuilding CUDA Graphs.

Shortcuts while the brush is active:
  - Left-Drag:         Grab / Pull (or Push) simulated cloth, strands, and soft bodies
  - Shift + Left-Drag: Resize brush Radius live (with 3D viewport ring preview)
  - Ctrl + Left-Drag:  Adjust brush Strength live
"""
from __future__ import annotations

import math
import mmap
import os
import struct
import time
from typing import Optional

CTX_NAME = "nedoInteractiveGrabCtx"
WIN_NAME = "nedoInteractiveGrabWindow"
RING_NAME = "nedoBrushPreviewRing"

_state: dict = {
    "shm": None,
    "radius_cm": 30.0,
    "strength": 600.0,
    "mode": "grab",  # "grab" or "push"
    "prev_xy": None,
    "last_step_t": 0.0,
    "drag_action": "brush",  # "brush" | "radius" | "strength"
    "rad_slider": None,
    "str_slider": None,
}


def _ensure_mailbox() -> Optional[mmap.mmap]:
    if _state["shm"] is None:
        try:
            tag = f"Local\\nedo_bifrost_impulse_{os.getpid()}"
            _state["shm"] = mmap.mmap(-1, 64, tagname=tag, access=mmap.ACCESS_WRITE)
        except Exception:
            return None
    return _state["shm"]


def write_impulse(
    active: bool,
    ray_origin_cm: tuple[float, float, float] = (0.0, 0.0, 0.0),
    ray_dir: tuple[float, float, float] = (0.0, 0.0, -1.0),
    force_cm: tuple[float, float, float] = (0.0, 0.0, 0.0),
    radius_cm: float = 25.0,
) -> None:
    """Write a 44-byte 3D camera-ray impulse packet into the lock-free mailbox."""
    shm = _ensure_mailbox()
    if shm is None:
        return
    pkt = struct.pack(
        "<Iffffffffff",
        1 if active else 0,
        float(ray_origin_cm[0]), float(ray_origin_cm[1]), float(ray_origin_cm[2]),
        float(ray_dir[0]), float(ray_dir[1]), float(ray_dir[2]),
        float(force_cm[0]), float(force_cm[1]), float(force_cm[2]),
        float(radius_cm),
    )
    shm[:44] = pkt


def clear_impulse() -> None:
    write_impulse(False)


def _delete_ring() -> None:
    try:
        import maya.cmds as cmds

        if cmds.objExists(RING_NAME):
            cmds.delete(RING_NAME)
    except Exception:
        pass


def _update_ring(ro, rd, cam_r, cam_u, radius_cm: float) -> None:
    """Display a clean red NURBS circle in Viewport 2.0 showing exact brush radius."""
    try:
        import maya.cmds as cmds

        # Project ring onto plane passing near origin perpendicular to camera ray
        # t = max(20, dot(-ro, rd)) so ring sits at the scene depth (where cloth/tets live)
        t = max(25.0, -(ro[0] * rd[0] + ro[1] * rd[1] + ro[2] * rd[2]))
        cx = ro[0] + rd[0] * t
        cy = ro[1] + rd[1] * t
        cz = ro[2] + rd[2] * t

        if not cmds.objExists(RING_NAME):
            ring = cmds.circle(name=RING_NAME, normal=(0, 0, 1), radius=1.0, sections=32, constructionHistory=False)[0]
            shape = cmds.listRelatives(ring, shapes=True)[0]
            cmds.setAttr(f"{shape}.overrideEnabled", 1)
            cmds.setAttr(f"{shape}.overrideColor", 13)  # Bright red like Maya sculpt brush
            cmds.setAttr(f"{ring}.hiddenInOutliner", 1)

        # Build 4x4 transform matrix: X=cam_r*R, Y=cam_u*R, Z=-rd*R, T=(cx,cy,cz)
        r = max(1.0, float(radius_cm))
        mat = [
            cam_r[0] * r, cam_r[1] * r, cam_r[2] * r, 0.0,
            cam_u[0] * r, cam_u[1] * r, cam_u[2] * r, 0.0,
            -rd[0] * r,   -rd[1] * r,   -rd[2] * r,   0.0,
            cx,           cy,           cz,           1.0,
        ]
        cmds.xform(RING_NAME, matrix=mat, worldSpace=True)
    except Exception:
        pass


def _screen_to_ray_and_basis(sx: float, sy: float):
    """Convert Maya viewport pixel (sx, sy) to world (ray_origin, ray_dir, cam_right, cam_up)."""
    import maya.OpenMaya as om
    import maya.OpenMayaUI as omui

    view = omui.M3dView.active3dView()
    p0 = om.MPoint()
    d0 = om.MVector()
    view.viewToWorld(int(round(sx)), int(round(sy)), p0, d0)
    d0.normalize()

    pr = om.MPoint()
    dr = om.MVector()
    view.viewToWorld(int(round(sx)) + 10, int(round(sy)), pr, dr)
    dr.normalize()
    right = (dr - d0)
    if right.length() < 1e-6:
        right = om.MVector(1.0, 0.0, 0.0)
    else:
        right.normalize()

    pu = om.MPoint()
    du = om.MVector()
    view.viewToWorld(int(round(sx)), int(round(sy)) + 10, pu, du)
    du.normalize()
    up = (du - d0)
    if up.length() < 1e-6:
        up = om.MVector(0.0, 1.0, 0.0)
    else:
        up.normalize()

    return (
        (p0.x, p0.y, p0.z),
        (d0.x, d0.y, d0.z),
        (right.x, right.y, right.z),
        (up.x, up.y, up.z),
    )


def _step_viewport_live() -> None:
    """Advance Maya's timeline by +1 frame while dragging (since Maya's modal draggerContext pauses Play)."""
    import maya.cmds as cmds

    now = time.perf_counter()
    if now - _state["last_step_t"] < 0.028:
        return
    _state["last_step_t"] = now
    cur = int(round(cmds.currentTime(query=True)))
    max_t = int(round(cmds.playbackOptions(query=True, maxTime=True)))
    min_t = int(round(cmds.playbackOptions(query=True, minTime=True)))
    nxt = cur + 1 if cur < max_t else min_t
    cmds.currentTime(nxt, edit=True)
    cmds.refresh(force=True)


def _on_press() -> None:
    import maya.cmds as cmds

    try:
        mod = cmds.draggerContext(CTX_NAME, query=True, modifier=True)
        pt = cmds.draggerContext(CTX_NAME, query=True, anchorPoint=True)
        sx, sy = float(pt[0]), float(pt[1])
        _state["prev_xy"] = (sx, sy)
        ro, rd, cam_r, cam_u = _screen_to_ray_and_basis(sx, sy)

        if mod == "shift":
            _state["drag_action"] = "radius"
            _update_ring(ro, rd, cam_r, cam_u, _state["radius_cm"])
            cmds.refresh(force=True)
            return
        if mod == "ctrl":
            _state["drag_action"] = "strength"
            _update_ring(ro, rd, cam_r, cam_u, _state["radius_cm"])
            cmds.refresh(force=True)
            return

        _state["drag_action"] = "brush"
        _update_ring(ro, rd, cam_r, cam_u, _state["radius_cm"])
        if _state["mode"] == "push":
            s = float(_state["strength"]) * 15.0
            write_impulse(True, ro, rd, (rd[0] * s, rd[1] * s, rd[2] * s), _state["radius_cm"])
            _step_viewport_live()
        else:
            write_impulse(True, ro, rd, (0.0, 0.0, 0.0), _state["radius_cm"])
    except Exception as exc:
        cmds.warning(f"[NeDO Brush] press error: {exc}")


def _on_drag() -> None:
    import maya.cmds as cmds

    try:
        pt = cmds.draggerContext(CTX_NAME, query=True, dragPoint=True)
        sx, sy = float(pt[0]), float(pt[1])
        prev = _state["prev_xy"] or (sx, sy)
        dx = sx - prev[0]
        dy = sy - prev[1]
        _state["prev_xy"] = (sx, sy)

        ro, rd, cam_r, cam_u = _screen_to_ray_and_basis(sx, sy)

        if _state["drag_action"] == "radius":
            new_r = max(2.0, min(150.0, float(_state["radius_cm"]) + dx * 0.25))
            _state["radius_cm"] = new_r
            if _state["rad_slider"] and cmds.floatSliderGrp(_state["rad_slider"], exists=True):
                cmds.floatSliderGrp(_state["rad_slider"], edit=True, value=new_r)
            _update_ring(ro, rd, cam_r, cam_u, new_r)
            cmds.inViewMessage(amg=f"NeDO Brush Radius: <hl>{new_r:.1f} cm</hl>", pos="topCenter", fade=True, fadeStayTime=600)
            cmds.refresh(force=True)
            return

        if _state["drag_action"] == "strength":
            new_s = max(20.0, min(2000.0, float(_state["strength"]) + dx * 4.0))
            _state["strength"] = new_s
            if _state["str_slider"] and cmds.floatSliderGrp(_state["str_slider"], exists=True):
                cmds.floatSliderGrp(_state["str_slider"], edit=True, value=new_s)
            cmds.inViewMessage(amg=f"NeDO Brush Strength: <hl>{new_s:.0f}</hl>", pos="topCenter", fade=True, fadeStayTime=600)
            return

        _update_ring(ro, rd, cam_r, cam_u, _state["radius_cm"])
        strength = float(_state["strength"])
        if _state["mode"] == "push":
            poke = strength * 15.0
            steer = strength * 1.2
            fx = rd[0] * poke + (dx * cam_r[0] + dy * cam_u[0]) * steer
            fy = rd[1] * poke + (dx * cam_r[1] + dy * cam_u[1]) * steer
            fz = rd[2] * poke + (dx * cam_r[2] + dy * cam_u[2]) * steer
        else:
            gain = strength * 5.0
            fx = (dx * cam_r[0] + dy * cam_u[0]) * gain
            fy = (dx * cam_r[1] + dy * cam_u[1]) * gain
            fz = (dx * cam_r[2] + dy * cam_u[2]) * gain

        max_f = strength * 50.0
        mag = math.sqrt(fx * fx + fy * fy + fz * fz)
        if mag > max_f and mag > 1e-6:
            sc = max_f / mag
            fx, fy, fz = fx * sc, fy * sc, fz * sc

        write_impulse(True, ro, rd, (fx, fy, fz), _state["radius_cm"])
        _step_viewport_live()
    except Exception as exc:
        cmds.warning(f"[NeDO Brush] drag error: {exc}")


def _on_release() -> None:
    _state["prev_xy"] = None
    _state["drag_action"] = "brush"
    clear_impulse()
    _delete_ring()


def activate_brush() -> None:
    """Activate the Maya draggerContext grab brush."""
    import maya.cmds as cmds

    _ensure_mailbox()
    if cmds.draggerContext(CTX_NAME, exists=True):
        cmds.deleteUI(CTX_NAME)
    cmds.draggerContext(
        CTX_NAME,
        pressCommand=_on_press,
        dragCommand=_on_drag,
        releaseCommand=_on_release,
        cursor="hand",
        space="screen",
        name="NeDO Interactive Grab",
    )
    cmds.setToolTo(CTX_NAME)
    cmds.inViewMessage(
        amg="NeDO <hl>Grab Brush</hl> active: Drag to pull/push, <hl>Shift+Drag</hl> = Radius, <hl>Ctrl+Drag</hl> = Strength.",
        pos="topCenter",
        fade=True,
        fadeStayTime=3000,
    )


def deactivate_brush() -> None:
    """Exit the grab brush and return to Maya's Select tool."""
    import maya.cmds as cmds

    clear_impulse()
    _delete_ring()
    try:
        cmds.setToolTo("selectSuperContext")
    except Exception:
        pass


def _cleanup_on_close() -> None:
    clear_impulse()
    _delete_ring()


def show_brush_window(*_args) -> None:
    """Open the compact floating control window for the NeDO Interactive Grab Brush."""
    import maya.cmds as cmds

    if cmds.window(WIN_NAME, exists=True):
        cmds.deleteUI(WIN_NAME)

    win = cmds.window(WIN_NAME, title="NeDO Interactive Grab Brush", widthHeight=(330, 215), sizeable=False)
    cmds.columnLayout(adjustableColumn=True, rowSpacing=6, columnAttach=("both", 10))
    cmds.separator(height=4, style="none")
    cmds.text(
        label="Left-Drag: Pull / Push live   |   Shift+Drag: Radius\nCtrl+Drag: Strength           |   Red ring shows brush size",
        align="left",
    )
    cmds.separator(height=4, style="in")

    _state["rad_slider"] = cmds.floatSliderGrp(
        label="Radius (cm)",
        field=True,
        minValue=2.0,
        maxValue=150.0,
        value=_state["radius_cm"],
        columnWidth3=(80, 55, 165),
        changeCommand=lambda v: _state.__setitem__("radius_cm", float(v)),
        dragCommand=lambda v: _state.__setitem__("radius_cm", float(v)),
    )
    _state["str_slider"] = cmds.floatSliderGrp(
        label="Strength",
        field=True,
        minValue=20.0,
        maxValue=2000.0,
        value=_state["strength"],
        columnWidth3=(80, 55, 165),
        changeCommand=lambda v: _state.__setitem__("strength", float(v)),
        dragCommand=lambda v: _state.__setitem__("strength", float(v)),
    )
    cmds.radioButtonGrp(
        label="Mode",
        labelArray2=["Grab / Pull", "Push (Poke)"],
        numberOfRadioButtons=2,
        select=1 if _state["mode"] == "grab" else 2,
        columnWidth3=(80, 95, 105),
        onCommand1=lambda *_: _state.__setitem__("mode", "grab"),
        onCommand2=lambda *_: _state.__setitem__("mode", "push"),
    )

    cmds.separator(height=4, style="in")
    cmds.rowLayout(numberOfColumns=2, columnWidth2=(155, 150), columnAttach=[(1, "both", 2), (2, "both", 2)])
    cmds.button(label="Activate Grab Brush", height=28, backgroundColor=(0.22, 0.48, 0.34), command=lambda *_: activate_brush())
    cmds.button(label="Exit Tool (Select)", height=28, command=lambda *_: deactivate_brush())
    cmds.setParent("..")

    cmds.scriptJob(uiDeleted=[win, _cleanup_on_close], protected=True)
    cmds.showWindow(win)
    activate_brush()
