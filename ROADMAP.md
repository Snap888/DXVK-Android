# Roadmap

## Phase 0 — Architecture and baseline

- [x] Создать RU/EN документацию.
- [x] Зафиксировать upstream DXVK 2.6.2 tag и commit prefix.
- [x] Проверить архитектуру FC2/FC3/AC: native DXVK 1.9.2b static D3D9/Vulkan, Android WSI, launcher loader handoff.
- [x] Отделить native Android target от Windows PE DLL target.
- [x] CI cross-build Windows PE DLL x86/x64 и проверить состав, архитектуру, SHA-256.
- [x] Добавить unit tests package validator; исправить ошибки фикстуры.
- [x] Перенести native Android WSI и Vulkan loader integration на upstream 2.6.2.

## Phase 1 — Native Android 2.6.2

- [x] Зафиксировать полный upstream commit SHA и submodule revisions.
- [x] Android WSI backend на новом WsiDriver interface.
- [x] Vulkan loader injection через launcher-provided vkGetInstanceProcAddr.
- [x] ARM64 portability patches, отделённые от игровых изменений.
- [x] D3D9 + DXSO + DXVK core static library для arm64-v8a.
- [x] SPIR-V shader generation и validation.
- [x] CI NDK build и manifest.
- [x] CMake consumer link smoke test с --no-undefined.
- [x] Build signed NativeActivity smoke APK for Android ARM64.
- [ ] Device smoke test: install APK, load library, create Vulkan device, present frame.

## Phase 2 — Shared package and game adapters

- [x] Package layout revision 3: relocatable CMake/pkg-config, RU/EN guides, licenses, manifest.
- [x] Общий integration contract для FC2/FC3/AC.
- [ ] Тонкие game-specific adapters без копирования DXVK source.
- [ ] Per-game config/log/cache separation.
- [ ] Versioned package selection and rollback.
- [x] Документировать миграцию с native 1.9.2b на 2.6.2.

## Phase 3 — Device compatibility

- [ ] Qualcomm Turnip/Freedreno matrix (Adreno 610/740 and newer).
- [ ] Qualcomm vendor Vulkan matrix.
- [ ] Mali/vendor Vulkan investigation.
- [ ] Vulkan feature capability gating.
- [ ] Surface lifecycle, resize, rotation and swapchain recreation tests.
- [ ] Memory/performance profiling.
- [ ] FC2, FC3 and Assassin's Creed runtime/game tests.

## Phase 4 — Release

- [x] Versioned native Android ARM64 preview bundle + checksums uploaded as a 30-day Actions artifact (not a permanent release).
- [ ] Source patch set and reproducible build metadata.
- [ ] Stable integration API.
- [ ] Device test records and known-issues list.
- [ ] Stable release policy.

## Secondary target — Windows PE DLL

- [x] DXVK 2.6.2 x86/x64 CI build.
- [x] PE machine type, required DLLs and SHA-256 validation.
- [ ] Optional permanent release artifacts.

## Current truth

Windows CI run #48 proves PE x86/x64 cross-compilation and package validation. Native CI run #37 also passed four unit tests for ARM64 archive and package validation. Native Android CI run #37 proves the ARM64 build, archive hashes, CMake consumer link and package metadata. Native validator unit tests are included in the latest native workflow run. The installable smoke APK CI run #3 proves APK packaging only. None of these prove Android device/game runtime compatibility.


## Native Android ARM64 progress

- [x] Pin upstream DXVK 2.6.2 and NDK 27.3.13750724.
- [x] Build D3D9, DXSO, DXVK core, Vulkan common, SPIR-V, utility and Android WSI static archives for AArch64.
- [x] Validate all seven archive architectures and SHA-256; upload CI artifact.
- [x] Export the Android ANativeWindow and selected Vulkan loader bridge symbols in `libwsi.a`.
- [x] Verify relocatable CMake consumer link in CI; validate pkg-config metadata and archive hashes.
- [ ] Test Android surface, swapchain, present, resize/rotation and lifecycle on device.
- [ ] Integrate the shared package into FC2, FC3 and Assassin's Creed and run game-specific regression tests.
