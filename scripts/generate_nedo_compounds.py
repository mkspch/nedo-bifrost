"""Generate all artist-facing Simulation::NeDO::* Bifrost JSON compounds.

Follows exact native Bifrost solver conventions (matching Simulation::MPM):
  - `make_nedo_cloth` and `make_nedo_tet` accept fan-in `geometry : array<Object>`
    (1 or many meshes) and output `array<Object>`.
  - `simulate_nedo` uses `isDefaultFanIn: true` + `quick_create` metadata on
    `sources`, `colliders`, `influences`, and `constraints`.
  - All choice parameters use native Bifrost `UIWidget: ComboBox` dropdowns.
  - All nodes organize parameters into collapsible `UILayout` groups with
    `UiSoftMin`/`UiSoftMax` slider ranges.
  - All distance/thickness parameters use Maya scene units (cm by default).
"""
from __future__ import annotations

import json
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parents[1] / "pack" / "json" / "NeDO"
DOCS_DIR = Path(__file__).resolve().parents[1] / "pack" / "docs"


def _doc_rel_path(full_name: str) -> str:
    return f"../../docs/{full_name.replace('::', '_')}.md"


def combo_meta(items: list[str]) -> list[dict]:
    """Return Bifrost ComboBox dropdown metadata for a string port."""
    return [
        {"metaName": "UIWidget", "metaType": "string", "metaValue": "ComboBox"},
        {
            "metaName": "UIWidgetProp",
            "metaType": "string",
            "metaValue": "items={" + ";".join(items) + "}",
        },
    ]


def range_meta(soft_min: str | None = None, soft_max: str | None = None) -> list[dict]:
    """Return Bifrost UiSoftMin / UiSoftMax metadata for numeric sliders."""
    out: list[dict] = []
    if soft_min is not None:
        out.append({"metaName": "UiSoftMin", "metaType": "string", "metaValue": soft_min})
    if soft_max is not None:
        out.append({"metaName": "UiSoftMax", "metaType": "string", "metaValue": soft_max})
    return out


def ui_layout_meta(layout_spec: list[tuple[str | None, bool, list[str]]]) -> dict:
    """Build Bifrost `UILayout` metadata JSON for collapsible parameter groups.

    `layout_spec` is a list of `(group_name_or_None, expanded, port_names)`:
      - If `group_name` is None, ports are placed directly at the top level.
      - Otherwise, ports are wrapped in a collapsible UI group.
    """
    items: list[dict] = []
    uid = 1
    for group_name, expanded, port_names in layout_spec:
        if group_name is None:
            for p in port_names:
                items.append({"port": p})
        else:
            items.append({
                "expanded": expanded,
                "group": group_name,
                "items": [{"port": p} for p in port_names],
                "unique_id": uid,
            })
            uid += 1
    layout_obj = {
        "NodeLayout": {
            "hideUndeclaredPorts": False,
            "items": items,
        }
    }
    return {
        "metaName": "UILayout",
        "metaType": "string",
        "metaValue": json.dumps(layout_obj, indent=4) + "\n",
    }


def make_header() -> dict:
    return {
        "header": {
            "metadata": [
                {"metaName": "adskFileFormatVersion", "metaValue": "100L"}
            ]
        },
        "namespaces": [],
        "types": [],
    }


def _chain_set_properties(
    fixed_props: list[tuple[str, str, str]],
    port_props: list[str],
    out_port_name: str,
    geo_port_alias: tuple[str, str] | None = None,
):
    """Build Core::Object::set_property chain nodes, connections, and values."""
    nodes = []
    conns = []
    values = []
    prev_out = None
    step = 0

    def add_set_prop(key: str, val_source: str | None = None, val_type: str | None = None, val_lit: str | None = None):
        nonlocal prev_out, step
        n = f"sp_{step}"
        step += 1
        nodes.append({"nodeName": n, "nodeType": "Core::Object::set_property"})
        values.append({"valueName": f"{n}.key", "valueType": "string", "value": key})
        if prev_out is not None:
            conns.append({"source": prev_out, "target": f"{n}.object"})
        if val_source is not None:
            conns.append({"source": val_source, "target": f"{n}.value"})
        elif val_type is not None and val_lit is not None:
            values.append({"valueName": f"{n}.value", "valueType": val_type, "value": val_lit})
        prev_out = f"{n}.out_object"

    for k, vt, vl in fixed_props:
        add_set_prop(k, val_type=vt, val_lit=vl)
    if geo_port_alias is not None:
        key_name, src_port = geo_port_alias
        add_set_prop(key_name, val_source=f".{src_port}")
    for p in port_props:
        add_set_prop(p, val_source=f".{p}")

    conns.append({"source": prev_out, "target": f".{out_port_name}"})
    return nodes, conns, values


def make_property_packer_compound(
    full_name: str,
    ports: list[dict],
    out_port_name: str,
    fixed_props: list[tuple[str, str, str]],
    port_props: list[str],
    wrap_as_array: bool = False,
    layout_spec: list[tuple[str | None, bool, list[str]]] | None = None,
) -> dict:
    """Build a compound that chains Core::Object::set_property calls into an Object (or array<Object>)."""
    parts = full_name.rsplit("::", 1)
    vnn_type = f"BifrostGraph,{parts[0]},{parts[1]}"

    nodes, conns, values = _chain_set_properties(fixed_props, port_props, out_port_name)
    if wrap_as_array:
        last_conn = conns.pop()
        nodes.append({
            "nodeName": "pack_arr",
            "nodeType": "Core::Array::build_array",
            "multiInPortNames": ["val0"],
        })
        conns.append({"source": last_conn["source"], "target": "pack_arr.first.val0"})
        conns.append({"source": "pack_arr.array", "target": f".{out_port_name}"})
        out_type = "array<Object>"
    else:
        out_type = "Object"

    meta = [
        {"metaName": "type", "metaType": "string", "metaValue": vnn_type},
        {"metaName": "documentation", "metaType": "string", "metaValue": _doc_rel_path(full_name)},
    ]
    if layout_spec is not None:
        meta.append(ui_layout_meta(layout_spec))

    doc = make_header()
    doc["compounds"] = [{
        "name": full_name,
        "metadata": meta,
        "ports": ports + [
            {"portName": out_port_name, "portDirection": "output", "portType": out_type}
        ],
        "compoundNodes": nodes,
        "connections": conns,
        "values": values,
    }]
    return doc


def make_multi_geo_source_compound(
    full_name: str,
    extra_ports: list[dict],
    out_port_name: str,
    source_type: str,
    extra_prop_names: list[str],
    layout_spec: list[tuple[str | None, bool, list[str]]] | None = None,
) -> dict:
    """Build a native-style source compound accepting fan-in `geometry : array<Object>`."""
    ports = [
        {
            "portName": "geometry",
            "portDirection": "input",
            "portType": "array<Object>",
            "isDefaultFanIn": "true",
            "metadata": [
                {
                    "metaName": "quick_create",
                    "metaType": "string",
                    "metaValue": "Simulation::Common::vary_source_property",
                }
            ],
        },
        *extra_ports,
    ]
    return make_property_packer_compound(
        full_name,
        ports=ports,
        out_port_name=out_port_name,
        fixed_props=[("nedo_source_type", "string", source_type)],
        port_props=["geometry", *extra_prop_names],
        wrap_as_array=True,
        layout_spec=layout_spec,
    )


def build_simulate_nedo() -> dict:
    """Build Simulation::NeDO::simulate_nedo mirroring Simulation::MPM::simulate_mpm."""
    doc = make_header()
    doc["compounds"] = [{
        "name": "Simulation::NeDO::simulate_nedo",
        "metadata": [
            {
                "metaName": "type",
                "metaType": "string",
                "metaValue": "BifrostGraph,Simulation::NeDO,simulate_nedo",
            },
            {
                "metaName": "documentation",
                "metaType": "string",
                "metaValue": _doc_rel_path("Simulation::NeDO::simulate_nedo"),
            },
        ],
        "ports": [
            {
                "portName": "sources",
                "portDirection": "input",
                "portType": "array<Object>",
                "isDefaultFanIn": "true",
                "metadata": [
                    {
                        "metaName": "quick_create",
                        "metaType": "string",
                        "metaValue": "Simulation::NeDO::make_nedo_cloth;Simulation::NeDO::make_nedo_tet",
                    }
                ],
            },
            {
                "portName": "colliders",
                "portDirection": "input",
                "portType": "array<Object>",
                "isDefaultFanIn": "true",
                "metadata": [
                    {
                        "metaName": "quick_create",
                        "metaType": "string",
                        "metaValue": "Simulation::NeDO::make_nedo_collider;Simulation::Common::collider",
                    }
                ],
            },
            {
                "portName": "influences",
                "portDirection": "input",
                "portType": "array<Object>",
                "isDefaultFanIn": "true",
                "metadata": [
                    {
                        "metaName": "quick_create",
                        "metaType": "string",
                        "metaValue": "Simulation::Influence::wind_influence;Simulation::Influence::drag_influence;Simulation::Influence::turbulence_influence;Simulation::Influence::gravity_influence;Simulation::Influence::ground_plane_influence",
                    }
                ],
            },
            {
                "portName": "constraints",
                "portDirection": "input",
                "portType": "array<Object>",
                "isDefaultFanIn": "true",
                "metadata": [
                    {
                        "metaName": "quick_create",
                        "metaType": "string",
                        "metaValue": "Simulation::NeDO::nedo_pin_constraint;Simulation::NeDO::nedo_attach_constraint;Simulation::NeDO::nedo_stitch_constraint;Simulation::NeDO::nedo_glue_constraint",
                    }
                ],
            },
            {
                "portName": "settings",
                "portDirection": "input",
                "portType": "Object",
                "portDefault": {},
                "metadata": [
                    {
                        "metaName": "quick_create",
                        "metaType": "string",
                        "metaValue": "Simulation::NeDO::nedo_solver_settings",
                    }
                ],
            },
            {"portName": "cloth_mesh", "portDirection": "output", "portType": "array<Object>"},
            {"portName": "tet_mesh", "portDirection": "output", "portType": "array<Object>"},
            {"portName": "diagnostic_geo", "portDirection": "output", "portType": "array<Object>"},
        ],
        "compounds": [
            {
                "name": "eval_influences_on_sources",
                "ports": [
                    {"portName": "source", "portDirection": "input", "portIterationTarget": "true"},
                    {"portName": "influences", "portDirection": "input", "portType": "array<Object>"},
                    {"portName": "time", "portDirection": "input", "portType": "float"},
                    {"portName": "settings", "portDirection": "input", "portType": "Object"},
                    {"portName": "out_source", "portDirection": "output", "portIterationTarget": "true"},
                ],
                "compounds": [
                    {
                        "name": "eval_influences_on_meshes",
                        "ports": [
                            {"portName": "mesh", "portDirection": "input", "portIterationTarget": "true"},
                            {"portName": "influences", "portDirection": "input", "portType": "array<Object>"},
                            {"portName": "time", "portDirection": "input", "portType": "float"},
                            {"portName": "settings", "portDirection": "input", "portType": "Object"},
                            {"portName": "out_mesh", "portDirection": "output", "portIterationTarget": "true"},
                        ],
                        "compoundNodes": [
                            {"nodeName": "get_pos", "nodeType": "Geometry::Properties::get_point_position"},
                            {"nodeName": "zero_vel", "nodeType": "Core::Math::multiply", "multiInPortNames": ["pos", "zero"]},
                            {"nodeName": "zero_vec3", "valueType": "Math::float3"},
                            {"nodeName": "init_vel", "nodeType": "Geometry::Properties::set_geo_property"},
                            {"nodeName": "apply_fields", "nodeType": "Simulation::Influence::Internal::apply_fields"},
                            {"nodeName": "vec3_type", "valueType": "array<Math::float3>"},
                            {"nodeName": "get_vel", "nodeType": "Geometry::Properties::get_geo_property"},
                            {"nodeName": "set_accel", "nodeType": "Core::Object::set_property"},
                        ],
                        "connections": [
                            {"source": ".mesh", "target": "get_pos.geometry"},
                            {"source": "get_pos.point_position", "target": "zero_vel.first.pos"},
                            {"source": ".mesh", "target": "init_vel.geometry"},
                            {"source": "zero_vec3.output", "target": "init_vel.default"},
                            {"source": "zero_vel.output", "target": "init_vel.data"},
                            {"source": "init_vel.out_geometry", "target": "apply_fields.body"},
                            {"source": ".influences", "target": "apply_fields.fields"},
                            {"source": ".time", "target": "apply_fields.time"},
                            {"source": ".settings", "target": "apply_fields.settings"},
                            {"source": "apply_fields.out_body", "target": "get_vel.geometry"},
                            {"source": "vec3_type.output", "target": "get_vel.type"},
                            {"source": ".mesh", "target": "set_accel.object"},
                            {"source": "get_vel.data", "target": "set_accel.value"},
                            {"source": "set_accel.out_object", "target": ".out_mesh"},
                        ],
                        "values": [
                            {"valueName": "zero_vel.first.zero", "valueType": "float", "value": "0.0f"},
                            {"valueName": "init_vel.property", "valueType": "string", "value": "point_velocity"},
                            {"valueName": "init_vel.target", "valueType": "string", "value": "point_component"},
                            {"valueName": "apply_fields.time_step", "valueType": "float", "value": "1.0f"},
                            {"valueName": "get_vel.property", "valueType": "string", "value": "point_velocity"},
                            {"valueName": "set_accel.key", "valueType": "string", "value": "nedo_external_acceleration"},
                        ],
                        "forEachCompound": {"ports": []},
                    }
                ],
                "compoundNodes": [
                    {"nodeName": "geo_arr_type", "valueType": "array<Object>"},
                    {"nodeName": "get_geo", "nodeType": "Core::Object::get_property"},
                    {"nodeName": "eval_meshes", "nodeType": "eval_influences_on_meshes"},
                    {"nodeName": "set_geo", "nodeType": "Core::Object::set_property"},
                ],
                "connections": [
                    {"source": ".source", "target": "get_geo.object"},
                    {"source": "geo_arr_type.output", "target": "get_geo.default_and_type"},
                    {"source": "get_geo.value", "target": "eval_meshes.mesh"},
                    {"source": ".influences", "target": "eval_meshes.influences"},
                    {"source": ".time", "target": "eval_meshes.time"},
                    {"source": ".settings", "target": "eval_meshes.settings"},
                    {"source": ".source", "target": "set_geo.object"},
                    {"source": "eval_meshes.out_mesh", "target": "set_geo.value"},
                    {"source": "set_geo.out_object", "target": ".out_source"},
                ],
                "values": [
                    {"valueName": "get_geo.key", "valueType": "string", "value": "geometry"},
                    {"valueName": "set_geo.key", "valueType": "string", "value": "geometry"},
                ],
                "forEachCompound": {"ports": []},
            },
        ],
        "compoundNodes": [
            {"nodeName": "time_node", "nodeType": "Core::Time::time"},
            {"nodeName": "inv_frame_len", "nodeType": "Core::Math::power"},
            {"nodeName": "inf_count", "nodeType": "Core::Array::array_size"},
            {"nodeName": "has_inf", "nodeType": "Core::Logic::greater"},
            {"nodeName": "eval_sources", "nodeType": "eval_influences_on_sources"},
            {"nodeName": "choose_sources", "nodeType": "Core::Logic::if"},
            {"nodeName": "nedo_step", "nodeType": "Simulation::NeDO::Internal::nedo_solve_step"},
        ],
        "connections": [
            {"source": "time_node.frame", "target": "nedo_step.frame"},
            {"source": "time_node.frame_length", "target": "inv_frame_len.base"},
            {"source": "inv_frame_len.power", "target": "nedo_step.fps"},
            {"source": ".influences", "target": "inf_count.array"},
            {"source": "inf_count.size", "target": "has_inf.first"},
            {"source": ".sources", "target": "eval_sources.source"},
            {"source": ".influences", "target": "eval_sources.influences"},
            {"source": "time_node.seconds", "target": "eval_sources.time"},
            {"source": ".settings", "target": "eval_sources.settings"},
            {"source": "has_inf.output", "target": "choose_sources.condition"},
            {"source": "eval_sources.out_source", "target": "choose_sources.true_case"},
            {"source": ".sources", "target": "choose_sources.false_case"},
            {"source": "choose_sources.output", "target": "nedo_step.sources"},
            {"source": ".colliders", "target": "nedo_step.colliders"},
            {"source": ".constraints", "target": "nedo_step.constraints"},
            {"source": ".settings", "target": "nedo_step.settings"},
            {"source": "nedo_step.cloth_mesh", "target": ".cloth_mesh"},
            {"source": "nedo_step.tet_mesh", "target": ".tet_mesh"},
            {"source": "nedo_step.diagnostic_geo", "target": ".diagnostic_geo"},
        ],
        "values": [
            {"valueName": "inv_frame_len.exponent", "valueType": "float", "value": "-1.0f"},
            {"valueName": "has_inf.second", "valueType": "long", "value": "0L"},
        ],
    }]
    return doc


def build_tetrahedralize_mesh() -> dict:
    """Build Simulation::NeDO::tetrahedralize_mesh with ComboBox mode dropdown and UI groups."""
    full_name = "Simulation::NeDO::tetrahedralize_mesh"
    doc = make_header()
    doc["compounds"] = [{
        "name": full_name,
        "metadata": [
            {
                "metaName": "type",
                "metaType": "string",
                "metaValue": "BifrostGraph,Simulation::NeDO,tetrahedralize_mesh",
            },
            {
                "metaName": "documentation",
                "metaType": "string",
                "metaValue": _doc_rel_path(full_name),
            },
            ui_layout_meta([
                (None, True, ["mesh"]),
                ("General", True, ["mode"]),
                ("Resolution", True, ["tet_size_ratio", "voxel_size"]),
                ("Advanced", False, ["optimize_quality", "surface_tolerance"]),
            ]),
        ],
        "ports": [
            {"portName": "mesh", "portDirection": "input", "portType": "Object", "portDefault": {}},
            {
                "portName": "mode",
                "portDirection": "input",
                "portType": "string",
                "portDefault": "fTetWild",
                "metadata": combo_meta(["fTetWild", "VoxelCage"]),
            },
            {
                "portName": "tet_size_ratio",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "0.05f",
                "metadata": range_meta("0.01", "0.25"),
            },
            {
                "portName": "voxel_size",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "0.0f",
                "metadata": range_meta("0", "20"),
            },
            {"portName": "optimize_quality", "portDirection": "input", "portType": "bool", "portDefault": "true"},
            {
                "portName": "surface_tolerance",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "0.001f",
                "metadata": range_meta("0.0001", "0.02"),
            },
            {"portName": "out_mesh", "portDirection": "output", "portType": "Object"},
            {"portName": "tet_indices", "portDirection": "output", "portType": "array<int>"},
        ],
        "compoundNodes": [
            {"nodeName": "is_voxel", "nodeType": "Core::Logic::equal"},
            {"nodeName": "tet_op", "nodeType": "Simulation::NeDO::Internal::nedo_tetrahedralize_mesh"},
            {"nodeName": "build_mesh", "nodeType": "Geometry::Mesh::construct_mesh"},
            {"nodeName": "embed_tets", "nodeType": "Core::Object::set_property"},
        ],
        "connections": [
            {"source": ".mesh", "target": "tet_op.mesh"},
            {"source": ".mode", "target": "is_voxel.first"},
            {"source": "is_voxel.output", "target": "tet_op.use_voxel_cage"},
            {"source": ".tet_size_ratio", "target": "tet_op.edge_length_factor"},
            {"source": ".surface_tolerance", "target": "tet_op.envelope_epsilon"},
            {"source": ".optimize_quality", "target": "tet_op.optimize"},
            {"source": ".voxel_size", "target": "tet_op.voxel_size"},
            {"source": "tet_op.point_position", "target": "build_mesh.point_position"},
            {"source": "tet_op.face_offset", "target": "build_mesh.face_offset"},
            {"source": "tet_op.face_vertex", "target": "build_mesh.face_vertex"},
            {"source": "build_mesh.mesh", "target": "embed_tets.object"},
            {"source": "tet_op.tet_indices", "target": "embed_tets.value"},
            {"source": "embed_tets.out_object", "target": ".out_mesh"},
            {"source": "tet_op.tet_indices", "target": ".tet_indices"},
        ],
        "values": [
            {"valueName": "is_voxel.second", "valueType": "string", "value": "VoxelCage"},
            {"valueName": "embed_tets.key", "valueType": "string", "value": "tet_indices"},
        ],
    }]
    return doc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    obsolete = OUT_DIR / "merge_nedo_arrays.json"
    if obsolete.exists():
        obsolete.unlink()

    files: dict[str, dict] = {}

    files["make_nedo_cloth.json"] = make_multi_geo_source_compound(
        "Simulation::NeDO::make_nedo_cloth",
        extra_ports=[
            {"portName": "enable", "portDirection": "input", "portType": "bool", "portDefault": "true"},
            {"portName": "start_frame", "portDirection": "input", "portType": "float", "portDefault": "1f"},
            {"portName": "initial_velocity", "portDirection": "input", "portType": "Math::float3", "portDefault": {"x": "0f", "y": "0f", "z": "0f"}},
            {
                "portName": "mass_density",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "0.2f",
                "metadata": range_meta("0.01", "2.0"),
            },
            {
                "portName": "stretch_stiffness",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "10.0f",
                "metadata": range_meta("0.1", "200.0"),
            },
            {
                "portName": "area_stiffness",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "20.0f",
                "metadata": range_meta("0.1", "200.0"),
            },
            {
                "portName": "bend_stiffness",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "0.001f",
                "metadata": range_meta("0.0", "0.1"),
            },
            {
                "portName": "friction",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "0.6f",
                "metadata": range_meta("0.0", "1.0"),
            },
            {
                "portName": "damping",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "0.0f",
                "metadata": range_meta("0.0", "10.0"),
            },
            {"portName": "enable_tearing", "portDirection": "input", "portType": "bool", "portDefault": "false"},
            {
                "portName": "tear_mode",
                "portDirection": "input",
                "portType": "string",
                "portDefault": "Triangle Erosion",
                "metadata": combo_meta(["Triangle Erosion", "Pre-Split Seams", "Dynamic Edge Split"]),
            },
            {
                "portName": "tear_stretch",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "1.35f",
                "metadata": range_meta("1.05", "3.0"),
            },
            {"portName": "enable_plasticity", "portDirection": "input", "portType": "bool", "portDefault": "false"},
            {
                "portName": "yield_threshold",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "0.15f",
                "metadata": range_meta("0.01", "1.0"),
            },
            {
                "portName": "plastic_rate",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "0.2f",
                "metadata": range_meta("0.01", "1.0"),
            },
            {
                "portName": "max_plastic_strain",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "0.5f",
                "metadata": range_meta("0.05", "2.0"),
            },
            {"portName": "mass_weights", "portDirection": "input", "portType": "array<float>", "portDefault": []},
            {"portName": "stretch_weights", "portDirection": "input", "portType": "array<float>", "portDefault": []},
            {"portName": "bend_weights", "portDirection": "input", "portType": "array<float>", "portDefault": []},
            {"portName": "tear_weights", "portDirection": "input", "portType": "array<float>", "portDefault": []},
            {"portName": "rest_positions", "portDirection": "input", "portType": "array<Math::float3>", "portDefault": []},
        ],
        out_port_name="cloth_source",
        source_type="cloth",
        extra_prop_names=[
            "enable", "start_frame", "initial_velocity", "mass_density",
            "stretch_stiffness", "area_stiffness", "bend_stiffness",
            "friction", "damping", "enable_tearing", "tear_mode", "tear_stretch",
            "enable_plasticity", "yield_threshold", "plastic_rate", "max_plastic_strain",
            "mass_weights", "stretch_weights", "bend_weights", "tear_weights",
            "rest_positions",
        ],
        layout_spec=[
            (None, True, ["geometry"]),
            ("General", True, ["enable", "start_frame", "initial_velocity"]),
            ("Material", True, ["mass_density", "stretch_stiffness", "area_stiffness", "bend_stiffness", "friction", "damping"]),
            ("Tearing", False, ["enable_tearing", "tear_mode", "tear_stretch"]),
            ("Plasticity", False, ["enable_plasticity", "yield_threshold", "plastic_rate", "max_plastic_strain"]),
            ("Weight Maps", False, ["mass_weights", "stretch_weights", "bend_weights", "tear_weights"]),
            ("Advanced", False, ["rest_positions"]),
        ],
    )

    files["make_nedo_tet.json"] = make_multi_geo_source_compound(
        "Simulation::NeDO::make_nedo_tet",
        extra_ports=[
            {"portName": "tet_indices", "portDirection": "input", "portType": "array<int>", "portDefault": []},
            {"portName": "enable", "portDirection": "input", "portType": "bool", "portDefault": "true"},
            {"portName": "start_frame", "portDirection": "input", "portType": "float", "portDefault": "1f"},
            {"portName": "initial_velocity", "portDirection": "input", "portType": "Math::float3", "portDefault": {"x": "0f", "y": "0f", "z": "0f"}},
            {
                "portName": "mass_density",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "1000.0f",
                "metadata": range_meta("10.0", "10000.0"),
            },
            {
                "portName": "stiffness",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "100000.0f",
                "metadata": range_meta("100.0", "5000000.0"),
            },
            {
                "portName": "volume_preservation",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "0.4f",
                "metadata": range_meta("0.0", "0.49"),
            },
            {
                "portName": "friction",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "0.6f",
                "metadata": range_meta("0.0", "1.0"),
            },
            {
                "portName": "damping",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "0.0f",
                "metadata": range_meta("0.0", "10.0"),
            },
            {"portName": "enable_plasticity", "portDirection": "input", "portType": "bool", "portDefault": "false"},
            {
                "portName": "yield_threshold",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "0.15f",
                "metadata": range_meta("0.01", "1.0"),
            },
            {
                "portName": "plastic_rate",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "0.2f",
                "metadata": range_meta("0.01", "1.0"),
            },
            {
                "portName": "max_plastic_strain",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "0.5f",
                "metadata": range_meta("0.05", "2.0"),
            },
            {"portName": "mass_weights", "portDirection": "input", "portType": "array<float>", "portDefault": []},
            {"portName": "stiffness_weights", "portDirection": "input", "portType": "array<float>", "portDefault": []},
            {"portName": "rest_positions", "portDirection": "input", "portType": "array<Math::float3>", "portDefault": []},
            {"portName": "surface_only_output", "portDirection": "input", "portType": "bool", "portDefault": "false"},
        ],
        out_port_name="tet_source",
        source_type="tet",
        extra_prop_names=[
            "tet_indices", "enable", "start_frame", "initial_velocity",
            "mass_density", "stiffness", "volume_preservation", "friction", "damping",
            "enable_plasticity", "yield_threshold", "plastic_rate", "max_plastic_strain",
            "mass_weights", "stiffness_weights",
            "rest_positions", "surface_only_output",
        ],
        layout_spec=[
            (None, True, ["geometry", "tet_indices"]),
            ("General", True, ["enable", "start_frame", "initial_velocity"]),
            ("Material", True, ["mass_density", "stiffness", "volume_preservation", "friction", "damping"]),
            ("Plasticity", False, ["enable_plasticity", "yield_threshold", "plastic_rate", "max_plastic_strain"]),
            ("Weight Maps", False, ["mass_weights", "stiffness_weights"]),
            ("Advanced", False, ["rest_positions", "surface_only_output"]),
        ],
    )

    # v1.3.0: Hair, cables & ropes source (strands -> internal cloth ribbon/tube)
    _strand_nodes, _strand_conns, _strand_vals = _chain_set_properties(
        fixed_props=[("nedo_source_type", "string", "strand")],
        port_props=[
            "enable", "start_frame", "initial_velocity",
            "ribbon_width", "profile", "pin_roots",
            "mass_density", "stretch_stiffness", "area_stiffness", "bend_stiffness", "friction", "damping",
        ],
        out_port_name="strand_source",
        geo_port_alias=("geometry", "strands"),
    )
    _strand_last = _strand_conns.pop()
    _strand_nodes.append({
        "nodeName": "pack_arr",
        "nodeType": "Core::Array::build_array",
        "multiInPortNames": ["val0"],
    })
    _strand_conns.append({"source": _strand_last["source"], "target": "pack_arr.first.val0"})
    _strand_conns.append({"source": "pack_arr.array", "target": ".strand_source"})
    _strand_doc = make_header()
    _strand_doc["compounds"] = [{
        "name": "Simulation::NeDO::make_nedo_strand",
        "metadata": [
            {"metaName": "type", "metaType": "string", "metaValue": "BifrostGraph,Simulation::NeDO,make_nedo_strand"},
            {"metaName": "documentation", "metaType": "string", "metaValue": _doc_rel_path("Simulation::NeDO::make_nedo_strand")},
            ui_layout_meta([
                (None, True, ["strands"]),
                ("General", True, ["enable", "start_frame", "initial_velocity"]),
                ("Strand Shape", True, ["ribbon_width", "profile", "pin_roots"]),
                ("Material", True, ["mass_density", "stretch_stiffness", "area_stiffness", "bend_stiffness", "friction", "damping"]),
            ]),
        ],
        "ports": [
            {"portName": "strands", "portDirection": "input", "portType": "array<Object>", "isDefaultFanIn": "true"},
            {"portName": "enable", "portDirection": "input", "portType": "bool", "portDefault": "true"},
            {"portName": "start_frame", "portDirection": "input", "portType": "float", "portDefault": "1f"},
            {"portName": "initial_velocity", "portDirection": "input", "portType": "Math::float3", "portDefault": {"x": "0f", "y": "0f", "z": "0f"}},
            {"portName": "ribbon_width", "portDirection": "input", "portType": "float", "portDefault": "0.5f", "metadata": range_meta("0.05", "5.0")},
            {"portName": "profile", "portDirection": "input", "portType": "string", "portDefault": "Ribbon Strip", "metadata": combo_meta(["Ribbon Strip", "Cable Tube"])},
            {"portName": "pin_roots", "portDirection": "input", "portType": "bool", "portDefault": "true"},
            {"portName": "mass_density", "portDirection": "input", "portType": "float", "portDefault": "2.0f", "metadata": range_meta("0.1", "10.0")},
            {"portName": "stretch_stiffness", "portDirection": "input", "portType": "float", "portDefault": "25.0f", "metadata": range_meta("0.1", "200.0")},
            {"portName": "area_stiffness", "portDirection": "input", "portType": "float", "portDefault": "25.0f", "metadata": range_meta("0.1", "200.0")},
            {"portName": "bend_stiffness", "portDirection": "input", "portType": "float", "portDefault": "0.005f", "metadata": range_meta("0.0", "0.2")},
            {"portName": "friction", "portDirection": "input", "portType": "float", "portDefault": "0.4f", "metadata": range_meta("0.0", "1.0")},
            {"portName": "damping", "portDirection": "input", "portType": "float", "portDefault": "1.5f", "metadata": range_meta("0.0", "10.0")},
            {"portName": "strand_source", "portDirection": "output", "portType": "array<Object>"},
        ],
        "compoundNodes": _strand_nodes,
        "connections": _strand_conns,
        "values": _strand_vals,
    }]
    files["make_nedo_strand.json"] = _strand_doc

    files["make_nedo_collider.json"] = make_property_packer_compound(
        "Simulation::NeDO::make_nedo_collider",
        ports=[
            {
                "portName": "geometry",
                "portDirection": "input",
                "portType": "array<Object>",
                "isDefaultFanIn": "true",
            },
            {"portName": "enable", "portDirection": "input", "portType": "bool", "portDefault": "true"},
            {"portName": "start_frame", "portDirection": "input", "portType": "float", "portDefault": "1f"},
            {"portName": "initial_velocity", "portDirection": "input", "portType": "Math::float3", "portDefault": {"x": "0f", "y": "0f", "z": "0f"}},
            {"portName": "use_end_frame", "portDirection": "input", "portType": "bool", "portDefault": "false"},
            {"portName": "end_frame", "portDirection": "input", "portType": "float", "portDefault": "1000f"},
            {
                "portName": "offset",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "0.0f",
                "metadata": range_meta("0.0", "5.0"),
            },
            {
                "portName": "friction",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "0.6f",
                "metadata": range_meta("0.0", "1.0"),
            },
        ],
        out_port_name="collider",
        fixed_props=[("nedo_collider_type", "string", "mesh")],
        port_props=[
            "geometry", "enable", "start_frame", "use_end_frame",
            "end_frame", "offset", "friction",
        ],
        wrap_as_array=False,
        layout_spec=[
            (None, True, ["geometry"]),
            ("General", True, ["enable"]),
            ("Timing", False, ["start_frame", "use_end_frame", "end_frame"]),
            ("Collision", True, ["offset", "friction"]),
        ],
    )

    files["nedo_pin_constraint.json"] = make_property_packer_compound(
        "Simulation::NeDO::nedo_pin_constraint",
        ports=[
            {"portName": "geometry", "portDirection": "input", "portType": "Object", "portDefault": {}},
            {"portName": "enable", "portDirection": "input", "portType": "bool", "portDefault": "true"},
            {"portName": "component_tag", "portDirection": "input", "portType": "string", "portDefault": ""},
            {"portName": "vertex_indices", "portDirection": "input", "portType": "array<int>", "portDefault": []},
            {"portName": "target_geometry", "portDirection": "input", "portType": "Object", "portDefault": {}},
            {"portName": "target_positions", "portDirection": "input", "portType": "array<Math::float3>", "portDefault": []},
            {"portName": "weights", "portDirection": "input", "portType": "array<float>", "portDefault": []},
            {
                "portName": "target_domain",
                "portDirection": "input",
                "portType": "string",
                "portDefault": "cloth",
                "metadata": combo_meta(["cloth", "tet"]),
            },
            {"portName": "source_index", "portDirection": "input", "portType": "int", "portDefault": "0L"},
        ],
        out_port_name="constraint",
        fixed_props=[("nedo_constraint_type", "string", "pin")],
        port_props=["geometry", "enable", "component_tag", "vertex_indices", "target_geometry", "target_positions", "weights", "target_domain", "source_index"],
        wrap_as_array=True,
        layout_spec=[
            (None, True, ["geometry"]),
            ("Constraint", True, ["enable", "component_tag", "vertex_indices", "target_geometry", "target_positions"]),
            ("Weight Maps", False, ["weights"]),
            ("Target", False, ["target_domain", "source_index"]),
        ],
    )

    files["nedo_attach_constraint.json"] = make_property_packer_compound(
        "Simulation::NeDO::nedo_attach_constraint",
        ports=[
            {"portName": "geometry", "portDirection": "input", "portType": "Object", "portDefault": {}},
            {"portName": "enable", "portDirection": "input", "portType": "bool", "portDefault": "true"},
            {
                "portName": "binding_mode",
                "portDirection": "input",
                "portType": "string",
                "portDefault": "Closest Surface",
                "metadata": combo_meta(["Closest Surface", "Match Vertex (Goal)"]),
            },
            {"portName": "component_tag", "portDirection": "input", "portType": "string", "portDefault": ""},
            {"portName": "vertex_indices", "portDirection": "input", "portType": "array<int>", "portDefault": []},
            {"portName": "target_geometry", "portDirection": "input", "portType": "Object", "portDefault": {}},
            {
                "portName": "stiffness",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "1000.0f",
                "metadata": range_meta("1.0", "100000.0"),
            },
            {
                "portName": "damping_ratio",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "0.0f",
                "metadata": range_meta("0.0", "2.0"),
            },
            {
                "portName": "max_distance",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "0.0f",
                "metadata": range_meta("0.0", "50.0"),
            },
            {"portName": "weights", "portDirection": "input", "portType": "array<float>", "portDefault": []},
            {
                "portName": "target_domain",
                "portDirection": "input",
                "portType": "string",
                "portDefault": "cloth",
                "metadata": combo_meta(["cloth", "tet"]),
            },
            {"portName": "source_index", "portDirection": "input", "portType": "int", "portDefault": "0L"},
        ],
        out_port_name="constraint",
        fixed_props=[("nedo_constraint_type", "string", "attach")],
        port_props=["geometry", "enable", "binding_mode", "component_tag", "vertex_indices", "target_geometry", "stiffness", "damping_ratio", "max_distance", "weights", "target_domain", "source_index"],
        wrap_as_array=True,
        layout_spec=[
            (None, True, ["geometry"]),
            ("Constraint", True, ["enable", "binding_mode", "component_tag", "vertex_indices", "target_geometry", "stiffness", "damping_ratio", "max_distance"]),
            ("Weight Maps", False, ["weights"]),
            ("Target", False, ["target_domain", "source_index"]),
        ],
    )

    files["nedo_stitch_constraint.json"] = make_property_packer_compound(
        "Simulation::NeDO::nedo_stitch_constraint",
        ports=[
            {"portName": "geometry", "portDirection": "input", "portType": "array<Object>", "isDefaultFanIn": "true"},
            {"portName": "enable", "portDirection": "input", "portType": "bool", "portDefault": "true"},
            {
                "portName": "stitch_mode",
                "portDirection": "input",
                "portType": "string",
                "portDefault": "Manual Indices",
                "metadata": combo_meta(["Manual Indices", "Auto Proximity"]),
            },
            {
                "portName": "stitch_radius",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "1.0f",
                "metadata": range_meta("0.01", "20.0"),
            },
            {"portName": "vertex_indices", "portDirection": "input", "portType": "array<int>", "portDefault": []},
            {
                "portName": "stiffness",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "1000.0f",
                "metadata": range_meta("1.0", "100000.0"),
            },
            {
                "portName": "break_distance",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "0.0f",
                "metadata": range_meta("0.0", "20.0"),
            },
            {"portName": "edge_ratios", "portDirection": "input", "portType": "array<float>", "portDefault": []},
            {"portName": "weights", "portDirection": "input", "portType": "array<float>", "portDefault": []},
            {
                "portName": "target_domain",
                "portDirection": "input",
                "portType": "string",
                "portDefault": "cloth",
                "metadata": combo_meta(["cloth", "tet"]),
            },
            {"portName": "source_index", "portDirection": "input", "portType": "int", "portDefault": "0L"},
        ],
        out_port_name="constraint",
        fixed_props=[("nedo_constraint_type", "string", "stitch")],
        port_props=["geometry", "enable", "stitch_mode", "stitch_radius", "vertex_indices", "stiffness", "break_distance", "edge_ratios", "weights", "target_domain", "source_index"],
        wrap_as_array=True,
        layout_spec=[
            (None, True, ["geometry"]),
            ("Constraint", True, ["enable", "stitch_mode", "stitch_radius", "vertex_indices", "stiffness", "break_distance"]),
            ("Weight Maps", False, ["weights"]),
            ("Target", False, ["target_domain", "source_index"]),
            ("Advanced", False, ["edge_ratios"]),
        ],
    )

    files["nedo_glue_constraint.json"] = make_property_packer_compound(
        "Simulation::NeDO::nedo_glue_constraint",
        ports=[
            {"portName": "geometry", "portDirection": "input", "portType": "array<Object>", "isDefaultFanIn": "true"},
            {"portName": "enable", "portDirection": "input", "portType": "bool", "portDefault": "true"},
            {
                "portName": "glue_mode",
                "portDirection": "input",
                "portType": "string",
                "portDefault": "All Sources (Auto)",
                "metadata": combo_meta(["All Sources (Auto)", "Source Pair (A <-> B)"]),
            },
            {
                "portName": "glue_radius",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "1.0f",
                "metadata": range_meta("0.01", "20.0"),
            },
            {
                "portName": "stiffness",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "5000.0f",
                "metadata": range_meta("1.0", "100000.0"),
            },
            {
                "portName": "break_distance",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "0.0f",
                "metadata": range_meta("0.0", "20.0"),
            },
            {"portName": "source_index_a", "portDirection": "input", "portType": "int", "portDefault": "0L"},
            {"portName": "source_index_b", "portDirection": "input", "portType": "int", "portDefault": "1L"},
            {"portName": "weights", "portDirection": "input", "portType": "array<float>", "portDefault": []},
            {
                "portName": "target_domain",
                "portDirection": "input",
                "portType": "string",
                "portDefault": "cloth",
                "metadata": combo_meta(["cloth", "tet"]),
            },
        ],
        out_port_name="constraint",
        fixed_props=[("nedo_constraint_type", "string", "glue")],
        port_props=["geometry", "enable", "glue_mode", "glue_radius", "stiffness", "break_distance", "source_index_a", "source_index_b", "weights", "target_domain"],
        wrap_as_array=True,
        layout_spec=[
            ("Constraint", True, ["enable", "glue_mode", "glue_radius", "stiffness", "break_distance"]),
            ("Weight Maps", False, ["weights"]),
            ("Target", True, ["target_domain", "source_index_a", "source_index_b"]),
        ],
    )

    files["nedo_pressure_constraint.json"] = make_property_packer_compound(
        "Simulation::NeDO::nedo_pressure_constraint",
        ports=[
            {"portName": "geometry", "portDirection": "input", "portType": "Object", "portDefault": {}},
            {"portName": "enable", "portDirection": "input", "portType": "bool", "portDefault": "true"},
            {"portName": "pressure_scale", "portDirection": "input", "portType": "float", "portDefault": "1.0f", "metadata": range_meta("0.1", "5.0")},
            {"portName": "pump_rate", "portDirection": "input", "portType": "float", "portDefault": "0.0f", "metadata": range_meta("-2.0", "2.0")},
            {"portName": "stiffness", "portDirection": "input", "portType": "float", "portDefault": "15.0f", "metadata": range_meta("0.0", "100.0")},
            {"portName": "target_domain", "portDirection": "input", "portType": "string", "portDefault": "cloth", "metadata": combo_meta(["cloth", "tet"])},
            {"portName": "source_index", "portDirection": "input", "portType": "int", "portDefault": "0L"},
        ],
        out_port_name="constraint",
        fixed_props=[("nedo_constraint_type", "string", "pressure")],
        port_props=["geometry", "enable", "pressure_scale", "pump_rate", "stiffness", "target_domain", "source_index"],
        wrap_as_array=True,
        layout_spec=[
            (None, True, ["geometry"]),
            ("Constraint", True, ["enable", "pressure_scale", "pump_rate", "stiffness"]),
            ("Target", False, ["target_domain", "source_index"]),
        ],
    )

    files["nedo_distance_constraint.json"] = make_property_packer_compound(
        "Simulation::NeDO::nedo_distance_constraint",
        ports=[
            {"portName": "geometry", "portDirection": "input", "portType": "array<Object>", "isDefaultFanIn": "true"},
            {"portName": "strands", "portDirection": "input", "portType": "Object", "portDefault": {}},
            {"portName": "enable", "portDirection": "input", "portType": "bool", "portDefault": "true"},
            {"portName": "max_distance", "portDirection": "input", "portType": "float", "portDefault": "5.0f", "metadata": range_meta("0.0", "50.0")},
            {"portName": "rest_scale", "portDirection": "input", "portType": "float", "portDefault": "1.0f", "metadata": range_meta("0.1", "3.0")},
            {"portName": "stiffness", "portDirection": "input", "portType": "float", "portDefault": "20.0f", "metadata": range_meta("0.0", "200.0")},
            {"portName": "break_distance", "portDirection": "input", "portType": "float", "portDefault": "0.0f", "metadata": range_meta("0.0", "20.0")},
            {"portName": "target_domain", "portDirection": "input", "portType": "string", "portDefault": "cloth", "metadata": combo_meta(["cloth", "tet"])},
            {"portName": "source_index", "portDirection": "input", "portType": "int", "portDefault": "0L"},
        ],
        out_port_name="constraint",
        fixed_props=[("nedo_constraint_type", "string", "distance")],
        port_props=["geometry", "strands", "enable", "max_distance", "rest_scale", "stiffness", "break_distance", "target_domain", "source_index"],
        wrap_as_array=True,
        layout_spec=[
            (None, True, ["geometry", "strands"]),
            ("Constraint", True, ["enable", "max_distance", "rest_scale", "stiffness", "break_distance"]),
            ("Target", False, ["target_domain", "source_index"]),
        ],
    )

    files["nedo_struts_constraint.json"] = make_property_packer_compound(
        "Simulation::NeDO::nedo_struts_constraint",
        ports=[
            {"portName": "geometry", "portDirection": "input", "portType": "Object", "portDefault": {}},
            {"portName": "enable", "portDirection": "input", "portType": "bool", "portDefault": "true"},
            {"portName": "strut_count", "portDirection": "input", "portType": "int", "portDefault": "256L", "metadata": range_meta("16", "2048")},
            {"portName": "stiffness", "portDirection": "input", "portType": "float", "portDefault": "10.0f", "metadata": range_meta("0.0", "100.0")},
            {"portName": "max_distance", "portDirection": "input", "portType": "float", "portDefault": "0.0f", "metadata": range_meta("0.0", "100.0")},
            {"portName": "break_distance", "portDirection": "input", "portType": "float", "portDefault": "0.0f", "metadata": range_meta("0.0", "20.0")},
            {"portName": "target_domain", "portDirection": "input", "portType": "string", "portDefault": "cloth", "metadata": combo_meta(["cloth", "tet"])},
            {"portName": "source_index", "portDirection": "input", "portType": "int", "portDefault": "0L"},
        ],
        out_port_name="constraint",
        fixed_props=[("nedo_constraint_type", "string", "struts")],
        port_props=["geometry", "enable", "strut_count", "stiffness", "max_distance", "break_distance", "target_domain", "source_index"],
        wrap_as_array=True,
        layout_spec=[
            (None, True, ["geometry"]),
            ("Constraint", True, ["enable", "strut_count", "stiffness", "max_distance", "break_distance"]),
            ("Target", False, ["target_domain", "source_index"]),
        ],
    )

    files["nedo_solver_settings.json"] = make_property_packer_compound(
        "Simulation::NeDO::nedo_solver_settings",
        ports=[
            {"portName": "enable_solver", "portDirection": "input", "portType": "bool", "portDefault": "true"},
            {"portName": "start_frame", "portDirection": "input", "portType": "float", "portDefault": "1f"},
            {
                "portName": "substeps",
                "portDirection": "input",
                "portType": "int",
                "portDefault": "10L",
                "metadata": range_meta("1", "30"),
            },
            {
                "portName": "iterations",
                "portDirection": "input",
                "portType": "int",
                "portDefault": "10L",
                "metadata": range_meta("1", "50"),
            },
            {"portName": "enable_gravity", "portDirection": "input", "portType": "bool", "portDefault": "true"},
            {"portName": "gravity", "portDirection": "input", "portType": "Math::float3", "portDefault": {"x": "0f", "y": "-9.81f", "z": "0f"}},
            {
                "portName": "damping",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "0.0f",
                "metadata": range_meta("0.0", "10.0"),
            },
            {
                "portName": "collision_thickness",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "0.2f",
                "metadata": range_meta("0.01", "5.0"),
            },
            {
                "portName": "collision_stiffness",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "1000.0f",
                "metadata": range_meta("10.0", "50000.0"),
            },
            {"portName": "enable_self_collision", "portDirection": "input", "portType": "bool", "portDefault": "true"},
            {
                "portName": "self_collision_thickness",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "0.2f",
                "metadata": range_meta("0.01", "5.0"),
            },
            {
                "portName": "self_collision_stiffness",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "1000.0f",
                "metadata": range_meta("10.0", "50000.0"),
            },
            {"portName": "override_self_collision_friction", "portDirection": "input", "portType": "bool", "portDefault": "false"},
            {
                "portName": "self_collision_friction",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "0.2f",
                "metadata": range_meta("0.0", "1.0"),
            },
            {
                "portName": "rest_exclusion_radius",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "0.0f",
                "metadata": range_meta("0.0", "5.0"),
            },
            {
                "portName": "collider_sign_mode",
                "portDirection": "input",
                "portType": "string",
                "portDefault": "auto",
                "metadata": combo_meta(["auto", "parity", "normal"]),
            },
            {"portName": "prevent_intersections", "portDirection": "input", "portType": "bool", "portDefault": "true"},
            {
                "portName": "intersection_safety",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "0.85f",
                "metadata": range_meta("0.1", "1.0"),
            },
            {
                "portName": "collision_search_radius",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "2.0f",
                "metadata": range_meta("0.1", "20.0"),
            },
            {"portName": "scene_units_in_meters", "portDirection": "input", "portType": "float", "portDefault": "0.01f"},
            {"portName": "weights_path", "portDirection": "input", "portType": "string", "portDefault": ""},
            {
                "portName": "diagnostic_display",
                "portDirection": "input",
                "portType": "string",
                "portDefault": "Off",
                "metadata": combo_meta(["Off", "Strain / Stretch", "Contact Force", "Bending / Creases", "Constraint Tension", "Velocity / Speed"]),
            },
            {
                "portName": "diagnostic_range",
                "portDirection": "input",
                "portType": "float",
                "portDefault": "0.0f",
                "metadata": range_meta("0.0", "500.0"),
            },
            {"portName": "compute_energy", "portDirection": "input", "portType": "bool", "portDefault": "false"},
            {"portName": "enable_cuda_graph", "portDirection": "input", "portType": "bool", "portDefault": "true"},
            {"portName": "enable_memory_cache", "portDirection": "input", "portType": "bool", "portDefault": "true"},
            {"portName": "use_tf32", "portDirection": "input", "portType": "bool", "portDefault": "true"},
            {"portName": "use_torch_compile", "portDirection": "input", "portType": "bool", "portDefault": "false"},
            {"portName": "deterministic_mode", "portDirection": "input", "portType": "bool", "portDefault": "false"},
            {
                "portName": "collision_search_mode",
                "portDirection": "input",
                "portType": "string",
                "portDefault": "Standard (Spatial Hash)",
                "metadata": combo_meta(["Standard (Spatial Hash)", "Fast Dense (Meshlet)", "Fast Coherent (BVH8)"]),
            },
        ],
        out_port_name="solver_settings",
        fixed_props=[],
        port_props=[
            "enable_solver", "start_frame", "substeps", "iterations",
            "enable_gravity", "gravity", "damping",
            "collision_thickness", "collision_stiffness",
            "enable_self_collision", "self_collision_thickness", "self_collision_stiffness",
            "override_self_collision_friction", "self_collision_friction", "rest_exclusion_radius",
            "collider_sign_mode",
            "prevent_intersections", "intersection_safety", "collision_search_radius",
            "scene_units_in_meters", "weights_path",
            "diagnostic_display", "diagnostic_range", "compute_energy",
            "enable_cuda_graph", "enable_memory_cache",
            "use_tf32", "use_torch_compile", "deterministic_mode", "collision_search_mode",
        ],
        layout_spec=[
            ("General", True, ["enable_solver", "start_frame"]),
            ("Quality & Stepping", True, ["substeps", "iterations"]),
            ("Forces", True, ["enable_gravity", "gravity", "damping"]),
            ("Collisions", True, [
                "collision_thickness", "collision_stiffness",
                "enable_self_collision", "self_collision_thickness", "self_collision_stiffness",
                "override_self_collision_friction", "self_collision_friction", "rest_exclusion_radius",
                "collider_sign_mode",
            ]),
            ("Diagnostics", False, [
                "diagnostic_display", "diagnostic_range", "compute_energy",
            ]),
            ("Advanced", False, [
                "prevent_intersections", "intersection_safety", "collision_search_radius",
                "scene_units_in_meters", "weights_path",
            ]),
            ("Performance", False, [
                "enable_cuda_graph", "enable_memory_cache",
                "use_tf32", "use_torch_compile", "deterministic_mode", "collision_search_mode",
            ]),
        ],
    )

    # NOTE: simulate_nedo.json contains custom drag probe + diagnostic shading sub-compounds;
    # never overwrite it automatically from this generator.
    files["tetrahedralize_mesh.json"] = build_tetrahedralize_mesh()

    for fname, content in files.items():
        path = OUT_DIR / fname
        path.write_text(json.dumps(content, indent=4), encoding="utf-8")
        print(f"Wrote {path}")

    from generate_nedo_docs import write_all_docs
    write_all_docs()


if __name__ == "__main__":
    main()
