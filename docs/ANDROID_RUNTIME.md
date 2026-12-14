> **Область документа:** Windows guest DLL через Wine/совместимый runtime. Это дополнительный сценарий. Текущие FC2/FC3/Assassin's Creed recompiler-порты используют native DXVK static library без Wine DLL ABI. Основной Android target описан в [NATIVE_ANDROID.md](NATIVE_ANDROID.md).

# Android runtime: практическая модель интеграции

## 1. Не смешивать host и guest

Android обычно работает на ARM64, но Windows-игра может быть 32- или 64-битной. DXVK DLL остаются PE-библиотеками Windows:

| Windows guest | Пакет DXVK |
|---|---|
| 32-bit | x86 DLL |
| 64-bit | x64 DLL |

ARM64 ABI Android не означает, что игре нужны ARM64 PE DLL. Совместимость обеспечивается Wine/runtime и механизмом запуска guest-кода.

## 2. Внешние зависимости

Для работы нужны все звенья:
1. Windows API compatibility runtime (обычно Wine или производный runtime).
2. Механизм исполнения guest-кода, если архитектура игры отличается от host.
3. Реализация Win32/Wine Vulkan loader bridge, совместимая с runtime.
4. Android Vulkan loader/driver.
5. Surface/WSI bridge, который корректно связывает окно игры с Android surface.

DXVK не реализует эти компоненты и не может заменить их.

## 3. Драйверы

DXVK использует Vulkan API, который предоставляет runtime. Возможные варианты на Android:
- системный vendor Vulkan driver;
- Turnip/Freedreno для поддерживаемых GPU;
- другие драйверы, если они доступны и совместимы с runtime.

Не копируйте произвольный `libvulkan.so` в каталог приложения. Путь загрузчика, ICD, vendor blobs и namespace Android зависят от устройства и runtime. Внешние драйверы должны устанавливаться отдельным поддерживаемым механизмом.

## 4. Что собирать при диагностике

Минимальный runtime report:
- Android release и API level;
- SoC и GPU;
- ABI host;
- архитектура Windows guest;
- Wine/runtime name, version и build;
- версия DXVK package и upstream commit;
- Vulkan loader и driver name/version;
- Vulkan API version и список доступных extensions;
- WSI/surface backend;
- DXVK logs, runtime logs и logcat.

## 5. Этапы Android-валидации

1. Runtime видит нужный Vulkan loader.
2. Wine Vulkan bridge создаёт Vulkan instance.
3. Перечисляется физическое устройство.
4. Создаётся Vulkan device с необходимыми функциями.
5. Создаётся swapchain на Android surface.
6. DXVK DLL загружаются в нужном guest процессе.
7. Тестовая D3D сцена выводится на экран.
8. Проверяются resize, pause/resume, surface recreation и повторный запуск.

Успешный пункт 4 не означает, что пройдены пункты 5–8.
