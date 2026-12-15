#include "wsi_platform.h"
#include "wsi_monitor.h"
#include "wsi_window.h"

#include <android/native_window.h>
#include <android/log.h>
#include <vulkan/vulkan_android.h>
#include <cstdlib>

#include <algorithm>
#include <atomic>
#include <cstdint>
#include <iterator>
#include <mutex>
#include <string>
#include <vector>

namespace dxvk::wsi {
namespace {

#define WSI_LOGI(...) __android_log_print(ANDROID_LOG_INFO, "DXVK-Android-WSI", __VA_ARGS__)
#define WSI_LOGW(...) __android_log_print(ANDROID_LOG_WARN, "DXVK-Android-WSI", __VA_ARGS__)
#define WSI_LOGE(...) __android_log_print(ANDROID_LOG_ERROR, "DXVK-Android-WSI", __VA_ARGS__)

std::mutex g_windowMutex;
ANativeWindow* g_window = nullptr;
HWND g_windowHandle = nullptr;
uint32_t g_screenWidth = 0;
uint32_t g_screenHeight = 0;
uint32_t g_renderWidth = 0;
uint32_t g_renderHeight = 0;
std::atomic<uintptr_t> g_nextWindowHandle{0x1000};
std::atomic<PFN_vkGetInstanceProcAddr> g_loaderProc{nullptr};

HMONITOR monitorHandle() {
  return reinterpret_cast<HMONITOR>(uintptr_t{1});
}

ANativeWindow* acquireWindow(HWND handle = nullptr) {
  std::lock_guard<std::mutex> lock(g_windowMutex);
  if (!g_window || (handle && handle != g_windowHandle))
    return nullptr;
  ANativeWindow_acquire(g_window);
  return g_window;
}

void refreshScreenMetrics() {
  ANativeWindow* window = acquireWindow();
  if (!window)
    return;

  int32_t width = ANativeWindow_getWidth(window);
  int32_t height = ANativeWindow_getHeight(window);
  {
    std::lock_guard<std::mutex> lock(g_windowMutex);
    if (g_window == window && width > 0 && height > 0) {
      g_screenWidth = uint32_t(width);
      g_screenHeight = uint32_t(height);
    }
  }
  ANativeWindow_release(window);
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
    constexpr char label[] = "DISPLAY1";
    for (size_t i = 0; i + 1 < sizeof(label); ++i)
      name[i] = static_cast<WCHAR>(label[i]);
    return true;
  }

  bool getDesktopCoordinates(HMONITOR monitor, RECT* rect) override {
    if (monitor != monitorHandle() || !rect)
      return false;
    refreshScreenMetrics();
    std::lock_guard<std::mutex> lock(g_windowMutex);
    if (!g_window || !g_screenWidth || !g_screenHeight)
      return false;
    rect->left = 0;
    rect->top = 0;
    rect->right = LONG(g_screenWidth);
    rect->bottom = LONG(g_screenHeight);
    return true;
  }

  bool getDisplayMode(HMONITOR monitor, uint32_t index, WsiMode* mode) override {
    if (monitor != monitorHandle() || !mode)
      return false;
    refreshScreenMetrics();
    uint32_t screenWidth = 0, screenHeight = 0;
    uint32_t renderWidth = 0, renderHeight = 0;
    {
      std::lock_guard<std::mutex> lock(g_windowMutex);
      screenWidth = g_screenWidth;
      screenHeight = g_screenHeight;
      renderWidth = g_renderWidth;
      renderHeight = g_renderHeight;
    }
    if (!screenWidth || !screenHeight)
      return false;

    if (renderWidth && renderHeight) {
      auto scaled = [&](uint32_t percent) {
        return WsiMode {
          std::max(320u, (screenWidth * percent / 100u) & ~1u),
          std::max(240u, (screenHeight * percent / 100u) & ~1u),
          { 60, 1 }, 32, false,
        };
      };
      const WsiMode modes[] = {
        scaled(25), scaled(50), scaled(75),
        { screenWidth, screenHeight, { 60, 1 }, 32, false },
        { 1280, 720, { 60, 1 }, 32, false },
        { renderWidth, renderHeight, { 60, 1 }, 32, false },
      };
      if (index >= sizeof(modes) / sizeof(modes[0]))
        return false;
      *mode = modes[index];
      return true;
    }

    static constexpr uint32_t resolutions[][2] = {
      { 640, 480 }, { 800, 600 }, { 1024, 768 },
      { 1280, 720 }, { 1280, 960 }, { 1280, 1024 },
      { 1600, 900 }, { 1600, 1200 }, { 1920, 1080 },
    };
    std::vector<WsiMode> modes;
    for (const auto& resolution : resolutions)
      modes.push_back({ resolution[0], resolution[1], { 60, 1 }, 32, false });
    modes.push_back({ screenWidth, screenHeight, { 60, 1 }, 32, false });
    if (index >= modes.size())
      return false;
    *mode = modes[index];
    return true;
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
    return g_window && handle == g_windowHandle;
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
    WSI_LOGI("createSurface begin hwnd=%p window=%p size=%dx%d gipa=%p instance=%p",
             reinterpret_cast<void*>(handle), reinterpret_cast<void*>(window),
             ANativeWindow_getWidth(window), ANativeWindow_getHeight(window),
             reinterpret_cast<void*>(gipa), reinterpret_cast<void*>(instance));
    VkResult result = createSurface(instance, &info, nullptr, surface);
    WSI_LOGI("createSurface end result=%d surface=%p", int(result),
             surface ? reinterpret_cast<void*>(*surface) : nullptr);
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
  WSI_LOGI("setWindow requested=%p", reinterpret_cast<void*>(window));
  if (window)
    ANativeWindow_acquire(window);
  ANativeWindow* previous = nullptr;
  uint32_t screenWidth = 0, screenHeight = 0;
  uint32_t renderWidth = 0, renderHeight = 0;
  {
    std::lock_guard<std::mutex> lock(dxvk::wsi::g_windowMutex);
    if (window == dxvk::wsi::g_window) {
      if (window)
        ANativeWindow_release(window);
      return;
    }
    previous = dxvk::wsi::g_window;
    dxvk::wsi::g_window = window;
    dxvk::wsi::g_screenWidth = window ? uint32_t(ANativeWindow_getWidth(window)) : 0;
    dxvk::wsi::g_screenHeight = window ? uint32_t(ANativeWindow_getHeight(window)) : 0;
    screenWidth = dxvk::wsi::g_screenWidth;
    screenHeight = dxvk::wsi::g_screenHeight;
    renderWidth = dxvk::wsi::g_renderWidth;
    renderHeight = dxvk::wsi::g_renderHeight;
    dxvk::wsi::g_windowHandle = window
      ? reinterpret_cast<HWND>(dxvk::wsi::g_nextWindowHandle.fetch_add(1, std::memory_order_relaxed))
      : nullptr;
    WSI_LOGI("setWindow active=%p hwnd=%p size=%ux%u render=%ux%u",
             reinterpret_cast<void*>(window), reinterpret_cast<void*>(dxvk::wsi::g_windowHandle),
             screenWidth, screenHeight, renderWidth, renderHeight);
  }
  // Android's BufferQueue may wait for a dequeued buffer here. Never hold the
  // WSI state mutex across this framework call: Surface callbacks also enter
  // this bridge and must remain able to publish the next window.
  if (window && renderWidth && renderHeight
      && renderWidth < screenWidth && renderHeight < screenHeight)
    ANativeWindow_setBuffersGeometry(window, int32_t(renderWidth), int32_t(renderHeight), 0);
  if (previous)
    ANativeWindow_release(previous);
}

extern "C" void dxvkAndroidSetInstanceProcAddr(PFN_vkGetInstanceProcAddr entry) {
  setenv("DXVK_WSI_DRIVER", "Android", 1);
  dxvk::wsi::g_loaderProc.store(entry, std::memory_order_release);
  WSI_LOGI("Vulkan loader handoff gipa=%p", reinterpret_cast<void*>(entry));
}

extern "C" PFN_vkGetInstanceProcAddr dxvkAndroidGetInstanceProcAddr() {
  return dxvk::wsi::g_loaderProc.load(std::memory_order_acquire);
}


extern "C" void* dxvkAndroidGetWindowHandle() {
  std::lock_guard<std::mutex> lock(dxvk::wsi::g_windowMutex);
  return reinterpret_cast<void*>(dxvk::wsi::g_windowHandle);
}

extern "C" void dxvkAndroidSetRenderSize(uint32_t width, uint32_t height) {
  WSI_LOGI("setRenderSize requested=%ux%u", width, height);
  dxvk::wsi::refreshScreenMetrics();
  ANativeWindow* window = nullptr;
  uint32_t screenWidth = 0, screenHeight = 0;
  {
    std::lock_guard<std::mutex> lock(dxvk::wsi::g_windowMutex);
    dxvk::wsi::g_renderWidth = width;
    dxvk::wsi::g_renderHeight = height;
    window = dxvk::wsi::g_window;
    screenWidth = dxvk::wsi::g_screenWidth;
    screenHeight = dxvk::wsi::g_screenHeight;
    if (window)
      ANativeWindow_acquire(window);
  }
  if (!window)
    return;
  // Keep BufferQueue/framework work outside g_windowMutex; the retained
  // reference makes this safe even if Surface is replaced concurrently.
  if (width && height && width < screenWidth && height < screenHeight)
    ANativeWindow_setBuffersGeometry(window, int32_t(width), int32_t(height), 0);
  else
    ANativeWindow_setBuffersGeometry(window, 0, 0, 0);
  ANativeWindow_release(window);
}
