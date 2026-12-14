#!/usr/bin/env python3
"""Validate native Android DXVK static archives and emit a SHA-256 manifest."""
import argparse
import hashlib
import json
import pathlib
import subprocess
import sys

REQUIRED = (
    "libdxvk_d3d9.a",
    "libdxso.a",
    "libdxvk.a",
    "libspirv.a",
    "libutil.a",
    "libvkcommon.a",
    "libwsi.a",
)


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--directory", required=True, type=pathlib.Path)
    parser.add_argument("--readelf", default="llvm-readelf")
    parser.add_argument("--manifest", required=True, type=pathlib.Path)
    args = parser.parse_args()

    if not args.directory.is_dir():
        raise SystemExit("Missing native library directory: " + str(args.directory))

    entries = []
    for name in REQUIRED:
        path = args.directory / name
        if not path.is_file() or path.stat().st_size == 0:
            raise SystemExit("Missing or empty static archive: " + name)
        result = subprocess.run([args.readelf, "--file-headers", str(path)],
                                check=True, capture_output=True, text=True)
        output = result.stdout + result.stderr
        if "AArch64" not in output:
            raise SystemExit(name + ": no AArch64 ELF members detected")
        if "X86-64" in output or "Intel 80386" in output:
            raise SystemExit(name + ": unexpected non-ARM64 ELF member")
        entries.append({
            "file": name,
            "size": path.stat().st_size,
            "architecture": "AArch64",
            "sha256": sha256(path),
        })

    manifest = {
        "package": "DXVK-Android-Native",
        "upstream_repository": "https://github.com/doitsujin/dxvk",
        "upstream_tag": "v2.6.2",
        "upstream_commit": "9d6f54a1ade20d1d27dd421024717a636f3d8c68",
        "target": "android-arm64-v8a",
        "artifact_type": "native-static-libraries",
        "apis": ["D3D9", "DXSO", "DXVK", "Vulkan"],
        "android_runtime_tested": False,
        "libraries": entries,
        "note": "Native Android ARM64 archives; not Windows PE DLLs and not a Vulkan driver.",
    }
    args.manifest.parent.mkdir(parents=True, exist_ok=True)
    args.manifest.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except subprocess.CalledProcessError as error:
        print("ELF inspection failed: " + str(error), file=sys.stderr)
        sys.exit(error.returncode or 1)
