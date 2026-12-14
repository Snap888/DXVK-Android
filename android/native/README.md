# Android native WSI bridge

This directory contains the shared DXVK 2.6.2 Android WSI implementation.

## Public bridge

- dxvkAndroidSetWindow(ANativeWindow*) — set or replace the current window; the bridge acquires its own reference.
- dxvkAndroidGetWindowHandle() — return an opaque HWND-compatible handle expected by existing D3D9 recompiler bridges. A new generation handle is assigned on each window replacement; it is not the ANativeWindow pointer.
- dxvkAndroidSetRenderSize(width, height) — set buffer geometry; pass zero dimensions to restore native geometry.
- dxvkAndroidSetInstanceProcAddr(PFN_vkGetInstanceProcAddr) — provide the Vulkan entry point from the launcher-selected driver.
- dxvkAndroidGetInstanceProcAddr() — internal DXVK loader hook.

The WSI keeps physical display dimensions separate from ANativeWindow buffer geometry and exposes the shared 25/50/75%, native, 1280x720 and requested render-size modes. The no-custom-size path exposes common PC resolutions plus the current display mode. The caller must set the Vulkan entry point and window before creating the first D3D9 device. Call dxvkAndroidSetWindow(nullptr) before releasing a destroyed window. Keep the selected Vulkan driver loaded for as long as DXVK may call its function pointers.

## Implementation notes

- WSI backend implements the DXVK 2.6.2 WsiDriver interface.
- Surface creation uses VK_KHR_android_surface and the current ANativeWindow.
- EDID/HDR metadata is not exposed by this initial Android backend.
- The backend currently exposes one logical display and reports the current window dimensions.
- This is an initial compile target; resize, rotation, lifecycle and present behavior require device testing.
