# Релизы и версионирование

## Номер пакета

Формат: `<upstream>-android.<revision>`, например `2.6.2-android.4`.

- upstream version — версия оригинального DXVK;
- android revision — номер изменений упаковки/адаптеров проекта;
- build metadata — commit, toolchain и CI run.

Не называйте изменённый upstream бинарник просто «официальным DXVK».

## Release checklist

- [x] Source tag и commit зафиксированы.
- [x] Лицензии и notices включены в native SDK package.
- [x] x86 и x64 сборки проверены.
- [x] PE architecture проверена.
- [x] Состав DLL соответствует manifest.
- [x] SHA-256 опубликованы в CI artifacts.
- [x] Build logs и toolchain versions доступны.
- [x] Preview notes описывают локальные изменения; stable release ещё не создан.
- [ ] Android runtime tests указаны честно.
- [ ] Ограничения и известные проблемы перечислены.

## Каналы

- **CI artifact** — тестовая сборка, не стабильный релиз.
- **Preview** — пакет для ограниченного тестирования.
- **Stable** — только после выполнения критериев тестирования.


## Текущий статус DXVK 2.6.2

Windows PE x86/x64: [CI run #48](https://github.com/Snap888/DXVK-Android/actions/runs/49345127419) успешно собрал и провалидировал оба гостевых варианта. Native Android ARM64: [CI run #37](https://github.com/Snap888/DXVK-Android/actions/runs/49347023730) успешно собрал SDK revision 3, проверил семь AArch64 архивов и SHA-256, выполнил CMake consumer link с `--no-undefined` и `pkg-config --validate`. Revision 4 сейчас проходит CI: он добавляет безопасный для Adreno порядок сброса command pools до повторного использования descriptor pools и отдельную regression unit-проверку.

Версионированный preview bundle доступен как [latest ARM64 Actions artifact](https://github.com/Snap888/DXVK-Android/actions/runs/49347023730/artifacts/16787573543); versioned preview bundle remains in [run #35](https://github.com/Snap888/DXVK-Android/actions/runs/49343632421) (30 дней). Публикация GitHub prerelease опциональна и требует repository secret `RELEASE_TOKEN` с правом `contents:write`. На данный момент публичный GitHub Release не создан. Android runtime/device tests не выполнялись; пакет не объявляется Android-compatible.
