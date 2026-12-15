#!/usr/bin/env python3
"""Apply the shared Android-native WSI/loader patches to pinned DXVK 2.6.2."""
import argparse
import pathlib
import shutil
import subprocess
import sys

EXPECTED_COMMIT = "9d6f54a1ade20d1d27dd421024717a636f3d8c68"


def replace_once(path: pathlib.Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    count = text.count(old)
    if count != 1:
        raise RuntimeError(f"{path}: expected one patch anchor, found {count}: {old[:100]!r}")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def verify_source(root: pathlib.Path) -> None:
    actual = subprocess.check_output(
        ["git", "-C", str(root), "rev-parse", "HEAD"], text=True
    ).strip()
    if actual != EXPECTED_COMMIT:
        raise RuntimeError(f"Expected DXVK {EXPECTED_COMMIT}, got {actual}")


def patch_meson(root: pathlib.Path) -> None:
    replace_once(
        root / "meson.build",
        """dep_displayinfo = dependency(
  'libdisplay-info',
  version: ['>= 0.0.0', '< 0.2.0'],
  fallback: ['libdisplay-info', 'di_dep'],
  default_options: ['default_library=static'],
)
""",
        """if platform == 'android'
  dep_displayinfo = declare_dependency()
else
  dep_displayinfo = dependency(
    'libdisplay-info',
    version: ['>= 0.0.0', '< 0.2.0'],
    fallback: ['libdisplay-info', 'di_dep'],
    default_options: ['default_library=static'],
  )
endif
""",
    )

    old_wsi = """  lib_sdl3 = dependency('sdl3', required: get_option('native_sdl3'))
  lib_sdl2 = dependency('sdl2', required: get_option('native_sdl2'))
  lib_glfw = dependency('glfw', required: get_option('native_glfw'))
  if lib_sdl3.found()
    compiler_args += ['-DDXVK_WSI_SDL3']
  endif
  if lib_sdl2.found()
    compiler_args += ['-DDXVK_WSI_SDL2']
  endif
  if lib_glfw.found()
    compiler_args += ['-DDXVK_WSI_GLFW']
  endif
  if (not lib_sdl3.found() and not lib_sdl2.found() and not lib_glfw.found())
    error('SDL3, SDL2, or GLFW are required to build dxvk-native')
  endif
  
  dxvk_name_prefix = 'dxvk_'
  dxvk_pkg_prefix = 'dxvk-'

  link_args += [
    '-static-libgcc',
    '-static-libstdc++',
  ]
"""
    new_wsi = """  if platform == 'android'
    compiler_args += [
      '-DDXVK_WSI_ANDROID',
      '-DDXVK_NATIVE',
      '-DDXVK_PLATFORM_LINUX',
      '-DVK_USE_PLATFORM_ANDROID_KHR',
    ]
    dxvk_name_prefix = 'dxvk_'
    dxvk_pkg_prefix = 'dxvk-'
    link_args += [ '-landroid', '-llog', '-ldl' ]
  else
    lib_sdl3 = dependency('sdl3', required: get_option('native_sdl3'))
    lib_sdl2 = dependency('sdl2', required: get_option('native_sdl2'))
    lib_glfw = dependency('glfw', required: get_option('native_glfw'))
    if lib_sdl3.found()
      compiler_args += ['-DDXVK_WSI_SDL3']
    endif
    if lib_sdl2.found()
      compiler_args += ['-DDXVK_WSI_SDL2']
    endif
    if lib_glfw.found()
      compiler_args += ['-DDXVK_WSI_GLFW']
    endif
    if (not lib_sdl3.found() and not lib_sdl2.found() and not lib_glfw.found())
      error('SDL3, SDL2, or GLFW are required to build dxvk-native')
    endif

    dxvk_name_prefix = 'dxvk_'
    dxvk_pkg_prefix = 'dxvk-'

    link_args += [
      '-static-libgcc',
      '-static-libstdc++',
    ]
  endif
"""
    replace_once(root / "meson.build", old_wsi, new_wsi)

    replace_once(
        root / "src/wsi/meson.build",
        """wsi_src = [
  'wsi_edid.cpp',
  'wsi_platform.cpp',
  'win32/wsi_monitor_win32.cpp',
  'win32/wsi_platform_win32.cpp',
  'win32/wsi_window_win32.cpp',
  'sdl3/wsi_monitor_sdl3.cpp',
  'sdl3/wsi_platform_sdl3.cpp',
  'sdl3/wsi_window_sdl3.cpp',
  'sdl2/wsi_monitor_sdl2.cpp',
  'sdl2/wsi_platform_sdl2.cpp',
  'sdl2/wsi_window_sdl2.cpp',
  'glfw/wsi_monitor_glfw.cpp',
  'glfw/wsi_platform_glfw.cpp',
  'glfw/wsi_window_glfw.cpp',
]

wsi_deps = [ dep_displayinfo ]

if platform == 'windows'
""",
        """if platform == 'android'
  wsi_src = [
    'wsi_platform.cpp',
    'android/wsi_platform_android.cpp',
    'android/wsi_edid_android.cpp',
  ]
  wsi_deps = []
else
  wsi_src = [
    'wsi_edid.cpp',
    'wsi_platform.cpp',
    'win32/wsi_monitor_win32.cpp',
    'win32/wsi_platform_win32.cpp',
    'win32/wsi_window_win32.cpp',
    'sdl3/wsi_monitor_sdl3.cpp',
    'sdl3/wsi_platform_sdl3.cpp',
    'sdl3/wsi_window_sdl3.cpp',
    'sdl2/wsi_monitor_sdl2.cpp',
    'sdl2/wsi_platform_sdl2.cpp',
    'sdl2/wsi_window_sdl2.cpp',
    'glfw/wsi_monitor_glfw.cpp',
    'glfw/wsi_platform_glfw.cpp',
    'glfw/wsi_window_glfw.cpp',
  ]
  wsi_deps = [ dep_displayinfo ]
endif

if platform == 'windows'
""",
    )

    replace_once(
        root / "src/wsi/meson.build",
        """if platform == 'windows'
  lib_setupapi = cpp.find_library('setupapi')
  wsi_deps += [ lib_setupapi ]
else
  wsi_deps += [
    lib_sdl3.partial_dependency(compile_args: true, includes: true),
    lib_sdl2.partial_dependency(compile_args: true, includes: true),
    lib_glfw.partial_dependency(compile_args: true, includes: true),
  ]
endif
""",
        """if platform == 'windows'
  lib_setupapi = cpp.find_library('setupapi')
  wsi_deps += [ lib_setupapi ]
elif platform != 'android'
  wsi_deps += [
    lib_sdl3.partial_dependency(compile_args: true, includes: true),
    lib_sdl2.partial_dependency(compile_args: true, includes: true),
    lib_glfw.partial_dependency(compile_args: true, includes: true),
  ]
endif
""",
    )

    # Install every archive required by the native D3D9 static target.
    install_patches = [
        ("src/util/meson.build",
         """util_lib = static_library('util', util_src,
  include_directories : [ dxvk_include_path ],
)""",
         """util_lib = static_library('util', util_src,
  include_directories : [ dxvk_include_path ],
  install             : true,
)"""),
        ("src/spirv/meson.build",
         """spirv_lib = static_library('spirv', spirv_src,
  include_directories : [ dxvk_include_path ],
)""",
         """spirv_lib = static_library('spirv', spirv_src,
  include_directories : [ dxvk_include_path ],
  install             : true,
)"""),
        ("src/vulkan/meson.build",
         """vkcommon_lib = static_library('vkcommon', vkcommon_src,
  dependencies        : [ thread_dep ],
  include_directories : [ dxvk_include_path ],
)""",
         """vkcommon_lib = static_library('vkcommon', vkcommon_src,
  dependencies        : [ thread_dep ],
  include_directories : [ dxvk_include_path ],
  install             : true,
)"""),
        ("src/wsi/meson.build",
         """wsi_lib = static_library('wsi', wsi_src,
  dependencies        : wsi_deps,
  include_directories : [ dxvk_include_path ])""",
         """wsi_lib = static_library('wsi', wsi_src,
  dependencies        : wsi_deps,
  include_directories : [ dxvk_include_path ],
  install             : true)"""),
        ("src/dxso/meson.build",
         """dxso_lib = static_library('dxso', dxso_src,
  include_directories : [ dxvk_include_path ],
)""",
         """dxso_lib = static_library('dxso', dxso_src,
  include_directories : [ dxvk_include_path ],
  install             : true,
)"""),
        ("src/dxvk/meson.build",
         """dxvk_lib = static_library('dxvk', dxvk_src, glsl_generator.process(dxvk_shaders), dxvk_version,
  link_with           : [ util_lib, spirv_lib, wsi_lib ],
  dependencies        : [ vkcommon_dep ] + dxvk_extra_deps,
  include_directories : [ dxvk_include_path ],
)""",
         """dxvk_lib = static_library('dxvk', dxvk_src, glsl_generator.process(dxvk_shaders), dxvk_version,
  link_with           : [ util_lib, spirv_lib, wsi_lib ],
  dependencies        : [ vkcommon_dep ] + dxvk_extra_deps,
  include_directories : [ dxvk_include_path ],
  install             : true,
)"""),
    ]
    for relative, old, new in install_patches:
        replace_once(root / relative, old, new)

    replace_once(
        root / "src/wsi/wsi_platform.h",
        """#if defined(DXVK_WSI_WIN32)
  extern WsiBootstrap Win32WSI;
#endif
""",
        """#if defined(DXVK_WSI_WIN32)
  extern WsiBootstrap Win32WSI;
#endif
#if defined(DXVK_WSI_ANDROID)
  extern WsiBootstrap AndroidWSI;
#endif
""",
    )

    replace_once(
        root / "src/wsi/wsi_platform.cpp",
        """#if defined(DXVK_WSI_WIN32)
    &Win32WSI,
#endif
""",
        """#if defined(DXVK_WSI_WIN32)
    &Win32WSI,
#endif
#if defined(DXVK_WSI_ANDROID)
    &AndroidWSI,
#endif
""",
    )

    replace_once(
        root / "src/wsi/wsi_platform.cpp",
        """#if defined(DXVK_WSI_WIN32)
        hint = "Win32";
#else
        throw DxvkError("DXVK_WSI_DRIVER environment variable unset");
#endif
""",
        """#if defined(DXVK_WSI_WIN32)
        hint = "Win32";
#elif defined(DXVK_WSI_ANDROID)
        hint = "Android";
#else
        throw DxvkError("DXVK_WSI_DRIVER environment variable unset");
#endif
""",
    )

    replace_once(
        root / "src/d3d9/meson.build",
        """d3d9_dll = shared_library(dxvk_name_prefix+'d3d9', d3d9_src, glsl_generator.process(d3d9_shaders), d3d9_res,
  dependencies        : [ dxso_dep, dxvk_dep ],
  include_directories : dxvk_include_path,
  install             : true,
  vs_module_defs      : 'd3d9'+def_spec_ext,
  link_args           : d3d9_ld_args,
  link_depends        : [ d3d9_link_depends ],
  kwargs              : dxvk_so_version,
)
""",
        """if platform == 'android'
  d3d9_dll = static_library(dxvk_name_prefix+'d3d9', d3d9_src, glsl_generator.process(d3d9_shaders), d3d9_res,
    dependencies        : [ dxso_dep, dxvk_dep ],
    include_directories : dxvk_include_path,
    install             : true,
  )
else
  d3d9_dll = shared_library(dxvk_name_prefix+'d3d9', d3d9_src, glsl_generator.process(d3d9_shaders), d3d9_res,
    dependencies        : [ dxso_dep, dxvk_dep ],
    include_directories : dxvk_include_path,
    install             : true,
    vs_module_defs      : 'd3d9'+def_spec_ext,
    link_args           : d3d9_ld_args,
    link_depends        : [ d3d9_link_depends ],
    kwargs              : dxvk_so_version,
  )
endif
""",
    )

    replace_once(
        root / "src/vulkan/vulkan_loader.cpp",
        """#include <tuple>

#include "vulkan_loader.h"
""",
        """#include <tuple>

#include "vulkan_loader.h"

#ifdef __ANDROID__
extern "C" PFN_vkGetInstanceProcAddr dxvkAndroidGetInstanceProcAddr();
#endif
""",
    )
    replace_once(
        root / "src/vulkan/vulkan_loader.cpp",
        """  static std::pair<HMODULE, PFN_vkGetInstanceProcAddr> loadVulkanLibrary() {
    static const std::array<const char*, 2> dllNames = {{
""",
        """  static std::pair<HMODULE, PFN_vkGetInstanceProcAddr> loadVulkanLibrary() {
#ifdef __ANDROID__
    if (auto importedProc = dxvkAndroidGetInstanceProcAddr())
      return { nullptr, importedProc };
#endif
    static const std::array<const char*, 2> dllNames = {{
""",
    )



def patch_adreno_command_pool_reset(root: pathlib.Path) -> None:
    """Reset recorded command buffers before recycling referenced descriptors."""
    cmdlist = root / "src/dxvk/dxvk_cmdlist.cpp"
    replace_once(
        cmdlist,
        """  void DxvkCommandList::reset() {
    // Free resources and other objects
    // that are no longer in use
    m_objectTracker.clear();""",
        """  void DxvkCommandList::reset() {
    // Android Adreno: invalidate recorded command buffers before recycling
    // descriptor pools or releasing resources they still reference.
    m_graphicsPool->reset();
    m_transferPool->reset();

    // Free resources and other objects
    // that are no longer in use
    m_objectTracker.clear();""",
    )
    replace_once(
        cmdlist,
        """    // Reset actual command buffers and pools
    m_graphicsPool->reset();
    m_transferPool->reset();""",
        """    // Command buffers were reset before descriptor/resource recycling.""",
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=pathlib.Path, help="clean upstream DXVK v2.6.2 checkout")
    parser.add_argument("--project-root", type=pathlib.Path,
                        default=pathlib.Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    root = args.source.resolve()
    verify_source(root)

    android_dir = args.project_root / "android/native"
    (root / "src/wsi/android").mkdir(parents=True, exist_ok=True)
    shutil.copy2(android_dir / "wsi_android.cpp", root / "src/wsi/android/wsi_platform_android.cpp")
    shutil.copy2(android_dir / "wsi_edid_android.cpp", root / "src/wsi/android/wsi_edid_android.cpp")
    patch_meson(root)
    patch_adreno_command_pool_reset(root)
    print(f"Prepared native Android WSI/loader integration for DXVK {EXPECTED_COMMIT}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f"prepare_native_android: {error}", file=sys.stderr)
        raise SystemExit(1)
