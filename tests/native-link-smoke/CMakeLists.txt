cmake_minimum_required(VERSION 3.22)
project(DXVKAndroidLinkSmoke LANGUAGES CXX)

find_package(DXVKAndroid CONFIG REQUIRED)

add_library(dxvk_android_link_smoke SHARED main.cpp)
target_link_libraries(dxvk_android_link_smoke PRIVATE DXVK::D3D9)
target_compile_features(dxvk_android_link_smoke PRIVATE cxx_std_17)
target_link_options(dxvk_android_link_smoke PRIVATE "-Wl,--no-undefined")
