# DXVK-Android

**Универсальная Android-интеграция DXVK для Windows-игр, запускаемых через Wine/совместимые среды.**

[English](README.en.md) · [Документация](docs/README.md) · [Roadmap](ROADMAP.md)

> **Текущий этап: Foundation / DXVK 2.6.2.** Репозиторий пока содержит документацию и воспроизводимую CI-сборку upstream DXVK. Готовые Android-совместимые бинарные файлы и совместимость с конкретными устройствами не заявляются до прохождения тестов.

## Цель

Сделать один сопровождаемый набор DXVK DLL и интеграционных инструментов, который можно подключать к разным Android-проектам без копирования и форка DXVK в каждом игровом репозитории.

Проект ориентирован на ARM64 Android-устройства, где Windows-игры запускаются через Wine или совместимый runtime и используют Vulkan-драйвер Android (например, Turnip/Freedreno либо системный драйвер).

## Базовая версия

| Компонент | Значение |
|---|---|
| Upstream | [doitsujin/dxvk](https://github.com/doitsujin/dxvk) |
| Версия | **2.6.2** |
| Tag | `v2.6.2` |
| Upstream commit | `9d6f54a` |
| Основная архитектура | Windows ARM64 Android host + x86/x64 guest через Wine/эмуляцию |
| DXVK API | D3D8/9/10/11 → Vulkan; DXGI |
| Состояние Android-порта | Требует проверки; upstream не заявляет официальную поддержку Android |

DXVK 2.6.2 — maintenance-релиз, не требующий новых Vulkan-функций относительно 2.6.1. Это не означает, что любой Android Vulkan-драйвер или Wine runtime совместимы с ним.

## Что входит в проект

- Зафиксированный upstream source revision.
- CI-сборка Windows DLL (x64 и x86) из исходников DXVK.
- Проверка состава и архитектуры артефактов.
- Общие правила конфигурации, логирования и изоляции кэшей.
- SDK-контракт для игровых Android-проектов.
- Матрица совместимости и воспроизводимые тесты.
- Документация на русском и английском языках.

## Что не входит в обещания проекта

- Это не самостоятельный Vulkan-драйвер.
- Это не Android-native D3D runtime: обычные DLL DXVK предназначены для Wine/Windows ABI.
- Turnip, Freedreno и vendor Vulkan drivers не поставляются вместе с DXVK.
- Наличие ARM64 Android не гарантирует запуск x86/x64 Windows DLL: необходим совместимый Wine/box86/box64 или другой слой трансляции.
- Нельзя считать сборку рабочей на устройстве без теста запуска игры и проверки изображения, звука, стабильности и логов.

## Быстрый старт

1. Откройте [Releases](https://github.com/Snap888/DXVK-Android/releases) или Actions artifacts.
2. Выберите сборку DXVK 2.6.2 с нужной архитектурой гостевого процесса.
3. Проверьте SHA-256 и распакуйте DLL.
4. Установите DLL в соответствующий Wine prefix/каталог игры согласно документации используемого runtime.
5. Включите логирование и HUD только на время диагностики.
6. Проверьте фактический DXVK log и Vulkan device в логах.

Подробно: [Сборка](docs/BUILD.md), [Android runtime](docs/ANDROID_RUNTIME.md), [Интеграция](docs/INTEGRATION.md), [Конфигурация](docs/CONFIGURATION.md), [Чек-лист подключения игровых портов](docs/PORTING_CHECKLIST.md), [Диагностика](docs/TROUBLESHOOTING.md).

## Структура

```
.
├── .github/workflows/       # CI build & validation
├── config/                  # общие профили конфигурации
├── docs/                    # техническая документация RU/EN
├── scripts/                 # сборка, упаковка, проверка
├── manifests/               # версии, hashes, метаданные
├── tests/                   # проверки пакета и smoke tests
├── README.md
├── README.en.md
└── ROADMAP.md
```

## Принцип интеграции

Игра не должна собирать DXVK самостоятельно. Проект-потребитель фиксирует версию пакета и интегрирует его через небольшой адаптер. Конфигурация, логи и кэш каждого приложения должны быть изолированы.

## Лицензирование

DXVK распространяется под лицензиями, указанными upstream. Производные бинарные пакеты должны сохранять upstream license notices и соответствующие исходные материалы/ссылки. См. [LICENSES.md](LICENSES.md).

## Источники

- [Официальный DXVK](https://github.com/doitsujin/dxvk)
- [DXVK v2.6.2 release](https://github.com/doitsujin/dxvk/releases/tag/v2.6.2)
- [Официальные инструкции по сборке](https://github.com/doitsujin/dxvk/blob/v2.6.2/README.md)
