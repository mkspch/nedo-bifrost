"""Zero-admin portable MSVC v143 + Windows SDK fetcher.

Downloads official Microsoft Visual Studio 2022 Build Tools packages (.vsix/.msi/.cab)
from the public VS release channel manifest and extracts them into a local directory
without requiring Administrator privileges or modifying the Windows registry.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import urllib.request
import zipfile

MANIFEST_URL = "https://aka.ms/vs/17/release/channel"


def download_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "NeDO-Bifrost-Builder"})
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode("utf-8"))


def download_file(url: str, dest: Path, expected_sha256: str | None = None) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and expected_sha256:
        h = hashlib.sha256(dest.read_bytes()).hexdigest()
        if h.lower() == expected_sha256.lower():
            return dest
    req = urllib.request.Request(url, headers={"User-Agent": "NeDO-Bifrost-Builder"})
    with urllib.request.urlopen(req) as resp, dest.open("wb") as out:
        shutil.copyfileobj(resp, out)
    if expected_sha256:
        h = hashlib.sha256(dest.read_bytes()).hexdigest()
        if h.lower() != expected_sha256.lower():
            raise RuntimeError(f"SHA256 mismatch for {dest.name}: {h} != {expected_sha256}")
    return dest


def first_matching(packages: dict[str, list[dict]], pid: str) -> dict:
    cands = packages.get(pid.lower(), [])
    if not cands:
        raise RuntimeError(f"Package not found in VS manifest: {pid}")
    for c in cands:
        if c.get("language", "").lower() in ("", "en-us", "neutral"):
            return c
    return cands[0]


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: fetch_portable_msvc.py <output_dir>")
        return 2

    out_dir = Path(sys.argv[1]).resolve()
    dl_dir = out_dir / "_downloads"
    out_dir.mkdir(parents=True, exist_ok=True)
    dl_dir.mkdir(parents=True, exist_ok=True)

    print("[MSVC] Downloading VS 2022 channel manifest...")
    channel = download_json(MANIFEST_URL)
    vs_item = next(
        i for i in channel["channelItems"]
        if i["id"] == "Microsoft.VisualStudio.Manifests.VisualStudio"
    )
    vs_manifest_url = vs_item["payloads"][0]["url"]
    print("[MSVC] Downloading VS package manifest...")
    vs = download_json(vs_manifest_url)

    packages: dict[str, list[dict]] = {}
    for p in vs["packages"]:
        packages.setdefault(p["id"].lower(), []).append(p)

    # Pick latest MSVC v143 toolset version (full prefix between "microsoft.vc." and ".tools.hostx64.targetx64.base")
    msvc_versions: dict[str, str] = {}
    for pid in packages:
        if pid.startswith("microsoft.vc.") and pid.endswith(".tools.hostx64.targetx64.base"):
            ver = pid[len("microsoft.vc."):-len(".tools.hostx64.targetx64.base")]
            if ver and ver[0].isdigit():
                msvc_versions[ver] = pid
    if not msvc_versions:
        raise RuntimeError("No MSVC hostx64.targetx64 packages found in manifest")
    msvc_ver = sorted(msvc_versions.keys(), key=lambda s: [int(x) for x in s.split(".") if x.isdigit()])[-1]
    print(f"[MSVC] Selected MSVC toolset: {msvc_ver}")

    # Pick latest Windows 10/11 SDK (numeric version, e.g. win11sdk_10.0.26100)
    sdk_pids = [
        pid for pid in packages
        if (pid.startswith("win10sdk_10.0.") or pid.startswith("win11sdk_10.0."))
        and pid.split("_", 1)[1][0].isdigit()
    ]
    sdk_pid = sorted(sdk_pids)[-1]
    print(f"[MSVC] Selected Windows SDK package: {sdk_pid}")

    # Extract MSVC VSIX packages
    msvc_pkg_ids = [
        f"microsoft.vc.{msvc_ver}.tools.hostx64.targetx64.base",
        f"microsoft.vc.{msvc_ver}.tools.hostx64.targetx64.res.base",
        f"microsoft.vc.{msvc_ver}.crt.headers.base",
        f"microsoft.vc.{msvc_ver}.crt.x64.desktop.base",
        f"microsoft.vc.{msvc_ver}.crt.x64.store.base",
        f"microsoft.vc.{msvc_ver}.crt.redist.x64.base",
    ]
    for pid in msvc_pkg_ids:
        pkg = first_matching(packages, pid)
        for payload in pkg.get("payloads", []):
            fname = payload["fileName"]
            dst = dl_dir / f"{pid}_{Path(fname).name}"
            print(f"[MSVC] Downloading {Path(fname).name}...")
            download_file(payload["url"], dst, payload.get("sha256"))
            with zipfile.ZipFile(dst) as zf:
                for member in zf.namelist():
                    if not member.startswith("Contents/"):
                        continue
                    rel = member[len("Contents/"):]
                    if not rel or rel.endswith("/"):
                        continue
                    target = out_dir / rel
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with zf.open(member) as src, target.open("wb") as out:
                        shutil.copyfileobj(src, out)

    # Extract Windows SDK MSIs (zero-admin via msiexec /a)
    sdk_pkg = first_matching(packages, sdk_pid)
    wanted_msi_substrings = (
        "Windows SDK Desktop Headers x86",
        "Windows SDK Desktop Headers x64",
        "Windows SDK Desktop Libs x64",
        "Windows SDK for Windows Store Apps Headers",
        "Windows SDK for Windows Store Apps Libs",
        "Universal CRT Headers Libraries and Sources",
        "Windows SDK Signing Tools",
    )
    msi_files: list[Path] = []
    # Download all required MSIs and their referenced .cab payloads
    sdk_payloads = sdk_pkg.get("payloads", [])
    needed_cabs: set[str] = set()
    for payload in sdk_payloads:
        fname = Path(payload["fileName"]).name
        if fname.endswith(".msi") and any(s in fname for s in wanted_msi_substrings):
            dst = dl_dir / "sdk" / fname
            print(f"[SDK]  Downloading {fname}...")
            download_file(payload["url"], dst, payload.get("sha256"))
            msi_files.append(dst)
            # Scan MSI bytes for referenced .cab filenames
            raw = dst.read_bytes()
            for p2 in sdk_payloads:
                cab = Path(p2["fileName"]).name
                if cab.endswith(".cab") and cab.encode("ascii") in raw:
                    needed_cabs.add(cab)

    for payload in sdk_payloads:
        fname = Path(payload["fileName"]).name
        if fname in needed_cabs:
            dst = dl_dir / "sdk" / fname
            print(f"[SDK]  Downloading {fname}...")
            download_file(payload["url"], dst, payload.get("sha256"))

    sdk_extract = out_dir / "WindowsKits"
    sdk_extract.mkdir(parents=True, exist_ok=True)
    for msi in msi_files:
        print(f"[SDK]  Extracting {msi.name} (msiexec /a)...")
        cmd = ["msiexec", "/a", str(msi), "/qn", f"TARGETDIR={sdk_extract}"]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"msiexec /a failed for {msi.name}: {res.stderr}")

    # Clean up temporary downloads
    shutil.rmtree(dl_dir, ignore_errors=True)

    # Locate exact MSVC + SDK subdirectories and emit env.json
    msvc_root = next((out_dir / "VC" / "Tools" / "MSVC").iterdir())
    kits_inc_root = sdk_extract / "Windows Kits" / "10" / "Include"
    kits_lib_root = sdk_extract / "Windows Kits" / "10" / "Lib"
    kits_bin_root = sdk_extract / "Windows Kits" / "10" / "bin"
    sdk_ver = sorted(p.name for p in kits_inc_root.iterdir() if p.is_dir())[-1]

    env_info = {
        "msvc_root": str(msvc_root),
        "msvc_bin": str(msvc_root / "bin" / "Hostx64" / "x64"),
        "msvc_include": str(msvc_root / "include"),
        "msvc_lib": str(msvc_root / "lib" / "x64"),
        "sdk_ver": sdk_ver,
        "sdk_include": [
            str(kits_inc_root / sdk_ver / "ucrt"),
            str(kits_inc_root / sdk_ver / "um"),
            str(kits_inc_root / sdk_ver / "shared"),
        ],
        "sdk_lib": [
            str(kits_lib_root / sdk_ver / "ucrt" / "x64"),
            str(kits_lib_root / sdk_ver / "um" / "x64"),
        ],
        "sdk_bin": str(kits_bin_root / sdk_ver / "x64"),
    }
    (out_dir / "env.json").write_text(json.dumps(env_info, indent=2), encoding="utf-8")
    print(f"[MSVC] Portable MSVC {msvc_root.name} + Windows SDK {sdk_ver} ready!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
