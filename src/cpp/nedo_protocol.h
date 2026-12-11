#pragma once
#include <cstdint>

namespace NeDO {
namespace IPC {

static constexpr uint32_t kProtocolMagic   = 0x4E45444F; // 'NEDO'
static constexpr uint32_t kProtocolVersion = 1;

enum CommandType : uint32_t {
    CMD_PING            = 1,
    CMD_INIT_SESSION    = 2,
    CMD_STEP_FRAME      = 3,
    CMD_RESET_SESSION   = 4,
    CMD_DESTROY_SESSION = 5,
    CMD_SHUTDOWN        = 6,
    CMD_TETRAHEDRALIZE  = 7,
};

enum StatusCode : uint32_t {
    STATUS_OK           = 0,
    STATUS_ERR_GENERIC  = 1,
    STATUS_ERR_NO_SESS  = 2,
    STATUS_ERR_BAD_DATA = 3,
    STATUS_ERR_CUDA     = 4,
};

#pragma pack(push, 1)

struct RequestHeader {
    uint32_t magic;
    uint32_t version;
    uint32_t command;
    uint32_t flags;
    uint64_t session_id;
    uint64_t shm_size;
    uint64_t json_size;   // UTF-8 metadata JSON at offset 0 of shared memory
    uint64_t bin_offset;  // Offset of tightly packed binary arrays in shared memory
    uint64_t bin_size;    // Byte size of binary payload in shared memory
};

struct ResponseHeader {
    uint32_t magic;
    uint32_t version;
    uint32_t status;
    uint32_t flags;
    uint64_t out_json_size; // UTF-8 response JSON at offset 0 of shared memory
    uint64_t out_bin_offset;
    uint64_t out_bin_size;
    float    step_time_ms;
    uint32_t cached_hit;
};

#pragma pack(pop)

} // namespace IPC
} // namespace NeDO
