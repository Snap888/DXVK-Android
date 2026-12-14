# Migrating game ports from DXVK native 1.9.2b to SDK 2.6.2

**Status:** migration guide for FC2/FC3/Assassin's Creed. SDK revision 3 build and CMake consumer link passed CI; game runtime tests have not yet been performed.

## What changes

The old game target built DXVK 1.9.2b sources inside gfx/dxvk9 and compiled a game-local android_wsi.cpp. The new package already contains:
- DXVK 2.6.2 D3D9, DXSO, DXVK core and dependencies;
- Android WSI on the 2.6.2 WsiDriver API;
- the ANativeWindow lifecycle bridge;
- PFN_vkGetInstanceProcAddr import from the Vulkan loader selected by the launcher;
- public headers and relocatable CMake/pkg-config metadata.

**Important:** do not compile the old android_wsi.cpp alongside the new package. It defines the same bridge/WSI symbols and will cause duplicates. Do not link only libdxvk_d3d9.a; use the CMake target that supplies the complete archive group.

## CMake migration

Extract the SDK into a stable directory, for example ${CMAKE_SOURCE_DIR}/third_party/dxvk-native. For Android cross-builds, set the exact package config path:

~~~cmake
if(ANDROID)
  set(DXVKAndroid_DIR
      "${CMAKE_SOURCE_DIR}/third_party/dxvk-native/lib/cmake/DXVKAndroid")
  find_package(DXVKAndroid CONFIG REQUIRED)

  add_library(ac_dxvk9 INTERFACE)
  target_link_libraries(ac_dxvk9 INTERFACE DXVK::D3D9)
else()
  # Keep the existing source-built DXVK target for Linux host/debug builds.
  add_library(ac_dxvk9 STATIC
    ${DXVK_UTIL_SOURCES}
    ${DXVK_GRAPHICS_SOURCES}
    ${CMAKE_CURRENT_SOURCE_DIR}/android_wsi.cpp)
endif()
~~~

The package path must contain lib/cmake/DXVKAndroid/DXVKAndroidConfig.cmake. The Android NDK toolchain may restrict package discovery to its sysroot; DXVKAndroid_DIR avoids ambiguity.

Do not add android_wsi.cpp to the Android target. Its functionality is already in libwsi.a.

## Keep in the game port

Keep these components unchanged:
- the D3D9 recompiler COM bridge (Direct3DCreate9, guest vtables and methods);
- the launcher and its Vulkan driver selection;
- game-owned ANativeWindow creation/destruction;
- game-specific render configuration, logs and settings;
- HUD, controls, frame generation and save-game features.

Check that the D3D9 bridge does not include internal headers from the old DXVK_SOURCE/src tree. Public Direct3D headers now come from DXVK::D3D9.

## Vulkan loader and window

Before the first Direct3DCreate9 call:
1. The launcher loads the selected Vulkan loader/driver and obtains its vkGetInstanceProcAddr.
2. It calls dxvkAndroidSetInstanceProcAddr(gipa).
3. It passes the current window through dxvkAndroidSetWindow(window).
4. It obtains an opaque HWND-compatible handle through dxvkAndroidGetWindowHandle() and uses it in D3D9 presentation parameters.
5. Only then does it create the D3D9 device.

Do not unload the loader until DXVK has stopped using it. When replacing/destroying the window, stop presentation first, call dxvkAndroidSetWindow(newWindow) or dxvkAndroidSetWindow(nullptr), then release the old reference.

dxvkAndroidGetWindowHandle() returns a generation handle, not the ANativeWindow address. Treat it as an opaque HWND; never dereference it.

## Render size and display modes

dxvkAndroidSetRenderSize(width, height) stores the selected render extent and updates ANativeWindow buffer geometry. A zero/native extent restores native geometry. WSI keeps physical display dimensions separate from buffer dimensions and exposes D3D9 display-mode enumeration.

Test separately:
- resolution changes without replacing the window;
- D3D9 device Reset;
- surface size/orientation changes;
- swapchain recreation;
- exit and relaunch.

## Migration order

1. Preserve the old target on a separate branch and capture an APK/log baseline.
2. Add SDK revision 3 to the Android build environment.
3. Switch only Android ac_dxvk9 to DXVK::D3D9; keep the old target for host/debug builds.
4. Remove the game-local Android WSI source from the Android link.
5. Verify Direct3DCreate9 and bridge symbols using a linker map/nm.
6. Build the APK and verify Vulkan instance/device, Android surface and first present.
7. Run game smoke tests and compare logs/FPS/graphics against 1.9.2b.
8. Keep the old migration fallback until device acceptance passes.

## Limitations

SDK revision 3 is confirmed by NDK build, ARM64 archive/SHA validation and CMake consumer link. It has not yet been confirmed by running FC2/FC3/Assassin's Creed on a device. Do not switch the production branch or remove the 1.9.2b fallback before device acceptance.
