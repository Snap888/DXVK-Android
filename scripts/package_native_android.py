#!/usr/bin/env python3
"""Finalize a relocatable DXVK 2.6.2 Android ARM64 SDK package."""
import argparse
import json
import os
import pathlib
import shutil
import sys

def read_package_revision(project: pathlib.Path) -> int:
    manifest_path = project / "manifests" / "dxvk-2.6.2-native-android.json"
    if not manifest_path.is_file():
        raise SystemExit("Missing project package manifest: " + str(manifest_path))
    project_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    revision = project_manifest.get("package_revision")
    if not isinstance(revision, int) or revision < 1:
        raise SystemExit("Invalid package_revision in " + str(manifest_path))
    return revision


LIBRARIES = [
    "libdxvk_d3d9.a", "libdxso.a", "libdxvk.a", "libvkcommon.a",
    "libspirv.a", "libutil.a", "libwsi.a",
]

README_RU = """# DXVK 2.6.2 — нативный пакет Android ARM64

Цель: Android arm64-v8a, минимальный API 26. Исходник: doitsujin/dxvk v2.6.2.
Пакет содержит статические библиотеки и Android WSI bridge. Это не Windows PE DLL
и не Vulkan-драйвер.

## Состав

- lib/libdxvk_d3d9.a — реализация Direct3D 9
- lib/libdxso.a — транслятор шейдеров
- lib/libdxvk.a — ядро DXVK
- lib/libvkcommon.a — Vulkan loader helpers
- lib/libspirv.a, lib/libutil.a — общие зависимости
- lib/libwsi.a — Android WSI и ANativeWindow bridge
- include/dxvk — заголовки Direct3D/DXVK
- include/dxvk-android/wsi_android.h — публичный Android bridge API
- lib/pkgconfig/dxvk-d3d9.pc — relocatable pkg-config
- lib/cmake/DXVKAndroid/DXVKAndroidConfig.cmake — CMake target
- manifest.json — архитектуры, версии и SHA-256 архивов
- share/licenses — лицензии upstream и проекта

## Подключение через CMake

Для Android cross-toolchain укажи путь к package config напрямую:

```cmake
set(DXVKAndroid_DIR "/path/to/dxvk-native/lib/cmake/DXVKAndroid")
find_package(DXVKAndroid CONFIG REQUIRED)
target_link_libraries(game_native PRIVATE DXVK::D3D9)
```

Цель DXVK::D3D9 подключает полный набор статических архивов как linker group,
Android system libraries и include directories. Используй совместимый Android NDK.

## Android bridge

До создания первого D3D9 device launcher передаёт DXVK Vulkan entrypoint
выбранного loader и действующее Android окно:

```cpp
#include <dxvk-android/wsi_android.h>

dxvkAndroidSetInstanceProcAddr(selectedLoaderGipa);
dxvkAndroidSetWindow(nativeWindow);
// Только после этого создавай DXVK-backed D3D9 device.
```

При замене окна вызови dxvkAndroidSetWindow(newWindow). Перед уничтожением окна
останови present и вызови dxvkAndroidSetWindow(nullptr). Не выгружай Vulkan
loader, пока DXVK использует его function pointers.

ANativeWindow reference остаётся у вызывающей стороны; DXVK удерживает свою
ссылку. dxvkAndroidGetWindowHandle() возвращает HWND-compatible handle для
существующего recompiler bridge. dxvkAndroidSetRenderSize(w, h) меняет геометрию
буфера; нулевые размеры восстанавливают native geometry.

## Требования и ограничения

Пакет предназначен только для ARM64. Используй все архивы одной package revision.
CMake и pkg-config передают полный набор зависимостей. Не смешивай архивы из
разных CI runs.

Игровой порт отвечает за D3D9 recompiler bridge, ANativeWindow lifecycle,
выбор Vulkan loader/driver, конфигурацию и логи. Turnip/Freedreno и системный
Vulkan driver поставляются отдельно.

Проверка архитектуры и SHA-256 подтверждает сборку и целостность файлов, но не
совместимость с реальным устройством. Отдельно проверяются Vulkan instance/device,
Android surface/swapchain, первый present, resize, rotation, teardown и relaunch.
"""

README = """# DXVK 2.6.2 — Android ARM64 native package

Target: Android arm64-v8a, minimum API 26. Upstream: doitsujin/dxvk v2.6.2.
This package contains static libraries and Android WSI bridge headers. It is
not a Windows PE DLL package and does not include a Vulkan driver.

## Contents

- lib/libdxvk_d3d9.a — D3D9 implementation
- lib/libdxso.a — shader translation
- lib/libdxvk.a — DXVK core
- lib/libvkcommon.a — Vulkan loader helpers
- lib/libspirv.a, lib/libutil.a — shared dependencies
- lib/libwsi.a — Android WSI and ANativeWindow bridge
- include/dxvk — upstream Direct3D/DXVK headers
- include/dxvk-android/wsi_android.h — Android bridge API
- lib/pkgconfig/dxvk-d3d9.pc — relocatable pkg-config metadata
- cmake/DXVKAndroid/DXVKAndroidConfig.cmake — CMake imported target
- manifest.json — per-archive SHA-256 and build metadata
- share/licenses — upstream and project license notices

## CMake

```cmake
set(DXVKAndroid_DIR "/path/to/dxvk-native/lib/cmake/DXVKAndroid")
find_package(DXVKAndroid CONFIG REQUIRED)
target_link_libraries(game_native PRIVATE DXVK::D3D9)
```

The imported target links the complete static archive set as a linker group and
propagates Android system libraries. Use the same NDK/toolchain as the consumer.

## C/C++ bridge

Before creating the first D3D9 device, the launcher must pass the Vulkan
entrypoint from the selected loader and the current Android window:

```cpp
#include <dxvk-android/wsi_android.h>

dxvkAndroidSetInstanceProcAddr(selectedLoaderGipa);
dxvkAndroidSetWindow(nativeWindow);
// Create the DXVK-backed D3D9 device only after both calls succeed.
```

When the window is replaced, call dxvkAndroidSetWindow(newWindow). Before
destroying it, stop presentation and call dxvkAndroidSetWindow(nullptr).
Keep the selected Vulkan loader loaded until DXVK has stopped using it.

The caller owns its ANativeWindow reference. DXVK acquires a separate reference.
dxvkAndroidGetWindowHandle() returns the HWND-compatible value used by the
existing recompiler bridge. dxvkAndroidSetRenderSize(w, h) changes buffer
geometry; zero dimensions restore native geometry.

## Linker and runtime requirements

The package is ARM64 only. Link all archives from one package revision together.
The CMake target or pkg-config metadata supplies the archive group and Android
system dependencies. Do not mix archives from different CI runs.

The host application remains responsible for its D3D9 recompiler bridge,
ANativeWindow lifecycle, Vulkan loader/driver selection, game configuration,
logging and surface lifecycle. Turnip/Freedreno and system Vulkan drivers are
external dependencies.

## Validation status

The manifest records compile-time architecture and SHA-256 validation. This
does not prove runtime compatibility. Vulkan instance/device creation,
Android surface/swapchain, first present, resize, rotation, teardown and
relaunch must be tested on actual Android devices and drivers.
"""

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--package-root", required=True, type=pathlib.Path)
    parser.add_argument("--upstream", required=True, type=pathlib.Path)
    parser.add_argument("--project-root", type=pathlib.Path,
                        default=pathlib.Path(__file__).resolve().parents[1])
    args = parser.parse_args()

    root = args.package_root.resolve()
    project = args.project_root.resolve()
    upstream = args.upstream.resolve()
    libdir = root / "lib"
    pc = libdir / "pkgconfig/dxvk-d3d9.pc"
    if not pc.is_file():
        raise SystemExit("Missing Meson pkg-config file: " + str(pc))
    for name in LIBRARIES:
        path = libdir / name
        if not path.is_file() or path.stat().st_size == 0:
            raise SystemExit("Missing native archive: " + name)

    lines = pc.read_text(encoding="utf-8").splitlines()
    output = []
    saw_libs = False
    for line in lines:
        if line.startswith("prefix="):
            output.append("prefix=${pcfiledir}/../..")
        elif line.startswith("Libs:"):
            output.append(
                "Libs: -L${libdir} -Wl,--start-group "
                "-ldxvk_d3d9 -ldxso -ldxvk -lvkcommon -lwsi -lspirv -lutil "
                "-Wl,--end-group -landroid -llog -ldl -pthread"
            )
            saw_libs = True
        elif line.startswith("Cflags:"):
            output.append("Cflags: -I${includedir}/dxvk -I${includedir} -pthread")
        else:
            output.append(line)
    if not saw_libs:
        raise SystemExit("pkg-config metadata has no Libs field")
    pc.write_text("\n".join(output) + "\n", encoding="utf-8")

    cmake_dir = root / "lib/cmake/DXVKAndroid"
    cmake_dir.mkdir(parents=True, exist_ok=True)
    cmake = """# Relocatable imported target for the DXVK Android ARM64 SDK.
get_filename_component(_DXVK_ANDROID_ROOT "${CMAKE_CURRENT_LIST_DIR}/../../.." ABSOLUTE)
if(NOT TARGET DXVK::D3D9)
  add_library(DXVK::D3D9 INTERFACE IMPORTED)
  set(_DXVK_ANDROID_LIBS
    "${_DXVK_ANDROID_ROOT}/lib/libdxvk_d3d9.a"
    "${_DXVK_ANDROID_ROOT}/lib/libdxso.a"
    "${_DXVK_ANDROID_ROOT}/lib/libdxvk.a"
    "${_DXVK_ANDROID_ROOT}/lib/libvkcommon.a"
    "${_DXVK_ANDROID_ROOT}/lib/libwsi.a"
    "${_DXVK_ANDROID_ROOT}/lib/libspirv.a"
    "${_DXVK_ANDROID_ROOT}/lib/libutil.a")
  set_target_properties(DXVK::D3D9 PROPERTIES
    INTERFACE_INCLUDE_DIRECTORIES
      "${_DXVK_ANDROID_ROOT}/include/dxvk;${_DXVK_ANDROID_ROOT}/include"
    INTERFACE_LINK_LIBRARIES
      "-Wl,--start-group;${_DXVK_ANDROID_LIBS};-Wl,--end-group;android;log;dl"
    INTERFACE_COMPILE_OPTIONS "-pthread"
    INTERFACE_LINK_OPTIONS "-pthread")
endif()
set(DXVKAndroid_FOUND TRUE)
"""
    (cmake_dir / "DXVKAndroidConfig.cmake").write_text(cmake, encoding="utf-8")

    license_dir = root / "share/licenses/DXVK-Android"
    license_dir.mkdir(parents=True, exist_ok=True)
    upstream_license = upstream / "LICENSE"
    if not upstream_license.is_file():
        raise SystemExit("Missing upstream LICENSE")
    shutil.copy2(upstream_license, license_dir / "UPSTREAM-LICENSE")
    project_licenses = project / "LICENSES.md"
    if project_licenses.is_file():
        shutil.copy2(project_licenses, license_dir / "PROJECT-LICENSES.md")
    (root / "README.md").write_text(README_RU, encoding="utf-8")
    (root / "README.en.md").write_text(README, encoding="utf-8")

    manifest_path = root / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest.update({
        "package_revision": read_package_revision(project),
        "package_readme_languages": ["ru", "en"],
        "project_commit": os.environ.get("GITHUB_SHA", "local-build"),
        "minimum_android_api": 26,
        "ndk_version": "27.3.13750724",
        "cmake_package": "DXVKAndroid",
        "pkg_config": "dxvk-d3d9",
        "license_files": [
            "share/licenses/DXVK-Android/UPSTREAM-LICENSE",
            "share/licenses/DXVK-Android/PROJECT-LICENSES.md",
        ],
        "runtime_tested": False,
        "package_status": "native-build-and-archive-validation-passed-runtime-pending",
    })
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print("Finalized relocatable Android ARM64 SDK package:", root)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError) as error:
        print("package_native_android:", error, file=sys.stderr)
        sys.exit(1)
