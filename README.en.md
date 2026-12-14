# DXVK-Android

**A reusable Android integration and packaging layer for DXVK used by Windows games running through Wine-compatible runtimes.**

[Русская версия](README.md) · [Documentation](docs/README.en.md) · [Roadmap](ROADMAP.md)

> **Current stage: Foundation / DXVK 2.6.2.** Documentation and a reproducible upstream build pipeline are being established. Android-ready binaries and device compatibility are not claimed until runtime tests pass.

## Goal

Maintain one reusable DXVK package and integration contract for multiple Android game ports, rather than copying and independently patching DXVK in every game repository.

## Pinned baseline

| Item | Value |
|---|---|
| Upstream | [doitsujin/dxvk](https://github.com/doitsujin/dxvk) |
| Version | **2.6.2** |
| Tag | `v2.6.2` |
| Upstream commit prefix | `9d6f54a` |
| APIs | D3D8/9/10/11 → Vulkan; DXGI |
| Android support | Must be validated; not officially claimed by upstream |

## Scope

- Pinned upstream source revision.
- CI builds of Windows PE DLLs for x86 and x64 Windows guest processes.
- Package manifest, hashes, and architecture validation.
- Android runtime integration guidance.
- Per-game configuration, log, and cache isolation.
- Compatibility matrix and repeatable tests.
- Russian and English documentation.

## Important limitations

- DXVK is not a Vulkan driver or an Android-native D3D runtime.
- Standard DXVK DLLs target the Windows ABI and are loaded through Wine or a compatible runtime.
- Turnip/Freedreno and vendor Vulkan drivers are external dependencies.
- Android host ABI and Windows guest DLL architecture are separate: choose x86/x64 DLLs based on the Windows process.
- No device compatibility claim is made without real runtime and game testing.

## Documentation

- [Documentation index](docs/README.en.md)
- [Build guide](docs/BUILD.md)
- [Android runtime model](docs/ANDROID_RUNTIME.en.md)
- [Game integration](docs/INTEGRATION.md)
- [Configuration](docs/CONFIGURATION.md)
- [SDK contract draft](docs/SDK_CONTRACT.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Compatibility matrix](docs/COMPATIBILITY.md)
- [Testing](docs/TESTING.md)
- [Troubleshooting](docs/TROUBLESHOOTING.md)
- [Release and versioning](docs/RELEASES.md)
- [Security](docs/SECURITY.md)
- [Licensing](LICENSES.md)
