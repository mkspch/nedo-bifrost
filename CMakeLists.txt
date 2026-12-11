cmake_minimum_required(VERSION 3.20)

# Parameterized Maya / Bifrost SDK location (defaults to Maya 2027 / Bifrost 3.1.0.8)
if(NOT BIFROST_LOCATION)
    if(DEFINED ENV{BIFROST_LOCATION})
        set(BIFROST_LOCATION "$ENV{BIFROST_LOCATION}")
    else()
        set(BIFROST_LOCATION "C:/Program Files/Autodesk/Bifrost/Maya2027/3.1.0.8/bifrost")
    endif()
endif()

project(NeDOBifrost VERSION 1.0.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

include("${BIFROST_LOCATION}/sdk/cmake/setup.cmake")
find_package(Bifrost REQUIRED SDK)

add_library(nedo_amino_ops SHARED
    src/cpp/nedo_ipc_client.cpp
    src/cpp/nedo_amino_ops.cpp
)

target_compile_definitions(nedo_amino_ops PRIVATE
    NEDO_OPS_BUILD_DLL
    NOMINMAX
    WIN32_LEAN_AND_MEAN
)

target_include_directories(nedo_amino_ops PRIVATE
    "${CMAKE_CURRENT_SOURCE_DIR}/src/cpp"
)

target_link_libraries(nedo_amino_ops
    PUBLIC
        Amino::Cpp
        Bifrost::Object
    PRIVATE
        Amino::Core
        Bifrost::Math
        Bifrost::Geometry
)

# Output DLL directly into pack/bin/
set_target_properties(nedo_amino_ops PROPERTIES
    RUNTIME_OUTPUT_DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}/pack/bin"
    RUNTIME_OUTPUT_DIRECTORY_RELEASE "${CMAKE_CURRENT_SOURCE_DIR}/pack/bin"
    RUNTIME_OUTPUT_DIRECTORY_DEBUG "${CMAKE_CURRENT_SOURCE_DIR}/pack/bin"
)

# Auto-generate Bifrost JSON metadata for the C++ operator into pack/json/NeDO_Internal/
bifrost_header_parser(
    nedo_amino_ops_json
    "json/NeDO_Internal"
    HEADER_FILES "${CMAKE_CURRENT_SOURCE_DIR}/src/cpp/nedo_amino_ops.h"
)

add_custom_command(TARGET nedo_amino_ops_json POST_BUILD
    COMMAND ${CMAKE_COMMAND} -E make_directory "${CMAKE_CURRENT_SOURCE_DIR}/pack/json/NeDO_Internal"
    COMMAND ${CMAKE_COMMAND} -E copy_directory
        "${CMAKE_CURRENT_BINARY_DIR}/json/NeDO_Internal"
        "${CMAKE_CURRENT_SOURCE_DIR}/pack/json/NeDO_Internal"
    COMMENT "Copying generated Amino operator JSON into pack/json/NeDO_Internal"
)
