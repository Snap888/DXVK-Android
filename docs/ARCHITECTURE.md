# Архитектура DXVK-Android

## 1. Два независимых build target

### Native Android ARM64 — основной target

Game recompiler / D3D9 bridge (per game)
          |
          v
DXVK Native D3D9 + DXSO + DXVK core (static ARM64)
          |
          +---- Android WSI (ANativeWindow)
          |
          +---- Vulkan loader bridge (launcher-provided GIPA)
          |
          v
Android Vulkan driver (Turnip/Freedreno/system/vendor)
          |
          v
GPU

Native target links DXVK sources into the Android app. It does not load Windows PE DLLs and does not require Wine for the current recompiler integration.

### Windows guest DLL — secondary target

Windows game (D3D8/9/10/11)
          |
          v
DXVK Windows PE DLLs (x86/x64)
          |
          v
Wine-compatible runtime + guest ABI translation
          |
          v
Vulkan loader/driver

This target is useful for Wine-based environments, but it is not the integration currently used by FC2/FC3/AC recompiler ports.

## 2. Shared and game-specific code

Shared repository owns:
- pinned upstream source revision and submodules;
- Android WSI implementation and patch set;
- Vulkan loader import bridge;
- ARM64 portability changes;
- native static-library build and package manifest;
- optional Windows PE build.

Each game repository owns:
- game/recompiler code;
- D3D9 bridge and game-specific resource/input behavior;
- ANativeWindow lifecycle handoff;
- launcher driver selection and Vulkan GIPA handoff;
- game-specific resolution, config, logs and caches.

HUD, touch controls, frame generation, save management, and vendor driver installation are not part of the DXVK core package.

## 3. Upstream source policy

Keep upstream DXVK source pinned by full commit SHA. Apply Android changes as a separate, reviewable patch set. Do not embed per-game optimizations or device workarounds into the shared core without a generic test and documented reason.

## 4. Android host and guest architectures

Native target: Android ARM64 / arm64-v8a. Windows PE target: separate x86 or x64 guest DLL selected by the Windows process, not by Android host ABI.

## 5. Runtime boundaries

DXVK translates Direct3D to Vulkan. It is not a Vulkan driver. Turnip/Freedreno, vendor drivers, Android loader, ANativeWindow and app lifecycle are external platform interfaces. Native WSI and loader integration must be validated for each Android device/runtime.
