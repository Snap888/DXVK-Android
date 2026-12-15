import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SOURCE = (ROOT / "android/native/wsi_android.cpp").read_text(encoding="utf-8")
HEADER = (ROOT / "android/native/wsi_android.h").read_text(encoding="utf-8")


def function_body(signature):
    start = SOURCE.index(signature)
    opening = SOURCE.index("{", start)
    depth = 0
    for index in range(opening, len(SOURCE)):
        if SOURCE[index] == "{":
            depth += 1
        elif SOURCE[index] == "}":
            depth -= 1
            if depth == 0:
                return SOURCE[opening + 1:index]
    raise AssertionError(f"Unclosed function: {signature}")


class AndroidWsiContractTests(unittest.TestCase):
    def test_surface_creation_uses_a_retained_window_without_holding_mutex(self):
        body = function_body("VkResult createSurface(")
        self.assertIn("ANativeWindow* window = acquireWindow(handle);", body)
        self.assertIn("createSurface(instance, &info, nullptr, surface)", body)
        self.assertIn("ANativeWindow_release(window);", body)
        self.assertNotIn("lock_guard", body)
        self.assertLess(body.index("createSurface(instance"), body.rindex("ANativeWindow_release(window)"))

    def test_window_acquisition_is_synchronized_and_reference_counted(self):
        body = function_body("ANativeWindow* acquireWindow(")
        self.assertIn("std::lock_guard<std::mutex>", body)
        self.assertIn("ANativeWindow_acquire(g_window)", body)
        self.assertIn("handle != g_windowHandle", body)

    def test_display_metrics_are_refreshed_from_the_current_native_window(self):
        refresh = function_body("void refreshScreenMetrics(")
        desktop = function_body("bool getDesktopCoordinates(")
        modes = function_body("bool getDisplayMode(")
        render_size = function_body('extern "C" void dxvkAndroidSetRenderSize(')
        self.assertIn("ANativeWindow_getWidth(window)", refresh)
        self.assertIn("ANativeWindow_getHeight(window)", refresh)
        self.assertIn("g_window == window", refresh)
        self.assertIn("refreshScreenMetrics();", desktop)
        self.assertIn("refreshScreenMetrics();", modes)
        self.assertIn("dxvk::wsi::refreshScreenMetrics();", render_size)

    def test_loader_handoff_selects_android_wsi_and_has_memory_ordering(self):
        body = function_body('extern "C" void dxvkAndroidSetInstanceProcAddr(')
        getter = function_body('extern "C" PFN_vkGetInstanceProcAddr dxvkAndroidGetInstanceProcAddr(')
        self.assertIn('setenv("DXVK_WSI_DRIVER", "Android", 1)', body)
        self.assertIn("std::memory_order_release", body)
        self.assertIn("std::memory_order_acquire", getter)

    def test_public_header_exposes_complete_c_bridge(self):
        for symbol in (
            "dxvkAndroidSetWindow",
            "dxvkAndroidGetWindowHandle",
            "dxvkAndroidSetRenderSize",
            "dxvkAndroidSetInstanceProcAddr",
            "dxvkAndroidGetInstanceProcAddr",
        ):
            self.assertIn(symbol, HEADER)


if __name__ == "__main__":
    unittest.main()
