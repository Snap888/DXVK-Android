# Build scripts

- `validate_package.py` validates required DXVK DLL presence, PE machine architecture, non-empty files and SHA-256 hashes.
- CI calls this script after each x86/x64 cross-build and stores the generated JSON manifest with the artifact.

The script does not prove that the DLL loads in Wine or works on Android. Runtime validation is tracked separately in the compatibility matrix.
