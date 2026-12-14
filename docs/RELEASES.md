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

CI run #9 успешно собрал и провалидировал оба гостевых варианта (x86 и x64). Это **CI artifacts**, не Stable и не Android-compatible release. Проверка загрузки DLL в Android Wine runtime ещё не выполнена. Временные артефакты Actions хранятся 30 дней; до выпуска постоянного пакета нужно подготовить версионированный архив и checksums.
