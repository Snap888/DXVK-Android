# Roadmap

## Phase 0 — Architecture and baseline

- [x] Создать RU/EN документацию.
- [x] Зафиксировать upstream DXVK 2.6.2 tag и commit prefix.
- [x] Проверить архитектуру FC2/FC3/AC: native DXVK 1.9.2b static D3D9/Vulkan, Android WSI, launcher loader handoff.
- [x] Отделить native Android target от Windows PE DLL target.
- [x] CI cross-build Windows PE DLL x86/x64 и проверить состав, архитектуру, SHA-256.
- [x] Добавить unit tests package validator; исправить ошибки фикстуры.
- [ ] Перенести native Android WSI и Vulkan loader integration на upstream 2.6.2.

## Phase 1 — Native Android 2.6.2

- [ ] Зафиксировать полный upstream commit SHA и submodule revisions.
- [ ] Android WSI backend на новом WsiDriver interface.
- [ ] Vulkan loader injection через launcher-provided vkGetInstanceProcAddr.
- [ ] ARM64 portability patches, отделённые от игровых изменений.
- [ ] D3D9 + DXSO + DXVK core static library для arm64-v8a.
- [ ] SPIR-V shader generation и validation.
- [ ] CI NDK build и manifest.
- [ ] Smoke test: load library, create Vulkan device, present frame.

## Phase 2 — Shared package and game adapters

- [ ] Стабильный package layout для native Android target.
- [ ] Общий integration contract для FC2/FC3/AC.
- [ ] Тонкие game-specific adapters без копирования DXVK source.
- [ ] Per-game config/log/cache separation.
- [ ] Versioned package selection and rollback.
- [ ] Документировать миграцию с native 1.9.2b на 2.6.2.

## Phase 3 — Device compatibility

- [ ] Qualcomm Turnip/Freedreno matrix (Adreno 610/740 and newer).
- [ ] Qualcomm vendor Vulkan matrix.
- [ ] Mali/vendor Vulkan investigation.
- [ ] Vulkan feature capability gating.
- [ ] Surface lifecycle, resize, rotation and swapchain recreation tests.
- [ ] Memory/performance profiling.
- [ ] FC2, FC3 and Assassin's Creed runtime/game tests.

## Phase 4 — Release

- [ ] Native Android ARM64 preview archive + checksums.
- [ ] Source patch set and reproducible build metadata.
- [ ] Stable integration API.
- [ ] Device test records and known-issues list.
- [ ] Stable release policy.

## Secondary target — Windows PE DLL

- [x] DXVK 2.6.2 x86/x64 CI build.
- [x] PE machine type, required DLLs and SHA-256 validation.
- [ ] Optional permanent release artifacts.

## Current truth

CI run #9 proves Windows PE x86/x64 cross-compilation and package validation only. It does not prove Android native compatibility. The primary milestone remains a successful NDK build and runtime smoke test for native Android ARM64.
\n\n## Native Android ARM64 progress\n\n- [x] Pin upstream DXVK 2.6.2 and NDK 27.3.13750724.\n- [x] Build D3D9, DXSO, DXVK core, Vulkan common, SPIR-V, utility and Android WSI static archives for AArch64.\n- [x] Validate all seven archive architectures and SHA-256; upload CI artifact.\n- [x] Export the Android ANativeWindow and selected Vulkan loader bridge symbols in `libwsi.a`.\n- [ ] Verify relocatable CMake/pkg-config consumer link in CI.\n- [ ] Test Android surface, swapchain, present, resize/rotation and lifecycle on device.\n- [ ] Integrate the shared package into FC2, FC3 and Assassin's Creed and run game-specific regression tests.\n