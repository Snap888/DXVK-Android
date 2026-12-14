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
    parser.add_argument("--verify", action="store_true",
                        help="verify the finalized SDK package and existing manifest")
    args = parser.parse_args()

    if not args.directory.is_dir():
        raise SystemExit("Missing native library directory: " + str(args.directory))

    if args.verify:
        if not args.manifest.is_file():
            raise SystemExit("Missing package manifest: " + str(args.manifest))
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        expected = {entry["file"]: entry for entry in manifest.get("libraries", [])}
        if set(expected) != set(REQUIRED):
            raise SystemExit("Manifest library set does not match required archives")
        for name in REQUIRED:
            path = args.directory / name
            if not path.is_file() or path.stat().st_size == 0:
                raise SystemExit("Missing or empty static archive: " + name)
            entry = expected[name]
            if path.stat().st_size != entry.get("size") or sha256(path) != entry.get("sha256"):
                raise SystemExit("Manifest size/SHA-256 mismatch: " + name)
            result = subprocess.run([args.readelf, "--file-headers", str(path)],
                                    check=True, capture_output=True, text=True)
            output = result.stdout + result.stderr
            if "AArch64" not in output or "X86-64" in output or "Intel 80386" in output:
                raise SystemExit("Unexpected ELF architecture in " + name)

        root = args.directory.parent
        required_files = [
            root / "manifest.json",
            root / "README.md",\n            root / "README.en.md",
            root / "include/dxvk-android/wsi_android.h",
            root / "lib/pkgconfig/dxvk-d3d9.pc",
            root / "lib/cmake/DXVKAndroid/DXVKAndroidConfig.cmake",
            root / "share/licenses/DXVK-Android/UPSTREAM-LICENSE",
            root / "share/licenses/DXVK-Android/PROJECT-LICENSES.md",
        ]
        for path in required_files:
            if not path.is_file() or path.stat().st_size == 0:
                raise SystemExit("Missing SDK package file: " + str(path.relative_to(root)))
        pc = (root / "lib/pkgconfig/dxvk-d3d9.pc").read_text(encoding="utf-8")
        for token in ["prefix=${pcfiledir}/../..", "-Wl,--start-group", "-I${includedir}",
                      "-landroid", "-llog", "-ldl"]:
            if token not in pc:
                raise SystemExit("pkg-config metadata missing required token: " + token)
        cmake = (root / "lib/cmake/DXVKAndroid/DXVKAndroidConfig.cmake").read_text(encoding="utf-8")
        if "DXVK::D3D9" not in cmake or "android;log;dl" not in cmake:
            raise SystemExit("CMake package config is missing target or Android system libraries")
        if manifest.get("package_readme_languages") != ["ru", "en"]:\n            raise SystemExit("SDK package must include Russian and English guides")\n        if manifest.get("runtime_tested") is not False:
            raise SystemExit("Runtime test state must remain false until device validation")
        print("Verified relocatable SDK package, ARM64 archives, SHA-256, headers, CMake, pkg-config and licenses.")
        return 0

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
