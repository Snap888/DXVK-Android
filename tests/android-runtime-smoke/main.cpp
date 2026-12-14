#include <android/log.h>
#include <android/native_window.h>
#include <android_native_app_glue.h>
#include <dlfcn.h>
#include <d3d9.h>
#include <dxvk-android/wsi_android.h>

#include <cstdint>
#include <cstdlib>
#include <unistd.h>

namespace {

constexpr const char* kTag = "DXVK-Android-Smoke";

#define LOGI(...) __android_log_print(ANDROID_LOG_INFO, kTag, __VA_ARGS__)
#define LOGE(...) __android_log_print(ANDROID_LOG_ERROR, kTag, __VA_ARGS__)

struct Runtime {
  void* vulkanLibrary = nullptr;
  IDirect3D9* d3d = nullptr;
  IDirect3DDevice9* device = nullptr;
  ANativeWindow* window = nullptr;
  bool initializationFailed = false;
  uint64_t frames = 0;
};

void releaseDevice(Runtime& runtime) {
  if (runtime.device) {
    runtime.device->Release();
    runtime.device = nullptr;
  }
  if (runtime.d3d) {
    runtime.d3d->Release();
    runtime.d3d = nullptr;
  }
}

void shutdownWindow(Runtime& runtime) {
  releaseDevice(runtime);
  dxvkAndroidSetWindow(nullptr);
  runtime.window = nullptr;
  runtime.initializationFailed = false;
}

bool initialize(Runtime& runtime, ANativeWindow* window) {
  if (!window)
    return false;

  setenv("DXVK_WSI_DRIVER", "Android", 1);

  if (!runtime.vulkanLibrary) {
    runtime.vulkanLibrary = dlopen("libvulkan.so", RTLD_NOW | RTLD_LOCAL);
    if (!runtime.vulkanLibrary) {
      LOGE("dlopen(libvulkan.so) failed: %s", dlerror());
      return false;
    }
  }

  auto gipa = reinterpret_cast<PFN_vkGetInstanceProcAddr>(
    dlsym(runtime.vulkanLibrary, "vkGetInstanceProcAddr"));
  if (!gipa) {
    LOGE("dlsym(vkGetInstanceProcAddr) failed: %s", dlerror());
    return false;
  }

  dxvkAndroidSetInstanceProcAddr(gipa);
  dxvkAndroidSetWindow(window);
  runtime.window = window;

  LOGI("window=%p size=%ux%u gipa=%p",
       window, ANativeWindow_getWidth(window), ANativeWindow_getHeight(window),
       reinterpret_cast<void*>(gipa));

  runtime.d3d = Direct3DCreate9(D3D_SDK_VERSION);
  if (!runtime.d3d) {
    LOGE("Direct3DCreate9 returned null");
    shutdownWindow(runtime);
    return false;
  }

  D3DPRESENT_PARAMETERS pp{};
  pp.BackBufferWidth = uint32_t(ANativeWindow_getWidth(window));
  pp.BackBufferHeight = uint32_t(ANativeWindow_getHeight(window));
  pp.BackBufferFormat = D3DFMT_X8R8G8B8;
  pp.BackBufferCount = 2;
  pp.MultiSampleType = D3DMULTISAMPLE_NONE;
  pp.SwapEffect = D3DSWAPEFFECT_DISCARD;
  pp.hDeviceWindow = reinterpret_cast<HWND>(dxvkAndroidGetWindowHandle());
  pp.Windowed = TRUE;
  pp.EnableAutoDepthStencil = TRUE;
  pp.AutoDepthStencilFormat = D3DFMT_D24S8;
  pp.PresentationInterval = D3DPRESENT_INTERVAL_ONE;

  HRESULT hr = runtime.d3d->CreateDevice(
    D3DADAPTER_DEFAULT,
    D3DDEVTYPE_HAL,
    pp.hDeviceWindow,
    D3DCREATE_HARDWARE_VERTEXPROCESSING,
    &pp,
    &runtime.device);

  if (FAILED(hr)) {
    LOGE("CreateDevice failed: HRESULT=0x%08x", uint32_t(hr));
    shutdownWindow(runtime);
    return false;
  }

  runtime.frames = 0;
  runtime.initializationFailed = false;
  LOGI("D3D9 device created successfully; beginning present loop");
  return true;
}

void render(Runtime& runtime) {
  if (!runtime.device)
    return;

  HRESULT hr = runtime.device->Clear(
    0, nullptr,
    D3DCLEAR_TARGET | D3DCLEAR_ZBUFFER,
    D3DCOLOR_XRGB(20, 56, 112),
    1.0f, 0);

  if (SUCCEEDED(hr)) {
    hr = runtime.device->Present(nullptr, nullptr, nullptr, nullptr);
  }

  if (FAILED(hr)) {
    LOGE("Present/Clear failed at frame %llu: HRESULT=0x%08x",
         static_cast<unsigned long long>(runtime.frames), uint32_t(hr));
    releaseDevice(runtime);
    runtime.initializationFailed = true;
    return;
  }

  ++runtime.frames;
  if ((runtime.frames % 120) == 0)
    LOGI("present OK: frames=%llu", static_cast<unsigned long long>(runtime.frames));
}

void handleCommand(android_app* app, int32_t command) {
  auto& runtime = *static_cast<Runtime*>(app->userData);
  switch (command) {
    case APP_CMD_INIT_WINDOW:
      LOGI("APP_CMD_INIT_WINDOW");
      if (app->window && !initialize(runtime, app->window)) {
        runtime.initializationFailed = true;
        LOGE("DXVK Android initialization failed; inspect preceding errors");
      }
      break;
    case APP_CMD_TERM_WINDOW:
      LOGI("APP_CMD_TERM_WINDOW");
      shutdownWindow(runtime);
      break;
    case APP_CMD_WINDOW_RESIZED:
    case APP_CMD_CONFIG_CHANGED:
      LOGI("window configuration changed");
      break;
    case APP_CMD_DESTROY:
      LOGI("APP_CMD_DESTROY");
      shutdownWindow(runtime);
      break;
    default:
      break;
  }
}

} // namespace

extern "C" void android_main(android_app* app) {
  app_dummy();
  Runtime runtime;
  app->userData = &runtime;
  app->onAppCmd = handleCommand;

  LOGI("DXVK Android native smoke test started");
  while (!app->destroyRequested) {
    int events = 0;
    android_poll_source* source = nullptr;
    int timeout = runtime.device ? 0 : 50;
    while (ALooper_pollOnce(timeout, nullptr, &events,
                            reinterpret_cast<void**>(&source)) >= 0) {
      if (source)
        source->process(app, source);
      if (app->destroyRequested)
        break;
      timeout = 0;
    }

    if (runtime.device)
      render(runtime);
    else
      usleep(10000);
  }

  shutdownWindow(runtime);
  dxvkAndroidSetInstanceProcAddr(nullptr);
  if (runtime.vulkanLibrary) {
    dlclose(runtime.vulkanLibrary);
    runtime.vulkanLibrary = nullptr;
  }
  LOGI("DXVK Android native smoke test stopped");
}
