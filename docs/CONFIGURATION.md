# Конфигурация DXVK 2.6.2

## Источник истины

Список параметров должен соответствовать файлу `dxvk.conf` из upstream tag `v2.6.2`. Не переносите настройки из master, DXVK 1.9.2b или других форков без проверки.

Upstream configuration reference: https://github.com/doitsujin/dxvk/blob/v2.6.2/dxvk.conf

## Диагностические переменные окружения

Поддерживаемые upstream переменные:
- `DXVK_HUD` — HUD: `fps`, `devinfo`, `frametimes`, `memory`, `gpuload`, `api` и другие поддерживаемые индикаторы.
- `DXVK_LOG_PATH` — каталог файлов логов.
- `DXVK_LOG_LEVEL` — уровень логирования.
- `DXVK_CONFIG_FILE` — путь к конфигурации.
- `DXVK_CONFIG` — параметры конфигурации в строке окружения.
- `DXVK_FRAME_RATE` — ограничение частоты кадров.
- `DXVK_FILTER_DEVICE_NAME` — фильтрация Vulkan device по имени.

Проверяйте точное описание и доступность параметра в документации v2.6.2.

## Рекомендуемые профили проекта

- `baseline`: upstream defaults, только отдельные пути логов/конфигурации.
- `diagnostic`: временно включает HUD и подробные логи.
- `game`: настройки конкретной игры, только после A/B-тестов.
- `compatibility`: точечные workaround-параметры для подтверждённой комбинации runtime/driver/game.

Не включайте все HUD counters постоянно: они могут добавлять нагрузку и менять результаты измерения FPS.

## Изоляция

Для каждой игры используйте уникальные каталоги:
`<app-data>/dxvk/<version>/config/`,
`<app-data>/dxvk/<version>/logs/`,
`<app-data>/dxvk/<version>/cache/`.

Реальные пути определяет интегрирующее приложение и его Android storage model.
