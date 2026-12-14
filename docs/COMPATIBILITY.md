> **Основной target проекта — native Android ARM64 static library.** Таблица ниже описывает дополнительный сценарий Windows PE DLL через Wine. Native DXVK 2.6.2 ещё требует отдельной NDK сборки и device tests; см. [NATIVE_ANDROID.md](NATIVE_ANDROID.md).

# Матрица совместимости

## Статус

Ни одна комбинация не считается подтверждённой только потому, что DXVK собрался. Статус **Untested** означает отсутствие воспроизводимого теста на реальном Android runtime.

| Компонент | Категория | Статус | Примечание |
|---|---|---|---|
| DXVK 2.6.2 x64 DLL | Windows guest | Build target | CI build pending |
| DXVK 2.6.2 x86 DLL | Windows guest | Build target | CI build pending |
| Android ARM64 | Host | Untested | Сам по себе не обеспечивает x86/x64 DLL loading |
| Turnip / Freedreno | Vulkan driver | Untested per device | Нужен точный build/driver/GPU |
| Qualcomm vendor Vulkan | Vulkan driver | Untested per device | Нужны проверки WSI и памяти |
| Mali / vendor Vulkan | Vulkan driver | Untested per device | Совместимость не предполагается |
| Wine runtime | Compatibility layer | Runtime-specific | Фиксировать версию и патчи |
| box64 / FEX / другие трансляторы | Guest execution | Runtime-specific | Не являются частью DXVK |

## Тестовая запись

Каждый тест должен фиксировать:
- устройство и SoC/GPU;
- Android version/API;
- runtime и версию;
- архитектуру guest-процесса;
- DXVK package version/commit;
- Vulkan driver name/version/API;
- Vulkan extensions/features, важные для запуска;
- игру, сцену и настройки;
- FPS/frametime и длительность теста;
- визуальные дефекты;
- crash/ANR;
- DXVK и runtime logs.

## Критерии статуса

- **Build verified** — DLL успешно собраны и проверены как PE-файлы нужной архитектуры.
- **Loads** — DLL загружаются в указанном runtime.
- **Smoke tested** — тестовая D3D-сцена отображается корректно.
- **Game tested** — конкретная игра прошла обозначенный сценарий.
- **Stable** — длительный тест без критических ошибок; длительность и сценарий указаны.
- **Unsupported** — выявлена блокирующая несовместимость.

Статус относится только к конкретной комбинации версий, не ко всем устройствам семейства.
