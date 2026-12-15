# Testing and acceptance criteria

## Stage A — Native Android CI/package (run #43 passed)

- Pin the full upstream commit and NDK toolchain.
- Build D3D9, DXSO, DXVK core, Vulkan common, SPIR-V, util and Android WSI for AArch64.
- Validate ELF architecture and SHA-256 for all seven archives.
- Link an Android NDK CMake consumer with --no-undefined.
- Validate relocatable CMake/pkg-config metadata, RU/EN package guides and license notices.
- Preserve the package manifest and CI artifact.

## Stage B — Native Android runtime (not yet performed)

On a real device and selected Vulkan driver:
- verify launcher GIPA handoff;
- create Vulkan instance and device;
- create Android surface and swapchain;
- present the first frame;
- test render-size changes, D3D9 Reset, rotation, surface recreation, exit and relaunch.

Repeat with the system Vulkan loader and Turnip/Freedreno separately. A successful CI build does not prove runtime compatibility.

## Stage C — D3D9 functional tests

Minimum coverage: device creation, textures, depth buffers, render targets, shaders, buffers and present. Include memory pressure and a long-running test.

## Stage D — Per-game tests

For each game independently:
- reach the main menu;
- load a save/level;
- play for 15–30 minutes;
- test resolution changes;
- inspect textures, water, shadows and post effects;
- exit and relaunch;
- preserve logs and device/driver details.

## Secondary target — Windows PE DLL through Wine

The x86/x64 CI pipeline validates required DLLs, PE machine types and SHA-256. Wine runtime loading and D3D10/11/DXGI functional tests are separate from the native Android target.

## Acceptance

Do not label the package Android-compatible based on cross-compilation alone. Runtime loading and at least one published test record from a real device are required. Claim game compatibility separately for each tested title.

## Runtime smoke APK — ready for device testing

CI run #5 built and signed a NativeActivity APK for arm64-v8a / Android API 26+. It loads the system libvulkan.so, passes GIPA to DXVK, sets ANativeWindow, creates a D3D9 device, and repeatedly clears/presents frames.

[Download the APK from the Actions artifact](https://github.com/Snap888/DXVK-Android/actions/runs/49352266198/artifacts/16789492650).

On-device test:

~~~sh
adb logcat -c
adb install -r dxvk-android-runtime-smoke.apk
adb shell am start -n org.snap888.dxvkandroidsmoke/android.app.NativeActivity
adb logcat -s DXVK-Android-Smoke DXVK-Android-WSI
~~~

Success is indicated by "D3D9 device created successfully" and repeated "present OK" messages. If it fails, provide the full DXVK-Android-Smoke log from launch. This APK uses the system Vulkan loader; custom Turnip injection and game ports are not covered. Each CI build uses a new debug signing key, so uninstall the previous package before updating: adb uninstall org.snap888.dxvkandroidsmoke.
