# Миграция игровых портов с DXVK native 1.9.2b на SDK 2.6.2

**Статус:** инструкция для FC2/FC3/Assassin's Creed. Сборка и CMake consumer link SDK revision 3 прошли CI; игровые runtime-тесты ещё не выполнялись.

## Что меняется

Старый игровой target собирал исходники DXVK 1.9.2b внутри gfx/dxvk9 и добавлял game-local android_wsi.cpp. Новый пакет уже содержит:
- DXVK 2.6.2 D3D9, DXSO, DXVK core и зависимости;
- Android WSI на WsiDriver API версии 2.6.2;
- ANativeWindow lifecycle bridge;
- импорт PFN_vkGetInstanceProcAddr из выбранного launcher-ом Vulkan loader;
- полный набор заголовков и relocatable CMake/pkg-config metadata.

**Важно:** не компилируй старый android_wsi.cpp одновременно с новым пакетом. Он определяет те же bridge/WSI symbols и приведёт к дублированию. Не линкуй только libdxvk_d3d9.a: используй готовый CMake target, который включает весь archive group.

## CMake migration

SDK распаковывается в стабильный каталог, например ${CMAKE_SOURCE_DIR}/third_party/dxvk-native. Для Android cross-build задавай точный путь к package config:

~~~cmake
if(ANDROID)
  set(DXVKAndroid_DIR
      "${CMAKE_SOURCE_DIR}/third_party/dxvk-native/lib/cmake/DXVKAndroid")
  find_package(DXVKAndroid CONFIG REQUIRED)

  add_library(ac_dxvk9 INTERFACE)
  target_link_libraries(ac_dxvk9 INTERFACE DXVK::D3D9)
else()
  # Keep the existing source-built DXVK target for Linux host/debug builds.
  add_library(ac_dxvk9 STATIC
    ${DXVK_UTIL_SOURCES}
    ${DXVK_GRAPHICS_SOURCES}
    ${CMAKE_CURRENT_SOURCE_DIR}/android_wsi.cpp)
endif()
~~~

Путь пакета должен быть реальным каталогом, содержащим lib/cmake/DXVKAndroid/DXVKAndroidConfig.cmake. Android NDK toolchain может ограничивать поиск пакетов sysroot-ом; DXVKAndroid_DIR снимает неоднозначность.

Не добавляй android_wsi.cpp в Android target. Его функциональность уже находится в libwsi.a.

## Сохранить в игровом порту

Оставь без изменений:
- D3D9 recompiler COM bridge (Direct3DCreate9, guest vtables и методы);
- launcher и его выбор Vulkan driver;
- игровой код создания/уничтожения ANativeWindow;
- game-specific render configuration, логи и настройки;
- HUD, управление, frame generation и сохранения.

Проверь, что игровой D3D9 bridge не включает внутренние заголовки из старого каталога DXVK_SOURCE/src. Публичные Direct3D headers теперь берутся из DXVK::D3D9.

## Vulkan loader и окно

Перед первым Direct3DCreate9:
1. Launcher загружает выбранный Vulkan loader/driver и получает его vkGetInstanceProcAddr.
2. Вызывает dxvkAndroidSetInstanceProcAddr(gipa).
3. Передаёт действующее окно через dxvkAndroidSetWindow(window).
4. Получает opaque HWND-compatible handle через dxvkAndroidGetWindowHandle() и использует его в D3D9 presentation parameters.
5. Только затем создаёт D3D9 device.

Не выгружай loader до завершения DXVK. При замене/уничтожении окна сначала останови present, вызови dxvkAndroidSetWindow(newWindow) либо dxvkAndroidSetWindow(nullptr), затем освобождай старую ссылку.

dxvkAndroidGetWindowHandle() возвращает generation handle, а не адрес ANativeWindow. Считай его непрозрачным HWND и не разыменовывай.

## Render size и режимы экрана

dxvkAndroidSetRenderSize(width, height) сохраняет выбранное разрешение и настраивает ANativeWindow buffer geometry. При нулевом/нативном размере восстанавливается native geometry. WSI отделяет физический размер экрана от размера буфера и выдаёт режимы разрешения для D3D9 enumeration.

Проверь отдельно:
- смену разрешения без пересоздания окна;
- Reset D3D9 device;
- изменение размера/ориентации surface;
- повторное создание swapchain;
- выход и повторный запуск.

## Порядок миграции

1. Сохрани старый target на отдельной ветке и зафиксируй APK/log baseline.
2. Добавь SDK revision 3 в Android build environment.
3. Переключи только Android ac_dxvk9 на DXVK::D3D9; host/debug build оставь на старом target.
4. Удали game-local Android WSI source из Android link.
5. Проверь Direct3DCreate9 и bridge symbols через linker map/nm.
6. Собери APK, проверь Vulkan instance/device, Android surface, первый present.
7. Проведи игровые smoke tests и сравни логи/FPS/графику с 1.9.2b.
8. Не удаляй старый путь миграции до успешного тестирования на устройстве.

## Ограничения

SDK revision 3 подтверждён NDK build, ARM64 archive/SHA validation и CMake consumer link. Он ещё не подтверждён запуском FC2/FC3/Assassin's Creed на устройстве. Не переключай production branch и не удаляй fallback 1.9.2b до device acceptance.
