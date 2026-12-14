#!/usr/bin/env python3
"""Unit tests for native ARM64 SDK archive validation."""
import contextlib
import hashlib
import importlib.util
import io
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "validate_native_package.py"
SPEC = importlib.util.spec_from_file_location("validate_native_package", SCRIPT)
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)
REQUIRED = validator.REQUIRED


class NativePackageValidatorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = pathlib.Path(self.temp.name)
        self.lib = self.root / "lib"
        self.lib.mkdir()
        for name in REQUIRED:
            (self.lib / name).write_bytes(("archive:" + name).encode())

    def invoke(self, *args):
        with mock.patch("sys.argv", ["validate_native_package.py",
                                     "--directory", str(self.lib),
                                     "--manifest", str(self.root / "manifest.json"),
                                     *args]):
            with contextlib.redirect_stdout(io.StringIO()):
                return validator.main()

    @staticmethod
    def readelf_output(machine="AArch64"):
        return subprocess.CompletedProcess([], 0, stdout=f"Machine: {machine}\n", stderr="")

    def test_generates_arm64_manifest_and_hashes(self):
        with mock.patch.object(validator.subprocess, "run",
                               return_value=self.readelf_output()):
            self.invoke()
        manifest = json.loads((self.root / "manifest.json").read_text())
        self.assertEqual(manifest["target"], "android-arm64-v8a")
        self.assertFalse(manifest["android_runtime_tested"])
        self.assertEqual({x["file"] for x in manifest["libraries"]}, set(REQUIRED))
        for entry in manifest["libraries"]:
            self.assertEqual(entry["sha256"], hashlib.sha256(
                (self.lib / entry["file"]).read_bytes()).hexdigest())

    def test_rejects_non_arm64_archive(self):
        with mock.patch.object(validator.subprocess, "run",
                               return_value=self.readelf_output("X86-64")):
            with self.assertRaises(SystemExit):
                self.invoke()

    def prepare_finalized_package(self):
        for name in (
            "README.md", "README.en.md",
            "include/dxvk-android/wsi_android.h",
            "lib/pkgconfig/dxvk-d3d9.pc",
            "lib/cmake/DXVKAndroid/DXVKAndroidConfig.cmake",
            "share/licenses/DXVK-Android/UPSTREAM-LICENSE",
            "share/licenses/DXVK-Android/PROJECT-LICENSES.md",
        ):
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("fixture", encoding="utf-8")
        (self.root / "lib/pkgconfig/dxvk-d3d9.pc").write_text(
            "prefix=${pcfiledir}/../..\n"
            "Libs: -Wl,--start-group -landroid -llog -ldl\n"
            "Cflags: -I${includedir}\n", encoding="utf-8")
        (self.root / "lib/cmake/DXVKAndroid/DXVKAndroidConfig.cmake").write_text(
            "DXVK::D3D9 android;log;dl", encoding="utf-8")
        entries = []
        for name in REQUIRED:
            path = self.lib / name
            entries.append({"file": name, "size": path.stat().st_size,
                            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
        manifest = {"libraries": entries, "package_readme_languages": ["ru", "en"],
                    "runtime_tested": False}
        (self.root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

    def test_verifies_complete_relocatable_sdk_package(self):
        self.prepare_finalized_package()
        with mock.patch.object(validator.subprocess, "run",
                               return_value=self.readelf_output()):
            self.assertEqual(self.invoke("--verify"), 0)

    def test_verify_rejects_archive_hash_mismatch(self):
        self.prepare_finalized_package()
        (self.lib / REQUIRED[0]).write_bytes(b"tampered")
        with mock.patch.object(validator.subprocess, "run",
                               return_value=self.readelf_output()):
            with self.assertRaises(SystemExit):
                self.invoke("--verify")


if __name__ == "__main__":
    unittest.main()
