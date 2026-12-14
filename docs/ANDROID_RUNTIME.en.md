> **Scope:** Windows guest DLL through Wine/compatible runtime. This is the secondary scenario. Current FC2/FC3/Assassin's Creed recompiler ports use a native DXVK static library without the Wine DLL ABI. See [NATIVE_ANDROID.en.md](NATIVE_ANDROID.en.md) for the primary Android target.

# Android runtime integration model

DXVK 2.6.2 Windows DLLs are not Android ELF libraries. They must be loaded by Wine or a compatible Windows API runtime. The Android host ABI and Windows guest architecture are separate concerns.

## Required layers

1. Wine or compatible Windows API runtime.
2. Guest-code execution/translation path when guest and host architectures differ.
3. Runtime-compatible Vulkan loader bridge.
4. Android Vulkan loader and device driver.
5. WSI/surface bridge connecting the guest window to Android's surface lifecycle.

DXVK implements none of the runtime, CPU translation, Android driver installation, or surface bridge layers.

## Guest DLL architecture

- 32-bit Windows process → x86 DXVK DLL package.
- 64-bit Windows process → x64 DXVK DLL package.

Do not select DLL architecture based only on Android's ARM64 ABI.

## Driver separation

System vendor Vulkan drivers and optional Turnip/Freedreno drivers are external dependencies. Do not bundle proprietary driver blobs in the generic DXVK package. Do not copy arbitrary `libvulkan.so` files into app directories.

## Validation sequence

Verify Vulkan instance creation, physical device enumeration, device creation, Android surface/swapchain creation, DLL loading, a D3D smoke scene, resize/pause/resume, surface recreation, and repeated launch. A successful Vulkan device creation alone does not establish Android game compatibility.
