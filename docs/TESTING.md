# Тестирование и критерии готовности

## Этап A — Native Android CI/package (подтверждён run #30)\n\n- Закрепить полный upstream commit и NDK toolchain.\n- Собрать D3D9, DXSO, DXVK core, Vulkan common, SPIR-V, util и Android WSI для AArch64.\n- Проверить ELF architecture и SHA-256 всех семи архивов.\n- Собрать CMake consumer с Android NDK и `--no-undefined`.\n- Проверить relocatable CMake/pkg-config, RU/EN package guides и license notices.\n- Сохранить package manifest и CI artifact.\n\n## Этап B — Native Android runtime (не выполнен)\n\nНа реальном устройстве и выбранном Vulkan driver: проверка GIPA handoff, Vulkan instance/device, Android surface, swapchain и первого present. Затем проверить смену render size, D3D9 Reset, rotation, surface recreation, выход и повторный запуск. Повторить с системным Vulkan loader и Turnip/Freedreno отдельно.\n\n## Этап C — Функциональные D3D9 тесты\n\nМинимальный набор: создание устройства, текстуры, depth buffer, render target, shaders, buffers, present; проверка memory pressure и длительный тест.\n\n## Этап D — Игровые тесты\n\nДля каждой игры отдельно: главный экран, сохранение/уровень, 15–30 минут gameplay, разрешение, текстуры/вода/тени/post effects, выход и повторный запуск.\n\n## Вторичный этап — Windows PE DLL через Wine\n\n## Этап A — CI/package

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
