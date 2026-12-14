# Релизы и версионирование

## Номер пакета

Формат: `<upstream>-android.<revision>`, например `2.6.2-android.1`.

- upstream version — версия оригинального DXVK;
- android revision — номер изменений упаковки/адаптеров проекта;
- build metadata — commit, toolchain и CI run.

Не называйте изменённый upstream бинарник просто «официальным DXVK».

## Release checklist

- [ ] Source tag и commit зафиксированы.
- [ ] Лицензии и notices включены.
- [ ] x86 и x64 сборки проверены.
- [ ] PE architecture проверена.
- [ ] Состав DLL соответствует manifest.
- [ ] SHA-256 опубликованы.
- [ ] Build logs и toolchain versions доступны.
- [ ] Release notes описывают локальные изменения.
- [ ] Android runtime tests указаны честно.
- [ ] Ограничения и известные проблемы перечислены.

## Каналы

- **CI artifact** — тестовая сборка, не стабильный релиз.
- **Preview** — пакет для ограниченного тестирования.
- **Stable** — только после выполнения критериев тестирования.


## Текущий статус DXVK 2.6.2

Windows PE x86/x64: [CI run #42](https://github.com/Snap888/DXVK-Android/actions/runs/49341878655) успешно собрал и провалидировал оба гостевых варианта. Native Android ARM64: [CI run #34](https://github.com/Snap888/DXVK-Android/actions/runs/49342251297) собрал SDK revision 3, проверил семь AArch64 архивов и SHA-256, выполнил CMake consumer link с `--no-undefined` и `pkg-config --validate`.\n\nВерсионированный preview bundle доступен как [Actions artifact](https://github.com/Snap888/DXVK-Android/actions/runs/49343632421) (30 дней). Публикация GitHub prerelease опциональна и требует repository secret `RELEASE_TOKEN` с правом `contents:write`. На данный момент публичный GitHub Release не создан. Android runtime/device tests не выполнялись; пакет не объявляется Android-compatible.
