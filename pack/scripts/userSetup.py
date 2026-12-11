"""Maya module startup hook for NeDO for Bifrost (registers the top-level 'NeDO' menu)."""
import maya.cmds as cmds
import maya.utils as mutils


def _init_nedo_menu():
    try:
        if not cmds.about(batch=True):
            import nedo_maya_menu
            nedo_maya_menu.create_menu()
    except Exception as exc:
        print(f"[NeDO] Menu init skipped: {exc}")


mutils.executeDeferred(_init_nedo_menu)
