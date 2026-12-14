# Roadmap

## Phase 0 — Documentation and baseline

- [x] Создать структуру документации RU/EN.
- [x] Зафиксировать upstream DXVK 2.6.2 tag и commit prefix.
- [x] Описать архитектуру, Android runtime, сборку, интеграцию и тестирование.
- [x] Подготовить черновик SDK-контракта и правила конфигурации.
- [x] CI cross-build x86 и x64 завершён успешно (run #9).
- [x] Проверка состава DLL, PE architecture и SHA-256 завершена.
- [x] Артефакты x86/x64 опубликованы в Actions.

## Phase 1 — Reproducible package

- [x] CI cross-build x64.
- [x] CI cross-build x86.
- [x] PE architecture validation.
- [x] DLL manifest + SHA-256 для каждого CI-артефакта.
- [x] Package layout с upstream license notices.
- [ ] Проверка воспроизводимости бинарных артефактов между независимыми запусками.
- [ ] Версионированный GitHub Release с архивами и checksums.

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
- [ ] Реальный запуск Windows guest DLL в Android Wine runtime.

## Phase 4 — SDK and stable release

- [ ] Stable package API.
- [ ] Integration sample.
- [ ] Automated smoke test harness.
- [ ] Android device test records.
- [ ] Stable release policy.

## Initial milestone

Получены и валидированы DXVK 2.6.2 x86/x64 Windows PE DLL в CI. Следующий milestone — подготовить версионированный пакет с checksums, затем интегрировать адаптер в один Android Wine runtime и проверить запуск на устройстве. Универсальная Android-совместимость не заявляется до прохождения device tests.
