#pragma once

#include "nedo_protocol.h"
#include <cstdint>
#include <mutex>
#include <string>
#include <vector>

#include <windows.h>

namespace NeDO {
namespace IPC {

struct BinaryBlob {
    std::string name;
    std::string dtype; // "float32", "int32"
    std::vector<int64_t> shape;
    const void* data = nullptr;
    size_t nbytes = 0;
};

struct StepResponse {
    bool ok = false;
    std::string error;
    std::string out_json;
    std::vector<float> positions;   // flat x,y,z ...
    std::vector<float> velocities;  // flat vx,vy,vz ...
    bool has_topology = false;
    std::vector<int32_t> faces;     // flat i0,i1,i2 ... (only populated when dynamic tearing is active)
    std::vector<size_t> cloth_counts;
    std::vector<size_t> cloth_face_counts;
    bool has_tet_surface = false;
    std::vector<int32_t> tet_faces; // flat i0,i1,i2 ... (only populated when surface_only_output is active)
    std::vector<size_t> tet_counts;
    std::vector<size_t> tet_face_counts;
    std::vector<float> diag_values;      // optional per-vertex diagnostic scalar
    std::vector<float> diag_strand_pts;  // optional live bond strand endpoints (2*B*3 floats)
    std::vector<float> diag_strand_vals; // optional live bond tension per strand (B floats)
    float step_time_ms = 0.0f;
    bool cached_hit = false;
};

struct TetResponse {
    bool ok = false;
    std::string error;
    std::vector<float> positions;       // flat x,y,z ...
    std::vector<int32_t> faces;         // flat i0,i1,i2 ...
    std::vector<int32_t> tet_indices;   // flat a,b,c,d ...
    float elapsed_ms = 0.0f;
};

class IpcClient {
public:
    static IpcClient& instance();

    bool ensure_connected(std::string& err_out);
    bool init_session(
        uint64_t session_id,
        const std::string& meta_json,
        const std::vector<BinaryBlob>& blobs,
        std::string& err_out);
    StepResponse step_frame(
        uint64_t session_id,
        const std::string& meta_json,
        const std::vector<BinaryBlob>& blobs);
    TetResponse tetrahedralize(
        const std::string& meta_json,
        const std::vector<BinaryBlob>& blobs);
    void shutdown();

private:
    IpcClient();
    ~IpcClient();
    IpcClient(const IpcClient&) = delete;
    IpcClient& operator=(const IpcClient&) = delete;

    bool spawn_worker(std::string& err_out);
    bool connect_pipe(int timeout_ms, std::string& err_out);
    bool ensure_shm(size_t required_bytes, std::string& err_out);
    bool send_and_recv(const RequestHeader& req, ResponseHeader& resp, std::string& err_out);
    std::wstring get_pack_root() const;

    std::mutex mu_;
    HANDLE pipe_ = INVALID_HANDLE_VALUE;
    HANDLE shm_handle_ = nullptr;
    void* shm_view_ = nullptr;
    size_t shm_size_ = 0;
    PROCESS_INFORMATION worker_proc_{};
    bool has_worker_proc_ = false;
    std::wstring pipe_name_;
    std::wstring shm_name_;
};

} // namespace IPC
} // namespace NeDO
