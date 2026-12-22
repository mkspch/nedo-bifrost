#include "nedo_amino_ops.h"
#include "nedo_ipc_client.h"

#include <Amino/Core/Any.h>
#include <Amino/Core/String.h>
#include <Bifrost/Geometry/GeoProperty.h>
#include <Bifrost/Geometry/GeoPropertyGuard.h>
#include <Bifrost/Geometry/GeoPropertyKey.h>
#include <Bifrost/Geometry/Primitives.h>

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
    float friction = 0.6f;      // body/collider contact friction
    float self_friction = 0.6f; // source's own cloth-on-cloth friction (unless overridden in settings)
};

ClothMatParams resolve_cloth_material(Bifrost::Object const& w, bool has_col_friction, float col_friction) {
    ClothMatParams m;
    m.density  = get_float_alt(w, "mass_density", "density", 0.2f);
    m.tri_ke   = get_float(w, "stretch_stiffness", 10.0f);
    m.tri_ka   = get_float(w, "area_stiffness", 20.0f);
    m.edge_ke  = get_float(w, "bend_stiffness", 1e-3f);
    float src_f = std::max(0.0f, get_float(w, "friction", 0.6f));
    m.self_friction = src_f;
    m.friction = has_col_friction ? std::sqrt(src_f * std::max(0.0f, col_friction)) : src_f;
    return m;
}

struct TetMatParams {
    float density = 1000.0f;
    float young_modulus = 100000.0f;
    float poisson_ratio = 0.4f;
    float friction = 0.6f;      // body/collider contact friction
    float self_friction = 0.6f; // source's own self-collision friction (unless overridden in settings)
};

TetMatParams resolve_tet_material(Bifrost::Object const& w, bool has_col_friction, float col_friction) {
    TetMatParams m;
    m.density       = get_float_alt(w, "mass_density", "density", 1000.0f);
    m.young_modulus = get_float_alt(w, "stiffness", "young_modulus", 100000.0f);
    m.poisson_ratio = get_float_alt(w, "volume_preservation", "poisson_ratio", 0.4f);
    float src_f     = std::max(0.0f, get_float(w, "friction", 0.6f));
    m.self_friction = src_f;
    m.friction      = has_col_friction ? std::sqrt(src_f * std::max(0.0f, col_friction)) : src_f;
    return m;
}

float3 get_float3(Bifrost::Object const& obj, const char* key, float3 def_val) {
    if (auto v = obj.getProperty<float3>(sv(key))) return *v;
    return def_val;
}

// Extract flat float3 array from a mesh geo property or plain object property (fast memcpy)
bool extract_float3_array(Bifrost::Object const& obj, const char* prop_name, std::vector<float>& out_xyz) {
    static_assert(sizeof(float3) == 3 * sizeof(float), "float3 must be tightly packed");
    if (auto geo_arr = Bifrost::Geometry::getDataGeoPropValues<float3>(obj, sv(prop_name))) {
        if (geo_arr->empty()) return false;
        out_xyz.resize(geo_arr->size() * 3);
        std::memcpy(out_xyz.data(), geo_arr->data(), geo_arr->size() * sizeof(float3));
        return true;
    }
    if (auto raw_arr = obj.getProperty<Amino::Ptr<Amino::Array<float3>>>(sv(prop_name))) {
        if (*raw_arr && !(*raw_arr)->empty()) {
            const auto& a = **raw_arr;
            out_xyz.resize(a.size() * 3);
            std::memcpy(out_xyz.data(), a.data(), a.size() * sizeof(float3));
            return true;
        }
    }
    return false;
}

// Fast zero-allocation raw mesh topology hash (avoids per-frame CPU fan triangulation on static meshes)
bool hash_raw_mesh_topology(Bifrost::Object const& mesh, uint64_t& h, size_t& out_nv) {
    auto pos = Bifrost::Geometry::getDataGeoPropValues<float3>(mesh, Bifrost::Geometry::sPointPosition);
    auto offsets = Bifrost::Geometry::getDataGeoPropValues<Index>(mesh, Bifrost::Geometry::sFaceOffset);
    auto verts   = Bifrost::Geometry::getDataGeoPropValues<Index>(mesh, Bifrost::Geometry::sFaceVertex);
    if (!pos || pos->empty() || !offsets || !verts || offsets->size() < 2) {
        return false;
    }
    out_nv = pos->size();
    h = fnv1a_update(h, &out_nv, sizeof(out_nv));
    h = fnv1a_update(h, offsets->data(), offsets->size() * sizeof(Index));
    h = fnv1a_update(h, verts->data(), verts->size() * sizeof(Index));
    return true;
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

// Extract vertex indices from a Bifrost Component Tag (tries exact name, then Maya's "point_<tag>_tag")
bool extract_component_tag_indices(Bifrost::Object const& mesh, const std::string& tag_name, std::vector<int32_t>& out_i) {
    if (tag_name.empty()) return false;
    std::string candidates[2] = { tag_name, "point_" + tag_name + "_tag" };
    for (const auto& cname : candidates) {
        if (auto barr = Bifrost::Geometry::getDataGeoPropValues<bool>(mesh, sv(cname.c_str()))) {
            out_i.clear();
            for (size_t k = 0; k < barr->size(); ++k) {
                if ((*barr)[k]) out_i.push_back(static_cast<int32_t>(k));
            }
            if (!out_i.empty()) return true;
        }
        if (auto uarr = Bifrost::Geometry::getDataGeoPropValues<uint8_t>(mesh, sv(cname.c_str()))) {
            out_i.clear();
            for (size_t k = 0; k < uarr->size(); ++k) {
                if ((*uarr)[k] != 0) out_i.push_back(static_cast<int32_t>(k));
            }
            if (!out_i.empty()) return true;
        }
        if (auto iarr = Bifrost::Geometry::getDataGeoPropValues<int32_t>(mesh, sv(cname.c_str()))) {
            out_i.clear();
            for (size_t k = 0; k < iarr->size(); ++k) {
                if ((*iarr)[k] != 0) out_i.push_back(static_cast<int32_t>(k));
            }
            if (!out_i.empty()) return true;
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

struct PrevMeshState {
    std::vector<float> pos; // orig_num_pts * 3 (Maya units)
    std::vector<float> vel; // orig_num_pts * 3 (Maya units/s)
};
struct PrevStateCache {
    std::mutex mu;
    float last_frame = -1e9f;
    std::unordered_map<uint64_t, PrevMeshState> entries;
};
PrevStateCache& prev_state_cache() {
    static PrevStateCache c;
    return c;
}
uint64_t make_prev_state_key(size_t src_idx, size_t mesh_idx, size_t num_pts) {
    uint64_t h = 14695981039346656037ULL;
    h = fnv1a_update(h, &src_idx, sizeof(src_idx));
    h = fnv1a_update(h, &mesh_idx, sizeof(mesh_idx));
    h = fnv1a_update(h, &num_pts, sizeof(num_pts));
    return h;
}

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
    Amino::MutablePtr<Amino::Array<Amino::Ptr<Bifrost::Object>>>& diagnostic_geo,
    Amino::MutablePtr<Amino::Array<Amino::Ptr<Bifrost::Object>>>& strand_geo) {

    cloth_mesh     = Amino::newMutablePtr<Amino::Array<Amino::Ptr<Bifrost::Object>>>();
    tet_mesh       = Amino::newMutablePtr<Amino::Array<Amino::Ptr<Bifrost::Object>>>();
    diagnostic_geo = Amino::newMutablePtr<Amino::Array<Amino::Ptr<Bifrost::Object>>>();
    strand_geo     = Amino::newMutablePtr<Amino::Array<Amino::Ptr<Bifrost::Object>>>();

    if (sources.empty()) return;

    bool enable_solver = get_bool(settings, "enable_solver", true);

    // 1. Collect cloth sources, strand sources (wrapped as cloth ribbons/tubes), & tet sources
    struct SourceData {
        std::string kind; // "cloth", "strand", or "tet"
        size_t orig_src_idx = 0;
        size_t orig_mesh_idx = 0;
        size_t orig_num_pts = 0;
        Amino::Ptr<Bifrost::Object> wrapper;
        Amino::Ptr<Bifrost::Object> mesh;
        size_t num_verts = 0;
        uint64_t topo_hash = 14695981039346656037ULL;
        bool extracted_full = false;
        bool is_strand = false;
        int strand_ring_k = 2;
        float ribbon_width = 0.5f;
        size_t strand_orig_pts = 0;
        std::vector<Index> strand_orig_offsets;
        std::vector<int32_t> strand_root_pins;
        std::vector<float> positions;
        std::vector<float> rest;
        std::vector<float> velocity;
        std::vector<float> ext_accel;
        std::vector<float> ext_drag;
        std::vector<int32_t> faces; // triangles (cloth / strand ribbon)
        std::vector<int32_t> tets;  // flat 4*T (tet)
        std::vector<float> mass_weights;
        std::vector<float> stretch_weights;
        std::vector<float> bend_weights;
        std::vector<float> tear_weights;
        std::vector<float> stiffness_weights;
    };

    auto expand_strands_to_ribbon = [](Bifrost::Object const& strand_obj, float width, bool is_tube, bool pin_roots, SourceData& sd) -> bool {
        auto pos = Bifrost::Geometry::getDataGeoPropValues<float3>(strand_obj, Bifrost::Geometry::sPointPosition);
        auto off = Bifrost::Geometry::getDataGeoPropValues<Index>(strand_obj, Bifrost::Geometry::sStrandOffset);
        if (!pos || pos->empty() || !off || off->size() < 2) return false;

        int k = is_tube ? 3 : 2;
        float hw = std::max(width * 0.5f, 1e-3f);
        sd.is_strand = true;
        sd.strand_ring_k = k;
        sd.ribbon_width = width;
        sd.strand_orig_pts = pos->size();
        sd.strand_orig_offsets.assign(off->begin(), off->end());
        sd.positions.clear();
        sd.faces.clear();
        sd.strand_root_pins.clear();

        auto norm3 = [](float3 v) -> float3 {
            float l = std::sqrt(v.x * v.x + v.y * v.y + v.z * v.z);
            return (l > 1e-8f) ? float3{v.x / l, v.y / l, v.z / l} : float3{0.0f, 1.0f, 0.0f};
        };
        auto cross3 = [](float3 a, float3 b) -> float3 {
            return float3{a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x};
        };
        auto dot3 = [](float3 a, float3 b) -> float {
            return a.x * b.x + a.y * b.y + a.z * b.z;
        };

        int32_t v_cursor = 0;
        const float angles[3] = {0.0f, 2.0943951f, 4.1887902f};
        for (size_t si = 0; si + 1 < off->size(); ++si) {
            size_t s0 = (*off)[si];
            size_t s1 = (*off)[si + 1];
            if (s1 <= s0 + 1 || s1 > pos->size()) continue;
            float3 t0 = norm3(float3{(*pos)[s0 + 1].x - (*pos)[s0].x, (*pos)[s0 + 1].y - (*pos)[s0].y, (*pos)[s0 + 1].z - (*pos)[s0].z});
            float3 ref = (std::abs(t0.x) < 0.9f) ? float3{1.0f, 0.0f, 0.0f} : float3{0.0f, 1.0f, 0.0f};
            float3 b1 = norm3(cross3(t0, ref));
            float3 b2 = norm3(cross3(t0, b1));

            for (size_t pi = s0; pi < s1; ++pi) {
                float3 tp;
                if (pi == s0) tp = float3{(*pos)[pi + 1].x - (*pos)[pi].x, (*pos)[pi + 1].y - (*pos)[pi].y, (*pos)[pi + 1].z - (*pos)[pi].z};
                else if (pi + 1 == s1) tp = float3{(*pos)[pi].x - (*pos)[pi - 1].x, (*pos)[pi].y - (*pos)[pi - 1].y, (*pos)[pi].z - (*pos)[pi - 1].z};
                else tp = float3{(*pos)[pi + 1].x - (*pos)[pi - 1].x, (*pos)[pi + 1].y - (*pos)[pi - 1].y, (*pos)[pi + 1].z - (*pos)[pi - 1].z};
                float3 tu = norm3(tp);
                float d = dot3(b1, tu);
                b1 = norm3(float3{b1.x - tu.x * d, b1.y - tu.y * d, b1.z - tu.z * d});
                b2 = norm3(cross3(tu, b1));

                float3 p = (*pos)[pi];
                if (is_tube) {
                    for (int a = 0; a < 3; ++a) {
                        float ca = std::cos(angles[a]), sa = std::sin(angles[a]);
                        sd.positions.push_back(p.x + hw * (ca * b1.x + sa * b2.x));
                        sd.positions.push_back(p.y + hw * (ca * b1.y + sa * b2.y));
                        sd.positions.push_back(p.z + hw * (ca * b1.z + sa * b2.z));
                    }
                    if (pi == s0 && pin_roots) {
                        sd.strand_root_pins.push_back(v_cursor);
                        sd.strand_root_pins.push_back(v_cursor + 1);
                        sd.strand_root_pins.push_back(v_cursor + 2);
                    }
                    if (pi > s0) {
                        int32_t p0 = v_cursor - 3, p1 = v_cursor;
                        for (int a = 0; a < 3; ++a) {
                            int32_t an = (a + 1) % 3;
                            sd.faces.push_back(p0 + a); sd.faces.push_back(p0 + an); sd.faces.push_back(p1 + an);
                            sd.faces.push_back(p0 + a); sd.faces.push_back(p1 + an); sd.faces.push_back(p1 + a);
                        }
                    }
                    v_cursor += 3;
                } else {
                    sd.positions.push_back(p.x - hw * b1.x); sd.positions.push_back(p.y - hw * b1.y); sd.positions.push_back(p.z - hw * b1.z);
                    sd.positions.push_back(p.x + hw * b1.x); sd.positions.push_back(p.y + hw * b1.y); sd.positions.push_back(p.z + hw * b1.z);
                    if (pi == s0 && pin_roots) {
                        sd.strand_root_pins.push_back(v_cursor);
                        sd.strand_root_pins.push_back(v_cursor + 1);
                    }
                    if (pi > s0) {
                        int32_t a0 = v_cursor - 2, a1 = v_cursor - 1, b0 = v_cursor, b1i = v_cursor + 1;
                        sd.faces.push_back(a0); sd.faces.push_back(a1); sd.faces.push_back(b1i);
                        sd.faces.push_back(a0); sd.faces.push_back(b1i); sd.faces.push_back(b0);
                    }
                    v_cursor += 2;
                }
            }
        }
        if (sd.positions.empty() || sd.faces.empty()) return false;
        sd.num_verts = sd.positions.size() / 3;
        sd.rest = sd.positions;
        sd.velocity.assign(sd.positions.size(), 0.0f);
        sd.topo_hash = fnv1a_update(sd.topo_hash, &sd.num_verts, sizeof(sd.num_verts));
        sd.topo_hash = fnv1a_update(sd.topo_hash, sd.faces.data(), sd.faces.size() * sizeof(int32_t));
        sd.extracted_full = true;
        return true;
    };

    int start_frame_peek = get_int_alt(settings, "start_frame", "master_start_frame", 1);
    bool at_start_frame_peek = (frame <= static_cast<float>(start_frame_peek) + 1e-4f);

    auto ensure_source_extracted = [](SourceData& sd) -> bool {
        if (sd.extracted_full) return true;
        const auto& src_obj = sd.wrapper;
        const auto& mesh = sd.mesh;
        if (sd.kind == "tet") {
            if (!extract_float3_array(*mesh, "point_position", sd.positions)) return false;
            if (sd.tets.empty()) {
                if (!extract_int_array(*src_obj, "tet_indices", sd.tets)) {
                    extract_int_array(*mesh, "tet_indices", sd.tets);
                }
            }
            if (sd.tets.size() < 4) return false;
        } else {
            if (!extract_triangulated_mesh(*mesh, sd.positions, sd.faces)) return false;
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
        if (!extract_float_array(*src_obj, "mass_weights", sd.mass_weights)) {
            extract_float_array(*mesh, "mass_weights", sd.mass_weights);
        }
        if (sd.kind == "tet") {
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
        }
        sd.extracted_full = true;
        return true;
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
        for (size_t mi = 0; mi < meshes.size(); ++mi) {
            const auto& mesh = meshes[mi];
            SourceData sd;
            sd.kind          = kind;
            sd.orig_src_idx  = i;
            sd.orig_mesh_idx = mi;
            sd.wrapper       = src_obj;
            sd.mesh          = mesh;

            if (kind == "strand") {
                float r_width = get_float(*src_obj, "ribbon_width", 0.5f);
                bool is_tube = (get_string(*src_obj, "profile", "Ribbon Strip") == "Cable Tube");
                bool pin_roots = get_bool(*src_obj, "pin_roots", true);
                if (!expand_strands_to_ribbon(*mesh, r_width, is_tube, pin_roots, sd)) continue;
                sd.orig_num_pts = sd.strand_orig_pts;
                float3 init_vel = get_float3(*src_obj, "initial_velocity", float3{0.0f, 0.0f, 0.0f});
                if (std::abs(init_vel.x) > 1e-6f || std::abs(init_vel.y) > 1e-6f || std::abs(init_vel.z) > 1e-6f) {
                    for (size_t vi = 0; vi + 2 < sd.velocity.size(); vi += 3) {
                        sd.velocity[vi + 0] += init_vel.x;
                        sd.velocity[vi + 1] += init_vel.y;
                        sd.velocity[vi + 2] += init_vel.z;
                    }
                }
                sd.kind = "cloth";
            } else if (kind == "tet") {
                auto pos_prop = Bifrost::Geometry::getDataGeoPropValues<float3>(*mesh, Bifrost::Geometry::sPointPosition);
                if (!pos_prop || pos_prop->empty()) continue;
                sd.num_verts = pos_prop->size();
                sd.orig_num_pts = sd.num_verts;
                if (!extract_int_array(*src_obj, "tet_indices", sd.tets)) {
                    extract_int_array(*mesh, "tet_indices", sd.tets);
                }
                if (sd.tets.size() < 4) continue;
                sd.topo_hash = fnv1a_update(sd.topo_hash, &sd.num_verts, sizeof(sd.num_verts));
                sd.topo_hash = fnv1a_update(sd.topo_hash, sd.tets.data(), sd.tets.size() * sizeof(int32_t));
            } else {
                if (!hash_raw_mesh_topology(*mesh, sd.topo_hash, sd.num_verts)) continue;
                sd.orig_num_pts = sd.num_verts;
            }

            // Optional per-vertex influences evaluated by simulate_nedo compound (live v_after -> exact (v_after - v_prev) * fps)
            std::vector<float> v_after;
            if (extract_float3_array(*mesh, "nedo_external_v_after", v_after) && !v_after.empty()) {
                std::vector<float> v_prev;
                extract_float3_array(*mesh, "nedo_live_velocity", v_prev);
                const float eff_fps = (fps > 1e-3f) ? fps : 24.0f;
                sd.ext_accel.resize(v_after.size());
                const bool has_vp = (v_prev.size() == v_after.size());
                for (size_t k = 0; k < v_after.size(); ++k) {
                    const float vp = has_vp ? v_prev[k] : 0.0f;
                    sd.ext_accel[k] = (v_after[k] - vp) * eff_fps;
                }
            } else if (!extract_float3_array(*src_obj, "nedo_external_acceleration", sd.ext_accel)) {
                extract_float3_array(*mesh, "nedo_external_acceleration", sd.ext_accel);
            }
            if (!extract_float_array(*src_obj, "nedo_external_drag", sd.ext_drag)) {
                extract_float_array(*mesh, "nedo_external_drag", sd.ext_drag);
            }
            const size_t expected_inf_pts = sd.is_strand ? sd.strand_orig_pts : sd.num_verts;
            if (sd.ext_drag.empty()) {
                std::vector<float> vel1;
                if (extract_float3_array(*mesh, "nedo_external_vel1", vel1) && vel1.size() == expected_inf_pts * 3) {
                    const size_t nv_inf = vel1.size() / 3;
                    sd.ext_drag.resize(nv_inf, 0.0f);
                    bool any_drag = false;
                    for (size_t vi = 0; vi < nv_inf; ++vi) {
                        const float ax = (sd.ext_accel.size() == vel1.size()) ? sd.ext_accel[3 * vi] : 0.0f;
                        const float rx = std::clamp(vel1[3 * vi] - ax, 1e-5f, 1.0f);
                        const float d = std::max(0.0f, -std::log(rx));
                        sd.ext_drag[vi] = d;
                        if (d > 1e-5f) any_drag = true;
                    }
                    if (!any_drag) sd.ext_drag.clear();
                }
            }
            // For strands, replicate per-strand-point influences (wind, drag, turbulence) across each k-vertex ribbon/tube ring
            if (sd.is_strand && sd.strand_ring_k > 1 && sd.strand_orig_pts > 0) {
                const int rk = sd.strand_ring_k;
                if (sd.ext_accel.size() == sd.strand_orig_pts * 3) {
                    std::vector<float> rep(sd.num_verts * 3);
                    for (size_t p = 0; p < sd.strand_orig_pts; ++p) {
                        for (int j = 0; j < rk; ++j) {
                            size_t dst = (p * static_cast<size_t>(rk) + static_cast<size_t>(j)) * 3;
                            rep[dst + 0] = sd.ext_accel[p * 3 + 0];
                            rep[dst + 1] = sd.ext_accel[p * 3 + 1];
                            rep[dst + 2] = sd.ext_accel[p * 3 + 2];
                        }
                    }
                    sd.ext_accel.swap(rep);
                }
                if (sd.ext_drag.size() == sd.strand_orig_pts) {
                    std::vector<float> rep(sd.num_verts);
                    for (size_t p = 0; p < sd.strand_orig_pts; ++p) {
                        for (int j = 0; j < rk; ++j) {
                            rep[p * static_cast<size_t>(rk) + static_cast<size_t>(j)] = sd.ext_drag[p];
                        }
                    }
                    sd.ext_drag.swap(rep);
                }
            }
            // Apply local per-source damping on cloth, tet, and strand sources (zero CUDA Graph overhead!)
            float src_damp = get_float(*src_obj, "damping", 0.0f);
            if (src_damp > 1e-6f && sd.num_verts > 0) {
                if (sd.ext_drag.size() != sd.num_verts) {
                    sd.ext_drag.assign(sd.num_verts, src_damp);
                } else {
                    for (float& dv : sd.ext_drag) dv += src_damp;
                }
            }
            if (kind != "tet") {
                if (!extract_float_array(*src_obj, "tear_weights", sd.tear_weights)) {
                    extract_float_array(*mesh, "tear_weights", sd.tear_weights);
                }
            }

            if (at_start_frame_peek) {
                if (!ensure_source_extracted(sd)) continue;
            }

            if (kind == "tet") tet_srcs.push_back(std::move(sd));
            else cloth_srcs.push_back(std::move(sd));
        }
    }

    if (cloth_srcs.empty() && tet_srcs.empty()) return;

        // Passthrough if solver is disabled
    if (!enable_solver) {
        for (const auto& s : cloth_srcs) {
            if (s.is_strand) strand_geo->push_back(s.mesh);
            else cloth_mesh->push_back(s.mesh);
        }
        for (const auto& s : tet_srcs) tet_mesh->push_back(s.mesh);
        return;
    }

    // 2. Collect merged collider positions (and lazy-triangulate faces only when needed!)
    struct ColMeshRef {
        Amino::Ptr<Bifrost::Object> mesh;
        float offset = 0.0f;
    };
    std::vector<ColMeshRef> col_mesh_refs;
    std::vector<float> col_positions;
    std::vector<int32_t> col_faces;
    uint64_t col_topo_hash = 14695981039346656037ULL;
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
            size_t c_nv = 0;
            if (!hash_raw_mesh_topology(*c_mesh, col_topo_hash, c_nv)) continue;
            std::vector<float> vp;
            if (std::abs(c_offset) > 1e-6f) {
                std::vector<int32_t> vf;
                if (!extract_triangulated_mesh(*c_mesh, vp, vf)) continue;
                apply_normal_offset(vp, vf, c_offset);
            } else {
                if (!extract_float3_array(*c_mesh, "point_position", vp)) continue;
            }
            if (!c_active) {
                for (size_t k = 1; k < vp.size(); k += 3) vp[k] -= 10000.0f;
            }
            col_positions.insert(col_positions.end(), vp.begin(), vp.end());
            col_mesh_refs.push_back({c_mesh, c_offset});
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
        float pressure_scale = 1.0f;
        float pump_rate = 0.0f;
        float rest_scale = 1.0f;
        int strut_count = 256;
        bool enable = true;
        std::vector<int32_t> indices;
        std::vector<float> ratios;
        std::vector<float> weights;
        std::vector<float> targets; // optional dynamic pin targets OR attach target_geometry positions
        std::vector<int32_t> target_faces; // optional attach target_geometry triangulated faces
        std::vector<float> strand_positions; // optional Bifrost strands endpoints for nedo_distance_constraint
    };
    auto match_mesh_to_source = [](const Bifrost::Object& gm, const auto& dom_srcs) -> int {
        auto gpos = Bifrost::Geometry::getDataGeoPropValues<float3>(gm, Bifrost::Geometry::sPointPosition);
        if (!gpos || gpos->empty()) return -1;
        float3 gp0 = (*gpos)[0];
        for (size_t si = 0; si < dom_srcs.size(); ++si) {
            if (dom_srcs[si].is_strand) {
                if (dom_srcs[si].strand_orig_pts != gpos->size()) continue;
                auto spos = Bifrost::Geometry::getDataGeoPropValues<float3>(*dom_srcs[si].mesh, Bifrost::Geometry::sPointPosition);
                if (spos && !spos->empty()) {
                    float3 sp0 = (*spos)[0];
                    float dx = gp0.x - sp0.x, dy = gp0.y - sp0.y, dz = gp0.z - sp0.z;
                    if (dx * dx + dy * dy + dz * dz < 1e-4f) return static_cast<int>(si);
                }
                continue;
            }
            if (dom_srcs[si].num_verts != gpos->size()) continue;
            auto spos = Bifrost::Geometry::getDataGeoPropValues<float3>(*dom_srcs[si].mesh, Bifrost::Geometry::sPointPosition);
            if (spos && !spos->empty()) {
                float3 sp0 = (*spos)[0];
                float dx = gp0.x - sp0.x, dy = gp0.y - sp0.y, dz = gp0.z - sp0.z;
                if (dx * dx + dy * dy + dz * dz < 1e-4f) {
                    return static_cast<int>(si);
                }
            }
        }
        return -1;
    };

    std::vector<ConstraintData> cons_list;
    for (size_t i = 0; i < constraints.size(); ++i) {
        const auto& co = constraints[i];
        if (!co) continue;
        if (!get_bool(*co, "enable", true)) continue;
        ConstraintData cd;
        cd.type           = get_string(*co, "nedo_constraint_type", "pin");
        cd.domain         = get_string_alt(*co, "target_domain", "domain", "cloth");
        if (cd.type == "glue") {
            cd.binding_mode = get_string(*co, "glue_mode", "Source Pair (A <-> B)");
        } else if (cd.type == "stitch") {
            cd.binding_mode = get_string(*co, "stitch_mode", "Manual Indices");
        } else {
            cd.binding_mode = get_string(*co, "binding_mode", "Closest Surface");
        }
        cd.source_index   = get_int(*co, "source_index", 0);
        cd.source_index_a = get_int(*co, "source_index_a", 0);
        cd.source_index_b = get_int(*co, "source_index_b", 1);
        cd.stiffness      = get_float(*co, "stiffness", 1000.0f);
        cd.damping_ratio  = get_float(*co, "damping_ratio", 0.0f);
        if (cd.type == "stitch") {
            cd.max_distance = get_float_alt(*co, "stitch_radius", "max_distance", 1.0f);
        } else if (cd.type == "distance") {
            cd.max_distance = get_float_alt(*co, "search_radius", "max_distance", 2.0f);
        } else {
            cd.max_distance = get_float_alt(*co, "glue_radius", "max_distance", 0.0f);
        }
        cd.break_distance = get_float(*co, "break_distance", 0.0f);
        cd.pressure_scale = get_float(*co, "pressure_scale", 1.0f);
        cd.pump_rate      = get_float(*co, "pump_rate", 0.0f);
        cd.rest_scale     = get_float(*co, "rest_scale", 1.0f);
        cd.strut_count    = get_int(*co, "strut_count", 256);
        if (!extract_int_array(*co, "vertex_indices", cd.indices)) {
            extract_int_array(*co, "indices", cd.indices);
        }
        if (!extract_float_array(*co, "edge_ratios", cd.ratios)) {
            extract_float_array(*co, "ratios", cd.ratios);
        }
        extract_float_array(*co, "weights", cd.weights);

        if (cd.type == "pin" || cd.type == "attach" || cd.type == "pressure" || cd.type == "struts") {
            // Optional visual `geometry` port + `component_tag` string: auto-resolve domain, source_index, and tag indices
            Amino::Ptr<Bifrost::Object> wired_geo;
            if (auto g_opt = co->getProperty<Amino::Ptr<Bifrost::Object>>(sv("geometry"))) {
                if (*g_opt && Bifrost::Geometry::getDataGeoPropValues<float3>(**g_opt, Bifrost::Geometry::sPointPosition)) {
                    wired_geo = *g_opt;
                    const auto& primary_srcs = (cd.domain == "tet") ? tet_srcs : cloth_srcs;
                    const auto& other_srcs   = (cd.domain == "tet") ? cloth_srcs : tet_srcs;
                    int m_idx = match_mesh_to_source(*wired_geo, primary_srcs);
                    if (m_idx >= 0) {
                        cd.source_index = m_idx;
                    } else {
                        int o_idx = match_mesh_to_source(*wired_geo, other_srcs);
                        if (o_idx >= 0) {
                            cd.domain = (cd.domain == "tet") ? "cloth" : "tet";
                            cd.source_index = o_idx;
                        }
                    }
                }
            }
            if (cd.indices.empty()) {
                std::string ctag = get_string(*co, "component_tag", "");
                if (!ctag.empty()) {
                    if (wired_geo) {
                        extract_component_tag_indices(*wired_geo, ctag, cd.indices);
                    } else {
                        const auto& dom_srcs = (cd.domain == "tet") ? tet_srcs : cloth_srcs;
                        if (cd.source_index >= 0 && static_cast<size_t>(cd.source_index) < dom_srcs.size() && dom_srcs[cd.source_index].mesh) {
                            extract_component_tag_indices(*dom_srcs[cd.source_index].mesh, ctag, cd.indices);
                        }
                    }
                }
            }
        } else if (cd.type == "glue" || cd.type == "distance" || (cd.type == "stitch" && cd.binding_mode == "Auto Proximity")) {
            // Optional Bifrost `strands` input on nedo_distance_constraint: extract 2-point segment endpoints
            if (cd.type == "distance") {
                if (auto st_opt = co->getProperty<Amino::Ptr<Bifrost::Object>>(sv("strands"))) {
                    if (*st_opt) {
                        auto spos = Bifrost::Geometry::getDataGeoPropValues<float3>(**st_opt, Bifrost::Geometry::sPointPosition);
                        auto soff = Bifrost::Geometry::getDataGeoPropValues<Index>(**st_opt, Bifrost::Geometry::sStrandOffset);
                        if (spos && soff && soff->size() >= 2) {
                            for (size_t si = 0; si + 1 < soff->size(); ++si) {
                                size_t s0 = (*soff)[si], s1 = (*soff)[si + 1];
                                for (size_t pi = s0; pi + 1 < s1 && pi + 1 < spos->size(); ++pi) {
                                    float3 a = (*spos)[pi], b = (*spos)[pi + 1];
                                    cd.strand_positions.push_back(a.x); cd.strand_positions.push_back(a.y); cd.strand_positions.push_back(a.z);
                                    cd.strand_positions.push_back(b.x); cd.strand_positions.push_back(b.y); cd.strand_positions.push_back(b.z);
                                }
                            }
                        }
                    }
                }
            }
            // Optional visual `geometry` fan-in port: match wired meshes against domain sources
            if (auto g_arr_opt = co->getProperty<Amino::Ptr<Amino::Array<Amino::Ptr<Bifrost::Object>>>>(sv("geometry"))) {
                if (*g_arr_opt && !(*g_arr_opt)->empty()) {
                    if (cd.type == "stitch") cd.indices.clear();
                    const auto& primary_srcs = (cd.domain == "tet") ? tet_srcs : cloth_srcs;
                    const auto& other_srcs   = (cd.domain == "tet") ? cloth_srcs : tet_srcs;
                    std::vector<int32_t> primary_hits, other_hits;
                    for (const auto& gm : **g_arr_opt) {
                        if (!gm) continue;
                        int m_idx = match_mesh_to_source(*gm, primary_srcs);
                        if (m_idx >= 0) {
                            primary_hits.push_back(static_cast<int32_t>(m_idx));
                        } else {
                            int o_idx = match_mesh_to_source(*gm, other_srcs);
                            if (o_idx >= 0) other_hits.push_back(static_cast<int32_t>(o_idx));
                        }
                    }
                    if (!primary_hits.empty()) {
                        cd.indices.insert(cd.indices.end(), primary_hits.begin(), primary_hits.end());
                    } else if (!other_hits.empty()) {
                        cd.domain = (cd.domain == "tet") ? "cloth" : "tet";
                        cd.indices.insert(cd.indices.end(), other_hits.begin(), other_hits.end());
                    }
                }
            }
        }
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

    // Auto-inject dynamic root pin constraints for any make_nedo_strand sources with pin_roots=true
    // Streaming live per-frame root positions lets an animated scalp/plane drive the hair roots automatically!
    for (size_t si = 0; si < cloth_srcs.size(); ++si) {
        if (cloth_srcs[si].is_strand && !cloth_srcs[si].strand_root_pins.empty()) {
            ConstraintData rpin;
            rpin.type = "pin";
            rpin.domain = "cloth";
            rpin.source_index = static_cast<int>(si);
            rpin.indices = cloth_srcs[si].strand_root_pins;
            rpin.targets.reserve(rpin.indices.size() * 3);
            for (int32_t vi : rpin.indices) {
                size_t b = static_cast<size_t>(vi) * 3;
                if (b + 2 < cloth_srcs[si].positions.size()) {
                    rpin.targets.push_back(cloth_srcs[si].positions[b + 0]);
                    rpin.targets.push_back(cloth_srcs[si].positions[b + 1]);
                    rpin.targets.push_back(cloth_srcs[si].positions[b + 2]);
                }
            }
            cons_list.push_back(std::move(rpin));
        }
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
    bool  compute_energy = get_bool(settings, "compute_energy", false);
    std::string diag_display = get_string(settings, "diagnostic_display", "Off");
    float diag_range    = get_float(settings, "diagnostic_range", 0.0f);
    bool  override_sc_fric = get_bool(settings, "override_self_collision_friction", false);
    float sc_fric       = get_float(settings, "self_collision_friction", 0.2f);
    float rest_excl_rad = get_float(settings, "rest_exclusion_radius", 0.0f) * scene_scale;
    bool  enable_self   = get_bool(settings, "enable_self_collision", true);
    float cloth_rad     = !enable_self ? 0.0f : (
                          has_prop(settings, "self_collision_thickness")
                          ? (get_float(settings, "self_collision_thickness", 0.2f) * scene_scale)
                          : get_float(settings, "cloth_contact_radius", 0.002f));
    float cloth_stiff   = !enable_self ? 0.0f : get_float_alt(settings, "self_collision_stiffness", "cloth_contact_stiffness", 1000.0f);
    bool  cuda_graph    = get_bool(settings, "enable_cuda_graph", true);
    bool  mem_cache     = get_bool(settings, "enable_memory_cache", true);
    bool  use_tf32      = get_bool(settings, "use_tf32", true);
    bool  use_compile   = get_bool(settings, "use_torch_compile", false);
    bool  det_mode      = get_bool(settings, "deterministic_mode", false);
    std::string col_search_mode = get_string(settings, "collision_search_mode", "Standard (Spatial Hash)");
    std::string weights = get_string(settings, "weights_path", "");

    // 5. Compute deterministic topology + settings session_id (zero-allocation raw topology hashes)
    uint64_t sid = 14695981039346656037ULL;
    for (const auto& s : cloth_srcs) {
        sid = fnv1a_update(sid, &s.topo_hash, sizeof(s.topo_hash));
    }
    for (const auto& s : tet_srcs) {
        sid = fnv1a_update(sid, &s.topo_hash, sizeof(s.topo_hash));
    }
    sid = fnv1a_update(sid, &col_topo_hash, sizeof(col_topo_hash));
    for (const auto& c : cons_list) {
        sid = fnv1a_str(sid, c.type);
        sid = fnv1a_str(sid, c.domain);
        sid = fnv1a_str(sid, c.binding_mode);
        sid = fnv1a_update(sid, &c.source_index, sizeof(c.source_index));
        sid = fnv1a_update(sid, &c.source_index_a, sizeof(c.source_index_a));
        sid = fnv1a_update(sid, &c.source_index_b, sizeof(c.source_index_b));
        sid = fnv1a_update(sid, c.indices.data(), c.indices.size() * sizeof(int32_t));
        sid = fnv1a_update(sid, &c.stiffness, sizeof(c.stiffness));
        sid = fnv1a_update(sid, &c.damping_ratio, sizeof(c.damping_ratio));
        sid = fnv1a_update(sid, &c.max_distance, sizeof(c.max_distance));
        sid = fnv1a_update(sid, &c.break_distance, sizeof(c.break_distance));
        // Note: pressure_scale and pump_rate are streamed live per frame (zero session reset)
        sid = fnv1a_update(sid, &c.rest_scale, sizeof(c.rest_scale));
        sid = fnv1a_update(sid, &c.strut_count, sizeof(c.strut_count));
        if (!c.strand_positions.empty()) {
            size_t sn = c.strand_positions.size();
            sid = fnv1a_update(sid, &sn, sizeof(sn));
        }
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
    sid = fnv1a_update(sid, &compute_energy, sizeof(compute_energy));
    sid = fnv1a_update(sid, &override_sc_fric, sizeof(override_sc_fric));
    if (override_sc_fric) sid = fnv1a_update(sid, &sc_fric, sizeof(sc_fric));
    sid = fnv1a_update(sid, &rest_excl_rad, sizeof(rest_excl_rad));
    sid = fnv1a_update(sid, &cloth_rad, sizeof(cloth_rad));
    sid = fnv1a_update(sid, &cloth_stiff, sizeof(cloth_stiff));
    sid = fnv1a_update(sid, &cuda_graph, sizeof(cuda_graph));
    sid = fnv1a_update(sid, &use_tf32, sizeof(use_tf32));
    sid = fnv1a_update(sid, &use_compile, sizeof(use_compile));
    sid = fnv1a_update(sid, &det_mode, sizeof(det_mode));
    sid = fnv1a_str(sid, col_search_mode);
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
        bool en_pl = get_bool(*s.wrapper, "enable_plasticity", false);
        float yt_pl = get_float(*s.wrapper, "yield_threshold", 0.15f);
        float rt_pl = get_float(*s.wrapper, "plastic_rate", 0.25f);
        float ms_pl = get_float(*s.wrapper, "max_plastic_strain", 0.5f);
        float m[12] = {
            cm.density,
            cm.tri_ke,
            cm.tri_ka,
            cm.edge_ke,
            cm.friction,
            cm.self_friction,
            en_tear ? tear_th : -1.0f,
            static_cast<float>(s_start),
            en_pl ? 1.0f : 0.0f,
            yt_pl,
            rt_pl,
            ms_pl,
        };
        sid = fnv1a_update(sid, m, sizeof(m));
    }
    for (const auto& s : tet_srcs) {
        int s_start = get_int(*s.wrapper, "start_frame", start_frame);
        bool surf_only = get_bool(*s.wrapper, "surface_only_output", false);
        TetMatParams tm = resolve_tet_material(*s.wrapper, has_col_friction, col_friction);
        bool en_pl = get_bool(*s.wrapper, "enable_plasticity", false);
        float yt_pl = get_float(*s.wrapper, "yield_threshold", 0.15f);
        float rt_pl = get_float(*s.wrapper, "plastic_rate", 0.25f);
        float ms_pl = get_float(*s.wrapper, "max_plastic_strain", 0.5f);
        float m[11] = {
            tm.density,
            tm.young_modulus,
            tm.poisson_ratio,
            tm.friction,
            tm.self_friction,
            static_cast<float>(s_start),
            surf_only ? 1.0f : 0.0f,
            en_pl ? 1.0f : 0.0f,
            yt_pl,
            rt_pl,
            ms_pl,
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
        // Lazily extract full cloth/tet/collider meshes now that init_session is actually needed
        for (auto& s : cloth_srcs) ensure_source_extracted(s);
        for (auto& s : tet_srcs) ensure_source_extracted(s);
        col_faces.clear();
        int32_t col_v_off = 0;
        for (const auto& cm : col_mesh_refs) {
            std::vector<float> tmp_vp;
            std::vector<int32_t> tmp_vf;
            if (extract_triangulated_mesh(*cm.mesh, tmp_vp, tmp_vf)) {
                for (int32_t idx : tmp_vf) col_faces.push_back(idx + col_v_off);
                col_v_off += static_cast<int32_t>(tmp_vp.size() / 3);
            }
        }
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
           << "\"compute_energy\":" << (compute_energy ? "true" : "false") << ","
           << "\"override_self_collision_friction\":" << (override_sc_fric ? "true" : "false") << ","
           << "\"self_collision_friction\":" << sc_fric << ","
           << "\"rest_exclusion_radius\":" << rest_excl_rad << ","
           << "\"cloth_contact_radius\":" << cloth_rad << ","
           << "\"cloth_contact_stiffness\":" << cloth_stiff << ","
           << "\"enable_cuda_graph\":" << (cuda_graph ? "true" : "false") << ","
           << "\"enable_memory_cache\":" << (mem_cache ? "true" : "false") << ","
           << "\"use_tf32\":" << (use_tf32 ? "true" : "false") << ","
           << "\"use_torch_compile\":" << (use_compile ? "true" : "false") << ","
           << "\"deterministic_mode\":" << (det_mode ? "true" : "false") << ","
           << "\"collision_search_mode\":\"" << json_escape(col_search_mode) << "\","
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
               << "\"enable_plasticity\":" << (get_bool(*s.wrapper, "enable_plasticity", false) ? "true" : "false") << ","
               << "\"yield_threshold\":" << get_float(*s.wrapper, "yield_threshold", 0.15f) << ","
               << "\"plastic_rate\":" << get_float(*s.wrapper, "plastic_rate", 0.25f) << ","
               << "\"max_plastic_strain\":" << get_float(*s.wrapper, "max_plastic_strain", 0.5f) << ","
               << "\"material\":{"
               << "\"density\":" << cm.density << ","
               << "\"tri_ke\":" << cm.tri_ke << ","
               << "\"tri_ka\":" << cm.tri_ka << ","
               << "\"edge_ke\":" << cm.edge_ke << ","
               << "\"friction\":" << cm.friction << ","
               << "\"cloth_friction\":" << cm.self_friction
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
            bool surf_only = get_bool(*s.wrapper, "surface_only_output", false);
            mj << "{\"start_frame\":" << get_int(*s.wrapper, "start_frame", start_frame) << ","
               << "\"surface_only_output\":" << (surf_only ? "true" : "false") << ","
               << "\"enable_plasticity\":" << (get_bool(*s.wrapper, "enable_plasticity", false) ? "true" : "false") << ","
               << "\"yield_threshold\":" << get_float(*s.wrapper, "yield_threshold", 0.15f) << ","
               << "\"plastic_rate\":" << get_float(*s.wrapper, "plastic_rate", 0.25f) << ","
               << "\"max_plastic_strain\":" << get_float(*s.wrapper, "max_plastic_strain", 0.5f) << ","
               << "\"material\":{"
               << "\"density\":" << tm.density << ","
               << "\"young_modulus\":" << tm.young_modulus << ","
               << "\"poisson_ratio\":" << tm.poisson_ratio << ","
               << "\"friction\":" << tm.friction << ","
               << "\"cloth_friction\":" << tm.self_friction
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
               << "\"pressure_scale\":" << c.pressure_scale << ","
               << "\"pump_rate\":" << c.pump_rate << ","
               << "\"rest_scale\":" << c.rest_scale << ","
               << "\"strut_count\":" << c.strut_count << ","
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
            if (c.type == "distance" && !c.strand_positions.empty()) {
                init_blobs.push_back({"constraint_" + std::to_string(ci) + "_strand_positions", "float32", {static_cast<int64_t>(c.strand_positions.size() / 3), 3}, c.strand_positions.data(), c.strand_positions.size() * sizeof(float)});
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
            size_t nxyz = s.num_verts * 3;
            if (s.ext_accel.size() == nxyz) cloth_accel.insert(cloth_accel.end(), s.ext_accel.begin(), s.ext_accel.end());
            else cloth_accel.insert(cloth_accel.end(), nxyz, 0.0f);
        }
        step_blobs.push_back({"ext_accel_cloth", "float32", {static_cast<int64_t>(cloth_accel.size() / 3), 3}, cloth_accel.data(), cloth_accel.size() * sizeof(float)});
    }
    if (has_cloth_drag) {
        for (const auto& s : cloth_srcs) {
            size_t nv = s.num_verts;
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
            size_t nxyz = s.num_verts * 3;
            if (s.ext_accel.size() == nxyz) tet_accel.insert(tet_accel.end(), s.ext_accel.begin(), s.ext_accel.end());
            else tet_accel.insert(tet_accel.end(), nxyz, 0.0f);
        }
        step_blobs.push_back({"ext_accel_tet", "float32", {static_cast<int64_t>(tet_accel.size() / 3), 3}, tet_accel.data(), tet_accel.size() * sizeof(float)});
    }
    if (has_tet_drag) {
        for (const auto& s : tet_srcs) {
            size_t nv = s.num_verts;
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

    std::vector<float> step_pressure_scales;
    std::vector<float> step_pressure_rates;
    for (const auto& c : cons_list) {
        if (c.type == "pressure" && c.domain == "cloth") {
            step_pressure_scales.push_back(c.pressure_scale);
            step_pressure_rates.push_back(c.pump_rate);
        }
    }
    if (!step_pressure_scales.empty()) {
        step_blobs.push_back({"pressure_scales", "float32", {static_cast<int64_t>(step_pressure_scales.size())}, step_pressure_scales.data(), step_pressure_scales.size() * sizeof(float)});
        step_blobs.push_back({"pressure_pump_rates", "float32", {static_cast<int64_t>(step_pressure_rates.size())}, step_pressure_rates.data(), step_pressure_rates.size() * sizeof(float)});
    }

    std::ostringstream sj;
    sj << "{\"frame\":" << static_cast<int>(std::lround(frame))
       << ",\"fps\":" << fps
       << ",\"force_reset\":false"
       << ",\"diagnostic_display\":\"" << json_escape(diag_display) << "\"}";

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
    // Helper to extract a numeric field from resp.out_json (for diagnostics)
    auto parse_json_float = [](const std::string& js, const char* key, float def_val = 0.0f) -> float {
        std::string pat = std::string("\"") + key + "\":";
        size_t pos = js.find(pat);
        if (pos == std::string::npos) return def_val;
        pos += pat.size();
        while (pos < js.size() && (js[pos] == ' ' || js[pos] == '\t')) ++pos;
        char* endp = nullptr;
        float val = std::strtof(js.c_str() + pos, &endp);
        return (endp != js.c_str() + pos) ? val : def_val;
    };

    if (compute_energy) {
        float e_tot = parse_json_float(resp.out_json, "energy_total", 0.0f);
        float e_el  = parse_json_float(resp.out_json, "energy_elastic", 0.0f);
        float e_con = parse_json_float(resp.out_json, "energy_contact", 0.0f);
        std::fprintf(stderr, "[NeDO] step_frame(frame=%.1f) OK in %.1fms | E_total=%.4f (elastic=%.4f, contact=%.4f)\n",
                     frame, resp.step_time_ms, e_tot, e_el, e_con);
    } else {
        std::fprintf(stderr, "[NeDO] step_frame(frame=%.1f, fps=%.1f) OK in %.1fms (cache=%d)\n",
                     frame, fps, resp.step_time_ms, resp.cached_hit ? 1 : 0);
    }
    std::fflush(stderr);

    // Helper to stamp scalar solver metrics onto any Bifrost diagnostic object
    float step_ms = resp.step_time_ms;
    float solver_fps = (step_ms > 1e-4f) ? (1000.0f / step_ms) : 0.0f;
    float e_total = compute_energy ? parse_json_float(resp.out_json, "energy_total", 0.0f) : 0.0f;
    float e_elast = compute_energy ? parse_json_float(resp.out_json, "energy_elastic", 0.0f) : 0.0f;
    float e_bend  = compute_energy ? parse_json_float(resp.out_json, "energy_bending", 0.0f) : 0.0f;
    float e_cont  = compute_energy ? parse_json_float(resp.out_json, "energy_contact", 0.0f) : 0.0f;
    float e_stit  = compute_energy ? parse_json_float(resp.out_json, "energy_stitch", 0.0f) : 0.0f;

    auto stamp_scalar_metrics = [&](Bifrost::Object& obj) {
        obj.setProperty(sv("nedo_step_ms"), step_ms);
        obj.setProperty(sv("nedo_fps"), solver_fps);
        obj.setProperty(sv("nedo_cached_hit"), resp.cached_hit);
        auto metrics_obj = Bifrost::createObject();
        metrics_obj->setProperty(sv("step_ms"), step_ms);
        metrics_obj->setProperty(sv("fps"), solver_fps);
        metrics_obj->setProperty(sv("cached_hit"), resp.cached_hit);
        if (compute_energy) {
            obj.setProperty(sv("nedo_energy_total"), e_total);
            obj.setProperty(sv("nedo_energy_elastic"), e_elast);
            obj.setProperty(sv("nedo_energy_bending"), e_bend);
            obj.setProperty(sv("nedo_energy_contact"), e_cont);
            obj.setProperty(sv("nedo_energy_stitch"), e_stit);
            metrics_obj->setProperty(sv("energy_total"), e_total);
            metrics_obj->setProperty(sv("energy_elastic"), e_elast);
            metrics_obj->setProperty(sv("energy_bending"), e_bend);
            metrics_obj->setProperty(sv("energy_contact"), e_cont);
            metrics_obj->setProperty(sv("energy_stitch"), e_stit);
        }
        obj.setProperty(sv("nedo_metrics"), Amino::Ptr<Bifrost::Object>(std::move(metrics_obj)));
    };

    bool visual_diag = (diag_display != "Off" && !diag_display.empty());
    bool diag_is_speed = (diag_display == "Velocity / Speed");
    const char* diag_prop_name =
        (diag_display == "Strain / Stretch")   ? "nedo_strain" :
        (diag_display == "Contact Force")      ? "nedo_contact_force" :
        (diag_display == "Bending / Creases")  ? "nedo_bending" :
        (diag_display == "Constraint Tension") ? "nedo_constraint_tension" :
                                                 "nedo_speed";

    // Build unified per-vertex scalar array & heatmap range when visual diagnostics are enabled
    std::vector<float> all_diag_vals;
    float diag_scale_max = diag_range;
    if (visual_diag) {
        size_t total_out_v = resp.positions.size() / 3;
        if (diag_is_speed) {
            all_diag_vals.resize(total_out_v, 0.0f);
            for (size_t v = 0; v < total_out_v; ++v) {
                if (v * 3 + 2 < resp.velocities.size()) {
                    float vx = resp.velocities[v * 3 + 0];
                    float vy = resp.velocities[v * 3 + 1];
                    float vz = resp.velocities[v * 3 + 2];
                    all_diag_vals[v] = std::sqrt(vx * vx + vy * vy + vz * vz);
                }
            }
        } else if (resp.diag_values.size() == total_out_v) {
            all_diag_vals = resp.diag_values;
        } else {
            all_diag_vals.assign(total_out_v, 0.0f);
        }
        if (diag_scale_max <= 1e-6f) {
            float floor_v = (diag_display == "Strain / Stretch")   ? 0.25f :
                            (diag_display == "Contact Force")      ? 5.0f  :
                            (diag_display == "Bending / Creases")  ? 0.5f  :
                            (diag_display == "Constraint Tension") ? 5.0f  : 50.0f;
            float max_v = floor_v;
            for (float v : all_diag_vals) {
                if (v > max_v) max_v = v;
            }
            diag_scale_max = max_v;
        }
    }

    auto heatmap_rgb = [](float t) -> float3 {
        if (t < 0.0f) t = 0.0f;
        if (t > 1.0f) t = 1.0f;
        // 5-stop scientific Blue -> Cyan -> Green -> Yellow -> Red ramp
        static const float3 stops[5] = {
            {0.08f, 0.20f, 0.85f},
            {0.05f, 0.78f, 0.90f},
            {0.15f, 0.85f, 0.25f},
            {0.98f, 0.85f, 0.10f},
            {0.95f, 0.12f, 0.08f},
        };
        float x = t * 4.0f;
        int i = static_cast<int>(x);
        if (i >= 4) return stops[4];
        float f = x - static_cast<float>(i);
        return {
            stops[i].x + (stops[i + 1].x - stops[i].x) * f,
            stops[i].y + (stops[i + 1].y - stops[i].y) * f,
            stops[i].z + (stops[i + 1].z - stops[i].z) * f,
        };
    };

    auto set_point_prop_f = [](Bifrost::Object& obj, const char* name, Amino::MutablePtr<Amino::Array<float>> arr) {
        auto gp = Bifrost::createObject();
        Bifrost::Geometry::populateDataGeoProperty(0.0f, Amino::Ptr<Amino::Array<float>>(std::move(arr)), Bifrost::Geometry::sPointComp, *gp);
        obj.setProperty(sv(name), Amino::Ptr<Bifrost::Object>(std::move(gp)));
    };
    auto set_point_prop_f3 = [](Bifrost::Object& obj, const char* name, Amino::MutablePtr<Amino::Array<float3>> arr) {
        auto gp = Bifrost::createObject();
        float3 def_c{0.08f, 0.20f, 0.85f};
        Bifrost::Geometry::populateDataGeoProperty(def_c, Amino::Ptr<Amino::Array<float3>>(std::move(arr)), Bifrost::Geometry::sPointComp, *gp);
        obj.setProperty(sv(name), Amino::Ptr<Bifrost::Object>(std::move(gp)));
    };

    if (!visual_diag) {
        auto diag_obj = Bifrost::createObject();
        stamp_scalar_metrics(*diag_obj);
        diagnostic_geo->push_back(Amino::Ptr<Bifrost::Object>(std::move(diag_obj)));
    }

    // 8. Scatter simulated vertex positions & velocities (and dynamic torn faces / surface-only tet faces)
    size_t cursor = 0;
    size_t face_cursor = 0;
    size_t vert_base = 0;
    size_t tet_face_cursor = 0;
    size_t diag_vert_cursor = 0;
    auto write_mesh = [&](const SourceData& s, size_t idx, bool is_cloth) -> Amino::Ptr<Bifrost::Object> {
        auto mesh_copy = s.mesh;
        auto out_obj = mesh_copy.toMutable();
        size_t nv_orig = s.num_verts;
        bool dyn_cloth = is_cloth && resp.has_topology
            && idx < resp.cloth_counts.size()
            && idx < resp.cloth_face_counts.size();
        bool surf_tet = (!is_cloth) && resp.has_tet_surface
            && idx < resp.tet_counts.size()
            && idx < resp.tet_face_counts.size()
            && resp.tet_face_counts[idx] > 0;
        size_t nv = dyn_cloth ? resp.cloth_counts[idx]
                  : (surf_tet ? resp.tet_counts[idx] : nv_orig);
        if (cursor + nv * 3 <= resp.positions.size()) {
            {
                auto pos_guard = Bifrost::Geometry::createDataGeoPropGuard<float3>(
                    *out_obj, Bifrost::Geometry::sPointPosition);
                if (pos_guard) {
                    auto& dst = pos_guard.data();
                    if (dst.size() != nv) dst.resize(nv);
                    if (nv > 0) std::memcpy(dst.data(), resp.positions.data() + cursor, nv * sizeof(float3));
                }
            }
            if (auto vel_guard = Bifrost::Geometry::createDataGeoPropGuard<float3>(*out_obj, sv("point_velocity"))) {
                auto& vdst = vel_guard.data();
                if (cursor + nv * 3 <= resp.velocities.size()) {
                    if (vdst.size() != nv) vdst.resize(nv);
                    if (nv > 0) std::memcpy(vdst.data(), resp.velocities.data() + cursor, nv * sizeof(float3));
                }
            }
            // Cache live simulated pos & vel for next-frame live modulate_influence evaluation
            if (!surf_tet && nv == s.orig_num_pts && nv > 0) {
                PrevMeshState st;
                st.pos.assign(resp.positions.begin() + cursor, resp.positions.begin() + cursor + nv * 3);
                if (cursor + nv * 3 <= resp.velocities.size()) {
                    st.vel.assign(resp.velocities.begin() + cursor, resp.velocities.begin() + cursor + nv * 3);
                } else {
                    st.vel.assign(nv * 3, 0.0f);
                }
                std::lock_guard<std::mutex> lk(prev_state_cache().mu);
                prev_state_cache().entries[make_prev_state_key(s.orig_src_idx, s.orig_mesh_idx, s.orig_num_pts)] = std::move(st);
                prev_state_cache().last_frame = frame;
            }
            if (dyn_cloth || surf_tet) {
                size_t nf = dyn_cloth ? resp.cloth_face_counts[idx] : resp.tet_face_counts[idx];
                const auto& src_faces = dyn_cloth ? resp.faces : resp.tet_faces;
                size_t& cur_f = dyn_cloth ? face_cursor : tet_face_cursor;
                if (cur_f + nf * 3 <= src_faces.size()) {
                    if (auto fv_guard = Bifrost::Geometry::createDataGeoPropGuard<Index>(*out_obj, Bifrost::Geometry::sFaceVertex)) {
                        auto& fv = fv_guard.data();
                        fv.resize(nf * 3);
                        for (size_t k = 0; k < nf * 3; ++k) {
                            int32_t gvid = src_faces[cur_f + k];
                            if (dyn_cloth) {
                                fv[k] = static_cast<Index>(gvid >= static_cast<int32_t>(vert_base) ? (gvid - static_cast<int32_t>(vert_base)) : gvid);
                            } else {
                                fv[k] = static_cast<Index>(gvid);
                            }
                        }
                    }
                    if (auto fo_guard = Bifrost::Geometry::createDataGeoPropGuard<Index>(*out_obj, Bifrost::Geometry::sFaceOffset)) {
                        auto& fo = fo_guard.data();
                        fo.resize(nf + 1);
                        for (size_t f = 0; f <= nf; ++f) {
                            fo[f] = static_cast<Index>(f * 3);
                        }
                    }
                    // Clear stale per-vertex / per-face-vertex attributes whose counts no longer match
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
                    Bifrost::Geometry::setElementCount(Bifrost::Geometry::sPointComp, static_cast<Amino::uint_t>(nv), *out_obj);
                    Bifrost::Geometry::setElementCount(Bifrost::Geometry::sFaceComp, static_cast<Amino::uint_t>(nf), *out_obj);
                    Bifrost::Geometry::setElementCount(Bifrost::Geometry::sFaceVertexComp, static_cast<Amino::uint_t>(nf * 3), *out_obj);
                    cur_f += nf * 3;
                }
                if (dyn_cloth) vert_base += nv;
            }
            if (visual_diag && diag_vert_cursor + nv <= all_diag_vals.size()) {
                auto scalar_arr = Amino::newMutablePtr<Amino::Array<float>>();
                scalar_arr->resize(nv);
                auto color_arr = Amino::newMutablePtr<Amino::Array<float3>>();
                color_arr->resize(nv);
                float inv_max = 1.0f / std::max(diag_scale_max, 1e-6f);
                for (size_t v = 0; v < nv; ++v) {
                    float val = all_diag_vals[diag_vert_cursor + v];
                    (*scalar_arr)[v] = val;
                    (*color_arr)[v] = heatmap_rgb(val * inv_max);
                }
                // Attach per-point scalar property directly onto cloth_mesh / tet_mesh (for point_scope)
                set_point_prop_f(*out_obj, diag_prop_name, std::move(scalar_arr));
                // Push an independent copy with nedo_diag_color + scalar metrics into diagnostic_geo (for surface heatmap)
                Amino::Ptr<Bifrost::Object> finished_ptr(std::move(out_obj));
                auto diag_copy_ref = finished_ptr; // refcount=2 so toMutable() performs copy-on-write without nulling finished_ptr
                auto diag_mesh = diag_copy_ref.toMutable();
                set_point_prop_f3(*diag_mesh, "nedo_diag_color", std::move(color_arr));
                stamp_scalar_metrics(*diag_mesh);
                diagnostic_geo->push_back(Amino::Ptr<Bifrost::Object>(std::move(diag_mesh)));
                diag_vert_cursor += nv;
                cursor += nv * 3;
                return finished_ptr;
            }
            cursor += nv * 3;
        }
        return Amino::Ptr<Bifrost::Object>(std::move(out_obj));
    };

    for (size_t i = 0; i < cloth_srcs.size(); ++i) {
        if (cloth_srcs[i].is_strand) {
            // Reconstruct centerline Bifrost strands by averaging each k-vertex ribbon/tube ring
            const auto& s = cloth_srcs[i];
            size_t nv = s.num_verts;
            int k = std::max(1, s.strand_ring_k);
            size_t n_pts = s.strand_orig_pts;
            auto out_st = Bifrost::createObject();
            auto sp_arr = Amino::newMutablePtr<Amino::Array<float3>>();
            sp_arr->resize(n_pts);
            if (cursor + nv * 3 <= resp.positions.size() && nv == n_pts * static_cast<size_t>(k)) {
                const float inv_k = 1.0f / static_cast<float>(k);
                for (size_t p = 0; p < n_pts; ++p) {
                    float sx = 0.0f, sy = 0.0f, sz = 0.0f;
                    for (int j = 0; j < k; ++j) {
                        size_t base = cursor + (p * static_cast<size_t>(k) + static_cast<size_t>(j)) * 3;
                        sx += resp.positions[base + 0];
                        sy += resp.positions[base + 1];
                        sz += resp.positions[base + 2];
                    }
                    (*sp_arr)[p] = float3{sx * inv_k, sy * inv_k, sz * inv_k};
                }
                // Cache live ring-averaged strand pos & vel for next-frame live modulate_influence evaluation
                PrevMeshState st;
                st.pos.resize(n_pts * 3);
                st.vel.assign(n_pts * 3, 0.0f);
                for (size_t p = 0; p < n_pts; ++p) {
                    st.pos[p * 3 + 0] = (*sp_arr)[p].x;
                    st.pos[p * 3 + 1] = (*sp_arr)[p].y;
                    st.pos[p * 3 + 2] = (*sp_arr)[p].z;
                    if (cursor + nv * 3 <= resp.velocities.size()) {
                        float vx = 0.0f, vy = 0.0f, vz = 0.0f;
                        for (int j = 0; j < k; ++j) {
                            size_t base = cursor + (p * static_cast<size_t>(k) + static_cast<size_t>(j)) * 3;
                            vx += resp.velocities[base + 0];
                            vy += resp.velocities[base + 1];
                            vz += resp.velocities[base + 2];
                        }
                        st.vel[p * 3 + 0] = vx * inv_k;
                        st.vel[p * 3 + 1] = vy * inv_k;
                        st.vel[p * 3 + 2] = vz * inv_k;
                    }
                }
                {
                    std::lock_guard<std::mutex> lk(prev_state_cache().mu);
                    prev_state_cache().entries[make_prev_state_key(s.orig_src_idx, s.orig_mesh_idx, s.orig_num_pts)] = std::move(st);
                    prev_state_cache().last_frame = frame;
                }
            }
            // Compute per-point tangent & normal (required by Bifrost set_strand_shape Tube mode)
            auto tan_arr = Amino::newMutablePtr<Amino::Array<float3>>();
            auto nrm_arr = Amino::newMutablePtr<Amino::Array<float3>>();
            tan_arr->resize(n_pts, float3{0.0f, -1.0f, 0.0f});
            nrm_arr->resize(n_pts, float3{1.0f, 0.0f, 0.0f});
            for (size_t si = 0; si + 1 < s.strand_orig_offsets.size(); ++si) {
                size_t s0 = s.strand_orig_offsets[si];
                size_t s1 = s.strand_orig_offsets[si + 1];
                if (s1 <= s0 + 1 || s1 > n_pts) continue;
                float3 prev_n{1.0f, 0.0f, 0.0f};
                for (size_t p = s0; p < s1; ++p) {
                    float3 a = (p == s0) ? (*sp_arr)[p] : (*sp_arr)[p - 1];
                    float3 b = (p + 1 == s1) ? (*sp_arr)[p] : (*sp_arr)[p + 1];
                    float3 t{b.x - a.x, b.y - a.y, b.z - a.z};
                    float tl = std::sqrt(t.x * t.x + t.y * t.y + t.z * t.z);
                    if (tl > 1e-6f) { t.x /= tl; t.y /= tl; t.z /= tl; }
                    else { t = float3{0.0f, -1.0f, 0.0f}; }
                    (*tan_arr)[p] = t;
                    if (p == s0) {
                        prev_n = (std::abs(t.x) < 0.9f) ? float3{1.0f, 0.0f, 0.0f} : float3{0.0f, 1.0f, 0.0f};
                    }
                    float dot_tn = prev_n.x * t.x + prev_n.y * t.y + prev_n.z * t.z;
                    float3 n{prev_n.x - t.x * dot_tn, prev_n.y - t.y * dot_tn, prev_n.z - t.z * dot_tn};
                    float nl = std::sqrt(n.x * n.x + n.y * n.y + n.z * n.z);
                    if (nl > 1e-6f) { n.x /= nl; n.y /= nl; n.z /= nl; }
                    else { n = float3{1.0f, 0.0f, 0.0f}; }
                    (*nrm_arr)[p] = n;
                    prev_n = n;
                }
            }
            auto so_arr = Amino::newMutablePtr<Amino::Array<Index>>();
            so_arr->assign(s.strand_orig_offsets.begin(), s.strand_orig_offsets.end());
            Bifrost::Geometry::populateStrand(
                Amino::Ptr<Amino::Array<float3>>(std::move(sp_arr)),
                Amino::Ptr<Amino::Array<Index>>(std::move(so_arr)),
                *out_st);
            auto sz_arr = Amino::newMutablePtr<Amino::Array<float>>();
            sz_arr->resize(n_pts, std::max(s.ribbon_width, 0.1f));
            set_point_prop_f(*out_st, "point_size", std::move(sz_arr));
            set_point_prop_f3(*out_st, "point_tangent", std::move(tan_arr));
            set_point_prop_f3(*out_st, "point_normal", std::move(nrm_arr));

            if (visual_diag && diag_vert_cursor + nv <= all_diag_vals.size() && nv == n_pts * static_cast<size_t>(k)) {
                auto val_arr = Amino::newMutablePtr<Amino::Array<float>>();
                auto color_arr = Amino::newMutablePtr<Amino::Array<float3>>();
                val_arr->resize(n_pts);
                color_arr->resize(n_pts);
                const float inv_k = 1.0f / static_cast<float>(k);
                const float inv_max = 1.0f / std::max(diag_scale_max, 1e-6f);
                for (size_t p = 0; p < n_pts; ++p) {
                    float sum_v = 0.0f;
                    for (int j = 0; j < k; ++j) {
                        sum_v += all_diag_vals[diag_vert_cursor + p * static_cast<size_t>(k) + static_cast<size_t>(j)];
                    }
                    float v = sum_v * inv_k;
                    (*val_arr)[p] = v;
                    (*color_arr)[p] = heatmap_rgb(v * inv_max);
                }
                set_point_prop_f(*out_st, diag_prop_name, std::move(val_arr));
                set_point_prop_f3(*out_st, "point_color", std::move(color_arr));
                strand_geo->push_back(Amino::Ptr<Bifrost::Object>(std::move(out_st)));

                // Emit the actual simulated 3D Ribbon Strip / Cable Tube proxy mesh into diagnostic_geo
                // so artists can visually inspect exact ribbon_width, profile shape, and contact hotspots!
                auto diag_mesh = Bifrost::createObject();
                auto mp_arr = Amino::newMutablePtr<Amino::Array<float3>>();
                mp_arr->resize(nv);
                if (cursor + nv * 3 <= resp.positions.size()) {
                    std::memcpy(mp_arr->data(), resp.positions.data() + cursor, nv * sizeof(float3));
                }
                size_t nf = s.faces.size() / 3;
                auto fo_arr = Amino::newMutablePtr<Amino::Array<Index>>();
                fo_arr->resize(nf + 1);
                for (size_t fi = 0; fi <= nf; ++fi) (*fo_arr)[fi] = static_cast<Index>(fi * 3);
                auto fv_arr = Amino::newMutablePtr<Amino::Array<Index>>();
                fv_arr->resize(nf * 3);
                for (size_t fi = 0; fi < nf * 3; ++fi) (*fv_arr)[fi] = static_cast<Index>(s.faces[fi]);
                Bifrost::Geometry::populateMesh(
                    Amino::Ptr<Amino::Array<float3>>(std::move(mp_arr)),
                    Amino::Ptr<Amino::Array<Index>>(std::move(fv_arr)),
                    Amino::Ptr<Amino::Array<Index>>(std::move(fo_arr)),
                    *diag_mesh);
                auto mcol_arr = Amino::newMutablePtr<Amino::Array<float3>>();
                mcol_arr->resize(nv);
                for (size_t v = 0; v < nv; ++v) {
                    (*mcol_arr)[v] = heatmap_rgb(all_diag_vals[diag_vert_cursor + v] * inv_max);
                }
                set_point_prop_f3(*diag_mesh, "nedo_diag_color", std::move(mcol_arr));
                stamp_scalar_metrics(*diag_mesh);
                diagnostic_geo->push_back(Amino::Ptr<Bifrost::Object>(std::move(diag_mesh)));
                diag_vert_cursor += nv;
            } else {
                strand_geo->push_back(Amino::Ptr<Bifrost::Object>(std::move(out_st)));
                if (visual_diag && diag_vert_cursor + nv <= all_diag_vals.size()) diag_vert_cursor += nv;
            }
            cursor += nv * 3;
        } else {
            cloth_mesh->push_back(write_mesh(cloth_srcs[i], i, true));
        }
    }
    for (size_t i = 0; i < tet_srcs.size(); ++i) tet_mesh->push_back(write_mesh(tet_srcs[i], i, false));

    // Emit live 2-point Bifrost strands for intact glue/stitch/attach bonds when in Constraint Tension mode
    if (visual_diag && !resp.diag_strand_pts.empty() && (resp.diag_strand_pts.size() % 6 == 0)) {
        size_t n_bonds = resp.diag_strand_pts.size() / 6;
        size_t n_pts = n_bonds * 2;
        auto strand_obj = Bifrost::createObject();

        auto sp_arr = Amino::newMutablePtr<Amino::Array<float3>>();
        sp_arr->resize(n_pts);
        std::memcpy(sp_arr->data(), resp.diag_strand_pts.data(), n_pts * sizeof(float3));

        auto so_arr = Amino::newMutablePtr<Amino::Array<Index>>();
        so_arr->resize(n_bonds + 1);
        for (size_t b = 0; b <= n_bonds; ++b) (*so_arr)[b] = static_cast<Index>(b * 2);

        Bifrost::Geometry::populateStrand(
            Amino::Ptr<Amino::Array<float3>>(std::move(sp_arr)),
            Amino::Ptr<Amino::Array<Index>>(std::move(so_arr)),
            *strand_obj);

        auto sz_arr = Amino::newMutablePtr<Amino::Array<float>>();
        sz_arr->resize(n_pts, 0.35f);
        set_point_prop_f(*strand_obj, "point_size", std::move(sz_arr));

        auto sc_arr = Amino::newMutablePtr<Amino::Array<float3>>();
        sc_arr->resize(n_pts);
        float inv_max = 1.0f / std::max(diag_scale_max, 1e-6f);
        for (size_t b = 0; b < n_bonds; ++b) {
            float v = (b < resp.diag_strand_vals.size()) ? resp.diag_strand_vals[b] : 0.0f;
            // Bright cyan-green at rest (0.25) ramping to yellow/red under tension so intact bonds are clearly visible on frame 1!
            float t = std::max(0.25f, v * inv_max);
            float3 col = heatmap_rgb(t);
            (*sc_arr)[b * 2 + 0] = col;
            (*sc_arr)[b * 2 + 1] = col;
        }
        set_point_prop_f3(*strand_obj, "nedo_diag_color", std::move(sc_arr));
        stamp_scalar_metrics(*strand_obj);
        diagnostic_geo->push_back(Amino::Ptr<Bifrost::Object>(std::move(strand_obj)));
    }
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

void nedo_prepare_influence_sources(
    const Amino::Array<Amino::Ptr<Bifrost::Object>>& sources,
    const Amino::Array<Amino::Ptr<Bifrost::Object>>& influences,
    float frame,
    const Bifrost::Object& settings,
    Amino::MutablePtr<Amino::Array<Amino::Ptr<Bifrost::Object>>>& out_sources
) {
    out_sources = Amino::newMutablePtr<Amino::Array<Amino::Ptr<Bifrost::Object>>>();
    out_sources->reserve(sources.size());

    int start_frame = get_int_alt(settings, "start_frame", "master_start_frame", 1);
    bool at_start = (frame <= static_cast<float>(start_frame) + 1e-4f);
    if (at_start) {
        std::lock_guard<std::mutex> lk(prev_state_cache().mu);
        prev_state_cache().entries.clear();
        prev_state_cache().last_frame = -1e9f;
    }

    // Zero-overhead passthrough when no influences are connected
    if (influences.empty()) {
        for (size_t i = 0; i < sources.size(); ++i) {
            out_sources->push_back(sources[i]);
        }
        return;
    }

    float s_scale = get_float(settings, "scene_units_in_meters", 0.01f);
    if (s_scale <= 0.0f) s_scale = 0.01f;

    std::lock_guard<std::mutex> lk(prev_state_cache().mu);
    for (size_t si = 0; si < sources.size(); ++si) {
        const auto& src_obj = sources[si];
        if (!src_obj) {
            out_sources->push_back(src_obj);
            continue;
        }
        auto meshes = unwrap_geometries(src_obj);
        if (meshes.empty()) {
            out_sources->push_back(src_obj);
            continue;
        }
        auto new_geo_arr = Amino::newMutablePtr<Amino::Array<Amino::Ptr<Bifrost::Object>>>();
        new_geo_arr->reserve(meshes.size());

        for (size_t mi = 0; mi < meshes.size(); ++mi) {
            const auto& m = meshes[mi];
            auto rest_pos = Bifrost::Geometry::getDataGeoPropValues<float3>(*m, Bifrost::Geometry::sPointPosition);
            if (!rest_pos || rest_pos->empty()) {
                new_geo_arr->push_back(m);
                continue;
            }
            size_t n_pts = rest_pos->size();
            auto live_pos = Amino::newMutablePtr<Amino::Array<float3>>();
            auto live_vel = Amino::newMutablePtr<Amino::Array<float3>>();
            live_pos->resize(n_pts);
            live_vel->resize(n_pts, float3{0.0f, 0.0f, 0.0f});

            auto it = prev_state_cache().entries.find(make_prev_state_key(si, mi, n_pts));
            if (!at_start && it != prev_state_cache().entries.end() && it->second.pos.size() == n_pts * 3) {
                std::memcpy(live_pos->data(), it->second.pos.data(), n_pts * sizeof(float3));
                if (it->second.vel.size() == n_pts * 3) {
                    // Convert Maya scene units/s (cm/s) -> SI m/s so Bifrost influences (wind/drag/modulate) match solver units
                    for (size_t p = 0; p < n_pts; ++p) {
                        (*live_vel)[p] = float3{
                            it->second.vel[p * 3 + 0] * s_scale,
                            it->second.vel[p * 3 + 1] * s_scale,
                            it->second.vel[p * 3 + 2] * s_scale
                        };
                    }
                }
            } else {
                std::memcpy(live_pos->data(), rest_pos->data(), n_pts * sizeof(float3));
            }

            // Clone mesh header (copy-on-write) and attach live pos/vel WITHOUT touching original point_position
            Amino::Ptr<Bifrost::Object> m_ref = m;
            auto m_mut = m_ref.toMutable();
            m_mut->setProperty(sv("nedo_live_position"), Amino::Ptr<Amino::Array<float3>>(std::move(live_pos)));
            m_mut->setProperty(sv("nedo_live_velocity"), Amino::Ptr<Amino::Array<float3>>(std::move(live_vel)));
            new_geo_arr->push_back(Amino::Ptr<Bifrost::Object>(std::move(m_mut)));
        }

        Amino::Ptr<Bifrost::Object> s_ref = src_obj;
        auto s_mut = s_ref.toMutable();
        s_mut->setProperty(sv("geometry"), Amino::Ptr<Amino::Array<Amino::Ptr<Bifrost::Object>>>(std::move(new_geo_arr)));
        out_sources->push_back(Amino::Ptr<Bifrost::Object>(std::move(s_mut)));
    }
}

} // namespace Internal
} // namespace NeDO
} // namespace Simulation
