"""Migrate all Maya .ma scenes in scenes/ to the artist-friendly NeDO v2 node ports.

Directly updates the embedded Bifrost graph JSON inside each `setAttr ".sc"` block
so 100% of Maya scene geometry, animation curves, component tags, shaders, cameras,
and node layouts are preserved untouched.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

SCENES_ROOT = Path(__file__).resolve().parents[1] / "scenes"

FPS_MAP = {
    "game": 15.0,
    "film": 24.0,
    "pal": 25.0,
    "ntsc": 30.0,
    "show": 48.0,
    "palf": 50.0,
    "ntscf": 60.0,
}

# Simple port renames per nodeType (value type & units unchanged)
PORT_RENAMES: dict[str, dict[str, str]] = {
    "Simulation::NeDO::make_nedo_cloth": {
        "density": "mass_density",
        "tear_threshold": "tear_stretch",
        "reference_point_position": "rest_positions",
    },
    "Simulation::NeDO::make_nedo_tet": {
        "density": "mass_density",
        "young_modulus": "stiffness",
        "poisson_ratio": "volume_preservation",
        "reference_point_position": "rest_positions",
    },
    "Simulation::NeDO::nedo_pin_constraint": {
        "domain": "target_domain",
        "indices": "vertex_indices",
    },
    "Simulation::NeDO::nedo_attach_constraint": {
        "domain": "target_domain",
        "indices": "vertex_indices",
    },
    "Simulation::NeDO::nedo_stitch_constraint": {
        "domain": "target_domain",
        "indices": "vertex_indices",
        "ratios": "edge_ratios",
    },
    "Simulation::NeDO::nedo_glue_constraint": {
        "domain": "target_domain",
        "max_distance": "glue_radius",
    },
    "Simulation::NeDO::tetrahedralize_mesh": {
        "edge_length_factor": "tet_size_ratio",
        "envelope_epsilon": "surface_tolerance",
        "optimize": "optimize_quality",
    },
    "Simulation::NeDO::nedo_solver_settings": {
        "master_start_frame": "start_frame",
        "dt": "substeps",
        "damping_rate": "damping",
        "enable_dat": "prevent_intersections",
        "dat_gamma": "intersection_safety",
        "query_radius": "collision_search_radius",
        "body_contact_radius": "collision_thickness",
        "body_contact_stiffness": "collision_stiffness",
        "cloth_contact_radius": "self_collision_thickness",
        "cloth_contact_stiffness": "self_collision_stiffness",
    },
}

METERS_TO_SCENE_PORTS = {
    "query_radius",
    "body_contact_radius",
    "cloth_contact_radius",
}


def parse_float_lit(val) -> float:
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip()
    if s.endswith(("f", "F", "d", "D", "L", "l")):
        s = s[:-1]
    return float(s)


def fmt_float_lit(v: float) -> str:
    return f"{v:.6g}f"


def detect_fps(ma_text: str) -> float:
    m = re.search(r'currentUnit\b[^;]*-t\s+(\w+)', ma_text)
    if m:
        unit = m.group(1)
        if unit in FPS_MAP:
            return FPS_MAP[unit]
        if unit.endswith("fps"):
            try:
                return float(unit[:-3])
            except ValueError:
                pass
    return 24.0


def migrate_compound(comp: dict, fps: float) -> int:
    changes = 0
    # Recurse into nested compounds first
    for sub in comp.get("compounds", []):
        changes += migrate_compound(sub, fps)

    node_types: dict[str, str] = {}
    for nd in comp.get("compoundNodes", []):
        name = nd.get("nodeName")
        ntype = nd.get("nodeType", "")
        if name and ntype in PORT_RENAMES:
            node_types[name] = ntype
            renames = PORT_RENAMES[ntype]
            # Rename any fanInPortNames keys (e.g. indices -> vertex_indices)
            fan_in = nd.get("fanInPortNames")
            if isinstance(fan_in, dict):
                for old_p, new_p in renames.items():
                    if old_p in fan_in:
                        fan_in[new_p] = fan_in.pop(old_p)
                        changes += 1
            # Rename any portMetadata:<old_p>... keys
            for md in nd.get("metadata", []):
                mn = md.get("metaName", "")
                if mn.startswith("portMetadata:"):
                    rest = mn[len("portMetadata:"):]
                    p0 = rest.split(".", 1)[0].split(":", 1)[0]
                    if p0 in renames:
                        md["metaName"] = "portMetadata:" + renames[p0] + rest[len(p0):]
                        changes += 1

    if not node_types:
        return changes

    # First pass on values: find scene_units_in_meters per solver_settings node
    scene_scales: dict[str, float] = {}
    for v in comp.get("values", []):
        vname = v.get("valueName", "")
        if "." not in vname:
            continue
        nname, pname = vname.split(".", 1)
        if node_types.get(nname) == "Simulation::NeDO::nedo_solver_settings" and pname == "scene_units_in_meters":
            try:
                scene_scales[nname] = parse_float_lit(v.get("value", "0.01f"))
            except Exception:
                pass

    # Migrate connections
    for conn in comp.get("connections", []):
        for end in ("source", "target"):
            ep = conn.get(end, "")
            if "." not in ep or ep.startswith("."):
                continue
            parts = ep.split(".")
            nname, pname = parts[0], parts[1]
            ntype = node_types.get(nname)
            if not ntype:
                continue
            renames = PORT_RENAMES[ntype]
            if pname in renames:
                parts[1] = renames[pname]
                conn[end] = ".".join(parts)
                changes += 1

    # Migrate values
    for v in comp.get("values", []):
        vname = v.get("valueName", "")
        if "." not in vname:
            continue
        parts = vname.split(".")
        nname, pname = parts[0], parts[1]
        ntype = node_types.get(nname)
        if not ntype:
            continue
        renames = PORT_RENAMES[ntype]
        if pname not in renames:
            continue
        new_pname = renames[pname]
        parts[1] = new_pname
        v["valueName"] = ".".join(parts)
        changes += 1

        if ntype == "Simulation::NeDO::nedo_solver_settings":
            scale = scene_scales.get(nname, 0.01)
            if scale <= 0:
                scale = 0.01
            if pname == "dt":
                dt_val = parse_float_lit(v.get("value", "0.0033333334f"))
                substeps = max(1, round((1.0 / fps) / max(dt_val, 1e-6)))
                v["valueType"] = "int"
                v["value"] = f"{substeps}L"
            elif pname in METERS_TO_SCENE_PORTS:
                rad_m = parse_float_lit(v.get("value", "0.002f"))
                v["value"] = fmt_float_lit(rad_m / scale)

    return changes


def unescape_mel_string(s: str) -> str:
    out = []
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        if ch == "\\" and i + 1 < n:
            nxt = s[i + 1]
            if nxt == "n":
                out.append("\n")
            elif nxt == "r":
                out.append("\r")
            elif nxt == "t":
                out.append("\t")
            elif nxt == '"':
                out.append('"')
            elif nxt == "\\":
                out.append("\\")
            else:
                out.append(nxt)
            i += 2
        else:
            out.append(ch)
            i += 1
    return "".join(out)


def escape_mel_string(s: str) -> str:
    return (
        s.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\r", "\\r")
        .replace("\n", "\\n")
        .replace("\t", "\\t")
    )


def format_mel_sc_block(json_text: str) -> str:
    escaped = escape_mel_string(json_text)
    chunk_size = 900
    chunks: list[str] = []
    i = 0
    n = len(escaped)
    while i < n:
        end = min(n, i + chunk_size)
        # Never split in the middle of an escape sequence (trailing odd number of backslashes)
        bs = 0
        j = end - 1
        while j >= i and escaped[j] == "\\":
            bs += 1
            j -= 1
        if bs % 2 == 1 and end < n:
            end -= 1
        chunks.append(escaped[i:end])
        i = end

    if len(chunks) == 1:
        return f'setAttr ".sc" -type "string" "{chunks[0]}";'
    lines = ['setAttr ".sc" -type "string" (']
    for idx, ch in enumerate(chunks):
        prefix = '\t\t"' if idx == 0 else '\t\t+ "'
        lines.append(f'{prefix}{ch}"')
    lines.append("\t);")
    return "\n".join(lines)


SC_PATTERN = re.compile(
    r'setAttr\s+"\.sc"\s+-type\s+"string"\s+(?:\(\s*((?:"(?:[^"\\]|\\.)*"\s*(?:\+\s*)?)+)\s*\)|("(?:[^"\\]|\\.)*"))\s*;',
    re.DOTALL,
)
STR_LIT_PATTERN = re.compile(r'"((?:[^"\\]|\\.)*)"')


def migrate_ma_file(path: Path) -> tuple[int, int]:
    text = path.read_text(encoding="utf-8", errors="replace")
    fps = detect_fps(text)
    total_graphs = 0
    total_changes = 0

    def repl(match: re.Match) -> str:
        nonlocal total_graphs, total_changes
        total_graphs += 1
        if match.group(1) is not None:
            raw_joined = "".join(unescape_mel_string(m.group(1)) for m in STR_LIT_PATTERN.finditer(match.group(1)))
        else:
            raw_joined = unescape_mel_string(match.group(2)[1:-1])

        data = json.loads(raw_joined)
        changes = 0
        for comp in data.get("compounds", []):
            changes += migrate_compound(comp, fps)
        total_changes += changes
        if changes == 0:
            return match.group(0)
        new_json = json.dumps(data, indent=4)
        return format_mel_sc_block(new_json)

    new_text = SC_PATTERN.sub(repl, text)
    if total_changes > 0:
        path.write_text(new_text, encoding="utf-8")
    return total_graphs, total_changes


def main() -> None:
    ma_files = sorted(SCENES_ROOT.rglob("*.ma"))
    print(f"Found {len(ma_files)} .ma scenes under {SCENES_ROOT}")
    for p in ma_files:
        graphs, changes = migrate_ma_file(p)
        rel = p.relative_to(SCENES_ROOT)
        print(f"  {rel}: {graphs} graph(s), {changes} port/value update(s)")


if __name__ == "__main__":
    main()
