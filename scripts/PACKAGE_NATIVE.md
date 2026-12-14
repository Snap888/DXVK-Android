# DXVK Android ARM64 package

The native workflow produces a relocatable SDK package, not a standalone APK.

- Build: `.github/workflows/build-native-android.yml`
- Patcher: `prepare_native_android.py`
- Package finalizer: `package_native_android.py`
- Archive validator: `validate_native_package.py`
- Public bridge: `android/native/wsi_android.h`
- Runtime contract: `docs/INTEGRATION_NATIVE.md`

The package exposes a CMake imported target `DXVK::D3D9` and a pkg-config
module `dxvk-d3d9`. Both carry the full static archive set and Android system
link dependencies. Use a single package revision for all archives.
