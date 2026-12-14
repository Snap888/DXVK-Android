# Roadmap

## Phase 0 — Documentation and baseline

- [x] Создать структуру документации.
- [x] Зафиксировать DXVK 2.6.2 / upstream tag.
- [x] Описать архитектуру, сборку, интеграцию и тестирование.
- [ ] Проверить точный upstream commit и build requirements в CI.

## Phase 1 — Reproducible package

- [ ] CI cross-build x64.
- [ ] CI cross-build x86.
- [ ] PE architecture validation.
- [ ] DLL manifest + SHA-256.
- [ ] Release ZIP layout and notices.

## Phase 2 — Android runtime adapter

- [ ] Исследовать runtime interfaces в Far Cry 2 / Far Cry 3 / Assassin's Creed Android.
- [ ] Выделить независимый install/rollback adapter.
- [ ] Изолировать config/log/cache per game.
- [ ] Описать version selection API.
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

## Initial target

Первый функциональный milestone: получить валидные DXVK 2.6.2 x86/x64 DLL, упаковать их с manifest и проверить загрузку в одном реальном Android Wine runtime. До этого не заявлять универсальную Android-совместимость.
