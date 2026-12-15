import importlib.util
import json
import pathlib
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "prepare_native_android", ROOT / "scripts" / "prepare_native_android.py"
)
PREPARE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PREPARE)

PACKAGE_SPEC = importlib.util.spec_from_file_location(
    "package_native_android", ROOT / "scripts" / "package_native_android.py"
)
PACKAGE = importlib.util.module_from_spec(PACKAGE_SPEC)
PACKAGE_SPEC.loader.exec_module(PACKAGE)


class AndroidDxvkPatchTests(unittest.TestCase):

    def test_package_revision_is_read_from_project_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = pathlib.Path(tmp)
            manifest_dir = project / "manifests"
            manifest_dir.mkdir()
            manifest = manifest_dir / "dxvk-2.6.2-native-android.json"
            manifest.write_text(json.dumps({"package_revision": 4}), encoding="utf-8")
            self.assertEqual(PACKAGE.read_package_revision(project), 4)

    def test_command_pools_reset_before_descriptor_pools_are_recycled(self):
        source = """  void DxvkCommandList::reset() {
    // Free resources and other objects
    // that are no longer in use
    m_objectTracker.clear();
    m_signalTracker.reset();
    m_eventTracker.reset();
    m_descriptorPools.recycleAll();
    // Reset actual command buffers and pools
    m_graphicsPool->reset();
    m_transferPool->reset();
  }
"""
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            cmdlist = root / "src" / "dxvk" / "dxvk_cmdlist.cpp"
            cmdlist.parent.mkdir(parents=True)
            cmdlist.write_text(source, encoding="utf-8")

            PREPARE.patch_adreno_command_pool_reset(root)
            patched = cmdlist.read_text(encoding="utf-8")

        self.assertLess(patched.index("m_graphicsPool->reset();"),
                        patched.index("m_objectTracker.clear();"))
        self.assertLess(patched.index("m_transferPool->reset();"),
                        patched.index("m_descriptorPools.recycleAll();"))
        self.assertEqual(patched.count("m_graphicsPool->reset();"), 1)
        self.assertEqual(patched.count("m_transferPool->reset();"), 1)


if __name__ == "__main__":
    unittest.main()
