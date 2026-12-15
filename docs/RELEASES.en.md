# Releases and versioning

## Package version

Format: upstream version plus Android package revision, for example 2.6.2-android.4.

- upstream version identifies the original DXVK release;
- Android revision identifies this project's Android WSI, packaging and integration changes;
- build metadata records source commit, toolchain and CI evidence.

Do not label a modified upstream binary as an unmodified official DXVK release.

## Release checklist

- [x] Upstream tag and full commit are pinned.
- [x] License notices are included in the native SDK package.
- [x] Windows PE x86/x64 builds and machine types are validated.
- [x] Native Android ARM64 archives and SHA-256 are validated.
- [x] CMake consumer link and pkg-config interface are tested.
- [x] RU/EN package documentation is included.
- [ ] Android runtime/device tests are published.
- [ ] At least one game-port acceptance record is published.
- [ ] Stable release notes and known-issues list are approved.

## Channels

- **CI artifact** — temporary test build, not a stable release.
- **Preview** — versioned package for limited integration testing.
- **Stable** — only after device and game acceptance criteria pass.

## Current DXVK 2.6.2 status

Windows PE x86/x64 passed [CI run #48](https://github.com/Snap888/DXVK-Android/actions/runs/49345127419). Native Android ARM64 SDK revision 3 passed [CI run #37](https://github.com/Snap888/DXVK-Android/actions/runs/49347023730): seven AArch64 archives, SHA-256 manifest, CMake consumer link with --no-undefined, relocatable CMake/pkg-config and package metadata validation. Revision 4 is now in CI; it adds Adreno-safe command-pool reset ordering before descriptor-pool recycling and a dedicated regression unit test.

The latest ARM64 SDK is available as an [Actions artifact](https://github.com/Snap888/DXVK-Android/actions/runs/49347023730/artifacts/16787573543). A versioned preview bundle is also available from [run #35](https://github.com/Snap888/DXVK-Android/actions/runs/49343632421) for 30 days. Publishing a public GitHub prerelease is optional and requires a repository secret named RELEASE_TOKEN with contents:write permission. No public GitHub Release has been created yet.

Android runtime/device tests have not been performed. The SDK must not be described as Android-compatible until runtime and per-game acceptance records exist.
