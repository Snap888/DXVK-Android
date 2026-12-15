# Native DXVK 2.6.2 for Android

The **primary goal of DXVK-Android** is a reusable upstream DXVK 2.6.2 native D3D9/Vulkan static library for ARM64 Android recompiler ports. This is different from a regular Windows DLL build.

**Status:** native NDK build [run #37](https://github.com/Snap888/DXVK-Android/actions/runs/49347023730) passed. All seven static archives passed AArch64 and SHA-256 validation; the CMake consumer linked with `--no-undefined`; package revision 3 included relocatable CMake/pkg-config metadata, RU/EN guides and license notices. CI also built an installable NativeActivity smoke APK to test the system Vulkan loader, GIPA handoff, D3D9 device creation and Clear/Present. The APK has not yet been run on a physical device; Android runtime/game tests are awaiting device logs. Revision 4 adds an Adreno-safe command-pool reset order: recorded command buffers are invalidated before descriptor pools and referenced resources are recycled. A regression test covers the patch; CI is pending. [Latest ARM64 artifact](https://github.com/Snap888/DXVK-Android/actions/runs/49347023730/artifacts/16787573543).

## Existing game-port integration

The following source trees were inspected:
- Snap888/far-cry-2-android, branch feature/touch-look-toggle-controls;
- Snap888/far-cry-3-android, branch mod_3;
- Snap888/assassins-creed-android, branch main.

All three projects contain a separate gfx/dxvk9 directory. Its CMake target builds DXVK native 1.9.2b as a static library with DXVK_NATIVE, D3D9, Vulkan, and a custom android_wsi.cpp. The source revision is pinned by full commit SHA, prepared by prepare.py, and embedded shaders are generated separately. The launcher selects a Vulkan driver and passes vkGetInstanceProcAddr into DXVK through an Android bridge.

This is the actual target architecture for the shared repository.

## Two different artifact types

| Artifact | Purpose | Status |
|---|---|---|
| Native Android ARM64 static library | Integration into recompiler ports without Wine DLL ABI | Primary goal; CI build, package validation and CMake consumer link passed; runtime tests pending |
| Windows PE DLL x86/x64 | Use in Wine-compatible Windows runtimes | Secondary build; DXVK 2.6.2 CI already passes |

Windows DLLs do not replace the native Android library. They cannot simply be copied into gfx/dxvk9 and expected to work with the existing D3D9 bridge.

## Native build pipeline

1. Pin upstream DXVK v2.6.2 by full commit SHA and submodules.
2. Maintain a separate Android patch set: ANativeWindow WSI, imported Vulkan loader entry point, and Android/ARM64 portability fixes.
3. Keep upstream D3D9/DXVK/DXSO code free of game-specific changes.
4. Build D3D9 + DXVK + DXSO as an ARM64 static library with the Android NDK.
5. Generate and validate embedded SPIR-V shaders for the selected Vulkan target.
6. Validate ABI, bridge symbols, manifest, and SHA-256.
7. Integrate the same package into FC2/FC3/AC through thin game adapters.
8. Run device tests on real Android GPUs and drivers.

## Separation of responsibilities

The shared native package contains the DXVK source revision, Android patch set, D3D9 static target, WSI, and Vulkan loader bridge. It must not contain game code, HUD, control settings, frame generation, or vendor Vulkan driver installation.

Each game project owns ANativeWindow creation, window and Vulkan loader handoff, its recompiler-specific D3D9 bridge, resolution settings, and game lifecycle. Turnip/Freedreno and the system Vulkan driver remain external dependencies.

## Limitations

- Upstream DXVK 2.6.2 does not provide the required ready-made Android WSI backend.
- The native Android port needs WSI API and Vulkan loader adaptation.
- DXVK 2.6.2 must not be considered compatible with the existing 1.9.2b patches until build and runtime tests pass.
- A successful NDK build does not prove correct presentation, full D3D9 feature support, or game stability.

## Acceptance

The first milestone—building the native ARM64 static target and linking a CMake consumer—is complete. The next milestone is validating loading and presentation inside one game port. Then test FC2, FC3, and Assassin's Creed independently. Do not claim general compatibility based on compilation alone.
