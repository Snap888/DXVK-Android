# Сборка DXVK 2.6.2

## Закреплённый исходник

- Repository: https://github.com/doitsujin/dxvk
- Tag: `v2.6.2`
- Expected commit prefix: `9d6f54a`
- Clone обязательно с submodules: `git clone --recursive`.

CI должна проверять, что checkout tag указывает на ожидаемый upstream commit. Не заменяйте tag плавающей веткой.

## Требования

Для официального MinGW cross-build:
- Linux x86_64 build host;
- Meson 0.58+ (версия из upstream документации для актуальной ветки; при сборке v2.6.2 CI фиксирует конкретную версию);
- Ninja;
- MinGW-w64 x86_64 и i686 компиляторы/headers с POSIX threads;
- glslang;
- Git и submodules.

Точный набор зависимостей уточняется по README и Meson cross files именно тега v2.6.2. Не переносите требования из master автоматически.

## Ручная сборка x64

```bash
git clone --recursive --branch v2.6.2 https://github.com/doitsujin/dxvk.git dxvk-2.6.2
cd dxvk-2.6.2
git rev-parse HEAD
meson setup --cross-file build-win64.txt --buildtype release --prefix "$PWD/out/x64" build.w64
ninja -C build.w64
meson install -C build.w64 --skip-subprojects
```

## Ручная сборка x86

```bash
meson setup --cross-file build-win32.txt --buildtype release --prefix "$PWD/out/x86" build.w32
ninja -C build.w32
meson install -C build.w32 --skip-subprojects
```

Если версия Meson из окружения v2.6.2 не поддерживает параметр `--skip-subprojects`, используйте установочную команду, указанную в README этого тега (для старых версий это может быть `ninja install`). CI не должна смешивать инструкции разных upstream-релизов.

## Ожидаемые DLL

В зависимости от опций и версии upstream пакет должен содержать:
- d3d8.dll
- d3d9.dll
- d3d10core.dll
- d3d11.dll
- dxgi.dll

Состав нужно подтверждать по фактическому install manifest конкретной сборки. Не создавайте пустые или подменные DLL ради прохождения проверки.

## Важное различие

Это Windows PE DLL для Wine, а не Android ELF .so. Сборка DLL на Linux cross-compiler не делает DXVK Android-native. Отдельная нативная интеграция Vulkan/WSI — самостоятельная задача и не должна смешиваться с обычным Wine-пакетом.

## Воспроизводимость

Каждый артефакт должен сопровождаться:
- upstream tag и полный commit SHA;
- build workflow run и toolchain versions;
- target guest architecture;
- список файлов;
- SHA-256;
- build log;
- отметкой, что runtime-тест на Android пройден или ещё не выполнялся.


## Подтверждённая CI-сборка

GitHub Actions run #9 (commit `562ca5db894ad250952181c8741e1d2ae355f9e7`) успешно завершил x86 и x64 cross-build, проверку набора DLL, PE machine type и SHA-256, а также загрузил оба артефакта. Это подтверждение сборки и структуры пакета, но не проверки запуска DLL в Android runtime. Артефакты CI имеют срок хранения 30 дней; для постоянного распространения требуется versioned release.


## Native Android ARM64 build (primary target)

Native Android build uses upstream v2.6.2 and the project patcher:

```bash
git clone --recursive --branch v2.6.2 https://github.com/doitsujin/dxvk.git upstream
python3 scripts/prepare_native_android.py upstream
meson setup --cross-file build-android-arm64.txt --buildtype release --prefix "$PWD/package/native" -Dlibdir=lib upstream/build.android upstream
ninja -C upstream/build.android
meson install -C upstream/build.android --skip-subprojects
```

The cross file must point to the Android NDK ARM64 API-level clang wrappers and declare host machine system=android, cpu_family=aarch64. The current CI pins NDK 27.3.13750724 and Android API 26. The native patcher rejects any upstream commit other than the full v2.6.2 commit recorded in the script.

The resulting package is a set of static archives: D3D9, DXSO, DXVK core, Vulkan common, SPIR-V, utilities and Android WSI. The consumer links the complete archive set as one group; do not copy only the top-level D3D9 archive. See [Native Android integration contract](INTEGRATION_NATIVE.md).

Windows PE x86/x64 builds remain a separate secondary target and are described in the sections above.
\n\n## Native package consumption\n\nThe CI finalizer emits a relocatable SDK root. In a consumer CMake project, add that root to `CMAKE_PREFIX_PATH`, call `find_package(DXVKAndroid CONFIG REQUIRED)`, and link `DXVK::D3D9`. The target exports all seven archives as a linker group and propagates Android system dependencies. The package also includes a relocatable `dxvk-d3d9.pc` for NDK pkg-config users. CI links a minimal Android shared-library consumer with `--no-undefined` before publishing the package.\n