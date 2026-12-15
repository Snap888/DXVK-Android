# DXVK-Android

**Универсальная native-сборка DXVK 2.6.2 для Android ARM64 recompiler-портов.**

[English](README.en.md) · [Документация](docs/README.md) · [Roadmap](ROADMAP.md)

> **Текущий этап:** native Android ARM64 SDK revision 3 прошёл сборку, четыре unit tests валидатора, CMake consumer link и package validation в [CI run #46](https://github.com/Snap888/DXVK-Android/actions/runs/49488599150). Windows PE DLL x86/x64 успешно собраны в [CI run #53](https://github.com/Snap888/DXVK-Android/actions/runs/49350535497). Smoke APK собран в [run #8](https://github.com/Snap888/DXVK-Android/actions/runs/49488876326), но физический Android runtime/game test ещё не выполнялся.

## Цель

Вынести общий DXVK native source, Android WSI, Vulkan loader bridge, ARM64 portability fixes и сборочные сценарии из отдельных игровых репозиториев в один сопровождаемый проект. FC2, FC3 и Assassin's Creed должны использовать одну закреплённую версию DXVK и общий набор Android-патчей, а игровой код и D3D9 recompiler bridge должны оставаться в соответствующих игровых репозиториях.

## Исходная интеграция

В репозиториях [Far Cry 2](https://github.com/Snap888/far-cry-2-android), [Far Cry 3](https://github.com/Snap888/far-cry-3-android) и [Assassin's Creed](https://github.com/Snap888/assassins-creed-android) обнаружен одинаковый подход:

- gfx/dxvk9 собирает DXVK native 1.9.2b как static library;
- используется DXVK_NATIVE, D3D9, DXVK core, DXSO и Vulkan;
- android_wsi.cpp связывает DXVK с ANativeWindow;
- launcher выбирает Vulkan driver и передаёт vkGetInstanceProcAddr;
- source revision фиксируется полным Git SHA, подготовка и генерация shaders выполняются отдельно.

Эта архитектура является основной целью DXVK-Android.

## Версия и артефакты

| Target | Статус |
|---|---|
| Upstream DXVK 2.6.2 | Закреплён tag v2.6.2, commit prefix 9d6f54a |
| Native Android ARM64 static D3D9 library | CI run #43 passed: seven ARM64 archives, 4 validator tests, CMake consumer link and package validation; device runtime pending |
| Windows PE DLL x86/x64 | CI run #53 успешно собрал и провалидировал обе PE-архитектуры |

**Важно:** Windows PE DLL для Wine и native Android static library — разные артефакты. Windows DLL нельзя использовать как замену libdxvk в текущем recompiler D3D9 bridge.

## План native build

1. Pin upstream v2.6.2 и submodules.
2. Перенести Android WSI на WsiDriver API DXVK 2.6.2.
3. Добавить безопасный Vulkan loader import через launcher-provided vkGetInstanceProcAddr.
4. Выделить только необходимые ARM64 portability patches.
5. Собирать D3D9 + DXSO + DXVK core как ARM64 static library через Android NDK.
6. Генерировать и валидировать встроенные SPIR-V shaders.
7. Проверять ABI, symbols, manifest и SHA-256.
8. Интегрировать единый пакет в FC2/FC3/AC через тонкие game-specific адаптеры.
9. Проверить загрузку, Vulkan device, present, повторный запуск и игровые сцены на реальном устройстве.

## Границы ответственности

Общий проект не включает игровой код, HUD, настройки управления, frame generation, сохранения или установку Turnip/Freedreno. Vulkan driver остаётся внешней зависимостью. Каждый игровой порт отвечает за ANativeWindow, lifecycle, Vulkan loader handoff и свой D3D9 bridge.

## CI artifacts
- [Android runtime smoke APK](https://github.com/Snap888/DXVK-Android/actions/runs/49488876326/artifacts/16855210791) — подписанный APK для проверки system Vulkan loader, D3D9 device и present на ARM64 устройстве.

- [Native Android ARM64 build run #46](https://github.com/Snap888/DXVK-Android/actions/runs/49488599150) — package revision 3, seven ARM64 archives, four validator tests, CMake consumer link and final package validation passed. Artifact: [dxvk-native-2.6.2-android-arm64-r3](https://github.com/Snap888/DXVK-Android/actions/runs/49488599150/artifacts/16853908911). [Versioned preview bundle](https://github.com/Snap888/DXVK-Android/actions/runs/49343632421) (30-day CI artifact).
- [Windows x86/x64 build run #53](https://github.com/Snap888/DXVK-Android/actions/runs/49350535497) — both PE DLL architectures passed.

Native package has not yet been tested in a game on Android; the manifest correctly records `runtime_tested: false`.

## Документация

- [Нативный Android target](docs/NATIVE_ANDROID.md)
- [Миграция игровых портов на SDK 2.6.2](docs/MIGRATION_NATIVE.md)
- [Проектирование Android adapter](docs/ADAPTER_DESIGN.md)
- [Архитектура](docs/ARCHITECTURE.md)
- [Сборка DXVK 2.6.2](docs/BUILD.md)
- [Интеграция](docs/INTEGRATION.md)
- [Конфигурация](docs/CONFIGURATION.md)
- [Тестирование](docs/TESTING.md)
- [Совместимость](docs/COMPATIBILITY.md)
- [Roadmap](ROADMAP.md)

## Лицензии

DXVK использует zlib license. Android-адаптации и дополнительные компоненты должны сохранять upstream notices и собственные лицензии. См. [LICENSES.md](LICENSES.md).
