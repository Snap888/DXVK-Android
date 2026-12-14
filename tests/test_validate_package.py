#!/usr/bin/env python3
"""Unit tests for the DXVK package validator."""
import contextlib
import hashlib
import importlib.util
import io
import json
import pathlib
import shutil
import tempfile
import unittest
from unittest import mock

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "validate_package.py"
SPEC = importlib.util.spec_from_file_location("validate_package", SCRIPT)
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)
REQUIRED = sorted(validator.EXPECTED)


class ValidatePackageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name)
        self.package = self.root / "bin"
        self.package.mkdir()
        self.manifest = self.root / "manifest.json"
        for name in REQUIRED:
            (self.package / name).write_bytes(("fixture:" + name).encode())

    def run_validator(self, expected_arch="x64", actual_arch="x64"):
        with mock.patch.object(validator, "pe_machine", return_value=actual_arch):
            with mock.patch("sys.argv", ["validate_package.py", "--directory", str(self.package),
                                         "--architecture", expected_arch, "--manifest", str(self.manifest)]):
                with contextlib.redirect_stdout(io.StringIO()):
                    return validator.main()

    def test_writes_manifest_and_sha256(self):
        self.run_validator("x64", "x64")
        data = json.loads(self.manifest.read_text(encoding="utf-8"))
        self.assertEqual(data["guest_architecture"], "x64")
        self.assertFalse(data["android_runtime_tested"])
        self.assertEqual({x["file"].lower() for x in data["files"]}, set(REQUIRED))
        for entry in data["files"]:
            self.assertEqual(entry["sha256"], hashlib.sha256(
                (self.package / entry["file"]).read_bytes()).hexdigest())

    def test_rejects_missing_dll(self):
        (self.package / REQUIRED[0]).unlink()
        with self.assertRaises(SystemExit):
            self.run_validator()

    def test_rejects_empty_dll(self):
        (self.package / REQUIRED[0]).write_bytes(b"")
        with self.assertRaises(SystemExit):
            self.run_validator()

    def test_rejects_wrong_architecture(self):
        with self.assertRaises(SystemExit):
            self.run_validator("x64", "x86")

    def test_rejects_missing_directory(self):
        shutil.rmtree(self.package)
        with self.assertRaises(SystemExit):
            self.run_validator()


if __name__ == "__main__":
    unittest.main()
