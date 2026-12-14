cmake_minimum_required(VERSION 3.22)
project(DXVKAndroidRuntimeSmoke LANGUAGES C CXX)

find_package(DXVKAndroid CONFIG REQUIRED)

set(ANDROID_NATIVE_APP_GLUE "${CMAKE_ANDROID_NDK}/sources/android/native_app_glue")
if(NOT EXISTS "${ANDROID_NATIVE_APP_GLUE}/android_native_app_glue.c")
  message(FATAL_ERROR "Android NDK native_app_glue source was not found")
endif()

add_library(android_native_app_glue STATIC
  "${ANDROID_NATIVE_APP_GLUE}/android_native_app_glue.c")
target_include_directories(android_native_app_glue PUBLIC
  "${ANDROID_NATIVE_APP_GLUE}")

add_library(dxvk_android_smoke SHARED main.cpp)
target_compile_features(dxvk_android_smoke PRIVATE cxx_std_17)
target_link_libraries(dxvk_android_smoke PRIVATE
  DXVK::D3D9
  android_native_app_glue
  android
  log
  dl)
target_link_options(dxvk_android_smoke PRIVATE "-Wl,--no-undefined")
set_target_properties(dxvk_android_smoke PROPERTIES
  OUTPUT_NAME dxvk_android_smoke
  CXX_VISIBILITY_PRESET hidden
  VISIBILITY_INLINES_HIDDEN YES)
