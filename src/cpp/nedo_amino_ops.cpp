#include "nedo_amino_ops.h"
#include "nedo_ipc_client.h"

#include <Amino/Core/Any.h>
#include <Amino/Core/String.h>
#include <Bifrost/Geometry/GeoProperty.h>
#include <Bifrost/Geometry/GeoPropertyGuard.h>
#include <Bifrost/Geometry/GeoPropertyKey.h>

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <mutex>
#include <sstream>
#include <string>
#include <unordered_map>
#include <vector>

namespace Simulation {
namespace NeDO {
namespace Internal {

namespace {

using Bifrost::Geometry::Index;
using Bifrost::Math::float3;
using ::NeDO::IPC::BinaryBlob;
using ::NeDO::IPC::IpcClient;

// Simple FNV-1a 64-bit hash for topology & session keying
uint64_t fnv1a_update(uint64_t h, const void* data, size_t nbytes) {
    const auto* p = static_cast<const uint8_t*>(data);
    for (size_t i = 0; i < nbytes; ++i) {
        h ^= p[i];
        h *= 1099511628211ULL;
    }
    return h;
}

uint64_t fnv1a_str(uint64_t h, const std::string& s) {
    return fnv1a_update(h, s.data(), s.size());
}

std::string json_escape(const std::string& s) {
    std::string out;
    out.reserve(s.size() + 8);
    for (char c : s) {
        if (c == '\\') out += "\\\\";
        else if (c == '"') out += "\\\"";
        else if (c == '\n') out += "\\n";
        else if (c == '\r') out += "\\r";
        else out += c;
    }
    return out;
}

inline Amino::StringView sv(const char* s) {
    return Amino::StringView(s);
}

float get_float(Bifrost::Object const& obj, const char* key, float def_val) {
    if (auto v = obj.getProperty<float>(sv(key))) return *v;
    if (auto v = obj.getProperty<double>(sv(key))) return static_cast<float>(*v);
    if (auto v = obj.getProperty<int>(sv(key))) return static_cast<float>(*v);
    return def_val;
}

bool has_prop(Bifrost::Object const& obj, const char* key) {
    return obj.hasProperty(sv(key));
}

float get_float_alt(Bifrost::Object const& obj, const char* primary, const char* fallback, float def_val) {
    if (has_prop(obj, primary)) return get_float(obj, primary, def_val);
    return get_float(obj, fallback, def_val);
}

int get_int(Bifrost::Object const& obj, const char* key, int def_val) {
    if (auto v = obj.getProperty<int>(sv(key))) return *v;
    if (auto v = obj.getProperty<long>(sv(key))) return static_cast<int>(*v);
    if (auto v = obj.getProperty<int64_t>(sv(key))) return static_cast<int>(*v);
    if (auto v = obj.getProperty<float>(sv(key))) return static_cast<int>(std::lround(*v));
    return def_val;
}

int get_int_alt(Bifrost::Object const& obj, const char* primary, const char* fallback, int def_val) {
    if (has_prop(obj, primary)) return get_int(obj, primary, def_val);
    return get_int(obj, fallback, def_val);
}

bool get_bool(Bifrost::Object const& obj, const char* key, bool def_val) {
    if (auto v = obj.getProperty<bool>(sv(key))) return *v;
    if (auto v = obj.getProperty<int>(sv(key))) return (*v != 0);
    return def_val;
}

bool get_bool_alt(Bifrost::Object const& obj, const char* primary, const char* fallback, bool def_val) {
    if (has_prop(obj, primary)) return get_bool(obj, primary, def_val);
    return get_bool(obj, fallback, def_val);
}

std::string get_string(Bifrost::Object const& obj, const char* key, const char* def_val = "") {
    if (auto v = obj.getProperty<Amino::String>(sv(key))) {
        return std::string(v->c_str(), v->size());
    }
    return def_val;
}

std::string get_string_alt(Bifrost::Object const& obj, const char* primary, const char* fallback, const char* def_val = "") {
    if (has_prop(obj, primary)) return get_string(obj, primary, def_val);
    return get_string(obj, fallback, def_val);
}

struct ClothMatParams {
    float density = 0.2f;
    float tri_ke = 10.0f;
    float tri_ka = 20.0f;
    float edge_ke = 0.001f;
    float friction = 0.6f;
};

ClothMatParams resolve_cloth_material(Bifrost::Object const& w, bool has_col_friction, float col_friction) {
    ClothMatParams m;
    m.density  = get_float_alt(w, "mass_density", "density", 0.2f);
    m.tri_ke   = get_float(w, "stretch_stiffness", 10.0f);
    m.tri_ka   = get_float(w, "area_stiffness", 20.0f);
    m.edge_ke  = get_float(w, "bend_stiffness", 1e-3f);
    m.friction = get_float(w, "friction", 0.6f);
    if (has_col_friction) m.friction = col_friction;
    return m;
}

struct TetMatParams {
    float density = 1000.0f;
    float young_modulus = 100000.0f;
    float poisson_ratio = 0.4f;
    float friction = 0.6f;
};

TetMatParams resolve_tet_material(Bifrost::Object const& w, bool has_col_friction, float col_friction) {
    TetMatParams m;
    m.density       = get_float_alt(w, "mass_density", "density", 1000.0f);
    m.young_modulus = get_float_alt(w, "stiffness", "young_modulus", 100000.0f);
    m.poisson_ratio = get_float_alt(w, "volume_preservation", "poisson_ratio", 0.4f);
    m.friction      = get_float(w, "friction", 0.6f);
    if (has_col_friction) m.friction = col_friction;
    return m;
}

float3 get_float3(Bifrost::Object const& obj, const char* key, float3 def_val) {
    if (auto v = obj.getProperty<float3>(sv(key))) return *v;
    return def_val;
}

// Extract flat float3 array from a mesh geo property or plain object property
bool extract_float3_array(Bifrost::Object const& obj, const char* prop_name, std::vector<float>& out_xyz) {
    if (auto geo_arr = Bifrost::Geometry::getDataGeoPropValues<float3>(obj, sv(prop_name))) {
        out_xyz.resize(geo_arr->size() * 3);
        for (size_t i = 0; i < geo_arr->size(); ++i) {
            out_xyz[i * 3 + 0] = (*geo_arr)[i].x;
            out_xyz[i * 3 + 1] = (*geo_arr)[i].y;
            out_xyz[i * 3 + 2] = (*geo_arr)[i].z;
        }
        return !geo_arr->empty();
    }
    if (auto raw_arr = obj.getProperty<Amino::Ptr<Amino::Array<float3>>>(sv(prop_name))) {
        if (*raw_arr && !(*raw_arr)->empty()) {
            const auto& a = **raw_arr;
            out_xyz.resize(a.size() * 3);
            for (size_t i = 0; i < a.size(); ++i) {
                out_xyz[i * 3 + 0] = a[i].x;
                out_xyz[i * 3 + 1] = a[i].y;
                out_xyz[i * 3 + 2] = a[i].z;
            }
            return true;
        }
    }
    return false;
}

bool extract_float_array(Bifrost::Object const& obj, const char* prop_name, std::vector<float>& out_f) {
    if (auto geo_arr = Bifrost::Geometry::getDataGeoPropValues<float>(obj, sv(prop_name))) {
        out_f.assign(geo_arr->begin(), geo_arr->end());
        return !out_f.empty();
    }
    if (auto raw_arr = obj.getProperty<Amino::Ptr<Amino::Array<float>>>(sv(prop_name))) {
        if (*raw_arr && !(*raw_arr)->empty()) {
            out_f.assign((*raw_arr)->begin(), (*raw_arr)->end());
            return true;
        }
    }
    return false;
}

bool extract_int_array(Bifrost::Object const& obj, const char* prop_name, std::vector<int32_t>& out_i) {
    if (auto raw_i32 = obj.getProperty<Amino::Ptr<Amino::Array<int32_t>>>(sv(prop_name))) {
        if (*raw_i32 && !(*raw_i32)->empty()) {
            out_i.assign((*raw_i32)->begin(), (*raw_i32)->end());
            return true;
        }
    }
    if (auto raw_i64 = obj.getProperty<Amino::Ptr<Amino::Array<int64_t>>>(sv(prop_name))) {
        if (*raw_i64 && !(*raw_i64)->empty()) {
            out_i.resize((*raw_i64)->size());
            for (size_t i = 0; i < (*raw_i64)->size(); ++i) out_i[i] = static_cast<int32_t>((**raw_i64)[i]);
            return true;
        }
    }
    if (auto raw_u32 = obj.getProperty<Amino::Ptr<Amino::Array<uint32_t>>>(sv(prop_name))) {
        if (*raw_u32 && !(*raw_u32)->empty()) {
            out_i.resize((*raw_u32)->size());
            for (size_t i = 0; i < (*raw_u32)->size(); ++i) out_i[i] = static_cast<int32_t>((**raw_u32)[i]);
            return true;
        }
    }
    if (auto geo_i32 = Bifrost::Geometry::getDataGeoPropValues<int32_t>(obj, sv(prop_name))) {
        out_i.assign(geo_i32->begin(), geo_i32->end());
        return !out_i.empty();
    }
    return false;
}

// Triangulate a Bifrost polygon mesh (fan triangulation for quads/ngons)
bool extract_triangulated_mesh(
    Bifrost::Object const& mesh,
    std::vector<float>& out_positions,
    std::vector<int32_t>& out_triangles) {
    if (!extract_float3_array(mesh, "point_position", out_positions)) {
        return false;
    }
    auto offsets = Bifrost::Geometry::getDataGeoPropValues<Index>(mesh, Bifrost::Geometry::sFaceOffset);
    auto verts   = Bifrost::Geometry::getDataGeoPropValues<Index>(mesh, Bifrost::Geometry::sFaceVertex);
    if (!offsets || !verts || offsets->size() < 2) {
        return false;
    }
    out_triangles.clear();
    size_t nfaces = offsets->size() - 1;
    out_triangles.reserve(nfaces * 6);
    for (size_t f = 0; f < nfaces; ++f) {
        Index start = (*offsets)[f];
        Index end   = (*offsets)[f + 1];
        if (end < start + 3) continue;
        int32_t v0 = static_cast<int32_t>((*verts)[start]);
        for (Index k = start + 1; k + 1 < end; ++k) {
            out_triangles.push_back(v0);
            out_triangles.push_back(static_cast<int32_t>((*verts)[k]));
            out_triangles.push_back(static_cast<int32_t>((*verts)[k + 1]));
        }
    }
    return !out_triangles.empty();
}

// Offset mesh vertices along area-weighted vertex normals (in world/Maya units)
void apply_normal_offset(
    std::vector<float>& vp,
    std::vector<int32_t> const& vf,
    float offset) {
    size_t nv = vp.size() / 3;
    if (nv == 0 || vf.size() < 3 || std::abs(offset) <= 1e-6f) return;
    std::vector<float> normals(nv * 3, 0.0f);
    for (size_t t = 0; t + 2 < vf.size(); t += 3) {
        int32_t i0 = vf[t], i1 = vf[t + 1], i2 = vf[t + 2];
        if (i0 < 0 || i1 < 0 || i2 < 0) continue;
        size_t u0 = static_cast<size_t>(i0), u1 = static_cast<size_t>(i1), u2 = static_cast<size_t>(i2);
        if (u0 >= nv || u1 >= nv || u2 >= nv) continue;
        float e1x = vp[u1 * 3 + 0] - vp[u0 * 3 + 0];
        float e1y = vp[u1 * 3 + 1] - vp[u0 * 3 + 1];
        float e1z = vp[u1 * 3 + 2] - vp[u0 * 3 + 2];
        float e2x = vp[u2 * 3 + 0] - vp[u0 * 3 + 0];
        float e2y = vp[u2 * 3 + 1] - vp[u0 * 3 + 1];
        float e2z = vp[u2 * 3 + 2] - vp[u0 * 3 + 2];
        float nx = e1y * e2z - e1z * e2y;
        float ny = e1z * e2x - e1x * e2z;
        float nz = e1x * e2y - e1y * e2x;
        normals[u0 * 3 + 0] += nx; normals[u0 * 3 + 1] += ny; normals[u0 * 3 + 2] += nz;
        normals[u1 * 3 + 0] += nx; normals[u1 * 3 + 1] += ny; normals[u1 * 3 + 2] += nz;
        normals[u2 * 3 + 0] += nx; normals[u2 * 3 + 1] += ny; normals[u2 * 3 + 2] += nz;
    }
    for (size_t v = 0; v < nv; ++v) {
        float nx = normals[v * 3 + 0];
        float ny = normals[v * 3 + 1];
        float nz = normals[v * 3 + 2];
        float len = std::sqrt(nx * nx + ny * ny + nz * nz);
        if (len > 1e-8f) {
            float s = offset / len;
            vp[v * 3 + 0] += nx * s;
            vp[v * 3 + 1] += ny * s;
            vp[v * 3 + 2] += nz * s;
        }
    }
}

// Unwrap all meshes from either a direct mesh Object or a wrapper Object (Simulation::Common::collider uses "geo", make_nedo_* uses "geometry")
std::vector<Amino::Ptr<Bifrost::Object>> unwrap_geometries(Amino::Ptr<Bifrost::Object> const& obj) {
    std::vector<Amino::Ptr<Bifrost::Object>> result;
    if (!obj) return result;
    if (Bifrost::Geometry::getDataGeoPropValues<float3>(*obj, Bifrost::Geometry::sPointPosition)) {
        result.push_back(obj);
        return result;
    }
    for (const char* key : {"geo", "geometry"}) {
        if (auto g = obj->getProperty<Amino::Ptr<Bifrost::Object>>(sv(key))) {
            if (*g) { result.push_back(*g); return result; }
        }
        if (auto ga = obj->getProperty<Amino::Ptr<Amino::Array<Amino::Ptr<Bifrost::Object>>>>(sv(key))) {
            if (*ga) {
                for (size_t k = 0; k < (*ga)->size(); ++k) {
                    if ((**ga)[k]) result.push_back((**ga)[k]);
                }
                if (!result.empty()) return result;
            }
        }
    }
    return result;
}

struct SessionTracker {
    std::mutex mu;
    std::unordered_map<uint64_t, uint64_t> initialized_geo_hash;
};

SessionTracker& session_tracker() {
    static SessionTracker t;
    return t;
}

} // namespace

void nedo_solve_step(
    Amino::Array<Amino::Ptr<Bifrost::Object>> const& sources,
    Amino::Array<Amino::Ptr<Bifrost::Object>> const& colliders,
    Amino::Array<Amino::Ptr<Bifrost::Object>> const& constraints,
    Bifrost::Object const& settings,
    float frame,
    float fps,
    Amino::MutablePtr<Amino::Array<Amino::Ptr<Bifrost::Object>>>& cloth_mesh,
    Amino::MutablePtr<Amino::Array<Amino::Ptr<Bifrost::Object>>>& tet_mesh,
    Amino::MutablePtr<Amino::Array<Amino::Ptr<Bifrost::Object>>>& diagnostic_geo) {

    cloth_mesh     = Amino::newMutablePtr<Amino::Array<Amino::Ptr<Bifrost::Object>>>();
    tet_mesh       = Amino::newMutablePtr<Amino::Array<Amino::Ptr<Bifrost::Object>>>();
    diagnostic_geo = Amino::newMutablePtr<Amino::Array<Amino::Ptr<Bifrost::Object>>>();

    if (sources.empty()) return;

    bool enable_solver = get_bool(settings, "enable_solver", true);

    // 1. Collect cloth sources & tet sources
    struct SourceData {
        std::string kind; // "cloth" or "tet"
        Amino::Ptr<Bifrost::Object> wrapper;
        Amino::Ptr<Bifrost::Object> mesh;
        std::vector<float> positions;
        std::vector<float> rest;
        std::vector<float> velocity;
        std::vector<float> ext_accel;
        std::vector<float> ext_drag;
        std::vector<int32_t> faces; // triangles (cloth)
        std::vector<int32_t> tets;  // flat 4*T (tet)
        std::vector<float> mass_weights;
        std::vector<float> stretch_weights;
        std::vector<float> bend_weights;
        std::vector<float> tear_weights;
        std::vector<float> stiffness_weights;
    };

    std::vector<SourceData> cloth_srcs;
    std::vector<SourceData> tet_srcs;

    for (size_t i = 0; i < sources.size(); ++i) {
        const auto& src_obj = sources[i];
        if (!src_obj) continue;
        if (!get_bool(*src_obj, "enable", true)) continue;

        auto meshes = unwrap_geometries(src_obj);
        if (meshes.empty()) continue;

        std::string kind = get_string(*src_obj, "nedo_source_type", "cloth");
        for (const auto& mesh : meshes) {
            SourceData sd;
            sd.kind    = kind;
            sd.wrapper = src_obj;
            sd.mesh    = mesh;

            if (kind == "tet") {
                if (!extract_float3_array(*mesh, "point_position", sd.positions)) continue;
                if (!extract_int_array(*src_obj, "tet_indices", sd.tets)) {
                    extract_int_array(*mesh, "tet_indices", sd.tets);
                }
                if (sd.tets.size() < 4) continue;
            } else {
                if (!extract_triangulated_mesh(*mesh, sd.positions, sd.faces)) continue;
            }

            bool has_rest = extract_float3_array(*src_obj, "rest_positions", sd.rest) ||
                            extract_float3_array(*src_obj, "reference_point_position", sd.rest);
            if (!has_rest || sd.rest.size() != sd.positions.size()) {
                sd.rest = sd.positions;
            }
            if (!extract_float3_array(*mesh, "point_velocity", sd.velocity)) {
                sd.velocity.assign(sd.positions.size(), 0.0f);
            }
            float3 init_vel = get_float3(*src_obj, "initial_velocity", float3{0.0f, 0.0f, 0.0f});
            if (std::abs(init_vel.x) > 1e-6f || std::abs(init_vel.y) > 1e-6f || std::abs(init_vel.z) > 1e-6f) {
                for (size_t vi = 0; vi + 2 < sd.velocity.size(); vi += 3) {
                    sd.velocity[vi + 0] += init_vel.x;
                    sd.velocity[vi + 1] += init_vel.y;
                    sd.velocity[vi + 2] += init_vel.z;
                }
            }
            // Optional per-vertex influences evaluated by simulate_nedo compound
            if (!extract_float3_array(*src_obj, "nedo_external_acceleration", sd.ext_accel)) {
                extract_float3_array(*mesh, "nedo_external_acceleration", sd.ext_accel);
            }
            if (!extract_float_array(*src_obj, "nedo_external_drag", sd.ext_drag)) {
                extract_float_array(*mesh, "nedo_external_drag", sd.ext_drag);
            }
            if (sd.ext_drag.empty()) {
                std::vector<float> vel1;
                if (extract_float3_array(*mesh, "nedo_external_vel1", vel1) && vel1.size() == sd.positions.size()) {
                    const size_t nv_inf = vel1.size() / 3;
                    sd.ext_drag.resize(nv_inf, 0.0f);
                    bool any_drag = false;
                    for (size_t k = 0; k < nv_inf; ++k) {
                        const float ax = (sd.ext_accel.size() == vel1.size()) ? sd.ext_accel[3 * k] : 0.0f;
                        const float rx = std::clamp(vel1[3 * k] - ax, 1e-5f, 1.0f);
                        const float d = std::max(0.0f, -std::log(rx));
                        sd.ext_drag[k] = d;
                        if (d > 1e-5f) any_drag = true;
                    }
                    if (!any_drag) sd.ext_drag.clear();
                }
            }
            // Optional per-vertex paintable weight maps
            if (!extract_float_array(*src_obj, "mass_weights", sd.mass_weights)) {
                extract_float_array(*mesh, "mass_weights", sd.mass_weights);
            }
            if (kind == "tet") {
                if (!extract_float_array(*src_obj, "stiffness_weights", sd.stiffness_weights)) {
                    extract_float_array(*mesh, "stiffness_weights", sd.stiffness_weights);
                }
            } else {
                if (!extract_float_array(*src_obj, "stretch_weights", sd.stretch_weights)) {
                    extract_float_array(*mesh, "stretch_weights", sd.stretch_weights);
                }
                if (!extract_float_array(*src_obj, "bend_weights", sd.bend_weights)) {
                    extract_float_array(*mesh, "bend_weights", sd.bend_weights);
                }
                if (!extract_float_array(*src_obj, "tear_weights", sd.tear_weights)) {
                    extract_float_array(*mesh, "tear_weights", sd.tear_weights);
                }
            }

            if (kind == "tet") tet_srcs.push_back(std::move(sd));
            else cloth_srcs.push_back(std::move(sd));
        }
    }

    if (cloth_srcs.empty() && tet_srcs.empty()) return;

    // Passthrough if solver is disabled
    if (!enable_solver) {
        for (const auto& s : cloth_srcs) cloth_mesh->push_back(s.mesh);
        for (const auto& s : tet_srcs) tet_mesh->push_back(s.mesh);
        return;
    }

    // 2. Collect merged collider triangle mesh (supports make_nedo_collider, native Simulation::Common::collider & raw meshes)
    std::vector<float> col_positions;
    std::vector<int32_t> col_faces;
    float col_friction_sum = 0.0f;
    int col_friction_cnt = 0;
    for (size_t i = 0; i < colliders.size(); ++i) {
        const auto& c_obj = colliders[i];
        if (!c_obj) continue;
        if (!get_bool(*c_obj, "enable", true)) continue;
        float c_start = get_float(*c_obj, "start_frame", -1e9f);
        bool c_use_end = get_bool(*c_obj, "use_end_frame", false);
        float c_end = get_float(*c_obj, "end_frame", 1e9f);
        bool c_active = (frame >= c_start) && (!c_use_end || frame <= c_end);
        float c_offset = get_float(*c_obj, "offset", 0.0f);
        if (auto f_prop = c_obj->getProperty<float>(sv("friction"))) {
            if (*f_prop >= 0.0f) {
                col_friction_sum += *f_prop;
                col_friction_cnt += 1;
            }
        }
        auto c_meshes = unwrap_geometries(c_obj);
        for (const auto& c_mesh : c_meshes) {
            std::vector<float> vp;
            std::vector<int32_t> vf;
            if (!extract_triangulated_mesh(*c_mesh, vp, vf)) continue;
            if (std::abs(c_offset) > 1e-6f) {
                apply_normal_offset(vp, vf, c_offset);
            }
            if (!c_active) {
                // Keep collider topology intact to avoid resetting the cloth session
                for (size_t k = 1; k < vp.size(); k += 3) vp[k] -= 10000.0f;
            }
            int32_t v_off = static_cast<int32_t>(col_positions.size() / 3);
            col_positions.insert(col_positions.end(), vp.begin(), vp.end());
            for (int32_t idx : vf) col_faces.push_back(idx + v_off);
        }
    }
    bool has_col_friction = (col_friction_cnt > 0);
    float col_friction = has_col_friction ? (col_friction_sum / static_cast<float>(col_friction_cnt)) : 0.6f;

    // 3. Collect constraints (pin, attach, stitch, glue)
    struct ConstraintData {
        std::string type;
        std::string domain;
        std::string binding_mode;
        int source_index = 0;
        int source_index_a = 0;
        int source_index_b = 1;
        float stiffness = 1000.0f;
        float damping_ratio = 0.0f;
        float max_distance = 0.0f;
        float break_distance = 0.0f;
        bool enable = true;
        std::vector<int32_t> indices;
        std::vector<float> ratios;
        std::vector<float> weights;
        std::vector<float> targets; // optional dynamic pin targets OR attach target_geometry positions
        std::vector<int32_t> target_faces; // optional attach target_geometry triangulated faces
    };
    std::vector<ConstraintData> cons_list;
    for (size_t i = 0; i < constraints.size(); ++i) {
        const auto& co = constraints[i];
        if (!co) continue;
        if (!get_bool(*co, "enable", true)) continue;
        ConstraintData cd;
        cd.type           = get_string(*co, "nedo_constraint_type", "pin");
        cd.domain         = get_string_alt(*co, "target_domain", "domain", "cloth");
        cd.binding_mode   = get_string(*co, "binding_mode", "Closest Surface");
        cd.source_index   = get_int(*co, "source_index", 0);
        cd.source_index_a = get_int(*co, "source_index_a", 0);
        cd.source_index_b = get_int(*co, "source_index_b", 1);
        cd.stiffness      = get_float(*co, "stiffness", 1000.0f);
        cd.damping_ratio  = get_float(*co, "damping_ratio", 0.0f);
        cd.max_distance   = get_float_alt(*co, "glue_radius", "max_distance", 0.0f);
        cd.break_distance = get_float(*co, "break_distance", 0.0f);
        if (!extract_int_array(*co, "vertex_indices", cd.indices)) {
            extract_int_array(*co, "indices", cd.indices);
        }
        if (!extract_float_array(*co, "edge_ratios", cd.ratios)) {
            extract_float_array(*co, "ratios", cd.ratios);
        }
        extract_float_array(*co, "weights", cd.weights);
        if (!extract_float3_array(*co, "target_positions", cd.targets)) {
            if (auto tgeo = co->getProperty<Amino::Ptr<Bifrost::Object>>(sv("target_geometry"))) {
                if (*tgeo) {
                    if (cd.type == "attach" && cd.binding_mode != "Match Vertex (Goal)") {
                        extract_triangulated_mesh(**tgeo, cd.targets, cd.target_faces);
                    } else {
                        extract_float3_array(**tgeo, "point_position", cd.targets);
                    }
                }
            }
        }
        cons_list.push_back(std::move(cd));
    }

    // 4. Read solver settings (new artist-friendly names with backward-compatible legacy fallbacks)
    float scene_scale   = get_float(settings, "scene_units_in_meters", 0.01f);
    int   start_frame   = get_int_alt(settings, "start_frame", "master_start_frame", 1);
    float dt = 1.0f / 300.0f;
    if (has_prop(settings, "substeps")) {
        int substeps = std::max(1, get_int(settings, "substeps", 10));
        float safe_fps = (fps > 1e-3f) ? fps : 30.0f;
        dt = 1.0f / (safe_fps * static_cast<float>(substeps));
    } else {
        dt = get_float(settings, "dt", 1.0f / 300.0f);
    }
    int   iterations    = get_int(settings, "iterations", 10);
    bool  enable_grav   = get_bool(settings, "enable_gravity", true);
    float3 grav_vec     = get_float3(settings, "gravity", float3{0.0f, -9.81f, 0.0f});
    float grav_mag      = std::abs(grav_vec.y);
    float damping_rate  = get_float_alt(settings, "damping", "damping_rate", 0.0f);
    bool  enable_dat    = get_bool_alt(settings, "prevent_intersections", "enable_dat", true);
    float dat_gamma     = get_float_alt(settings, "intersection_safety", "dat_gamma", 0.85f);
    float query_radius  = has_prop(settings, "collision_search_radius")
                          ? (get_float(settings, "collision_search_radius", 2.0f) * scene_scale)
                          : get_float(settings, "query_radius", 0.02f);
    float body_rad      = has_prop(settings, "collision_thickness")
                          ? (get_float(settings, "collision_thickness", 0.2f) * scene_scale)
                          : get_float(settings, "body_contact_radius", 0.002f);
    float body_stiff    = get_float_alt(settings, "collision_stiffness", "body_contact_stiffness", 1000.0f);
    std::string col_sign_mode = get_string(settings, "collider_sign_mode", "auto");
    bool  enable_self   = get_bool(settings, "enable_self_collision", true);
    float cloth_rad     = !enable_self ? 0.0f : (
                          has_prop(settings, "self_collision_thickness")
                          ? (get_float(settings, "self_collision_thickness", 0.2f) * scene_scale)
                          : get_float(settings, "cloth_contact_radius", 0.002f));
    float cloth_stiff   = !enable_self ? 0.0f : get_float_alt(settings, "self_collision_stiffness", "cloth_contact_stiffness", 1000.0f);
    bool  cuda_graph    = get_bool(settings, "enable_cuda_graph", true);
    bool  mem_cache     = get_bool(settings, "enable_memory_cache", true);
    std::string weights = get_string(settings, "weights_path", "");

    // 5. Compute deterministic topology + settings session_id
    uint64_t sid = 14695981039346656037ULL;
    for (const auto& s : cloth_srcs) {
        size_t nv = s.positions.size() / 3;
        sid = fnv1a_update(sid, &nv, sizeof(nv));
        sid = fnv1a_update(sid, s.faces.data(), s.faces.size() * sizeof(int32_t));
    }
    for (const auto& s : tet_srcs) {
        size_t nv = s.positions.size() / 3;
        sid = fnv1a_update(sid, &nv, sizeof(nv));
        sid = fnv1a_update(sid, s.tets.data(), s.tets.size() * sizeof(int32_t));
    }
    sid = fnv1a_update(sid, col_faces.data(), col_faces.size() * sizeof(int32_t));
    for (const auto& c : cons_list) {
        sid = fnv1a_str(sid, c.type);
        sid = fnv1a_str(sid, c.binding_mode);
        sid = fnv1a_update(sid, c.indices.data(), c.indices.size() * sizeof(int32_t));
        sid = fnv1a_update(sid, &c.stiffness, sizeof(c.stiffness));
        sid = fnv1a_update(sid, &c.damping_ratio, sizeof(c.damping_ratio));
        sid = fnv1a_update(sid, &c.max_distance, sizeof(c.max_distance));
        sid = fnv1a_update(sid, &c.break_distance, sizeof(c.break_distance));
        bool has_w = !c.weights.empty();
        sid = fnv1a_update(sid, &has_w, sizeof(has_w));
        if (c.type == "attach" && !c.target_faces.empty()) {
            size_t tnv = c.targets.size() / 3;
            sid = fnv1a_update(sid, &tnv, sizeof(tnv));
            sid = fnv1a_update(sid, c.target_faces.data(), c.target_faces.size() * sizeof(int32_t));
        }
    }
    sid = fnv1a_update(sid, &scene_scale, sizeof(scene_scale));
    sid = fnv1a_update(sid, &dt, sizeof(dt));
    sid = fnv1a_update(sid, &iterations, sizeof(iterations));
    sid = fnv1a_update(sid, &enable_dat, sizeof(enable_dat));
    sid = fnv1a_update(sid, &dat_gamma, sizeof(dat_gamma));
    sid = fnv1a_update(sid, &query_radius, sizeof(query_radius));
    sid = fnv1a_update(sid, &enable_grav, sizeof(enable_grav));
    sid = fnv1a_update(sid, &grav_mag, sizeof(grav_mag));
    sid = fnv1a_update(sid, &damping_rate, sizeof(damping_rate));
    sid = fnv1a_update(sid, &body_rad, sizeof(body_rad));
    sid = fnv1a_update(sid, &body_stiff, sizeof(body_stiff));
    sid = fnv1a_str(sid, col_sign_mode);
    sid = fnv1a_update(sid, &cloth_rad, sizeof(cloth_rad));
    sid = fnv1a_update(sid, &cloth_stiff, sizeof(cloth_stiff));
    sid = fnv1a_update(sid, &cuda_graph, sizeof(cuda_graph));
    sid = fnv1a_str(sid, weights);
    sid = fnv1a_update(sid, &has_col_friction, sizeof(has_col_friction));
    if (has_col_friction) sid = fnv1a_update(sid, &col_friction, sizeof(col_friction));
    for (const auto& s : cloth_srcs) {
        bool en_tear = get_bool(*s.wrapper, "enable_tearing", false);
        std::string tear_mode = get_string(*s.wrapper, "tear_mode", "Triangle Erosion");
        float tear_th = get_float_alt(*s.wrapper, "tear_stretch", "tear_threshold", 1.35f);
        sid = fnv1a_str(sid, tear_mode);
        int s_start = get_int(*s.wrapper, "start_frame", start_frame);
        ClothMatParams cm = resolve_cloth_material(*s.wrapper, has_col_friction, col_friction);
        float m[7] = {
            cm.density,
            cm.tri_ke,
            cm.tri_ka,
            cm.edge_ke,
            cm.friction,
            en_tear ? tear_th : -1.0f,
            static_cast<float>(s_start),
        };
        sid = fnv1a_update(sid, m, sizeof(m));
    }
    for (const auto& s : tet_srcs) {
        int s_start = get_int(*s.wrapper, "start_frame", start_frame);
        TetMatParams tm = resolve_tet_material(*s.wrapper, has_col_friction, col_friction);
        float m[5] = {
            tm.density,
            tm.young_modulus,
            tm.poisson_ratio,
            tm.friction,
            static_cast<float>(s_start),
        };
        sid = fnv1a_update(sid, m, sizeof(m));
    }

    // 6. Initialize GPU session if not yet initialized, or if start-frame geometry was sculpted/modified
    uint64_t start_geo_hash = 14695981039346656037ULL;
    bool at_start_frame = (frame <= static_cast<float>(start_frame) + 1e-4f);
    if (at_start_frame) {
        for (const auto& s : cloth_srcs) {
            start_geo_hash = fnv1a_update(start_geo_hash, s.positions.data(), s.positions.size() * sizeof(float));
            start_geo_hash = fnv1a_update(start_geo_hash, s.rest.data(), s.rest.size() * sizeof(float));
            start_geo_hash = fnv1a_update(start_geo_hash, s.velocity.data(), s.velocity.size() * sizeof(float));
            if (!s.mass_weights.empty()) start_geo_hash = fnv1a_update(start_geo_hash, s.mass_weights.data(), s.mass_weights.size() * sizeof(float));
            if (!s.stretch_weights.empty()) start_geo_hash = fnv1a_update(start_geo_hash, s.stretch_weights.data(), s.stretch_weights.size() * sizeof(float));
            if (!s.bend_weights.empty()) start_geo_hash = fnv1a_update(start_geo_hash, s.bend_weights.data(), s.bend_weights.size() * sizeof(float));
            if (!s.tear_weights.empty()) start_geo_hash = fnv1a_update(start_geo_hash, s.tear_weights.data(), s.tear_weights.size() * sizeof(float));
        }
        for (const auto& s : tet_srcs) {
            start_geo_hash = fnv1a_update(start_geo_hash, s.positions.data(), s.positions.size() * sizeof(float));
            start_geo_hash = fnv1a_update(start_geo_hash, s.rest.data(), s.rest.size() * sizeof(float));
            start_geo_hash = fnv1a_update(start_geo_hash, s.velocity.data(), s.velocity.size() * sizeof(float));
            if (!s.mass_weights.empty()) start_geo_hash = fnv1a_update(start_geo_hash, s.mass_weights.data(), s.mass_weights.size() * sizeof(float));
            if (!s.stiffness_weights.empty()) start_geo_hash = fnv1a_update(start_geo_hash, s.stiffness_weights.data(), s.stiffness_weights.size() * sizeof(float));
        }
        if (!col_positions.empty()) {
            start_geo_hash = fnv1a_update(start_geo_hash, col_positions.data(), col_positions.size() * sizeof(float));
        }
        for (const auto& c : cons_list) {
            if (c.type == "attach" && !c.targets.empty()) {
                start_geo_hash = fnv1a_update(start_geo_hash, c.targets.data(), c.targets.size() * sizeof(float));
            }
        }
    }

    bool need_init = false;
    {
        std::lock_guard<std::mutex> lk(session_tracker().mu);
        auto it = session_tracker().initialized_geo_hash.find(sid);
        if (it == session_tracker().initialized_geo_hash.end()) {
            need_init = true;
        } else if (at_start_frame && it->second != start_geo_hash) {
            need_init = true;
        }
    }

    if (need_init) {
        std::ostringstream mj;
        mj << "{"
           << "\"topology_hash\":\"" << sid << "\","
           << "\"settings\":{"
           << "\"scene_units_in_meters\":" << scene_scale << ","
           << "\"master_start_frame\":" << start_frame << ","
           << "\"fps\":" << fps << ","
           << "\"dt\":" << dt << ","
           << "\"iterations\":" << iterations << ","
           << "\"enable_gravity\":" << (enable_grav ? "true" : "false") << ","
           << "\"gravity\":" << grav_mag << ","
           << "\"damping_rate\":" << damping_rate << ","
           << "\"enable_dat\":" << (enable_dat ? "true" : "false") << ","
           << "\"dat_gamma\":" << dat_gamma << ","
           << "\"query_radius\":" << query_radius << ","
           << "\"body_contact_radius\":" << body_rad << ","
           << "\"body_contact_stiffness\":" << body_stiff << ","
           << "\"collider_sign_mode\":\"" << json_escape(col_sign_mode) << "\","
           << "\"cloth_contact_radius\":" << cloth_rad << ","
           << "\"cloth_contact_stiffness\":" << cloth_stiff << ","
           << "\"enable_cuda_graph\":" << (cuda_graph ? "true" : "false") << ","
           << "\"enable_memory_cache\":" << (mem_cache ? "true" : "false") << ","
           << "\"weights_path\":\"" << json_escape(weights) << "\""
           << "},\"cloth_sources\":[";

        std::vector<BinaryBlob> init_blobs;
        for (size_t i = 0; i < cloth_srcs.size(); ++i) {
            const auto& s = cloth_srcs[i];
            if (i > 0) mj << ",";
            ClothMatParams cm = resolve_cloth_material(*s.wrapper, has_col_friction, col_friction);
            mj << "{\"enable_tearing\":" << (get_bool(*s.wrapper, "enable_tearing", false) ? "true" : "false") << ","
               << "\"tear_mode\":\"" << json_escape(get_string(*s.wrapper, "tear_mode", "Triangle Erosion")) << "\","
               << "\"tear_threshold\":" << get_float_alt(*s.wrapper, "tear_stretch", "tear_threshold", 1.35f) << ","
               << "\"start_frame\":" << get_int(*s.wrapper, "start_frame", start_frame) << ","
               << "\"material\":{"
               << "\"density\":" << cm.density << ","
               << "\"tri_ke\":" << cm.tri_ke << ","
               << "\"tri_ka\":" << cm.tri_ka << ","
               << "\"edge_ke\":" << cm.edge_ke << ","
               << "\"friction\":" << cm.friction
               << "}}";
            int64_t nv = static_cast<int64_t>(s.positions.size() / 3);
            int64_t nf = static_cast<int64_t>(s.faces.size() / 3);
            init_blobs.push_back({"cloth_" + std::to_string(i) + "_positions", "float32", {nv, 3}, s.positions.data(), s.positions.size() * sizeof(float)});
            init_blobs.push_back({"cloth_" + std::to_string(i) + "_rest", "float32", {nv, 3}, s.rest.data(), s.rest.size() * sizeof(float)});
            init_blobs.push_back({"cloth_" + std::to_string(i) + "_velocity", "float32", {nv, 3}, s.velocity.data(), s.velocity.size() * sizeof(float)});
            init_blobs.push_back({"cloth_" + std::to_string(i) + "_faces", "int32", {nf, 3}, s.faces.data(), s.faces.size() * sizeof(int32_t)});
            if (!s.mass_weights.empty())
                init_blobs.push_back({"cloth_" + std::to_string(i) + "_mass_weights", "float32", {static_cast<int64_t>(s.mass_weights.size())}, s.mass_weights.data(), s.mass_weights.size() * sizeof(float)});
            if (!s.stretch_weights.empty())
                init_blobs.push_back({"cloth_" + std::to_string(i) + "_stretch_weights", "float32", {static_cast<int64_t>(s.stretch_weights.size())}, s.stretch_weights.data(), s.stretch_weights.size() * sizeof(float)});
            if (!s.bend_weights.empty())
                init_blobs.push_back({"cloth_" + std::to_string(i) + "_bend_weights", "float32", {static_cast<int64_t>(s.bend_weights.size())}, s.bend_weights.data(), s.bend_weights.size() * sizeof(float)});
            if (!s.tear_weights.empty())
                init_blobs.push_back({"cloth_" + std::to_string(i) + "_tear_weights", "float32", {static_cast<int64_t>(s.tear_weights.size())}, s.tear_weights.data(), s.tear_weights.size() * sizeof(float)});
        }

        mj << "],\"tet_sources\":[";
        for (size_t i = 0; i < tet_srcs.size(); ++i) {
            const auto& s = tet_srcs[i];
            if (i > 0) mj << ",";
            TetMatParams tm = resolve_tet_material(*s.wrapper, has_col_friction, col_friction);
            mj << "{\"start_frame\":" << get_int(*s.wrapper, "start_frame", start_frame) << ","
               << "\"material\":{"
               << "\"density\":" << tm.density << ","
               << "\"young_modulus\":" << tm.young_modulus << ","
               << "\"poisson_ratio\":" << tm.poisson_ratio << ","
               << "\"friction\":" << tm.friction
               << "}}";
            int64_t nv = static_cast<int64_t>(s.positions.size() / 3);
            int64_t nt = static_cast<int64_t>(s.tets.size() / 4);
            init_blobs.push_back({"tet_" + std::to_string(i) + "_positions", "float32", {nv, 3}, s.positions.data(), s.positions.size() * sizeof(float)});
            init_blobs.push_back({"tet_" + std::to_string(i) + "_rest", "float32", {nv, 3}, s.rest.data(), s.rest.size() * sizeof(float)});
            init_blobs.push_back({"tet_" + std::to_string(i) + "_velocity", "float32", {nv, 3}, s.velocity.data(), s.velocity.size() * sizeof(float)});
            init_blobs.push_back({"tet_" + std::to_string(i) + "_tets", "int32", {nt, 4}, s.tets.data(), s.tets.size() * sizeof(int32_t)});
            if (!s.mass_weights.empty())
                init_blobs.push_back({"tet_" + std::to_string(i) + "_mass_weights", "float32", {static_cast<int64_t>(s.mass_weights.size())}, s.mass_weights.data(), s.mass_weights.size() * sizeof(float)});
            if (!s.stiffness_weights.empty())
                init_blobs.push_back({"tet_" + std::to_string(i) + "_stiffness_weights", "float32", {static_cast<int64_t>(s.stiffness_weights.size())}, s.stiffness_weights.data(), s.stiffness_weights.size() * sizeof(float)});
        }

        if (!col_positions.empty() && !col_faces.empty()) {
            init_blobs.push_back({"collider_positions", "float32", {static_cast<int64_t>(col_positions.size() / 3), 3}, col_positions.data(), col_positions.size() * sizeof(float)});
            init_blobs.push_back({"collider_faces", "int32", {static_cast<int64_t>(col_faces.size() / 3), 3}, col_faces.data(), col_faces.size() * sizeof(int32_t)});
        }

        mj << "],\"constraints\":[";
        for (size_t ci = 0; ci < cons_list.size(); ++ci) {
            const auto& c = cons_list[ci];
            if (ci > 0) mj << ",";
            mj << "{\"domain\":\"" << json_escape(c.domain) << "\","
               << "\"type\":\"" << json_escape(c.type) << "\","
               << "\"binding_mode\":\"" << json_escape(c.binding_mode) << "\","
               << "\"source_index\":" << c.source_index << ","
               << "\"source_index_a\":" << c.source_index_a << ","
               << "\"source_index_b\":" << c.source_index_b << ","
               << "\"stiffness\":" << c.stiffness << ","
               << "\"damping_ratio\":" << c.damping_ratio << ","
               << "\"max_distance\":" << c.max_distance << ","
               << "\"break_distance\":" << c.break_distance << ","
               << "\"enable\":true}";
            if (!c.indices.empty()) {
                if (c.type == "stitch" && (c.indices.size() % 3 == 0) && !c.ratios.empty()) {
                    init_blobs.push_back({"constraint_" + std::to_string(ci) + "_indices", "int32", {static_cast<int64_t>(c.indices.size() / 3), 3}, c.indices.data(), c.indices.size() * sizeof(int32_t)});
                } else if (c.type == "stitch" && (c.indices.size() % 2 == 0)) {
                    init_blobs.push_back({"constraint_" + std::to_string(ci) + "_indices", "int32", {static_cast<int64_t>(c.indices.size() / 2), 2}, c.indices.data(), c.indices.size() * sizeof(int32_t)});
                } else {
                    init_blobs.push_back({"constraint_" + std::to_string(ci) + "_indices", "int32", {static_cast<int64_t>(c.indices.size())}, c.indices.data(), c.indices.size() * sizeof(int32_t)});
                }
            }
            if (!c.ratios.empty()) {
                init_blobs.push_back({"constraint_" + std::to_string(ci) + "_ratios", "float32", {static_cast<int64_t>(c.ratios.size())}, c.ratios.data(), c.ratios.size() * sizeof(float)});
            }
            if (!c.weights.empty()) {
                init_blobs.push_back({"constraint_" + std::to_string(ci) + "_weights", "float32", {static_cast<int64_t>(c.weights.size())}, c.weights.data(), c.weights.size() * sizeof(float)});
            }
            if (c.type == "attach" && !c.targets.empty()) {
                init_blobs.push_back({"constraint_" + std::to_string(ci) + "_target_positions", "float32", {static_cast<int64_t>(c.targets.size() / 3), 3}, c.targets.data(), c.targets.size() * sizeof(float)});
                if (!c.target_faces.empty()) {
                    init_blobs.push_back({"constraint_" + std::to_string(ci) + "_target_faces", "int32", {static_cast<int64_t>(c.target_faces.size() / 3), 3}, c.target_faces.data(), c.target_faces.size() * sizeof(int32_t)});
                }
            }
        }
        mj << "]}";

        std::string init_err;
        if (!IpcClient::instance().init_session(sid, mj.str(), init_blobs, init_err)) {
            std::fprintf(stderr, "[NeDO] init_session FAILED: %s\n", init_err.c_str());
            std::fflush(stderr);
            // Fall back cleanly to input meshes on error
            for (const auto& s : cloth_srcs) cloth_mesh->push_back(s.mesh);
            for (const auto& s : tet_srcs) tet_mesh->push_back(s.mesh);
            return;
        }
        std::fprintf(stderr, "[NeDO] init_session OK (sid=%llu, cloth=%zu, tet=%zu, col_tris=%zu)\n",
                     static_cast<unsigned long long>(sid), cloth_srcs.size(), tet_srcs.size(), col_faces.size() / 3);
        std::fflush(stderr);
        std::lock_guard<std::mutex> lk(session_tracker().mu);
        session_tracker().initialized_geo_hash[sid] = start_geo_hash;
    }

    // 7. Pack per-frame dynamic buffers (colliders, pin targets, Bifrost influences) & step
    std::vector<BinaryBlob> step_blobs;
    if (!col_positions.empty()) {
        step_blobs.push_back({"collider_positions", "float32", {static_cast<int64_t>(col_positions.size() / 3), 3}, col_positions.data(), col_positions.size() * sizeof(float)});
    }

    // Merge per-vertex external accelerations & drags for cloth / tet domains
    std::vector<float> cloth_accel, cloth_drag, tet_accel, tet_drag;
    bool has_cloth_accel = false, has_cloth_drag = false;
    for (const auto& s : cloth_srcs) {
        if (!s.ext_accel.empty()) has_cloth_accel = true;
        if (!s.ext_drag.empty()) has_cloth_drag = true;
    }
    if (has_cloth_accel) {
        for (const auto& s : cloth_srcs) {
            if (s.ext_accel.size() == s.positions.size()) cloth_accel.insert(cloth_accel.end(), s.ext_accel.begin(), s.ext_accel.end());
            else cloth_accel.insert(cloth_accel.end(), s.positions.size(), 0.0f);
        }
        step_blobs.push_back({"ext_accel_cloth", "float32", {static_cast<int64_t>(cloth_accel.size() / 3), 3}, cloth_accel.data(), cloth_accel.size() * sizeof(float)});
    }
    if (has_cloth_drag) {
        for (const auto& s : cloth_srcs) {
            size_t nv = s.positions.size() / 3;
            if (s.ext_drag.size() == nv) cloth_drag.insert(cloth_drag.end(), s.ext_drag.begin(), s.ext_drag.end());
            else cloth_drag.insert(cloth_drag.end(), nv, 0.0f);
        }
        step_blobs.push_back({"ext_drag_cloth", "float32", {static_cast<int64_t>(cloth_drag.size())}, cloth_drag.data(), cloth_drag.size() * sizeof(float)});
    }

    bool has_tet_accel = false, has_tet_drag = false;
    for (const auto& s : tet_srcs) {
        if (!s.ext_accel.empty()) has_tet_accel = true;
        if (!s.ext_drag.empty()) has_tet_drag = true;
    }
    if (has_tet_accel) {
        for (const auto& s : tet_srcs) {
            if (s.ext_accel.size() == s.positions.size()) tet_accel.insert(tet_accel.end(), s.ext_accel.begin(), s.ext_accel.end());
            else tet_accel.insert(tet_accel.end(), s.positions.size(), 0.0f);
        }
        step_blobs.push_back({"ext_accel_tet", "float32", {static_cast<int64_t>(tet_accel.size() / 3), 3}, tet_accel.data(), tet_accel.size() * sizeof(float)});
    }
    if (has_tet_drag) {
        for (const auto& s : tet_srcs) {
            size_t nv = s.positions.size() / 3;
            if (s.ext_drag.size() == nv) tet_drag.insert(tet_drag.end(), s.ext_drag.begin(), s.ext_drag.end());
            else tet_drag.insert(tet_drag.end(), nv, 0.0f);
        }
        step_blobs.push_back({"ext_drag_tet", "float32", {static_cast<int64_t>(tet_drag.size())}, tet_drag.data(), tet_drag.size() * sizeof(float)});
    }

    // Dynamic pin targets (if supplied on pin constraints)
    std::vector<float> cloth_pin_targets, tet_pin_targets;
    for (const auto& c : cons_list) {
        if (c.type == "pin" && !c.targets.empty()) {
            if (c.domain == "tet") tet_pin_targets.insert(tet_pin_targets.end(), c.targets.begin(), c.targets.end());
            else cloth_pin_targets.insert(cloth_pin_targets.end(), c.targets.begin(), c.targets.end());
        }
    }
    if (!cloth_pin_targets.empty()) {
        step_blobs.push_back({"pin_targets_cloth", "float32", {static_cast<int64_t>(cloth_pin_targets.size() / 3), 3}, cloth_pin_targets.data(), cloth_pin_targets.size() * sizeof(float)});
    }
    if (!tet_pin_targets.empty()) {
        step_blobs.push_back({"pin_targets_tet", "float32", {static_cast<int64_t>(tet_pin_targets.size() / 3), 3}, tet_pin_targets.data(), tet_pin_targets.size() * sizeof(float)});
    }

    // Dynamic custom attach target_geometry positions & animated constraint weights
    for (size_t ci = 0; ci < cons_list.size(); ++ci) {
        const auto& c = cons_list[ci];
        if (c.type == "attach" && !c.targets.empty() && (!c.target_faces.empty() || c.binding_mode == "Match Vertex (Goal)")) {
            step_blobs.push_back({"constraint_" + std::to_string(ci) + "_target_positions", "float32", {static_cast<int64_t>(c.targets.size() / 3), 3}, c.targets.data(), c.targets.size() * sizeof(float)});
        }
        if (!c.weights.empty()) {
            step_blobs.push_back({"constraint_" + std::to_string(ci) + "_weights", "float32", {static_cast<int64_t>(c.weights.size())}, c.weights.data(), c.weights.size() * sizeof(float)});
        }
    }
    // Dynamic per-vertex tear weights (if supplied on cloth sources)
    for (size_t i = 0; i < cloth_srcs.size(); ++i) {
        const auto& s = cloth_srcs[i];
        if (!s.tear_weights.empty()) {
            step_blobs.push_back({"cloth_" + std::to_string(i) + "_tear_weights", "float32", {static_cast<int64_t>(s.tear_weights.size())}, s.tear_weights.data(), s.tear_weights.size() * sizeof(float)});
        }
    }

    std::ostringstream sj;
    sj << "{\"frame\":" << static_cast<int>(std::lround(frame))
       << ",\"fps\":" << fps
       << ",\"force_reset\":false}";

    auto resp = IpcClient::instance().step_frame(sid, sj.str(), step_blobs);
    if (!resp.ok) {
        // If the GPU worker was restarted mid-Maya-session, clear cached session state so the next eval re-inits cleanly
        {
            std::lock_guard<std::mutex> lk(session_tracker().mu);
            session_tracker().initialized_geo_hash.clear();
        }
        std::fprintf(stderr, "[NeDO] step_frame(%.1f) FAILED (%s) — session cache cleared for auto-reconnect\n",
                     frame, resp.error.c_str());
        std::fflush(stderr);
        for (const auto& s : cloth_srcs) cloth_mesh->push_back(s.mesh);
        for (const auto& s : tet_srcs) tet_mesh->push_back(s.mesh);
        return;
    }
    std::fprintf(stderr, "[NeDO] step_frame(frame=%.1f, fps=%.1f) OK in %.1fms (cache=%d)\n",
                 frame, fps, resp.step_time_ms, resp.cached_hit ? 1 : 0);
    std::fflush(stderr);

    // 8. Scatter simulated vertex positions & velocities (and dynamic torn faces if tearing is active)
    size_t cursor = 0;
    size_t face_cursor = 0;
    size_t vert_base = 0;
    auto write_mesh = [&](const SourceData& s, size_t cloth_idx, bool is_cloth) -> Amino::Ptr<Bifrost::Object> {
        auto mesh_copy = s.mesh;
        auto out_obj = mesh_copy.toMutable();
        size_t nv_orig = s.positions.size() / 3;
        bool dyn_topo = is_cloth && resp.has_topology
            && cloth_idx < resp.cloth_counts.size()
            && cloth_idx < resp.cloth_face_counts.size();
        size_t nv = dyn_topo ? resp.cloth_counts[cloth_idx] : nv_orig;
        if (cursor + nv * 3 <= resp.positions.size()) {
            auto pos_guard = Bifrost::Geometry::createDataGeoPropGuard<float3>(
                *out_obj, Bifrost::Geometry::sPointPosition);
            if (pos_guard) {
                auto& dst = pos_guard.data();
                if (dst.size() != nv) dst.resize(nv);
                for (size_t v = 0; v < nv; ++v) {
                    dst[v].x = resp.positions[cursor + v * 3 + 0];
                    dst[v].y = resp.positions[cursor + v * 3 + 1];
                    dst[v].z = resp.positions[cursor + v * 3 + 2];
                }
            }
            if (auto vel_guard = Bifrost::Geometry::createDataGeoPropGuard<float3>(*out_obj, sv("point_velocity"))) {
                auto& vdst = vel_guard.data();
                if (cursor + nv * 3 <= resp.velocities.size()) {
                    if (vdst.size() != nv) vdst.resize(nv);
                    for (size_t v = 0; v < nv; ++v) {
                        vdst[v].x = resp.velocities[cursor + v * 3 + 0];
                        vdst[v].y = resp.velocities[cursor + v * 3 + 1];
                        vdst[v].z = resp.velocities[cursor + v * 3 + 2];
                    }
                }
            }
            if (dyn_topo) {
                size_t nf = resp.cloth_face_counts[cloth_idx];
                if (face_cursor + nf * 3 <= resp.faces.size()) {
                    if (auto fv_guard = Bifrost::Geometry::createDataGeoPropGuard<Index>(*out_obj, Bifrost::Geometry::sFaceVertex)) {
                        auto& fv = fv_guard.data();
                        fv.resize(nf * 3);
                        for (size_t k = 0; k < nf * 3; ++k) {
                            int32_t gvid = resp.faces[face_cursor + k];
                            fv[k] = static_cast<Index>(gvid >= static_cast<int32_t>(vert_base) ? (gvid - static_cast<int32_t>(vert_base)) : gvid);
                        }
                    }
                    if (auto fo_guard = Bifrost::Geometry::createDataGeoPropGuard<Index>(*out_obj, Bifrost::Geometry::sFaceOffset)) {
                        auto& fo = fo_guard.data();
                        fo.resize(nf + 1);
                        for (size_t f = 0; f <= nf; ++f) {
                            fo[f] = static_cast<Index>(f * 3);
                        }
                    }
                    // Clear ALL stale per-vertex / per-face-vertex attributes (including Maya *_index & *_tag
                    // arrays from quad topology) whose element counts no longer match triangulated/torn topology,
                    // otherwise Viewport 2.0's Bifrost renderer rejects the mesh and draws nothing!
                    if (auto keys = out_obj->keys()) {
                        for (const auto& k : *keys) {
                            std::string ks(k.c_str(), k.size());
                            if (ks != "point_component" &&
                                ks != "face_component" &&
                                ks != "face_vertex_component" &&
                                ks != "point_position" &&
                                ks != "point_velocity" &&
                                ks != "face_offset" &&
                                ks != "face_vertex" &&
                                ks != "schema") {
                                out_obj->eraseProperty(k);
                            }
                        }
                    }
                    // Update Bifrost geometry component element counts
                    Bifrost::Geometry::setElementCount(Bifrost::Geometry::sPointComp, static_cast<Amino::uint_t>(nv), *out_obj);
                    Bifrost::Geometry::setElementCount(Bifrost::Geometry::sFaceComp, static_cast<Amino::uint_t>(nf), *out_obj);
                    Bifrost::Geometry::setElementCount(Bifrost::Geometry::sFaceVertexComp, static_cast<Amino::uint_t>(nf * 3), *out_obj);
                    face_cursor += nf * 3;
                }
                vert_base += nv;
            }
            cursor += nv * 3;
        }
        return Amino::Ptr<Bifrost::Object>(std::move(out_obj));
    };

    for (size_t i = 0; i < cloth_srcs.size(); ++i) cloth_mesh->push_back(write_mesh(cloth_srcs[i], i, true));
    for (size_t i = 0; i < tet_srcs.size(); ++i) tet_mesh->push_back(write_mesh(tet_srcs[i], i, false));
}

namespace {
struct TetCacheEntry {
    std::vector<float> positions;
    std::vector<int32_t> faces;
    std::vector<int32_t> tet_indices;
};
struct TetCache {
    std::mutex mu;
    std::unordered_map<uint64_t, TetCacheEntry> entries;
};
TetCache& tet_cache() {
    static TetCache c;
    return c;
}
} // namespace

void nedo_tetrahedralize_mesh(
    Bifrost::Object const& mesh,
    bool use_voxel_cage,
    float edge_length_factor,
    float envelope_epsilon,
    bool optimize,
    float voxel_size,
    Amino::MutablePtr<Amino::Array<Bifrost::Math::float3>>& point_position,
    Amino::MutablePtr<Amino::Array<uint32_t>>& face_offset,
    Amino::MutablePtr<Amino::Array<uint32_t>>& face_vertex,
    Amino::MutablePtr<Amino::Array<int32_t>>& tet_indices) {

    point_position = Amino::newMutablePtr<Amino::Array<Bifrost::Math::float3>>();
    face_offset    = Amino::newMutablePtr<Amino::Array<uint32_t>>();
    face_vertex    = Amino::newMutablePtr<Amino::Array<uint32_t>>();
    tet_indices    = Amino::newMutablePtr<Amino::Array<int32_t>>();

    std::vector<float> in_pos;
    std::vector<int32_t> in_faces;
    if (!extract_triangulated_mesh(mesh, in_pos, in_faces)) {
        return;
    }

    std::string mode_str = use_voxel_cage ? "VoxelCage" : "fTetWild";

    // Compute cache key from input geometry + parameters
    uint64_t key = 14695981039346656037ULL;
    key = fnv1a_update(key, in_pos.data(), in_pos.size() * sizeof(float));
    key = fnv1a_update(key, in_faces.data(), in_faces.size() * sizeof(int32_t));
    key = fnv1a_str(key, mode_str);
    key = fnv1a_update(key, &edge_length_factor, sizeof(edge_length_factor));
    key = fnv1a_update(key, &envelope_epsilon, sizeof(envelope_epsilon));
    key = fnv1a_update(key, &optimize, sizeof(optimize));
    key = fnv1a_update(key, &voxel_size, sizeof(voxel_size));

    TetCacheEntry entry;
    bool hit = false;
    {
        std::lock_guard<std::mutex> lk(tet_cache().mu);
        auto it = tet_cache().entries.find(key);
        if (it != tet_cache().entries.end()) {
            entry = it->second;
            hit = true;
        }
    }

    if (!hit) {
        std::ostringstream mj;
        mj << "{\"mode\":\"" << json_escape(mode_str) << "\","
           << "\"edge_length_factor\":" << edge_length_factor << ","
           << "\"envelope_epsilon\":" << envelope_epsilon << ","
           << "\"optimize\":" << (optimize ? "true" : "false") << ","
           << "\"voxel_size\":" << voxel_size << "}";

        std::vector<BinaryBlob> blobs;
        blobs.push_back({"positions", "float32", {static_cast<int64_t>(in_pos.size() / 3), 3}, in_pos.data(), in_pos.size() * sizeof(float)});
        blobs.push_back({"faces", "int32", {static_cast<int64_t>(in_faces.size() / 3), 3}, in_faces.data(), in_faces.size() * sizeof(int32_t)});

        auto resp = IpcClient::instance().tetrahedralize(mj.str(), blobs);
        if (!resp.ok) {
            std::fprintf(stderr, "[NeDO] tetrahedralize_mesh FAILED: %s\n", resp.error.c_str());
            std::fflush(stderr);
            return;
        }
        std::fprintf(stderr, "[NeDO] tetrahedralize_mesh(%s) OK in %.1fms (verts=%zu, bnd_tris=%zu, tets=%zu)\n",
                     mode_str.c_str(), resp.elapsed_ms,
                     resp.positions.size() / 3, resp.faces.size() / 3, resp.tet_indices.size() / 4);
        std::fflush(stderr);

        entry.positions   = std::move(resp.positions);
        entry.faces       = std::move(resp.faces);
        entry.tet_indices = std::move(resp.tet_indices);

        std::lock_guard<std::mutex> lk(tet_cache().mu);
        if (tet_cache().entries.size() >= 16) {
            tet_cache().entries.clear();
        }
        tet_cache().entries[key] = entry;
    }

    // Populate Bifrost output arrays
    size_t nv = entry.positions.size() / 3;
    point_position->resize(nv);
    for (size_t i = 0; i < nv; ++i) {
        (*point_position)[i] = {entry.positions[i * 3 + 0], entry.positions[i * 3 + 1], entry.positions[i * 3 + 2]};
    }

    size_t nf = entry.faces.size() / 3;
    face_offset->resize(nf + 1);
    face_vertex->resize(nf * 3);
    for (size_t f = 0; f <= nf; ++f) {
        (*face_offset)[f] = static_cast<uint32_t>(f * 3);
    }
    for (size_t i = 0; i < nf * 3; ++i) {
        (*face_vertex)[i] = static_cast<uint32_t>(entry.faces[i]);
    }

    tet_indices->resize(entry.tet_indices.size());
    for (size_t i = 0; i < entry.tet_indices.size(); ++i) {
        (*tet_indices)[i] = entry.tet_indices[i];
    }
}

} // namespace Internal
} // namespace NeDO
} // namespace Simulation
