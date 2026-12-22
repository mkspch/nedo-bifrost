"""Maya top-level 'NeDO' menu: GPU worker health check, live restart/reload, and utilities.

Automatically loaded by Maya via pack/scripts/userSetup.py when nedo_bifrost.mod is installed.
"""
from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys

MENU_NAME = "NeDOBifrostMainMenu"


def _find_worker_processes() -> list[dict]:
    """Find running nedo_worker processes spawned by this Maya instance (or any Maya)."""
    my_pid = os.getpid()
    ps_cmd = (
        "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | "
        "Where-Object { $_.CommandLine -like '*worker.nedo_worker*' } | "
        "ForEach-Object { \"$($_.ProcessId)|$($_.WorkingSetSize)|$($_.CommandLine)\" }"
    )
    try:
        out = subprocess.check_output(
            ["powershell", "-NoProfile", "-Command", ps_cmd],
            stderr=subprocess.DEVNULL,
            creationflags=0x08000000,  # CREATE_NO_WINDOW
            text=True,
            timeout=5,
        )
    except Exception:
        return []
    procs = []
    for line in out.splitlines():
        parts = line.strip().split("|", 2)
        if len(parts) == 3:
            pid = int(parts[0])
            mem_mb = int(parts[1]) / (1024.0 * 1024.0)
            cmdline = parts[2]
            is_mine = f"--parent-pid {my_pid}" in cmdline
            procs.append({"pid": pid, "mem_mb": mem_mb, "is_mine": is_mine, "cmdline": cmdline})
    return procs


def _get_pack_root() -> Path:
    return Path(__file__).resolve().parents[1]


def worker_status(show_dialog: bool = True) -> dict:
    """Inspect live NeDO GPU worker health and optionally show a Maya dialog."""
    procs = _find_worker_processes()
    mine = [p for p in procs if p["is_mine"]]
    pack_root = _get_pack_root()
    dll_path = pack_root / "bin" / "nedo_amino_ops.dll"
    py_exe = pack_root / "runtime" / "python" / "python.exe"
    weights = list((pack_root / "weights").glob("*.pt"))

    info = {
        "maya_pid": os.getpid(),
        "worker_running": len(mine) > 0,
        "worker_pid": mine[0]["pid"] if mine else None,
        "worker_ram_mb": round(mine[0]["mem_mb"], 1) if mine else 0.0,
        "total_workers": len(procs),
        "dll_ok": dll_path.exists(),
        "runtime_ok": py_exe.exists(),
        "weights": [w.name for w in weights],
        "pack_root": str(pack_root),
    }

    if show_dialog:
        import maya.cmds as cmds

        if info["worker_running"]:
            status_line = f"RUNNING (PID {info['worker_pid']}, RAM {info['worker_ram_mb']:.0f} MB)"
        else:
            status_line = "IDLE (not spawned yet — will auto-start on next simulation frame)"
        msg = (
            f"GPU Worker:  {status_line}\n"
            f"Maya PID:    {info['maya_pid']}\n"
            f"C++ Pack:    {'OK' if info['dll_ok'] else 'MISSING'} ({dll_path.name})\n"
            f"Runtime:     {'OK' if info['runtime_ok'] else 'MISSING'}\n"
            f"Weights:     {', '.join(info['weights']) if info['weights'] else 'None'}\n"
            f"Pack Root:   {info['pack_root']}"
        )
        cmds.confirmDialog(title="NeDO GPU Worker Status", message=msg, button=["OK"], defaultButton="OK")
    return info


def restart_worker(show_dialog: bool = True) -> int:
    """Terminate this Maya session's NeDO GPU worker so a fresh worker reloads code & clears VRAM."""
    procs = [p for p in _find_worker_processes() if p["is_mine"]]
    killed = 0
    for p in procs:
        try:
            subprocess.run(
                ["taskkill", "/F", "/PID", str(p["pid"])],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=0x08000000,
                timeout=5,
            )
            killed += 1
        except Exception:
            pass

    if show_dialog:
        import maya.cmds as cmds

        if killed > 0:
            msg = (
                f"Stopped {killed} NeDO GPU worker process(es) and freed VRAM.\n\n"
                "Rewind to the start frame and press Play — Maya will automatically\n"
                "spawn a fresh worker with the latest Python code (no Maya restart needed)."
            )
        else:
            msg = "No active NeDO GPU worker was running for this Maya session."
        cmds.confirmDialog(title="NeDO GPU Worker Restarted", message=msg, button=["OK"], defaultButton="OK")
    return killed


def open_demos_folder(*_args) -> None:
    pack_root = _get_pack_root()
    scenes_dir = pack_root.parent / "scenes"
    if not scenes_dir.exists():
        scenes_dir = pack_root
    os.startfile(str(scenes_dir))


def show_about(*_args) -> None:
    import json
    import maya.cmds as cmds

    pack_root = _get_pack_root()
    version = "1.3.0"
    cfg_path = pack_root / "nedo_pack_config.json"
    if cfg_path.exists():
        try:
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
            version = cfg["AminoConfigurations"][0].get("libraryVersion", version)
        except Exception:
            pass
    msg = (
        "NeDO Neural Physics Solver for Maya Bifrost\n"
        f"Version {version}\n\n"
        f"Pack Root: {pack_root}\n"
        "Nodes: Simulation::NeDO::*\n\n"
        "Based on Neural Deformable Optimizer (Zhou et al.)."
    )
    cmds.confirmDialog(title="About NeDO for Bifrost", message=msg, button=["OK"], defaultButton="OK")


def _open_demo_scene(scene_path: Path) -> None:
    import maya.cmds as cmds

    if cmds.file(query=True, modified=True):
        res = cmds.confirmDialog(
            title="Open NeDO Demo Scene",
            message=f"Discard unsaved changes and open:\n{scene_path.name}?",
            button=["Open", "Cancel"],
            defaultButton="Open",
            cancelButton="Cancel",
            dismissString="Cancel",
        )
        if res != "Open":
            return
    cmds.file(str(scene_path), open=True, force=True)


def open_interactive_brush(*_args) -> None:
    import nedo_interactive_brush

    nedo_interactive_brush.show_brush_window()


def create_menu() -> None:
    """Create the top-level 'NeDO' menu in Maya's main window (GUI mode only)."""
    import maya.cmds as cmds
    import maya.mel as mel

    if cmds.about(batch=True):
        return
    if cmds.menu(MENU_NAME, exists=True):
        cmds.deleteUI(MENU_NAME)
    main_window = mel.eval("$tmpVar = $gMainWindow")
    cmds.menu(MENU_NAME, label="NeDO", parent=main_window, tearOff=True)
    cmds.menuItem(label="Interactive Grab Brush...", command=open_interactive_brush, parent=MENU_NAME)
    cmds.menuItem(divider=True, parent=MENU_NAME)
    cmds.menuItem(label="GPU Worker Status...", command=lambda *_: worker_status(True), parent=MENU_NAME)
    cmds.menuItem(label="Restart GPU Worker (Reload & Clear VRAM)", command=lambda *_: restart_worker(True), parent=MENU_NAME)
    cmds.menuItem(divider=True, parent=MENU_NAME)

    # Dynamic submenu for all curated numbered demo scenes
    scenes_dir = _get_pack_root().parent / "scenes"
    demo_files = sorted(scenes_dir.glob("[0-9][0-9]_*.ma")) if scenes_dir.exists() else []
    if demo_files:
        sub = cmds.menuItem(label="Open Demo Scene", subMenu=True, tearOff=True, parent=MENU_NAME)
        for p in demo_files:
            pretty = p.stem.replace("_", " ")
            cmds.menuItem(label=pretty, command=lambda *_, sp=p: _open_demo_scene(sp), parent=sub)

    cmds.menuItem(label="Open Demo Scenes Folder", command=open_demos_folder, parent=MENU_NAME)
    cmds.menuItem(label="About NeDO for Bifrost...", command=show_about, parent=MENU_NAME)
