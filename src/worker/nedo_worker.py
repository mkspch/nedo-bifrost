"""Persistent Windows Named Pipe + Named Shared Memory NeDO GPU Worker.

Uses pure `ctypes` Win32 APIs (kernel32.dll) so zero external Windows IPC
packages are required in the portable Python distribution. Automatically exits
when the parent Maya process terminates (zero orphaned GPU processes).
"""
from __future__ import annotations

import argparse
import ctypes
from ctypes import wintypes
import json
import mmap
from pathlib import Path
import struct
import sys
import traceback

import numpy as np
import torch

from .win_compat import configure_environment, install_triton_fallback_if_needed

configure_environment(Path(__file__).resolve().parents[2] / "pack")
install_triton_fallback_if_needed()

from .session import NetworkCache, SimulationSession, build_session
from .tet_mesher import tetrahedralize_surface

# Protocol constants matching src/cpp/nedo_protocol.h
MAGIC = 0x4E45444F
VERSION = 1

CMD_PING = 1
CMD_INIT_SESSION = 2
CMD_STEP_FRAME = 3
CMD_RESET_SESSION = 4
CMD_DESTROY_SESSION = 5
CMD_SHUTDOWN = 6
CMD_TETRAHEDRALIZE = 7
CMD_SET_IMPULSE = 8

STATUS_OK = 0
STATUS_ERR_GENERIC = 1
STATUS_ERR_NO_SESS = 2
STATUS_ERR_BAD_DATA = 3
STATUS_ERR_CUDA = 4

REQ_FMT = "<IIIIQQQQQ"   # 56 bytes
RESP_FMT = "<IIIIQQQfI"  # 48 bytes
REQ_SIZE = struct.calcsize(REQ_FMT)
RESP_SIZE = struct.calcsize(RESP_FMT)

# Win32 Named Pipe constants
PIPE_ACCESS_DUPLEX = 0x00000003
PIPE_TYPE_BYTE = 0x00000000
PIPE_READMODE_BYTE = 0x00000000
PIPE_WAIT = 0x00000000
INVALID_HANDLE_VALUE = wintypes.HANDLE(-1).value
ERROR_PIPE_CONNECTED = 535
ERROR_BROKEN_PIPE = 109
SYNCHRONIZE = 0x00100000
WAIT_OBJECT_0 = 0x00000000

kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
kernel32.CreateNamedPipeW.restype = wintypes.HANDLE
kernel32.CreateNamedPipeW.argtypes = [
    wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.DWORD,
    wintypes.DWORD, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID,
]
kernel32.ConnectNamedPipe.restype = wintypes.BOOL
kernel32.ConnectNamedPipe.argtypes = [wintypes.HANDLE, wintypes.LPVOID]
kernel32.DisconnectNamedPipe.restype = wintypes.BOOL
kernel32.DisconnectNamedPipe.argtypes = [wintypes.HANDLE]
kernel32.ReadFile.restype = wintypes.BOOL
kernel32.ReadFile.argtypes = [
    wintypes.HANDLE, wintypes.LPVOID, wintypes.DWORD,
    ctypes.POINTER(wintypes.DWORD), wintypes.LPVOID,
]
kernel32.WriteFile.restype = wintypes.BOOL
kernel32.WriteFile.argtypes = [
    wintypes.HANDLE, wintypes.LPCVOID, wintypes.DWORD,
    ctypes.POINTER(wintypes.DWORD), wintypes.LPVOID,
]
kernel32.CloseHandle.restype = wintypes.BOOL
kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
kernel32.OpenProcess.restype = wintypes.HANDLE
kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
kernel32.WaitForSingleObject.restype = wintypes.DWORD
kernel32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]


def _read_exact(pipe_handle: int, nbytes: int) -> bytes | None:
    buf = ctypes.create_string_buffer(nbytes)
    read_total = 0
    while read_total < nbytes:
        got = wintypes.DWORD(0)
        ptr = ctypes.byref(buf, read_total)
        ok = kernel32.ReadFile(pipe_handle, ptr, nbytes - read_total, ctypes.byref(got), None)
        if not ok or got.value == 0:
            return None
        read_total += got.value
    return buf.raw


def _write_exact(pipe_handle: int, data: bytes) -> bool:
    view = memoryview(data)
    written_total = 0
    total = len(data)
    while written_total < total:
        put = wintypes.DWORD(0)
        chunk = view[written_total:].tobytes()
        ok = kernel32.WriteFile(pipe_handle, chunk, len(chunk), ctypes.byref(put), None)
        if not ok:
            return False
        written_total += put.value
    return True


def _unpack_arrays(shm_buf: memoryview, bin_offset: int, descriptors: list[dict]) -> dict[str, np.ndarray]:
    """Slice zero-copy NumPy views out of the shared-memory binary region."""
    arrays: dict[str, np.ndarray] = {}
    for d in descriptors:
        name = d["name"]
        dtype = np.dtype(d["dtype"])
        shape = tuple(d["shape"])
        offset = bin_offset + int(d["offset"])
        nbytes = int(d["nbytes"])
        if nbytes == 0:
            arrays[name] = np.empty(shape, dtype=dtype)
        else:
            raw = shm_buf[offset:offset + nbytes]
            arrays[name] = np.frombuffer(raw, dtype=dtype).reshape(shape).copy()
    return arrays


class WorkerServer:
    def __init__(self, pipe_name: str, shm_name: str, parent_pid: int | None = None):
        self.pipe_name = pipe_name
        self.shm_name = shm_name
        self.parent_pid = parent_pid
        self.parent_handle = (
            kernel32.OpenProcess(SYNCHRONIZE, False, parent_pid) if parent_pid else None
        )
        self.device = torch.device("cuda", 0) if torch.cuda.is_available() else torch.device("cpu")
        self.net_cache = NetworkCache(self.device)
        self.sessions: dict[int, SimulationSession] = {}
        self._shm_mmap: mmap.mmap | None = None
        self._shm_size: int = 0
        self._impulse_shm: mmap.mmap | None = None
        self._impulse_tag: str = f"Local\\nedo_bifrost_impulse_{parent_pid}" if parent_pid else ""

    def _poll_impulse_mailbox(self, sess: SimulationSession) -> None:
        """Read lock-free 64-byte Maya interactive brush mailbox if active."""
        if not self._impulse_tag:
            return
        if self._impulse_shm is None:
            try:
                self._impulse_shm = mmap.mmap(-1, 64, tagname=self._impulse_tag, access=mmap.ACCESS_WRITE)
            except Exception:
                return
        try:
            raw = bytes(self._impulse_shm[:44])
            active_i, rox, roy, roz, rdx, rdy, rdz, fx, fy, fz, rad_cm = struct.unpack("<Iffffffffff", raw)
            if active_i == 1 and rad_cm > 0.0:
                sc = sess.scene_scale
                imp = {
                    "active": True,
                    "ray_origin_m": [rox * sc, roy * sc, roz * sc],
                    "ray_dir": [rdx, rdy, rdz],
                    "force_m_s2": [fx * sc, fy * sc, fz * sc],
                    "radius_m": rad_cm * sc,
                }
                for dom in sess._active_domains():
                    dom.interactive_impulse = imp
            elif active_i == 0:
                for dom in sess._active_domains():
                    if dom.interactive_impulse is not None:
                        dom.interactive_impulse["active"] = False
        except Exception:
            pass

    def _ensure_shm(self, size: int) -> mmap.mmap:
        if self._shm_mmap is not None and self._shm_size == size:
            return self._shm_mmap
        if self._shm_mmap is not None:
            self._shm_mmap.close()
        self._shm_mmap = mmap.mmap(-1, size, tagname=self.shm_name, access=mmap.ACCESS_WRITE)
        self._shm_size = size
        return self._shm_mmap

    def _parent_alive(self) -> bool:
        if not self.parent_handle:
            return True
        return kernel32.WaitForSingleObject(self.parent_handle, 0) != WAIT_OBJECT_0

    def handle_request(self, req_bytes: bytes) -> tuple[bytes, bool]:
        magic, ver, cmd, _flags, sess_id, shm_size, json_size, bin_off, _bin_size = struct.unpack(REQ_FMT, req_bytes)
        if magic != MAGIC or ver != VERSION:
            return struct.pack(RESP_FMT, MAGIC, VERSION, STATUS_ERR_BAD_DATA, 0, 0, 0, 0, 0.0, 0), False

        if cmd == CMD_PING:
            return struct.pack(RESP_FMT, MAGIC, VERSION, STATUS_OK, 0, 0, 0, 0, 0.0, 0), False

        if cmd == CMD_SHUTDOWN:
            return struct.pack(RESP_FMT, MAGIC, VERSION, STATUS_OK, 0, 0, 0, 0, 0.0, 0), True

        try:
            shm = self._ensure_shm(shm_size) if shm_size > 0 else None
            meta = json.loads(bytes(shm[:json_size]).decode("utf-8")) if (shm and json_size > 0) else {}

            if cmd == CMD_INIT_SESSION:
                arrays = _unpack_arrays(memoryview(shm), bin_off, meta.get("arrays", [])) if shm else {}
                sess = build_session(sess_id, meta, arrays, self.net_cache, self.device)
                self.sessions[sess_id] = sess
                out_meta = json.dumps({"ok": True, "device": str(self.device)}).encode("utf-8")
                if shm:
                    shm[:len(out_meta)] = out_meta
                return struct.pack(RESP_FMT, MAGIC, VERSION, STATUS_OK, 0, len(out_meta), 0, 0, 0.0, 0), False

            if cmd == CMD_RESET_SESSION:
                sess = self.sessions.get(sess_id)
                if sess is None:
                    return struct.pack(RESP_FMT, MAGIC, VERSION, STATUS_ERR_NO_SESS, 0, 0, 0, 0, 0.0, 0), False
                sess.reset()
                return struct.pack(RESP_FMT, MAGIC, VERSION, STATUS_OK, 0, 0, 0, 0, 0.0, 0), False

            if cmd == CMD_DESTROY_SESSION:
                self.sessions.pop(sess_id, None)
                return struct.pack(RESP_FMT, MAGIC, VERSION, STATUS_OK, 0, 0, 0, 0, 0.0, 0), False

            if cmd == CMD_STEP_FRAME:
                sess = self.sessions.get(sess_id)
                if sess is None:
                    return struct.pack(RESP_FMT, MAGIC, VERSION, STATUS_ERR_NO_SESS, 0, 0, 0, 0, 0.0, 0), False
                self._poll_impulse_mailbox(sess)
                arrays = _unpack_arrays(memoryview(shm), bin_off, meta.get("arrays", [])) if shm else {}
                pos, vel, faces_out, c_counts, cf_counts, ms, hit = sess.step_frame(
                    frame=int(meta.get("frame", 1)),
                    fps=float(meta.get("fps", 24.0)),
                    collider_positions_maya=arrays.get("collider_positions", np.empty((0, 3), dtype=np.float32)),
                    pin_targets_cloth_maya=arrays.get("pin_targets_cloth"),
                    pin_targets_tet_maya=arrays.get("pin_targets_tet"),
                    ext_accel_cloth_maya=arrays.get("ext_accel_cloth"),
                    ext_drag_cloth=arrays.get("ext_drag_cloth"),
                    ext_accel_tet_maya=arrays.get("ext_accel_tet"),
                    ext_drag_tet=arrays.get("ext_drag_tet"),
                    force_reset=bool(meta.get("force_reset", False)),
                    extra_arrays=arrays,
                    diagnostic_display=str(meta.get("diagnostic_display", "Off")),
                )
                pos_bytes = np.ascontiguousarray(pos, dtype=np.float32).tobytes()
                vel_bytes = np.ascontiguousarray(vel, dtype=np.float32).tobytes()
                faces_bytes = (
                    np.ascontiguousarray(faces_out, dtype=np.int32).tobytes()
                    if faces_out is not None and len(faces_out) > 0
                    else b""
                )
                tet_faces_out = sess.last_tet_faces
                tet_faces_bytes = (
                    np.ascontiguousarray(tet_faces_out, dtype=np.int32).tobytes()
                    if tet_faces_out is not None and len(tet_faces_out) > 0
                    else b""
                )
                diag_vals_out = sess.last_diag_values
                diag_bytes = (
                    np.ascontiguousarray(diag_vals_out, dtype=np.float32).tobytes()
                    if diag_vals_out is not None and len(diag_vals_out) > 0
                    else b""
                )
                sp_out = sess.last_diag_strand_pts
                sp_bytes = (
                    np.ascontiguousarray(sp_out, dtype=np.float32).tobytes()
                    if sp_out is not None and len(sp_out) > 0
                    else b""
                )
                sv_out = sess.last_diag_strand_vals
                sv_bytes = (
                    np.ascontiguousarray(sv_out, dtype=np.float32).tobytes()
                    if sv_out is not None and len(sv_out) > 0
                    else b""
                )
                out_payload = {
                    "num_vertices": int(len(pos)),
                    "pos_nbytes": len(pos_bytes),
                    "vel_nbytes": len(vel_bytes),
                    "faces_nbytes": len(faces_bytes),
                    "tet_faces_nbytes": len(tet_faces_bytes),
                    "diag_nbytes": len(diag_bytes),
                    "strand_pts_nbytes": len(sp_bytes),
                    "strand_vals_nbytes": len(sv_bytes),
                    "cloth_counts": c_counts,
                    "cloth_face_counts": cf_counts,
                    "tet_counts": (
                        list(sess.last_tet_counts) if sess.last_tet_counts else (
                            sess.hybrid_domain.tet_counts if sess.hybrid_domain
                            else (sess.tet_domain.vertex_counts if sess.tet_domain else [])
                        )
                    ),
                    "tet_face_counts": list(sess.last_tet_face_counts),
                }
                if sess.last_diagnostics:
                    out_payload.update(sess.last_diagnostics)
                out_json = json.dumps(out_payload).encode("utf-8")
                out_bin_off = (len(out_json) + 63) & ~63
                out_bin_size = len(pos_bytes) + len(vel_bytes) + len(faces_bytes) + len(tet_faces_bytes) + len(diag_bytes) + len(sp_bytes) + len(sv_bytes)
                if shm is None or out_bin_off + out_bin_size > self._shm_size:
                    raise RuntimeError(f"Shared memory too small: need {out_bin_off + out_bin_size}, have {self._shm_size}")
                shm[:len(out_json)] = out_json
                shm[out_bin_off:out_bin_off + len(pos_bytes)] = pos_bytes
                shm[out_bin_off + len(pos_bytes):out_bin_off + len(pos_bytes) + len(vel_bytes)] = vel_bytes
                if faces_bytes:
                    f_off = out_bin_off + len(pos_bytes) + len(vel_bytes)
                    shm[f_off:f_off + len(faces_bytes)] = faces_bytes
                if tet_faces_bytes:
                    tf_off = out_bin_off + len(pos_bytes) + len(vel_bytes) + len(faces_bytes)
                    shm[tf_off:tf_off + len(tet_faces_bytes)] = tet_faces_bytes
                if diag_bytes:
                    d_off = out_bin_off + len(pos_bytes) + len(vel_bytes) + len(faces_bytes) + len(tet_faces_bytes)
                    shm[d_off:d_off + len(diag_bytes)] = diag_bytes
                if sp_bytes:
                    sp_off = out_bin_off + len(pos_bytes) + len(vel_bytes) + len(faces_bytes) + len(tet_faces_bytes) + len(diag_bytes)
                    shm[sp_off:sp_off + len(sp_bytes)] = sp_bytes
                if sv_bytes:
                    sv_off = out_bin_off + len(pos_bytes) + len(vel_bytes) + len(faces_bytes) + len(tet_faces_bytes) + len(diag_bytes) + len(sp_bytes)
                    shm[sv_off:sv_off + len(sv_bytes)] = sv_bytes
                return struct.pack(
                    RESP_FMT, MAGIC, VERSION, STATUS_OK, 0,
                    len(out_json), out_bin_off, out_bin_size, float(ms), 1 if hit else 0,
                ), False

            if cmd == CMD_TETRAHEDRALIZE:
                import time as _time
                t0 = _time.perf_counter()
                arrays = _unpack_arrays(memoryview(shm), bin_off, meta.get("arrays", [])) if shm else {}
                in_pos = arrays.get("positions", np.empty((0, 3), dtype=np.float32))
                in_faces = arrays.get("faces", np.empty((0, 3), dtype=np.int32))
                verts, bnd_faces, tets = tetrahedralize_surface(
                    in_pos,
                    in_faces,
                    mode=str(meta.get("mode", "fTetWild")),
                    edge_length_factor=float(meta.get("edge_length_factor", 0.05)),
                    envelope_epsilon=float(meta.get("envelope_epsilon", 1e-3)),
                    optimize=bool(meta.get("optimize", True)),
                    voxel_size=float(meta.get("voxel_size", 0.0)),
                )
                ms = (_time.perf_counter() - t0) * 1000.0
                v_bytes = np.ascontiguousarray(verts, dtype=np.float32).tobytes()
                f_bytes = np.ascontiguousarray(bnd_faces, dtype=np.int32).tobytes()
                t_bytes = np.ascontiguousarray(tets, dtype=np.int32).tobytes()
                out_json = json.dumps({
                    "num_verts": int(len(verts)),
                    "num_faces": int(len(bnd_faces)),
                    "num_tets": int(len(tets)),
                    "v_nbytes": len(v_bytes),
                    "f_nbytes": len(f_bytes),
                    "t_nbytes": len(t_bytes),
                }).encode("utf-8")
                out_bin_off = (len(out_json) + 63) & ~63
                out_bin_size = len(v_bytes) + len(f_bytes) + len(t_bytes)
                if shm is None or out_bin_off + out_bin_size > self._shm_size:
                    raise RuntimeError(f"Shared memory too small for tet output: need {out_bin_off + out_bin_size}, have {self._shm_size}")
                shm[:len(out_json)] = out_json
                p = out_bin_off
                shm[p:p + len(v_bytes)] = v_bytes
                p += len(v_bytes)
                shm[p:p + len(f_bytes)] = f_bytes
                p += len(f_bytes)
                shm[p:p + len(t_bytes)] = t_bytes
                return struct.pack(
                    RESP_FMT, MAGIC, VERSION, STATUS_OK, 0,
                    len(out_json), out_bin_off, out_bin_size, float(ms), 0,
                ), False

            if cmd == CMD_SET_IMPULSE:
                # Fire-and-forget live interactive grab brush impulse update
                active = bool(meta.get("active", False))
                pos_cm = meta.get("pos_cm", [0.0, 0.0, 0.0])
                force_cm = meta.get("force_cm", [0.0, 0.0, 0.0])
                radius_cm = float(meta.get("radius_cm", 25.0))
                for s in self.sessions.values():
                    sc = s.scene_scale
                    imp = {
                        "active": active,
                        "pos_m": [float(v) * sc for v in pos_cm],
                        "force_m_s2": [float(v) * sc for v in force_cm],
                        "radius_m": radius_cm * sc,
                    }
                    for dom in s._active_domains():
                        dom.interactive_impulse = imp
                return struct.pack(RESP_FMT, MAGIC, VERSION, STATUS_OK, 0, 0, 0, 0, 0.0, 0), False

            return struct.pack(RESP_FMT, MAGIC, VERSION, STATUS_ERR_BAD_DATA, 0, 0, 0, 0, 0.0, 0), False

        except Exception as exc:
            err_msg = json.dumps({"error": str(exc), "trace": traceback.format_exc()}).encode("utf-8")
            if self._shm_mmap is not None and len(err_msg) <= self._shm_size:
                self._shm_mmap[:len(err_msg)] = err_msg
            return struct.pack(RESP_FMT, MAGIC, VERSION, STATUS_ERR_GENERIC, 0, len(err_msg), 0, 0, 0.0, 0), False

    def serve_forever(self) -> None:
        pipe = kernel32.CreateNamedPipeW(
            self.pipe_name,
            PIPE_ACCESS_DUPLEX,
            PIPE_TYPE_BYTE | PIPE_READMODE_BYTE | PIPE_WAIT,
            1,
            65536,
            65536,
            0,
            None,
        )
        if pipe == INVALID_HANDLE_VALUE:
            raise OSError(f"CreateNamedPipeW failed for {self.pipe_name}: err={ctypes.get_last_error()}")

        try:
            while self._parent_alive():
                connected = kernel32.ConnectNamedPipe(pipe, None)
                if not connected and ctypes.get_last_error() != ERROR_PIPE_CONNECTED:
                    continue
                try:
                    while self._parent_alive():
                        req = _read_exact(pipe, REQ_SIZE)
                        if req is None:
                            break
                        resp, should_exit = self.handle_request(req)
                        _write_exact(pipe, resp)
                        if should_exit:
                            return
                finally:
                    kernel32.DisconnectNamedPipe(pipe)
        finally:
            kernel32.CloseHandle(pipe)
            if self._shm_mmap is not None:
                self._shm_mmap.close()
            if self.parent_handle:
                kernel32.CloseHandle(self.parent_handle)


def main() -> int:
    parser = argparse.ArgumentParser(description="NeDO GPU Worker for Maya Bifrost")
    parser.add_argument("--pipe", required=True, help="Win32 Named Pipe path")
    parser.add_argument("--shm", required=True, help="Win32 Shared Memory mapping name")
    parser.add_argument("--parent-pid", type=int, default=None, help="Parent process PID watchdog")
    args = parser.parse_args()

    server = WorkerServer(args.pipe, args.shm, args.parent_pid)
    server.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
