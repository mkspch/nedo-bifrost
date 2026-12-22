#pragma once

#include "nedo_export.h"

#include <Amino/Core/Array.h>
#include <Amino/Core/Ptr.h>
#include <Amino/Core/String.h>
#include <Amino/Cpp/Annotate.h>
#include <Bifrost/Math/Types.h>
#include <Bifrost/Object/Object.h>

namespace Simulation {
namespace NeDO {
namespace Internal {

/// \brief Executes one NeDO GPU physics frame via the persistent portable Python/CUDA worker.
NEDO_OPS_DECL
void nedo_solve_step(
    Amino::Array<Amino::Ptr<Bifrost::Object>> const& sources,
    Amino::Array<Amino::Ptr<Bifrost::Object>> const& colliders,
    Amino::Array<Amino::Ptr<Bifrost::Object>> const& constraints,
    Bifrost::Object const& settings,
    float frame AMINO_ANNOTATE("Amino::Port value=1.0f"),
    float fps   AMINO_ANNOTATE("Amino::Port value=24.0f"),
    Amino::MutablePtr<Amino::Array<Amino::Ptr<Bifrost::Object>>>& cloth_mesh,
    Amino::MutablePtr<Amino::Array<Amino::Ptr<Bifrost::Object>>>& tet_mesh,
    Amino::MutablePtr<Amino::Array<Amino::Ptr<Bifrost::Object>>>& diagnostic_geo,
    Amino::MutablePtr<Amino::Array<Amino::Ptr<Bifrost::Object>>>& strand_geo
) AMINO_ANNOTATE("Amino::Node");

/// \brief Tetrahedralizes a polygon surface mesh into volumetric tet arrays for Geometry::Mesh::construct_mesh.
NEDO_OPS_DECL
void nedo_tetrahedralize_mesh(
    Bifrost::Object const& mesh,
    bool use_voxel_cage       AMINO_ANNOTATE("Amino::Port value=false"),
    float edge_length_factor  AMINO_ANNOTATE("Amino::Port value=0.05f"),
    float envelope_epsilon    AMINO_ANNOTATE("Amino::Port value=0.001f"),
    bool optimize             AMINO_ANNOTATE("Amino::Port value=true"),
    float voxel_size          AMINO_ANNOTATE("Amino::Port value=0.0f"),
    Amino::MutablePtr<Amino::Array<Bifrost::Math::float3>>& point_position,
    Amino::MutablePtr<Amino::Array<uint32_t>>& face_offset,
    Amino::MutablePtr<Amino::Array<uint32_t>>& face_vertex,
    Amino::MutablePtr<Amino::Array<int32_t>>& tet_indices
) AMINO_ANNOTATE("Amino::Node");

/// \brief Attaches live previous-frame simulated positions & velocities onto source meshes for live modulate_influence.
NEDO_OPS_DECL
void nedo_prepare_influence_sources(
    Amino::Array<Amino::Ptr<Bifrost::Object>> const& sources,
    Amino::Array<Amino::Ptr<Bifrost::Object>> const& influences,
    float frame AMINO_ANNOTATE("Amino::Port value=1.0f"),
    Bifrost::Object const& settings,
    Amino::MutablePtr<Amino::Array<Amino::Ptr<Bifrost::Object>>>& out_sources
) AMINO_ANNOTATE("Amino::Node");

} // namespace Internal
} // namespace NeDO
} // namespace Simulation
