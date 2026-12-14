#!/usr/bin/env python3
"""Validate a DXVK Windows DLL package and write a SHA-256 manifest."""
import argparse
import hashlib
import json
import pathlib
import subprocess
import sys

EXPECTED = {"d3d8.dll", "d3d9.dll", "d3d10core.dll", "d3d11.dll", "dxgi.dll"}

def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()

def pe_machine(path):
    for tool in ("objdump", "llvm-objdump"):
        try:
            result = subprocess.run([tool, "-f", str(path)], check=True,
                                    capture_output=True, text=True)
            output = result.stdout.lower()
            if "pei-x86-64" in output or "pe-x86-64" in output:
                return "x64"
            if "pei-i386" in output or "pe-i386" in output:
                return "x86"
        except (FileNotFoundError, subprocess.CalledProcessError):
            continue
    raise RuntimeError("Unable to identify PE machine type: " + str(path))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--directory", required=True, type=pathlib.Path)
    parser.add_argument("--architecture", required=True, choices=("x86", "x64"))
    parser.add_argument("--manifest", required=True, type=pathlib.Path)
    args = parser.parse_args()

    if not args.directory.is_dir():
        raise SystemExit("Missing package directory: " + str(args.directory))
    dlls = sorted(p for p in args.directory.glob("*.dll") if p.is_file())
    names = {p.name.lower() for p in dlls}
    missing = sorted(EXPECTED - names)
    if missing:
        raise SystemExit("Missing expected DLLs: " + ", ".join(missing))

    entries = []
    for path in dlls:
        if path.stat().st_size == 0:
            raise SystemExit("Empty DLL: " + path.name)
        machine = pe_machine(path)
        if machine != args.architecture:
            raise SystemExit(path.name + ": expected " + args.architecture +
                             ", got " + machine)
        entries.append({"file": path.name, "size": path.stat().st_size,
                        "architecture": machine, "sha256": sha256(path)})

    manifest = {
        "package": "DXVK-Android",
        "upstream": "https://github.com/doitsujin/dxvk",
        "upstream_tag": "v2.6.2",
        "upstream_commit_prefix": "9d6f54a",
        "guest_architecture": args.architecture,
        "files": entries,
        "android_runtime_tested": False,
        "note": "Windows PE DLLs for Wine-compatible runtimes; not Android ELF libraries."
    }
    args.manifest.parent.mkdir(parents=True, exist_ok=True)
    args.manifest.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))

if __name__ == "__main__":
    sys.exit(main())
