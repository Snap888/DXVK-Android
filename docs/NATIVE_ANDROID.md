# Нативный DXVK 2.6.2 для Android

**Основная цель DXVK-Android** — отдельная переносимая сборка upstream DXVK 2.6.2 как native D3D9/Vulkan static library для ARM64 Android recompiler-портов. Это отличается от обычной Windows DLL-сборки DXVK.

**Статус:** native NDK build [run #37](https://github.com/Snap888/DXVK-Android/actions/runs/49349940390) прошёл для package revision 3. Семь статических архивов прошли AArch64 и SHA-256 validation; CMake consumer успешно слинковался с `--no-undefined`; revision 3 включает relocatable CMake/pkg-config, RU/EN guides и лицензии. CI также собрал NativeActivity smoke APK для проверки system Vulkan loader, GIPA handoff, D3D9 device creation и Clear/Present; APK ещё не запускался на физическом устройстве. Revision 4 находится в CI: он сбрасывает записанные command buffers до повторного использования descriptor pools, устраняя опасный порядок освобождения ресурсов для Adreno Vulkan drivers; добавлена regression unit-проверка. Runtime/game acceptance пока не подтверждена. [ARM64 artifact revision 3](https://github.com/Snap888/DXVK-Android/actions/runs/49349940390/artifacts/16788934905).

## Существующая интеграция в игровые порты

Проверены исходники:
- Snap888/far-cry-2-android, ветка feature/touch-look-toggle-controls;
- Snap888/far-cry-3-android, ветка mod_3;
- Snap888/assassins-creed-android, ветка main.

Во всех трёх проектах есть отдельный каталог gfx/dxvk9. Его CMake target собирает DXVK native 1.9.2b как статическую библиотеку с DXVK_NATIVE, D3D9, Vulkan и собственным android_wsi.cpp. Исходник DXVK фиксируется commit SHA, подготавливается скриптом prepare.py, а встроенные шейдеры генерируются отдельно. Launcher загружает выбранный Vulkan driver и передаёт vkGetInstanceProcAddr в DXVK через Android bridge.

Это фактическая целевая модель для общего репозитория.

## Два разных вида артефактов

| Вариант | Назначение | Статус |
|---|---|---|
| Native Android ARM64 static library | Интеграция в recompiler-порты без Wine DLL ABI | Основная цель; CI build, package validation и CMake consumer link прошли; runtime tests pending |
| Windows PE DLL x86/x64 | Использование в Wine/совместимых Windows runtime | Дополнительная сборка; CI 2.6.2 уже проходит |

Windows DLL не заменяют native Android library. Их нельзя просто скопировать в каталог gfx/dxvk9 и ожидать работу с текущим D3D9 bridge.

## Целевой native pipeline

1. Зафиксировать upstream DXVK v2.6.2 полным commit SHA и submodules.
2. Подготовить отдельный Android patch set: WSI через ANativeWindow, импорт Vulkan loader entrypoint, Android/ARM64 portability fixes.
3. Сохранить upstream D3D9/DXVK/ DXSO код без game-specific изменений.
4. Собрать D3D9 + DXVK + DXSO как статическую ARM64 библиотеку с NDK.
5. Генерировать и валидировать встроенные SPIR-V shaders для целевой Vulkan версии.
6. Проверять ABI, экспортируемые bridge symbols, manifest и SHA-256.
7. Интегрировать один и тот же пакет в FC2/FC3/AC через тонкий game adapter.
8. Выполнить device tests на реальном Android GPU/драйвере.

## Разделение ответственности

Общий native пакет включает DXVK source revision, Android patch set, D3D9 static target, WSI и Vulkan loader bridge. Он не должен содержать игровой код, HUD, настройки управления, frame generation или установку vendor Vulkan drivers.

Каждый игровой проект отвечает за создание ANativeWindow, передачу окна и Vulkan loader, D3D9 bridge для своего recompiler, параметры разрешения и жизненный цикл игры. Turnip/Freedreno и системный Vulkan driver остаются внешними зависимостями.

## Ограничения

- Upstream DXVK 2.6.2 не имеет готового Android WSI backend для этого сценария.
- Android native port требует адаптации WSI API и Vulkan loader.
- DXVK 2.6.2 нельзя считать совместимым с текущими патчами 1.9.2b до успешной сборки и runtime теста.
- Успешный NDK build не подтверждает корректный present, работу всех D3D9 возможностей или стабильность в игре.

## Приёмка

Первый milestone — сборка static ARM64 target и CMake consumer link завершены. Следующий milestone — проверка загрузки и present в одном игровом порту. Затем проверить FC2, FC3 и Assassin's Creed отдельно. Не заявлять общую совместимость на основании одной сборки.
