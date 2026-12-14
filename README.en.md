# DXVK-Android

**A reusable Android integration and packaging layer for DXVK used by Windows games running through Wine-compatible runtimes.**

[Русская версия](README.md) · [Documentation](docs/README.md) · [Roadmap](ROADMAP.md)

> **Current stage: Foundation / DXVK 2.6.2.** This repository currently establishes documentation and a reproducible upstream build pipeline. Android-ready binaries and device compatibility are not claimed until they pass runtime tests.

## Goal

Maintain one reusable DXVK package and integration contract for multiple Android game ports, rather than copying and independently patching DXVK in every game repository.

Target environment: ARM64 Android devices running Windows games through Wine or a compatible runtime, with Vulkan provided by the Android system driver or a separately installed driver such as Turnip/Freedreno.

## Pinned baseline

| Item | Value |
|---|---|
| Upstream | [doitsujin/dxvk](https://github.com/doitsujin/dxvk) |
| Version | **2.6.2** |
| Tag | `v2.6.2` |
| Upstream commit | `9d6f54a` |
| DXVK APIs | D3D8/9/10/11 → Vulkan; DXGI |
| Android support | Must be validated; upstream does not claim official Android support |

DXVK 2.6.2 is a maintenance release and does not introduce new Vulkan feature requirements over 2.6.1. This does not guarantee compatibility with every Android Vulkan driver or Wine runtime.

## Scope

- Pinned upstream source revision.
- CI builds of Windows DLLs for x64 and x86 guests.
- Package manifest, hashes, and architecture validation.
- Shared configuration, logging, and cache-isolation conventions.
- A small integration contract for game projects.
- Compatibility matrix and repeatable tests.
- Russian and English documentation.

## Important limitations

- DXVK is not a Vulkan driver.
- Standard DXVK DLLs target the Windows ABI and are loaded through Wine/compatible runtime; they are not standalone Android-native D3D libraries.
- Turnip, Freedreno, and vendor Vulkan drivers are not bundled.
- An ARM64 Android host still needs a compatible guest-code translation/runtime path for x86/x64 Windows applications.
- No device compatibility claim is made without real-game testing.

## Documentation

- [Build guide](docs/BUILD.md)
- [Integration guide](docs/INTEGRATION.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Compatibility matrix](docs/COMPATIBILITY.md)
- [Testing](docs/TESTING.md)
- [Troubleshooting](docs/TROUBLESHOOTING.md)
- [Release and versioning](docs/RELEASES.md)
- [Security](docs/SECURITY.md)
- [Licensing](LICENSES.md)
