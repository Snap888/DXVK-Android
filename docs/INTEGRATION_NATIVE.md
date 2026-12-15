# Native Android integration contract

**Статус: draft для DXVK 2.6.2; native archives, package SHA-256 validation and CMake consumer link passed in CI run #46. Android runtime acceptance remains pending.** Это контракт между общей native DXVK библиотекой и Android recompiler-портом. Конкретный D3D9 bridge остаётся в игровом репозитории.

## Состав native пакета

Native package содержит:
- libdxvk_d3d9.a — D3D9 implementation;
- libdxso.a — D3D9 shader translator;
- libdxvk.a — DXVK core;
- libvkcommon.a — Vulkan function loader;
- libspirv.a — SPIR-V module implementation;
- libutil.a — common utilities;
- libwsi.a — Android WSI backend;
- include/dxvk-android/wsi_android.h — C bridge API;
- manifest.json и SHA-256 для каждого архива.

Все архивы собраны для Android arm64-v8a. Это не Windows PE DLL и не Vulkan driver.

## Linker contract

Линковать статические библиотеки в группе, чтобы разрешить циклические ссылки между архивами:

```cmake
target_link_libraries(game_native PRIVATE
  "-Wl,--start-group"
  dxvk_d3d9 dxso dxvk vkcommon spirv util wsi
  "-Wl,--end-group"
  android log dl pthread
)
```

Имена imported CMake targets могут отличаться от имён архивов. Потребитель должен использовать только архивы из одного manifest/package revision.

## Vulkan loader handoff

1. Launcher выбирает и загружает Vulkan driver (system, Turnip или custom) своим существующим механизмом.
2. Получает настоящий PFN_vkGetInstanceProcAddr именно из выбранного loader/driver.
3. До создания D3D9 device вызывает dxvkAndroidSetInstanceProcAddr(gipa). Этот вызов выбирает `DXVK_WSI_DRIVER=Android` и публикует указатель с release/acquire-синхронизацией.
4. Не выгружает библиотеку Vulkan, пока DXVK использует указатели функций.
5. Передаёт тот же loader во все последующие device/swapchain lifecycle операции.

Не передавайте адрес vkGetInstanceProcAddr от другого Vulkan loader и не смешивайте указатели из двух драйверов.

## ANativeWindow lifecycle

- При создании/получении нового окна вызывайте dxvkAndroidSetWindow(window).
- dxvkAndroidGetWindowHandle() возвращает непрозрачный HWND-compatible handle с отдельным generation ID при каждой смене окна; не интерпретируйте его как указатель ANativeWindow.
- dxvkAndroidSetRenderSize(width, height) задаёт размер буфера; нулевые размеры возвращают native geometry.
- При смене окна передайте новый ANativeWindow; bridge удерживает собственную ссылку на активное окно.
- При уничтожении окна вызовите dxvkAndroidSetWindow(nullptr).
- Не уничтожайте Surface/ANativeWindow, пока DXVK ещё выполняет present.
- Передавайте размеры и события resize через game D3D9 bridge; не меняйте окно из произвольного render thread без синхронизации.
- Перед перечислением display modes WSI обновляет размеры активного окна. `ANativeWindow_setBuffersGeometry` меняет размер буферов, а не физический размер окна на экране ([справочник Android NDK](https://developer.android.com/ndk/reference/group/a-native-window)).
- При создании Vulkan surface WSI удерживает отдельную ссылку на `ANativeWindow`, но не держит mutex окна во время вызова `vkCreateAndroidSurfaceKHR`; это важно для драйверов, которые выполняют обратные вызовы во время создания surface.

WSI backend использует DXVK WsiDriver interface 2.6.2 и VK_KHR_android_surface. Режим WSI — Android. Диагностические сообщения пишутся в Android logcat с тегом `DXVK-Android-WSI`: передача окна, loader GIPA, размеры буфера и результат `vkCreateAndroidSurfaceKHR`.

## Инициализация

До первого Direct3DCreate9 / создания D3D9 device:
- установлен Vulkan GIPA;
- установлено действительное ANativeWindow;
- выбран Android WSI;
- все статические библиотеки соответствуют одному manifest;
- внешние зависимости Vulkan driver доступны.

Если GIPA или окно не установлены, инициализацию следует завершить контролируемой ошибкой, а не продолжать с случайным системным loader.

## Разделение ответственности

Общая библиотека владеет DXVK, Android WSI и Vulkan loader bridge. Игра владеет своим D3D9 API bridge, жизненным циклом recompiler, окном, разрешением, конфигурацией и логами. Установка Turnip/Freedreno и HUD/управление не относятся к этому пакету.

## Совместимость и версии

Не смешивайте архивы из разных CI runs или package revisions. Храните package revision и SHA-256 в метаданных игры. При обновлении останавливайте игру, переключайте весь набор библиотек согласованно и сохраняйте предыдущий комплект для отката.

## Приёмка

Для каждой игры проверять:
- успешную загрузку всех статических зависимостей;
- выбранный Vulkan device/driver в логах;
- создание Vulkan instance/device;
- создание Android surface и swapchain;
- первый present, resize, rotation и повторное создание surface;
- выход и повторный запуск;
- отсутствие ошибок/крашей после смены окна.

Один успешный NDK build не является runtime compatibility test.

## Готовый SDK package

Native artifact includes relocatable `pkg-config` metadata (`dxvk-d3d9.pc`) and a CMake config exporting `DXVK::D3D9`. Prefer `find_package(DXVKAndroid CONFIG REQUIRED)` and link `DXVK::D3D9`; it supplies the complete static archive group and Android system libraries. The package finalizer copies upstream/project license notices and a README. See `scripts/PACKAGE_NATIVE.md`.

## Рекомендуемый lifecycle на Android

1. Загрузить Vulkan loader выбранного драйвера.
2. Получить `PFN_vkGetInstanceProcAddr` именно из этой библиотеки.
3. При `APP_CMD_INIT_WINDOW` вызвать `dxvkAndroidSetInstanceProcAddr(gipa)` и `dxvkAndroidSetWindow(app->window)`.
4. Получить HWND-compatible handle через `dxvkAndroidGetWindowHandle()`.
5. Только после этого создавать D3D9 interface/device.
6. На `APP_CMD_TERM_WINDOW`: остановить render thread, дождаться завершения `Present`, освободить D3D9 device/interface, вызвать `dxvkAndroidSetWindow(nullptr)`.
7. Сбросить GIPA и выгрузить loader только после полного teardown DXVK. При новом окне повторить инициализацию; старый handle не переиспользовать.

Минимальный фрагмент:

~~~cpp
void* loader = dlopen("libvulkan.so", RTLD_NOW | RTLD_LOCAL);
auto gipa = reinterpret_cast<PFN_vkGetInstanceProcAddr>(
    dlsym(loader, "vkGetInstanceProcAddr"));
if (!gipa || !window)
  return false;

dxvkAndroidSetInstanceProcAddr(gipa);
dxvkAndroidSetWindow(window);
HWND hwnd = reinterpret_cast<HWND>(dxvkAndroidGetWindowHandle());
// Теперь допустимо создавать D3D9 device.
~~~

Фрагмент показывает только порядок операций. Владелец render thread обязан синхронизировать teardown и не освобождать loader до завершения всех Vulkan вызовов.

## Consumers

Far Cry 3 branch `DXVK_2.6.2` consumes the shared WSI source from this repository at pinned revision `5eb921e5ec4de2d1cc17d0a850b03ebce4dfed71`. The game-specific D3D9 bridge loads the isolated DXVK 2.6.2 shared library and resolves the same `dxvkAndroid*` C ABI declared by `android/native/wsi_android.h`; DXVK 1.9.2b remains isolated and unchanged.

## Smoke APK и device acceptance

[CI smoke APK](https://github.com/Snap888/DXVK-Android/actions/runs/49488876326/artifacts/16855210791) использует системный `libvulkan.so`, передаёт GIPA, создаёт D3D9 device и циклически выполняет Clear/Present. Инструкция установки и сбора logcat находится в [TESTING.md](TESTING.md).

Smoke APK ещё не прошёл запуск на физическом устройстве. Он не проверяет custom Turnip injection и не доказывает совместимость FC2, FC3 или Assassin's Creed. Перед интеграцией в каждый порт отдельно проверять system Vulkan и поддерживаемые custom drivers.
