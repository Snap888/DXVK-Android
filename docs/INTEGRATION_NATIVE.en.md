# Native Android integration contract

**Status: draft for DXVK 2.6.2; native archives, package SHA-256 validation and CMake consumer link passed in CI run #30. Android runtime acceptance remains pending.** This contract defines the boundary between the shared native DXVK library and an Android recompiler port. The game-specific D3D9 bridge remains in the game repository.

## Native package contents

The native package contains:
- libdxvk_d3d9.a — D3D9 implementation;
- libdxso.a — D3D9 shader translator;
- libdxvk.a — DXVK core;
- libvkcommon.a — Vulkan function loader;
- libspirv.a — SPIR-V module implementation;
- libutil.a — common utilities;
- libwsi.a — Android WSI backend;
- include/dxvk-android/wsi_android.h — C bridge API;
- manifest.json and SHA-256 hashes for every archive.

All archives target Android arm64-v8a. They are not Windows PE DLLs and not a Vulkan driver.

## Linker contract

Link the static libraries as a group to resolve circular references between archives:

```cmake
target_link_libraries(game_native PRIVATE
  "-Wl,--start-group"
  dxvk_d3d9 dxso dxvk vkcommon spirv util wsi
  "-Wl,--end-group"
  android vulkan log dl
)
```

Imported CMake target names may differ from archive names. A consumer must use only archives from the same manifest/package revision.

## Vulkan loader handoff

1. The launcher selects and loads the Vulkan driver (system, Turnip, or custom) through its existing mechanism.
2. It obtains the real PFN_vkGetInstanceProcAddr from that selected loader/driver.
3. Before creating a D3D9 device, it calls dxvkAndroidSetInstanceProcAddr(gipa).
4. It keeps the Vulkan library loaded while DXVK uses its function pointers.
5. The same loader must be used for subsequent device/swapchain lifecycle operations.

Do not pass vkGetInstanceProcAddr from a different Vulkan loader or mix function pointers from two drivers.

## ANativeWindow lifecycle

- Call dxvkAndroidSetWindow(window) when a new window becomes available.
- dxvkAndroidGetWindowHandle() returns an opaque HWND-compatible handle with a new generation ID on each window replacement; do not treat it as an ANativeWindow pointer.
- dxvkAndroidSetRenderSize(width, height) sets buffer dimensions; zero dimensions restore native geometry.
- Pass a replacement ANativeWindow when the window changes; the bridge retains its own reference to the active window.
- Call dxvkAndroidSetWindow(nullptr) when the window is destroyed.
- Do not destroy the Surface/ANativeWindow while DXVK is still presenting.
- Route resize events through the game's D3D9 bridge; do not mutate the window from an arbitrary render thread without synchronization.

The WSI backend uses the DXVK 2.6.2 WsiDriver interface and VK_KHR_android_surface. The WSI mode is Android.

## Initialization

Before the first Direct3DCreate9 / D3D9 device creation:
- Vulkan GIPA is set;
- a valid ANativeWindow is set;
- Android WSI is selected;
- all static libraries match one manifest;
- external Vulkan driver dependencies are available.

If GIPA or the window is missing, fail initialization in a controlled way instead of continuing with an arbitrary system loader.

## Responsibility boundaries

The shared library owns DXVK, Android WSI, and the Vulkan loader bridge. The game owns its D3D9 API bridge, recompiler lifecycle, window, resolution, configuration, and logs. Turnip/Freedreno installation and HUD/controls are outside this package.

## Compatibility and versioning

Do not mix archives from different CI runs or package revisions. Store package revision and SHA-256 in game metadata. During upgrades, stop the game, switch the complete library set consistently, and preserve the previous set for rollback.

## Acceptance

For each game, test:
- successful loading of all static dependencies;
- selected Vulkan device/driver in logs;
- Vulkan instance/device creation;
- Android surface and swapchain creation;
- first present, resize, rotation, and surface recreation;
- exit and relaunch;
- no errors/crashes after window replacement.

A successful NDK build alone is not a runtime compatibility test.

## SDK package

The native artifact includes relocatable `pkg-config` metadata (`dxvk-d3d9.pc`) and a CMake config exporting `DXVK::D3D9`. Prefer `find_package(DXVKAndroid CONFIG REQUIRED)` and link `DXVK::D3D9`; it supplies the complete static archive group and Android system libraries. The package finalizer copies upstream/project license notices and a README. See `scripts/PACKAGE_NATIVE.md`.
