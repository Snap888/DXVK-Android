# Build scripts

- `validate_package.py` validates required DXVK DLL presence, PE machine architecture, non-empty files and SHA-256 hashes.
- CI calls this script after each x86/x64 cross-build and stores the generated JSON manifest with the artifact.

The script does not prove that the DLL loads in Wine or works on Android. Runtime validation is tracked separately in the compatibility matrix.


## Native Android scripts

- `prepare_native_android.py` verifies the exact upstream DXVK 2.6.2 commit and applies the Android WSI, Vulkan loader import and Meson static-library packaging changes to a clean upstream checkout.
- `validate_native_package.py` checks the required ARM64 static archives, inspects ELF member architecture and emits a SHA-256 manifest.
- Native WSI bridge sources are in `android/native/`; they are shared platform code, not game-specific code.

The patcher intentionally fails when a source anchor changes. Update and review the patch set rather than applying partial or fuzzy edits to a different upstream revision.
\n\n## Final native package and consumer smoke test\n\n- `package_native_android.py` makes pkg-config metadata relocatable, exports the CMake target `DXVK::D3D9`, adds Android system link dependencies, copies license notices, and records package/toolchain metadata.\n- `validate_native_package.py --verify` checks archive hashes/architectures and required headers, licenses, README, pkg-config and CMake metadata.\n- `tests/native-link-smoke/` is an Android NDK CMake consumer that links the package with `--no-undefined`; CI uses it to catch missing archives and system libraries before upload.\n