#include "wsi_platform.h"
#include "wsi_monitor.h"
#include "wsi_window.h"

#include <android/native_window.h>
#include <vulkan/vulkan_android.h>

#include <algorithm>
#include <atomic>
#include <cstdint>
#include <iterator>
#include <mutex>
#include <string>
#include <vector>

namespace dxvk::wsi {
namespace {

std::mutex g_windowMutex;
ANativeWindow* g_window = nullptr;
std::atomic<PFN_vkGetInstanceProcAddr> g_loaderProc{nullptr};

HMONITOR monitorHandle() {
  return reinterpret_cast<HMONITOR>(uintptr_t{1});
}

ANativeWindow* acquireWindow(HWND handle = nullptr) {
  std::lock_guard<std::mutex> lock(g_windowMutex);
  if (!g_window || (handle && handle != reinterpret_cast<HWND>(g_window)))
    return nullptr;
  ANativeWindow_acquire(g_window);
  return g_window;
}

class AndroidWsiDriver final : public WsiDriver {
public:
  std::vector<const char*> getInstanceExtensions() override {
    return { VK_KHR_SURFACE_EXTENSION_NAME, VK_KHR_ANDROID_SURFACE_EXTENSION_NAME };
  }

  HMONITOR getDefaultMonitor() override { return monitorHandle(); }
  HMONITOR enumMonitors(uint32_t index) override { return index == 0 ? monitorHandle() : nullptr; }
  HMONITOR enumMonitors(const LUID*[], uint32_t, uint32_t index) override {
    return index == 0 ? monitorHandle() : nullptr;
  }

  bool getDisplayName(HMONITOR monitor, WCHAR (&name)[32]) override {
    if (monitor != monitorHandle())
      return false;
    std::fill(std::begin(name), std::end(name), WCHAR{0});
    constexpr char label[] = "Android Display";
    for (size_t i = 0; i + 1 < sizeof(label); ++i)
      name[i] = static_cast<WCHAR>(label[i]);
    return true;
  }

  bool getDesktopCoordinates(HMONITOR monitor, RECT* rect) override {
    if (monitor != monitorHandle() || !rect)
      return false;
    ANativeWindow* window = acquireWindow();
    if (!window)
      return false;
    rect->left = 0;
    rect->top = 0;
    rect->right = ANativeWindow_getWidth(window);
    rect->bottom = ANativeWindow_getHeight(window);
    ANativeWindow_release(window);
    return rect->right > 0 && rect->bottom > 0;
  }

  bool getDisplayMode(HMONITOR monitor, uint32_t index, WsiMode* mode) override {
    return index == 0 && getCurrentDisplayMode(monitor, mode);
  }

  bool getCurrentDisplayMode(HMONITOR monitor, WsiMode* mode) override {
    if (monitor != monitorHandle() || !mode)
      return false;
    RECT rect{};
    if (!getDesktopCoordinates(monitor, &rect))
      return false;
    *mode = { uint32_t(rect.right), uint32_t(rect.bottom), { 60, 1 }, 32, false };
    return true;
  }

  bool getDesktopDisplayMode(HMONITOR monitor, WsiMode* mode) override {
    return getCurrentDisplayMode(monitor, mode);
  }

  WsiEdidData getMonitorEdid(HMONITOR) override {
    return {};
  }

  void getWindowSize(HWND handle, uint32_t* width, uint32_t* height) override {
    ANativeWindow* window = acquireWindow(handle);
    if (width)
      *width = window ? uint32_t(ANativeWindow_getWidth(window)) : 0;
    if (height)
      *height = window ? uint32_t(ANativeWindow_getHeight(window)) : 0;
    if (window)
      ANativeWindow_release(window);
  }

  void resizeWindow(HWND handle, DxvkWindowState*, uint32_t width, uint32_t height) override {
    ANativeWindow* window = acquireWindow(handle);
    if (!window)
      return;
    ANativeWindow_setBuffersGeometry(window, int32_t(width), int32_t(height), 0);
    ANativeWindow_release(window);
  }

  bool setWindowMode(HMONITOR monitor, HWND handle, DxvkWindowState*, const WsiMode& mode) override {
    if (monitor != monitorHandle() || !isWindow(handle))
      return false;
    resizeWindow(handle, nullptr, mode.width, mode.height);
    return true;
  }

  bool enterFullscreenMode(HMONITOR monitor, HWND handle, DxvkWindowState*, bool) override {
    return monitor == monitorHandle() && isWindow(handle);
  }

  bool leaveFullscreenMode(HWND handle, DxvkWindowState*, bool) override {
    ANativeWindow* window = acquireWindow(handle);
    if (!window)
      return false;
    ANativeWindow_setBuffersGeometry(window, 0, 0, 0);
    ANativeWindow_release(window);
    return true;
  }

  bool restoreDisplayMode() override { return true; }
  HMONITOR getWindowMonitor(HWND handle) override { return isWindow(handle) ? monitorHandle() : nullptr; }
  bool isWindow(HWND handle) override {
    std::lock_guard<std::mutex> lock(g_windowMutex);
    return g_window && handle == reinterpret_cast<HWND>(g_window);
  }
  bool isMinimized(HWND) override { return false; }
  bool isOccluded(HWND) override { return false; }
  void updateFullscreenWindow(HMONITOR, HWND, bool) override { }

  VkResult createSurface(HWND handle, PFN_vkGetInstanceProcAddr gipa,
                         VkInstance instance, VkSurfaceKHR* surface) override {
    if (!surface)
      return VK_ERROR_INITIALIZATION_FAILED;
    ANativeWindow* window = acquireWindow(handle);
    if (!window)
      return VK_ERROR_SURFACE_LOST_KHR;
    auto createSurface = reinterpret_cast<PFN_vkCreateAndroidSurfaceKHR>(
      gipa ? gipa(instance, "vkCreateAndroidSurfaceKHR") : nullptr);
    if (!createSurface) {
      ANativeWindow_release(window);
      return VK_ERROR_EXTENSION_NOT_PRESENT;
    }
    VkAndroidSurfaceCreateInfoKHR info{ VK_STRUCTURE_TYPE_ANDROID_SURFACE_CREATE_INFO_KHR };
    info.window = window;
    VkResult result = createSurface(instance, &info, nullptr, surface);
    ANativeWindow_release(window);
    return result;
  }
};

bool createAndroidDriver(WsiDriver** driver) {
  if (!driver)
    return false;
  *driver = new AndroidWsiDriver();
  return true;
}

} // anonymous namespace

WsiBootstrap AndroidWSI = { "Android", createAndroidDriver };

} // namespace dxvk::wsi

extern "C" void dxvkAndroidSetWindow(ANativeWindow* window) {
  if (window)
    ANativeWindow_acquire(window);
  ANativeWindow* previous = nullptr;
  {
    std::lock_guard<std::mutex> lock(dxvk::wsi::g_windowMutex);
    previous = dxvk::wsi::g_window;
    dxvk::wsi::g_window = window;
  }
  if (previous)
    ANativeWindow_release(previous);
}

extern "C" void dxvkAndroidSetInstanceProcAddr(PFN_vkGetInstanceProcAddr entry) {
  dxvk::wsi::g_loaderProc.store(entry);
}

extern "C" PFN_vkGetInstanceProcAddr dxvkAndroidGetInstanceProcAddr() {
  return dxvk::wsi::g_loaderProc.load();
}


extern "C" void* dxvkAndroidGetWindowHandle() {
  std::lock_guard<std::mutex> lock(dxvk::wsi::g_windowMutex);
  return reinterpret_cast<void*>(dxvk::wsi::g_window);
}

extern "C" void dxvkAndroidSetRenderSize(uint32_t width, uint32_t height) {
  ANativeWindow* window = dxvk::wsi::acquireWindow();
  if (!window)
    return;
  if (width && height)
    ANativeWindow_setBuffersGeometry(window, int32_t(width), int32_t(height), 0);
  else
    ANativeWindow_setBuffersGeometry(window, 0, 0, 0);
  ANativeWindow_release(window);
}
