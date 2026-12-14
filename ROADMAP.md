# Roadmap

## Phase 0 — Documentation and baseline

- [x] Создать структуру документации RU/EN.
- [x] Зафиксировать upstream DXVK 2.6.2 tag и commit prefix.
- [x] Описать архитектуру, Android runtime, сборку, интеграцию и тестирование.
- [x] Подготовить черновик SDK-контракта и правила конфигурации.
- [ ] Успешно завершить CI cross-build x86/x64.

## Phase 1 — Reproducible package

- [ ] CI cross-build x64.
- [ ] CI cross-build x86.
- [ ] PE architecture validation.
- [ ] Полный DLL manifest + SHA-256.
- [ ] Release package layout and upstream notices.
- [ ] Reproducible build metadata.

## Phase 2 — Android runtime adapter

- [ ] Исследовать runtime interfaces в Far Cry 2 / Far Cry 3 / Assassin's Creed Android.
- [ ] Выделить независимый install/rollback adapter.
- [ ] Изолировать config/log/cache per game.
- [ ] Реализовать package validation и atomic activation.
- [ ] Не переносить game-specific пути в общий слой.

## Phase 3 — Device compatibility

- [ ] Qualcomm Turnip/Freedreno test matrix.
- [ ] Qualcomm vendor Vulkan test matrix.
- [ ] Mali/vendor Vulkan investigation.
- [ ] Vulkan capability reporting.
- [ ] Swapchain/surface lifecycle tests.
- [ ] Memory/performance profiling.

## Phase 4 — SDK and stable release

- [ ] Stable package API.
- [ ] Integration sample.
- [ ] Automated smoke test harness.
- [ ] Android device test records.
- [ ] Stable release policy.

## Initial milestone

Получить валидные DXVK 2.6.2 x86/x64 DLL, упаковать их с manifest и проверить загрузку в одном реальном Android Wine runtime. До этого не заявлять универсальную Android-совместимость.
