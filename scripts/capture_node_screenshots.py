"""Capture native Maya 2027 / Bifrost 3.2.0.8 screenshots of all 10 Simulation::NeDO nodes.

Launches inside Maya GUI (maya.exe -command "python(...)"), opens the Bifrost Graph Editor,
creates all 10 Simulation::NeDO nodes, frames & selects each node so both the graph node
and its Parameter Editor (dropdowns, collapsible UI groups) are captured cleanly to
docs/images/<node_name>.png, then exits cleanly.
"""
from __future__ import annotations

import os
import time
from pathlib import Path

import maya.cmds as cmds
import maya.mel as mel

ROOT = Path(__file__).resolve().parents[1]
IMG_DIR = ROOT / "docs" / "images"
IMG_DIR.mkdir(parents=True, exist_ok=True)

NODES = [
    ("simulate_nedo", "BifrostGraph,Simulation::NeDO,simulate_nedo"),
    ("nedo_solver_settings", "BifrostGraph,Simulation::NeDO,nedo_solver_settings"),
    ("make_nedo_cloth", "BifrostGraph,Simulation::NeDO,make_nedo_cloth"),
    ("make_nedo_tet", "BifrostGraph,Simulation::NeDO,make_nedo_tet"),
    ("make_nedo_strand", "BifrostGraph,Simulation::NeDO,make_nedo_strand"),
    ("make_nedo_collider", "BifrostGraph,Simulation::NeDO,make_nedo_collider"),
    ("tetrahedralize_mesh", "BifrostGraph,Simulation::NeDO,tetrahedralize_mesh"),
    ("nedo_pin_constraint", "BifrostGraph,Simulation::NeDO,nedo_pin_constraint"),
    ("nedo_attach_constraint", "BifrostGraph,Simulation::NeDO,nedo_attach_constraint"),
    ("nedo_stitch_constraint", "BifrostGraph,Simulation::NeDO,nedo_stitch_constraint"),
    ("nedo_glue_constraint", "BifrostGraph,Simulation::NeDO,nedo_glue_constraint"),
    ("nedo_pressure_constraint", "BifrostGraph,Simulation::NeDO,nedo_pressure_constraint"),
    ("nedo_distance_constraint", "BifrostGraph,Simulation::NeDO,nedo_distance_constraint"),
    ("nedo_struts_constraint", "BifrostGraph,Simulation::NeDO,nedo_struts_constraint"),
]


def _find_bifrost_editor_widget():
    from PySide6 import QtWidgets

    app = QtWidgets.QApplication.instance()
    # Look for the Bifrost Graph Editor top-level window or dock widget
    candidates = []
    for w in app.allWidgets():
        title = (w.windowTitle() or "").lower()
        obj = (w.objectName() or "").lower()
        if ("bifrost graph editor" in title or "bifrostgraph" in obj) and w.isVisible() and w.width() > 400 and w.height() > 300:
            candidates.append(w)
    if not candidates:
        for w in app.topLevelWidgets():
            if w.isVisible() and "bifrost" in (w.windowTitle() or "").lower():
                candidates.append(w)
    # Prefer the largest visible Bifrost Graph Editor window
    candidates.sort(key=lambda w: w.width() * w.height(), reverse=True)
    return candidates[0] if candidates else None


def _pump(ms: int = 300) -> None:
    from PySide6 import QtWidgets

    app = QtWidgets.QApplication.instance()
    t_end = time.perf_counter() + (ms / 1000.0)
    while time.perf_counter() < t_end:
        app.processEvents()
        time.sleep(0.02)


LOG_PATH = ROOT / "build" / "capture_log.txt"


def _log(msg: str) -> None:
    print(msg, flush=True)
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(msg + "\n")


def run_capture() -> None:
    try:
        _run_capture_impl()
    except Exception as exc:
        import traceback
        _log("EXCEPTION:\n" + traceback.format_exc())
    finally:
        os._exit(0)


def _run_capture_impl() -> None:
    from PySide6 import QtCore, QtGui, QtWidgets

    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    LOG_PATH.write_text("Starting capture...\n", encoding="utf-8")
    cmds.loadPlugin("bifrostGraph", quiet=True)
    cmds.file(new=True, force=True)

    bg_shape = cmds.createNode("bifrostGraphShape", name="nedo_docs_graphShape")
    bg_xform = cmds.listRelatives(bg_shape, parent=True)[0]
    cmds.select(bg_xform, replace=True)

    # Open Bifrost Graph Editor explicitly for our graph shape
    mel.eval(f'openBifrostGraphEditor("{bg_shape}");')
    _pump(2000)

    win = _find_bifrost_editor_widget()
    if win is None:
        app = QtWidgets.QApplication.instance()
        titles = [(w.windowTitle(), w.objectName(), w.width(), w.height()) for w in app.topLevelWidgets() if w.isVisible()]
        _log(f"[CAPTURE] ERROR: Could not find Bifrost Graph Editor widget! Top-levels: {titles}")
        return

    top = win.window()
    _log(f"[CAPTURE] Found widget: title={top.windowTitle()!r}, obj={top.objectName()!r}, size={top.width()}x{top.height()}")
    top.resize(1320, 860)
    top.show()
    _pump(600)

    # Remove default input/output nodes so only our hero node is framed cleanly
    for ex in (cmds.vnnCompound(bg_shape, "/", listNodes=True) or []):
        try:
            cmds.vnnCompound(bg_shape, "/", removeNode=ex)
        except Exception:
            pass
    _pump(200)

    # Capture each node individually in a clean graph unless overview-only mode is set
    only_env = [x.strip() for x in os.environ.get("NEDO_CAPTURE_ONLY", "").split(",") if x.strip()]
    if os.environ.get("NEDO_CAPTURE_OVERVIEW_ONLY", "0") != "1":
        for name, vnn_type in NODES:
            if only_env and name not in only_env:
                continue
            # Remove previous nodes cleanly
            for ex in (cmds.vnnCompound(bg_shape, "/", listNodes=True) or []):
                try:
                    cmds.vnnCompound(bg_shape, "/", removeNode=ex)
                except Exception:
                    pass
            _pump(150)

            created = cmds.vnnCompound(bg_shape, "/", addNode=vnn_type)[0]
            _pump(300)

            # Select the node in the Bifrost Graph Editor so Parameter Editor shows its ports & UI groups
            try:
                cmds.vnnCompoundEditor(edit=True, selectNodes=[f"/{created}"], name="bifrostGraphEditorControl")
            except Exception:
                try:
                    mel.eval(f'vnnCompoundEditor -e -sn "/{created}" bifrostGraphEditorControl;')
                except Exception:
                    pass
            # Ensure the 'Parameters' tab (not 'Info') is active in the right-side dock
            try:
                for tw in top.findChildren(QtWidgets.QTabWidget):
                    for idx in range(tw.count()):
                        if "parameter" in (tw.tabText(idx) or "").lower():
                            tw.setCurrentIndex(idx)
                for tb in top.findChildren(QtWidgets.QTabBar):
                    for idx in range(tb.count()):
                        if "parameter" in (tb.tabText(idx) or "").lower():
                            tb.setCurrentIndex(idx)
                for dock in top.findChildren(QtWidgets.QDockWidget):
                    if "parameter" in (dock.windowTitle() or "").lower():
                        dock.show()
                        dock.raise_()
            except Exception:
                pass
            _pump(400)

            # Frame All ('a' key) so the entire node is centered with comfortable padding
            try:
                for child in top.findChildren(QtWidgets.QWidget):
                    if child.isVisible() and child.width() > 300 and child.height() > 300:
                        ev_p = QtGui.QKeyEvent(QtCore.QEvent.KeyPress, QtCore.Qt.Key_A, QtCore.Qt.NoModifier, "a")
                        ev_r = QtGui.QKeyEvent(QtCore.QEvent.KeyRelease, QtCore.Qt.Key_A, QtCore.Qt.NoModifier, "a")
                        QtWidgets.QApplication.sendEvent(child, ev_p)
                        QtWidgets.QApplication.sendEvent(child, ev_r)
            except Exception:
                pass
            top.repaint()
            _pump(500)

            out_path = IMG_DIR / f"{name}.png"
            pm = top.grab()
            pm.save(str(out_path), "PNG")
            _log(f"[CAPTURE] Saved {out_path} ({pm.width()}x{pm.height()})")

    if only_env:
        return
    # Capture a crisp, zoomed-in grouped overview with all 10 nodes arranged in 3 stage groups (5x2 grid)
    for ex in (cmds.vnnCompound(bg_shape, "/", listNodes=True) or []):
        try:
            cmds.vnnCompound(bg_shape, "/", removeNode=ex)
        except Exception:
            pass
    _pump(200)

    # Wired 16:9 workflow overview: all 14 nodes connected cleanly into simulate_nedo
    layout = [
        # Top row: Sources & Collider
        ("tetrahedralize_mesh",      "BifrostGraph,Simulation::NeDO,tetrahedralize_mesh",      0,    0),
        ("make_nedo_tet",            "BifrostGraph,Simulation::NeDO,make_nedo_tet",            320,  0),
        ("make_nedo_cloth",          "BifrostGraph,Simulation::NeDO,make_nedo_cloth",          650,  0),
        ("make_nedo_strand",         "BifrostGraph,Simulation::NeDO,make_nedo_strand",         980,  0),
        ("make_nedo_collider",       "BifrostGraph,Simulation::NeDO,make_nedo_collider",       1310, 40),
        # Middle row: Volume & Spring Constraints
        ("nedo_pressure_constraint", "BifrostGraph,Simulation::NeDO,nedo_pressure_constraint", 320,  520),
        ("nedo_distance_constraint", "BifrostGraph,Simulation::NeDO,nedo_distance_constraint", 650,  520),
        ("nedo_struts_constraint",   "BifrostGraph,Simulation::NeDO,nedo_struts_constraint",   980,  520),
        # Bottom row: Core Constraints
        ("nedo_stitch_constraint",   "BifrostGraph,Simulation::NeDO,nedo_stitch_constraint",   0,    900),
        ("nedo_pin_constraint",      "BifrostGraph,Simulation::NeDO,nedo_pin_constraint",      320,  940),
        ("nedo_glue_constraint",     "BifrostGraph,Simulation::NeDO,nedo_glue_constraint",     650,  900),
        ("nedo_attach_constraint",   "BifrostGraph,Simulation::NeDO,nedo_attach_constraint",   980,  940),
        # Right: Solver Settings & Core Solver
        ("nedo_solver_settings",     "BifrostGraph,Simulation::NeDO,nedo_solver_settings",     1310, 620),
        ("simulate_nedo",            "BifrostGraph,Simulation::NeDO,simulate_nedo",            1700, 360),
    ]
    created_nodes = {}
    for name, vnn_type, x, y in layout:
        node = cmds.vnnCompound(bg_shape, "/", addNode=vnn_type)[0]
        cmds.vnnNode(bg_shape, f"/{node}", setMetaData=("LayoutPos", f"{x} {y}"))
        created_nodes[name] = node

    # Connect all nodes to show the complete NeDO simulation workflow
    def _fanin(src_n: str, src_p: str, dst_n: str, grp: str, sub: str, ptype: str = "Object") -> None:
        dn = created_nodes[dst_n]
        cmds.vnnNode(bg_shape, f"/{dn}", createInputPort=(f"{grp}.{sub}", ptype))
        cmds.vnnConnect(bg_shape, f"/{created_nodes[src_n]}.{src_p}", f"/{dn}.{grp}.{sub}")

    _fanin("tetrahedralize_mesh", "out_mesh", "make_nedo_tet", "geometry", "mesh")
    cmds.vnnConnect(bg_shape, f"/{created_nodes['tetrahedralize_mesh']}.tet_indices", f"/{created_nodes['make_nedo_tet']}.tet_indices")
    _fanin("make_nedo_tet", "tet_source", "simulate_nedo", "sources", "tet", "array<Object>")
    _fanin("make_nedo_cloth", "cloth_source", "simulate_nedo", "sources", "cloth", "array<Object>")
    _fanin("make_nedo_strand", "strand_source", "simulate_nedo", "sources", "strand", "array<Object>")
    _fanin("make_nedo_collider", "collider", "simulate_nedo", "colliders", "col", "Object")
    _fanin("nedo_pressure_constraint", "constraint", "simulate_nedo", "constraints", "pressure", "array<Object>")
    _fanin("nedo_distance_constraint", "constraint", "simulate_nedo", "constraints", "distance", "array<Object>")
    _fanin("nedo_struts_constraint", "constraint", "simulate_nedo", "constraints", "struts", "array<Object>")
    _fanin("nedo_stitch_constraint", "constraint", "simulate_nedo", "constraints", "stitch", "array<Object>")
    _fanin("nedo_pin_constraint", "constraint", "simulate_nedo", "constraints", "pin", "array<Object>")
    _fanin("nedo_glue_constraint", "constraint", "simulate_nedo", "constraints", "glue", "array<Object>")
    _fanin("nedo_attach_constraint", "constraint", "simulate_nedo", "constraints", "attach", "array<Object>")
    cmds.vnnConnect(bg_shape, f"/{created_nodes['nedo_solver_settings']}.solver_settings", f"/{created_nodes['simulate_nedo']}.settings")

    # Deselect all nodes and hide the Parameters/Info dock so the graph canvas fills 100% of the window
    try:
        cmds.vnnCompoundEditor(edit=True, selectNodes=[], name="bifrostGraphEditorControl")
    except Exception:
        pass

    top.resize(2000, 1280)
    _pump(400)
    for dock in top.findChildren(QtWidgets.QDockWidget):
        title = (dock.windowTitle() or "").lower()
        if "parameter" in title or "info" in title:
            dock.hide()
    for sp in top.findChildren(QtWidgets.QSplitter):
        if sp.orientation() == QtCore.Qt.Horizontal and sp.count() >= 2:
            sp.setSizes([2000, 0])
    _pump(500)

    # Frame all nodes tightly ('a' key)
    try:
        for child in top.findChildren(QtWidgets.QWidget):
            if child.isVisible() and child.width() > 600 and child.height() > 400:
                ev_p = QtGui.QKeyEvent(QtCore.QEvent.KeyPress, QtCore.Qt.Key_A, QtCore.Qt.NoModifier, "a")
                ev_r = QtGui.QKeyEvent(QtCore.QEvent.KeyRelease, QtCore.Qt.Key_A, QtCore.Qt.NoModifier, "a")
                QtWidgets.QApplication.sendEvent(child, ev_p)
                QtWidgets.QApplication.sendEvent(child, ev_r)
    except Exception:
        pass
    top.repaint()
    _pump(700)

    ov_path = IMG_DIR / "nedo_nodes_overview.png"
    pm = top.grab()
    pm.save(str(ov_path), "PNG")
    _log(f"[CAPTURE] Saved {ov_path} ({pm.width()}x{pm.height()})")


if __name__ == "__main__":
    run_capture()
