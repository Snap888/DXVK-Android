# Тестирование и критерии готовности

## Этап A — Native Android CI/package (подтверждён run #42)

- Закрепить полный upstream commit и NDK toolchain.
- Собрать D3D9, DXSO, DXVK core, Vulkan common, SPIR-V, util и Android WSI для AArch64.
- Проверить ELF architecture и SHA-256 всех семи архивов.
- Собрать CMake consumer с Android NDK и `--no-undefined`.
- Проверить relocatable CMake/pkg-config, RU/EN package guides и license notices.
- Сохранить package manifest и CI artifact.

## Этап B — Native Android runtime (не выполнен)

На реальном устройстве и выбранном Vulkan driver: проверка GIPA handoff, Vulkan instance/device, Android surface, swapchain и первого present. Затем проверить смену render size, D3D9 Reset, rotation, surface recreation, выход и повторный запуск. Повторить с системным Vulkan loader и Turnip/Freedreno отдельно.

## Этап C — Функциональные D3D9 тесты

Минимальный набор: создание устройства, текстуры, depth buffer, render target, shaders, buffers, present; проверка memory pressure и длительный тест.

## Этап D — Игровые тесты

Для каждой игры отдельно: главный экран, сохранение/уровень, 15–30 минут gameplay, разрешение, текстуры/вода/тени/post effects, выход и повторный запуск.

## Вторичный этап — Windows PE DLL через Wine

## Этап A — CI/package

- Проверить upstream commit.
- Собрать x64 и x86.
- Проверить PE machine type каждой DLL.
- Проверить ожидаемый состав файлов.
- Проверить отсутствие нулевых/пустых DLL.
- Сгенерировать SHA-256 manifest.
- Сохранить логи сборки.

## Этап B — runtime loading

В конкретном Android Wine runtime:
- установить DLL в отдельный тестовый prefix;
- проверить загрузку d3d9/d3d11 и dxgi;
- проверить создание Vulkan instance/device;
- проверить swapchain и вывод кадра;
- убедиться, что фактически используется DXVK, а не WineD3D.

## Этап C — функциональные тесты

Минимальный набор:
- D3D9: создание устройства, текстура, depth buffer, render target, present;
- D3D10/11: device creation, shaders, buffers, textures, swapchain;
- DXGI: adapter enumeration, format queries, resize/present;
- shader compilation/cache;
- alt-tab/surface recreation, если применимо;
- выход и повторный запуск;
- memory pressure и длительный тест.

## Этап D — игровые тесты

Для каждой игры:
- запуск до главного меню;
- загрузка сохранения/уровня;
- 15–30 минут игрового процесса;
- смена разрешения и оконного режима, если поддерживается;
- проверка текстур, теней, воды, постэффектов;
- проверка повторного запуска;
- сохранение логов.

## Критерии приёмки

Релиз нельзя маркировать Android-compatible, если есть только успешная cross-compilation. Необходимы runtime loading и хотя бы одна опубликованная запись теста на реальном устройстве. Игровая совместимость заявляется отдельно для каждой протестированной игры.

## Runtime smoke APK — готов к проверке на устройстве

CI run #3 собрал и подписал NativeActivity APK для arm64-v8a / Android API 26+. Он загружает системный libvulkan.so, передаёт GIPA в DXVK, устанавливает ANativeWindow, создаёт D3D9 device и выполняет повторный Clear/Present.

[Скачать APK из Actions artifact](https://github.com/Snap888/DXVK-Android/actions/runs/49350702674/artifacts/16790266718).

Проверка на устройстве:

~~~sh
adb logcat -c
adb install -r dxvk-android-runtime-smoke.apk
adb shell am start -n org.snap888.dxvkandroidsmoke/android.app.NativeActivity
adb logcat -s DXVK-Android-Smoke DXVK-Android-WSI
~~~

Успех: лог содержит "D3D9 device created successfully" и повторяющиеся "present OK". При ошибке пришли весь вывод DXVK-Android-Smoke с момента запуска. APK использует системный Vulkan loader; custom Turnip injection и игровые порты этим тестом ещё не проверяются. Для обновления APK с другим CI signing key сначала удали старую версию: adb uninstall org.snap888.dxvkandroidsmoke.
