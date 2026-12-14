# Диагностика

## DXVK не загружается

Проверьте:
- правильную архитектуру DLL (x86/x64);
- фактический каталог загрузки DLL;
- Wine DLL overrides;
- отсутствие конфликтующих старых DLL;
- соответствие runtime ABI;
- логи Wine и DXVK.

## Игра запускается через WineD3D

Проверьте overrides и наличие DXVK log. Само наличие DLL в файловой системе не доказывает, что она загружена.

## Ошибка Vulkan instance/device

Соберите:
- Vulkan loader/runtime log;
- имя и версию драйвера;
- список instance/device extensions;
- сообщения о missing features;
- сведения о runtime и Android версии.

Не пытайтесь лечить это случайным копированием `libvulkan.so` или заменой системного драйвера. Драйвер должен поставляться и устанавливаться поддерживаемым способом для устройства.

## Чёрный экран / swapchain

Проверить:
- surface lifecycle и recreation;
- формат и цветовое пространство;
- present mode;
- размер поверхности и ориентацию;
- runtime WSI bridge;
- DXVK log и Android logcat.

## Вылет или нехватка памяти

Зафиксировать полный лог и точку сбоя. Сравнить с базовым профилем без HUD и с консервативными настройками игры. Не увеличивать лимиты памяти без понимания реального бюджета GPU/Android.

## Что приложить к bug report

Шаблон:
- устройство / SoC / GPU:
- Android/API:
- runtime + версия:
- guest architecture:
- DXVK package version + commit:
- Vulkan driver + version:
- игра + точный сценарий:
- ожидаемое поведение:
- фактическое поведение:
- DXVK log:
- runtime log:
- logcat:
- воспроизводимость:
