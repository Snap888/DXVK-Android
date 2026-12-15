# DXVK-Android

**Reusable native DXVK 2.6.2 for Android ARM64 game recompiler ports.**

[Русская версия](README.md) · [Documentation](docs/README.en.md) · [Roadmap](ROADMAP.md)

> **Current stage:** native Android ARM64 SDK revision 3 passed the build, four validator unit tests, CMake consumer link and package validation in [CI run #46](https://github.com/Snap888/DXVK-Android/actions/runs/49488599150). Windows PE DLLs for x86/x64 passed in [CI run #53](https://github.com/Snap888/DXVK-Android/actions/runs/49350535497). A smoke APK was built in [run #8](https://github.com/Snap888/DXVK-Android/actions/runs/49488876326), but physical-device Android runtime/game testing is still pending.

## Project goal

Move shared DXVK native source, Android WSI, Vulkan loader bridge, ARM64 portability fixes, and build scripts out of individual game repositories into one maintained project. FC2, FC3, and Assassin's Creed should consume one pinned DXVK version and shared Android patch set, while game code and each D3D9 recompiler bridge remain in their respective repositories.

## Existing integration

The [Far Cry 2](https://github.com/Snap888/far-cry-2-android), [Far Cry 3](https://github.com/Snap888/far-cry-3-android), and [Assassin's Creed](https://github.com/Snap888/assassins-creed-android) repositories use the same architecture:

- gfx/dxvk9 builds DXVK native 1.9.2b as a static library;
- DXVK_NATIVE, D3D9, DXVK core, DXSO, and Vulkan are used;
- android_wsi.cpp connects DXVK to ANativeWindow;
- the launcher selects the Vulkan driver and passes vkGetInstanceProcAddr;
- the source revision is pinned by full Git SHA, with separate preparation and shader-generation scripts.

This is the primary target architecture for DXVK-Android.

## Version and artifacts

| Target | Status |
|---|---|
| Upstream DXVK 2.6.2 | Pinned to tag v2.6.2, commit prefix 9d6f54a |
| Native Android ARM64 static D3D9 library | CI run #43 passed: seven AArch64 archives, four validator tests, CMake consumer link, relocatable pkg-config and final package verification; device runtime pending |
| Windows PE DLL x86/x64 | CI run #53 successfully built and validated both PE architectures |

**Important:** Windows PE DLLs for Wine and a native Android static library are different artifacts. Windows DLLs cannot replace the libdxvk library used by the current recompiler D3D9 bridge.

## Native build plan

1. Pin upstream v2.6.2 and submodules.
2. Port Android WSI to the DXVK 2.6.2 WsiDriver API.
3. Add safe Vulkan loader import using the launcher's vkGetInstanceProcAddr.
4. Isolate only the required ARM64 portability patches.
5. Build D3D9 + DXSO + DXVK core as an ARM64 static library with the Android NDK.
6. Generate and validate embedded SPIR-V shaders.
7. Validate ABI, symbols, manifest, and SHA-256.
8. Integrate one shared package into FC2/FC3/AC through thin game-specific adapters.
9. Test loading, Vulkan device creation, presentation, relaunch, and game scenes on a real device.

## Responsibility boundaries

The shared project does not include game code, HUD, control settings, frame generation, save games, or Turnip/Freedreno installation. The Vulkan driver remains an external dependency. Each game port owns ANativeWindow, lifecycle, Vulkan loader handoff, and its D3D9 bridge.

## CI artifacts
- [Android runtime smoke APK](https://github.com/Snap888/DXVK-Android/actions/runs/49488876326/artifacts/16855210791) — signed APK to test the system Vulkan loader, D3D9 device creation and present on an ARM64 device.

- [Native Android ARM64 build run #46](https://github.com/Snap888/DXVK-Android/actions/runs/49488599150) — package revision 3, seven ARM64 archives, four validator tests, CMake consumer link and final package validation passed. Artifact: [dxvk-native-2.6.2-android-arm64-r3](https://github.com/Snap888/DXVK-Android/actions/runs/49488599150/artifacts/16853908911). [Versioned preview bundle](https://github.com/Snap888/DXVK-Android/actions/runs/49343632421) (30-day CI artifact).
- [Windows x86/x64 build run #53](https://github.com/Snap888/DXVK-Android/actions/runs/49350535497) — both PE DLL architectures passed.

The native package has not yet been tested inside a game on an Android device; the manifest correctly records `runtime_tested: false`.

## Documentation

- [Native Android target](docs/NATIVE_ANDROID.en.md)
- [Game-port migration to SDK 2.6.2](docs/MIGRATION_NATIVE.en.md)
- [Android adapter design](docs/ADAPTER_DESIGN.en.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Build guide](docs/BUILD.md)
- [Integration](docs/INTEGRATION.md)
- [Configuration](docs/CONFIGURATION.md)
- [Testing](docs/TESTING.md)
- [Compatibility](docs/COMPATIBILITY.md)
- [Roadmap](ROADMAP.md)

## Licensing

DXVK uses the zlib license. Android adaptations and additional components must preserve upstream notices and their own licenses. See LICENSES.md.
