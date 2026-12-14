# Архитектура

## 1. Слои

1. **Upstream DXVK** — неизменённый или минимально изменённый исходный код doitsujin/dxvk, закреплённый по tag и commit.
2. **Build & packaging** — CI, cross-compilation MinGW, упаковка DLL, manifest и SHA-256.
3. **Android integration contract** — правила выбора DLL, размещения, конфигурации, логов и кэша в конкретном Wine runtime.
4. **Game adapter** — тонкий адаптер внутри игрового приложения. Он отвечает за пути, lifecycle и UI, но не содержит форк DXVK.
5. **Runtime/driver** — Wine/совместимый runtime и Vulkan-драйвер устройства. Это внешние зависимости.

## 2. Поток рендеринга

```
Windows game (D3D8/9/10/11)
        |
        v
DXVK DLLs + DXGI (Windows ABI)
        |
        v
Wine / compatible runtime + guest ABI translation
        |
        v
Vulkan loader / Android runtime integration
        |
        v
Android Vulkan driver (Turnip/Freedreno/vendor)
        |
        v
GPU
```

Схема концептуальная: конкретный runtime может иметь собственные слои загрузки Vulkan, преобразования ABI и управления поверхностями.

## 3. Архитектуры DLL

- x64 DLL — для 64-битного Windows guest-процесса.
- x86 DLL — для 32-битного Windows guest-процесса.
- ARM64 Android host сам по себе не определяет требуемую архитектуру DLL. Выбор зависит от архитектуры запускаемой Windows-игры и возможностей runtime.
- ARM64EC/ARM64 Windows DLL не входят в текущий scope.

## 4. Изоляция приложений

Каждый потребитель обязан иметь отдельные:
- DXVK config;
- log directory;
- shader/pipeline cache directory;
- выбранную версию и архитектуру DLL;
- настройки runtime/driver.

Не следует делить изменяемые кэши между играми или версиями DXVK. Допускается общий read-only пакет DLL.

## 5. Границы ответственности

DXVK-Android отвечает за упаковку, интеграционные рекомендации и проверку пакета. Он не может гарантировать исправность Vulkan-драйвера, Wine, box64, Android surface bridge или конкретной игры.
