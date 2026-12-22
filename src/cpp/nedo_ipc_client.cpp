#include "nedo_ipc_client.h"

#include <algorithm>
#include <cstring>
#include <sstream>

namespace NeDO {
namespace IPC {

namespace {

constexpr size_t kMinShmBytes = 64ULL * 1024ULL * 1024ULL; // 64 MB default

std::wstring get_env_w(const wchar_t* name) {
    DWORD len = GetEnvironmentVariableW(name, nullptr, 0);
    if (len == 0) return {};
    std::wstring buf(len - 1, L'\0');
    GetEnvironmentVariableW(name, &buf[0], len);
    return buf;
}

SHORT poll_escape_state() {
    using GetAsyncKeyStateFn = SHORT(WINAPI*)(int);
    static GetAsyncKeyStateFn fn = []() -> GetAsyncKeyStateFn {
        HMODULE u32 = GetModuleHandleW(L"user32.dll");
        if (!u32) u32 = LoadLibraryW(L"user32.dll");
        return u32 ? reinterpret_cast<GetAsyncKeyStateFn>(GetProcAddress(u32, "GetAsyncKeyState")) : nullptr;
    }();
    return fn ? fn(VK_ESCAPE) : 0;
}

bool read_exact_interruptible(HANDLE h, void* dst, size_t nbytes, bool& aborted_out) {
    aborted_out = false;
    auto* p = static_cast<uint8_t*>(dst);
    size_t got_total = 0;
    ULONGLONG wait_start = GetTickCount64();
    // Clear any stale latched bit (0x0001) from before this frame started
    (void)poll_escape_state();
    while (got_total < nbytes) {
        DWORD avail = 0;
        if (!PeekNamedPipe(h, nullptr, 0, nullptr, &avail, nullptr)) {
            return false;
        }
        if (avail == 0) {
            ULONGLONG now = GetTickCount64();
            // Bit 0x8000 = currently held, bit 0x0001 = tapped since last poll (matches Bifrost's Esc cancel!)
            if ((poll_escape_state() & 0x8001) != 0) {
                aborted_out = true;
                return false;
            }
            if (now - wait_start >= 30000) {
                aborted_out = true;
                return false;
            }
            Sleep(1);
            continue;
        }
        DWORD to_read = static_cast<DWORD>(std::min<size_t>(nbytes - got_total, avail));
        DWORD got = 0;
        if (!ReadFile(h, p + got_total, to_read, &got, nullptr) || got == 0) {
            return false;
        }
        got_total += got;
    }
    return true;
}

bool write_exact(HANDLE h, const void* src, size_t nbytes) {
    const auto* p = static_cast<const uint8_t*>(src);
    size_t put_total = 0;
    while (put_total < nbytes) {
        DWORD put = 0;
        if (!WriteFile(h, p + put_total, static_cast<DWORD>(nbytes - put_total), &put, nullptr)) {
            return false;
        }
        put_total += put;
    }
    return true;
}

std::string build_array_descriptors_json(const std::vector<BinaryBlob>& blobs, size_t& total_bin_bytes) {
    std::ostringstream oss;
    oss << "[";
    size_t offset = 0;
    for (size_t i = 0; i < blobs.size(); ++i) {
        const auto& b = blobs[i];
        offset = (offset + 15) & ~size_t(15); // 16-byte align each array
        if (i > 0) oss << ",";
        oss << "{\"name\":\"" << b.name << "\",\"dtype\":\"" << b.dtype << "\",\"shape\":[";
        for (size_t d = 0; d < b.shape.size(); ++d) {
            if (d > 0) oss << ",";
            oss << b.shape[d];
        }
        oss << "],\"offset\":" << offset << ",\"nbytes\":" << b.nbytes << "}";
        offset += b.nbytes;
    }
    oss << "]";
    total_bin_bytes = offset;
    return oss.str();
}

// Inject `"arrays":[...]` into a JSON object string `{...}`
std::string inject_arrays_json(const std::string& meta_json, const std::string& arrays_json) {
    size_t pos = meta_json.rfind('}');
    if (pos == std::string::npos) return meta_json;
    std::string prefix = meta_json.substr(0, pos);
    bool has_fields = prefix.find(':') != std::string::npos;
    return prefix + (has_fields ? "," : "") + "\"arrays\":" + arrays_json + "}";
}

} // namespace

static size_t parse_json_size_field(const std::string& js, const char* key);
static std::vector<size_t> parse_json_size_array(const std::string& js, const char* key);

IpcClient& IpcClient::instance() {
    static IpcClient inst;
    return inst;
}

IpcClient::IpcClient() {
    DWORD pid = GetCurrentProcessId();
    std::wstring ext_pipe = get_env_w(L"NEDO_DAEMON_PIPE");
    std::wstring ext_shm  = get_env_w(L"NEDO_DAEMON_SHM");
    pipe_name_ = ext_pipe.empty() ? (L"\\\\.\\pipe\\nedo_bifrost_" + std::to_wstring(pid)) : ext_pipe;
    shm_name_  = ext_shm.empty()  ? (L"Local\\nedo_bifrost_shm_" + std::to_wstring(pid)) : ext_shm;
}

IpcClient::~IpcClient() {
    shutdown();
}

std::wstring IpcClient::get_pack_root() const {
    HMODULE hmod = nullptr;
    if (!GetModuleHandleExW(
            GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT,
            reinterpret_cast<LPCWSTR>(&IpcClient::instance),
            &hmod)) {
        return L".";
    }
    wchar_t path[MAX_PATH * 4]{};
    DWORD len = GetModuleFileNameW(hmod, path, MAX_PATH * 4);
    std::wstring full(path, len);
    // DLL is at <pack>/bin/nedo_amino_ops.dll -> strip \bin\nedo_amino_ops.dll
    for (int i = 0; i < 2; ++i) {
        size_t sep = full.find_last_of(L"\\/");
        if (sep != std::wstring::npos) full = full.substr(0, sep);
    }
    return full;
}

bool IpcClient::ensure_shm(size_t required_bytes, std::string& err_out) {
    size_t target = std::max(kMinShmBytes, ((required_bytes + 0xFFFFF) & ~size_t(0xFFFFF)));
    if (shm_view_ && shm_size_ >= target) {
        return true;
    }
    if (shm_view_) {
        UnmapViewOfFile(shm_view_);
        shm_view_ = nullptr;
    }
    if (shm_handle_) {
        CloseHandle(shm_handle_);
        shm_handle_ = nullptr;
    }
    DWORD hi = static_cast<DWORD>((target >> 32) & 0xFFFFFFFFULL);
    DWORD lo = static_cast<DWORD>(target & 0xFFFFFFFFULL);
    shm_handle_ = CreateFileMappingW(INVALID_HANDLE_VALUE, nullptr, PAGE_READWRITE, hi, lo, shm_name_.c_str());
    if (!shm_handle_) {
        err_out = "CreateFileMappingW failed: err=" + std::to_string(GetLastError());
        return false;
    }
    shm_view_ = MapViewOfFile(shm_handle_, FILE_MAP_ALL_ACCESS, 0, 0, target);
    if (!shm_view_) {
        err_out = "MapViewOfFile failed: err=" + std::to_string(GetLastError());
        CloseHandle(shm_handle_);
        shm_handle_ = nullptr;
        return false;
    }
    shm_size_ = target;
    return true;
}

bool IpcClient::spawn_worker(std::string& err_out) {
    std::wstring pack_root = get_pack_root();
    std::wstring py_exe = get_env_w(L"NEDO_PYTHON_EXE");
    if (py_exe.empty()) {
        py_exe = pack_root + L"\\runtime\\python\\python.exe";
    }
    std::wstring worker_script = get_env_w(L"NEDO_WORKER_SCRIPT");
    if (worker_script.empty()) {
        // Support both distributed pack/runtime/worker and repo src/worker
        std::wstring dist_worker = pack_root + L"\\runtime\\worker\\nedo_worker.py";
        if (GetFileAttributesW(dist_worker.c_str()) != INVALID_FILE_ATTRIBUTES) {
            worker_script = dist_worker;
        } else {
            // Repo root is parent of pack/
            size_t sep = pack_root.find_last_of(L"\\/");
            std::wstring repo_root = (sep != std::wstring::npos) ? pack_root.substr(0, sep) : pack_root;
            worker_script = repo_root + L"\\src\\worker\\nedo_worker.py";
        }
    }

    // Derive PYTHONPATH so `worker` package imports cleanly
    size_t sep = worker_script.find_last_of(L"\\/");
    std::wstring worker_dir = (sep != std::wstring::npos) ? worker_script.substr(0, sep) : L".";
    size_t sep2 = worker_dir.find_last_of(L"\\/");
    std::wstring py_path_root = (sep2 != std::wstring::npos) ? worker_dir.substr(0, sep2) : worker_dir;

    SetEnvironmentVariableW(L"PYTHONPATH", py_path_root.c_str());
    std::wstring warp_cache = pack_root + L"\\runtime\\.warp_cache";
    SetEnvironmentVariableW(L"WARP_CACHE_PATH", warp_cache.c_str());

    std::wstring cmd = L"\"" + py_exe + L"\" -m worker.nedo_worker --pipe \"" + pipe_name_ +
                       L"\" --shm \"" + shm_name_ + L"\" --parent-pid " + std::to_wstring(GetCurrentProcessId());

    STARTUPINFOW si{};
    si.cb = sizeof(si);
    si.dwFlags = STARTF_USESHOWWINDOW;
    si.wShowWindow = SW_HIDE;

    std::vector<wchar_t> cmd_buf(cmd.begin(), cmd.end());
    cmd_buf.push_back(L'\0');

    BOOL ok = CreateProcessW(
        nullptr,
        cmd_buf.data(),
        nullptr,
        nullptr,
        FALSE,
        CREATE_NO_WINDOW,
        nullptr,
        py_path_root.c_str(),
        &si,
        &worker_proc_);
    if (!ok) {
        err_out = "CreateProcessW failed for portable Python worker: err=" + std::to_string(GetLastError());
        return false;
    }
    has_worker_proc_ = true;
    return true;
}

bool IpcClient::connect_pipe(int timeout_ms, std::string& err_out) {
    ULONGLONG start = GetTickCount64();
    while (static_cast<int>(GetTickCount64() - start) < timeout_ms) {
        HANDLE h = CreateFileW(
            pipe_name_.c_str(),
            GENERIC_READ | GENERIC_WRITE,
            0,
            nullptr,
            OPEN_EXISTING,
            0,
            nullptr);
        if (h != INVALID_HANDLE_VALUE) {
            pipe_ = h;
            return true;
        }
        DWORD err = GetLastError();
        if (err == ERROR_PIPE_BUSY) {
            WaitNamedPipeW(pipe_name_.c_str(), 100);
        } else {
            Sleep(100);
        }
    }
    err_out = "Timed out connecting to NeDO worker pipe";
    return false;
}

bool IpcClient::ensure_connected(std::string& err_out) {
    if (pipe_ != INVALID_HANDLE_VALUE) {
        return true;
    }
    // First try attaching to an already-running daemon (e.g. NEDO_DAEMON_PIPE)
    if (connect_pipe(200, err_out)) {
        return true;
    }
    // Auto-spawn portable Python GPU worker
    if (!spawn_worker(err_out)) {
        return false;
    }
    // PyTorch + Warp import can take ~3-8s on cold start
    return connect_pipe(30000, err_out);
}

bool IpcClient::send_and_recv(const RequestHeader& req, ResponseHeader& resp, std::string& err_out) {
    if (!write_exact(pipe_, &req, sizeof(req))) {
        CloseHandle(pipe_);
        pipe_ = INVALID_HANDLE_VALUE;
        err_out = "Pipe write failed";
        return false;
    }
    bool aborted = false;
    if (!read_exact_interruptible(pipe_, &resp, sizeof(resp), aborted)) {
        CloseHandle(pipe_);
        pipe_ = INVALID_HANDLE_VALUE;
        if (aborted) {
            if (has_worker_proc_) {
                TerminateProcess(worker_proc_.hProcess, 1);
                CloseHandle(worker_proc_.hProcess);
                CloseHandle(worker_proc_.hThread);
                has_worker_proc_ = false;
            }
            err_out = "Simulation step aborted (Escape held or 60s timeout); worker restarted cleanly";
        } else {
            err_out = "Pipe read failed";
        }
        return false;
    }
    if (resp.magic != kProtocolMagic || resp.version != kProtocolVersion) {
        err_out = "Invalid IPC response header";
        return false;
    }
    return true;
}

bool IpcClient::init_session(
    uint64_t session_id,
    const std::string& meta_json,
    const std::vector<BinaryBlob>& blobs,
    std::string& err_out) {
    std::lock_guard<std::mutex> lock(mu_);
    if (!ensure_connected(err_out)) return false;

    size_t bin_bytes = 0;
    std::string arrays_json = build_array_descriptors_json(blobs, bin_bytes);
    std::string full_json = inject_arrays_json(meta_json, arrays_json);

    size_t bin_offset = (full_json.size() + 63) & ~size_t(63);
    size_t needed = bin_offset + bin_bytes + 4096;
    if (!ensure_shm(needed, err_out)) return false;

    auto* base = static_cast<uint8_t*>(shm_view_);
    std::memcpy(base, full_json.data(), full_json.size());
    size_t cur_off = 0;
    for (const auto& b : blobs) {
        cur_off = (cur_off + 15) & ~size_t(15);
        if (b.nbytes > 0 && b.data != nullptr) {
            std::memcpy(base + bin_offset + cur_off, b.data, b.nbytes);
        }
        cur_off += b.nbytes;
    }

    RequestHeader req{};
    req.magic      = kProtocolMagic;
    req.version    = kProtocolVersion;
    req.command    = CMD_INIT_SESSION;
    req.session_id = session_id;
    req.shm_size   = shm_size_;
    req.json_size  = full_json.size();
    req.bin_offset = bin_offset;
    req.bin_size   = bin_bytes;

    ResponseHeader resp{};
    if (!send_and_recv(req, resp, err_out)) {
        // Worker may have been restarted externally (e.g. NeDO -> Restart GPU Worker): reconnect & retry once
        if (!ensure_connected(err_out)) return false;
        if (!ensure_shm(needed, err_out)) return false;
        base = static_cast<uint8_t*>(shm_view_);
        std::memcpy(base, full_json.data(), full_json.size());
        cur_off = 0;
        for (const auto& b : blobs) {
            cur_off = (cur_off + 15) & ~size_t(15);
            if (b.nbytes > 0 && b.data != nullptr) {
                std::memcpy(base + bin_offset + cur_off, b.data, b.nbytes);
            }
            cur_off += b.nbytes;
        }
        req.shm_size = shm_size_;
        if (!send_and_recv(req, resp, err_out)) return false;
    }
    if (resp.status != STATUS_OK) {
        if (resp.out_json_size > 0 && resp.out_json_size <= shm_size_) {
            err_out.assign(reinterpret_cast<const char*>(shm_view_), resp.out_json_size);
        } else {
            err_out = "Worker INIT_SESSION failed with status " + std::to_string(resp.status);
        }
        return false;
    }
    return true;
}

StepResponse IpcClient::step_frame(
    uint64_t session_id,
    const std::string& meta_json,
    const std::vector<BinaryBlob>& blobs) {
    StepResponse out;
    std::lock_guard<std::mutex> lock(mu_);
    if (!ensure_connected(out.error)) return out;

    size_t bin_bytes = 0;
    std::string arrays_json = build_array_descriptors_json(blobs, bin_bytes);
    std::string full_json = inject_arrays_json(meta_json, arrays_json);

    size_t bin_offset = (full_json.size() + 63) & ~size_t(63);
    // Reserve ample room for both request and response buffers
    size_t needed = std::max(bin_offset + bin_bytes + 4096, kMinShmBytes);
    if (!ensure_shm(needed, out.error)) return out;

    auto* base = static_cast<uint8_t*>(shm_view_);
    std::memcpy(base, full_json.data(), full_json.size());
    size_t cur_off = 0;
    for (const auto& b : blobs) {
        cur_off = (cur_off + 15) & ~size_t(15);
        if (b.nbytes > 0 && b.data != nullptr) {
            std::memcpy(base + bin_offset + cur_off, b.data, b.nbytes);
        }
        cur_off += b.nbytes;
    }

    RequestHeader req{};
    req.magic      = kProtocolMagic;
    req.version    = kProtocolVersion;
    req.command    = CMD_STEP_FRAME;
    req.session_id = session_id;
    req.shm_size   = shm_size_;
    req.json_size  = full_json.size();
    req.bin_offset = bin_offset;
    req.bin_size   = bin_bytes;

    ResponseHeader resp{};
    if (!send_and_recv(req, resp, out.error)) return out;
    if (resp.status != STATUS_OK) {
        if (resp.out_json_size > 0 && resp.out_json_size <= shm_size_) {
            out.error.assign(reinterpret_cast<const char*>(shm_view_), resp.out_json_size);
        } else {
            out.error = "Worker STEP_FRAME failed with status " + std::to_string(resp.status);
        }
        return out;
    }

    if (resp.out_json_size > 0 && resp.out_json_size <= shm_size_) {
        out.out_json.assign(reinterpret_cast<const char*>(shm_view_), resp.out_json_size);
    }
    size_t pos_nbytes = parse_json_size_field(out.out_json, "pos_nbytes");
    size_t vel_nbytes = parse_json_size_field(out.out_json, "vel_nbytes");
    size_t faces_nbytes = parse_json_size_field(out.out_json, "faces_nbytes");
    size_t tet_faces_nbytes = parse_json_size_field(out.out_json, "tet_faces_nbytes");
    size_t diag_nbytes = parse_json_size_field(out.out_json, "diag_nbytes");
    size_t sp_nbytes = parse_json_size_field(out.out_json, "strand_pts_nbytes");
    size_t sv_nbytes = parse_json_size_field(out.out_json, "strand_vals_nbytes");
    if (pos_nbytes == 0 && vel_nbytes == 0) {
        pos_nbytes = resp.out_bin_size / 2;
        vel_nbytes = resp.out_bin_size / 2;
    }
    out.positions.resize(pos_nbytes / sizeof(float));
    out.velocities.resize(vel_nbytes / sizeof(float));
    if (resp.out_bin_offset + pos_nbytes + vel_nbytes + faces_nbytes + tet_faces_nbytes + diag_nbytes + sp_nbytes + sv_nbytes <= shm_size_) {
        if (pos_nbytes > 0) {
            std::memcpy(out.positions.data(), base + resp.out_bin_offset, pos_nbytes);
        }
        if (vel_nbytes > 0) {
            std::memcpy(out.velocities.data(), base + resp.out_bin_offset + pos_nbytes, vel_nbytes);
        }
        if (faces_nbytes > 0) {
            out.has_topology = true;
            out.faces.resize(faces_nbytes / sizeof(int32_t));
            std::memcpy(out.faces.data(), base + resp.out_bin_offset + pos_nbytes + vel_nbytes, faces_nbytes);
            out.cloth_counts = parse_json_size_array(out.out_json, "cloth_counts");
            out.cloth_face_counts = parse_json_size_array(out.out_json, "cloth_face_counts");
        }
        if (tet_faces_nbytes > 0) {
            out.has_tet_surface = true;
            out.tet_faces.resize(tet_faces_nbytes / sizeof(int32_t));
            std::memcpy(out.tet_faces.data(), base + resp.out_bin_offset + pos_nbytes + vel_nbytes + faces_nbytes, tet_faces_nbytes);
            out.tet_counts = parse_json_size_array(out.out_json, "tet_counts");
            out.tet_face_counts = parse_json_size_array(out.out_json, "tet_face_counts");
        }
        if (diag_nbytes > 0) {
            out.diag_values.resize(diag_nbytes / sizeof(float));
            std::memcpy(out.diag_values.data(), base + resp.out_bin_offset + pos_nbytes + vel_nbytes + faces_nbytes + tet_faces_nbytes, diag_nbytes);
        }
        if (sp_nbytes > 0) {
            out.diag_strand_pts.resize(sp_nbytes / sizeof(float));
            std::memcpy(out.diag_strand_pts.data(), base + resp.out_bin_offset + pos_nbytes + vel_nbytes + faces_nbytes + tet_faces_nbytes + diag_nbytes, sp_nbytes);
        }
        if (sv_nbytes > 0) {
            out.diag_strand_vals.resize(sv_nbytes / sizeof(float));
            std::memcpy(out.diag_strand_vals.data(), base + resp.out_bin_offset + pos_nbytes + vel_nbytes + faces_nbytes + tet_faces_nbytes + diag_nbytes + sp_nbytes, sv_nbytes);
        }
    }
    out.step_time_ms = resp.step_time_ms;
    out.cached_hit = (resp.cached_hit != 0);
    out.ok = true;
    return out;
}

static size_t parse_json_size_field(const std::string& js, const char* key) {
    std::string pat = std::string("\"") + key + "\":";
    size_t pos = js.find(pat);
    if (pos == std::string::npos) return 0;
    pos += pat.size();
    while (pos < js.size() && (js[pos] == ' ' || js[pos] == '\t')) ++pos;
    size_t end = pos;
    while (end < js.size() && js[end] >= '0' && js[end] <= '9') ++end;
    if (end == pos) return 0;
    return static_cast<size_t>(std::stoull(js.substr(pos, end - pos)));
}

static std::vector<size_t> parse_json_size_array(const std::string& js, const char* key) {
    std::vector<size_t> res;
    std::string pat = std::string("\"") + key + "\":";
    size_t pos = js.find(pat);
    if (pos == std::string::npos) return res;
    pos = js.find('[', pos + pat.size());
    if (pos == std::string::npos) return res;
    ++pos;
    size_t end = js.find(']', pos);
    if (end == std::string::npos) return res;
    while (pos < end) {
        while (pos < end && (js[pos] == ' ' || js[pos] == ',' || js[pos] == '\t')) ++pos;
        size_t num_start = pos;
        while (pos < end && js[pos] >= '0' && js[pos] <= '9') ++pos;
        if (pos > num_start) {
            res.push_back(static_cast<size_t>(std::stoull(js.substr(num_start, pos - num_start))));
        }
    }
    return res;
}

TetResponse IpcClient::tetrahedralize(
    const std::string& meta_json,
    const std::vector<BinaryBlob>& blobs) {
    TetResponse out;
    std::lock_guard<std::mutex> lock(mu_);
    if (!ensure_connected(out.error)) return out;

    size_t bin_bytes = 0;
    std::string arrays_json = build_array_descriptors_json(blobs, bin_bytes);
    std::string full_json = inject_arrays_json(meta_json, arrays_json);

    size_t bin_offset = (full_json.size() + 63) & ~size_t(63);
    // Reserve generous room (64 MB min) for dense tetrahedral outputs
    size_t needed = std::max(bin_offset + bin_bytes + 4096, size_t(64) * 1024 * 1024);
    if (!ensure_shm(needed, out.error)) return out;

    auto* base = static_cast<uint8_t*>(shm_view_);
    std::memcpy(base, full_json.data(), full_json.size());
    size_t cur_off = 0;
    for (const auto& b : blobs) {
        cur_off = (cur_off + 15) & ~size_t(15);
        if (b.nbytes > 0 && b.data != nullptr) {
            std::memcpy(base + bin_offset + cur_off, b.data, b.nbytes);
        }
        cur_off += b.nbytes;
    }

    RequestHeader req{};
    req.magic      = kProtocolMagic;
    req.version    = kProtocolVersion;
    req.command    = CMD_TETRAHEDRALIZE;
    req.session_id = 0;
    req.shm_size   = shm_size_;
    req.json_size  = full_json.size();
    req.bin_offset = bin_offset;
    req.bin_size   = bin_bytes;

    ResponseHeader resp{};
    if (!send_and_recv(req, resp, out.error)) return out;
    if (resp.status != STATUS_OK) {
        if (resp.out_json_size > 0 && resp.out_json_size <= shm_size_) {
            out.error.assign(reinterpret_cast<const char*>(shm_view_), resp.out_json_size);
        } else {
            out.error = "Worker TETRAHEDRALIZE failed with status " + std::to_string(resp.status);
        }
        return out;
    }

    std::string out_json;
    if (resp.out_json_size > 0 && resp.out_json_size <= shm_size_) {
        out_json.assign(reinterpret_cast<const char*>(shm_view_), resp.out_json_size);
    }
    size_t v_nbytes = parse_json_size_field(out_json, "v_nbytes");
    size_t f_nbytes = parse_json_size_field(out_json, "f_nbytes");
    size_t t_nbytes = parse_json_size_field(out_json, "t_nbytes");
    if (resp.out_bin_offset + v_nbytes + f_nbytes + t_nbytes > shm_size_) {
        out.error = "Worker TETRAHEDRALIZE output exceeds shared memory";
        return out;
    }

    out.positions.resize(v_nbytes / sizeof(float));
    out.faces.resize(f_nbytes / sizeof(int32_t));
    out.tet_indices.resize(t_nbytes / sizeof(int32_t));
    size_t p = resp.out_bin_offset;
    if (v_nbytes > 0) std::memcpy(out.positions.data(), base + p, v_nbytes);
    p += v_nbytes;
    if (f_nbytes > 0) std::memcpy(out.faces.data(), base + p, f_nbytes);
    p += f_nbytes;
    if (t_nbytes > 0) std::memcpy(out.tet_indices.data(), base + p, t_nbytes);

    out.elapsed_ms = resp.step_time_ms;
    out.ok = true;
    return out;
}

void IpcClient::shutdown() {
    std::lock_guard<std::mutex> lock(mu_);
    if (pipe_ != INVALID_HANDLE_VALUE) {
        RequestHeader req{};
        req.magic   = kProtocolMagic;
        req.version = kProtocolVersion;
        req.command = CMD_SHUTDOWN;
        ResponseHeader resp{};
        std::string ignore;
        send_and_recv(req, resp, ignore);
        CloseHandle(pipe_);
        pipe_ = INVALID_HANDLE_VALUE;
    }
    if (shm_view_) {
        UnmapViewOfFile(shm_view_);
        shm_view_ = nullptr;
    }
    if (shm_handle_) {
        CloseHandle(shm_handle_);
        shm_handle_ = nullptr;
    }
    if (has_worker_proc_) {
        WaitForSingleObject(worker_proc_.hProcess, 2000);
        CloseHandle(worker_proc_.hProcess);
        CloseHandle(worker_proc_.hThread);
        has_worker_proc_ = false;
    }
}

} // namespace IPC
} // namespace NeDO
