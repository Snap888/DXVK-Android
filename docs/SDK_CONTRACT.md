# DXVK-Android SDK contract (draft)

This document defines the integration boundary. It is not yet a stable binary SDK/API.

## Consumer-provided metadata

A game launcher should provide:
- application identifier;
- DXVK package version and immutable package ID;
- Windows guest architecture (x86/x64);
- runtime identifier and version;
- prefix identifier/path (never assume a global prefix);
- DLL install location and override mechanism;
- per-game config, log and cache directories;
- Vulkan driver selection metadata when exposed by the runtime.

## Required operations

A future adapter should expose equivalent operations:
- inspect installed package;
- validate package manifest and hashes;
- stage selected architecture DLLs;
- atomically activate package;
- restore previous package;
- create per-game DXVK config/log/cache directories;
- export diagnostic bundle;
- report actual loaded DXVK version when available.

## Safety properties

- Never overwrite Wine builtin DLLs without a reversible backup/override strategy.
- Never mix x86 and x64 DLL directories.
- Never modify another game's prefix.
- Never delete user saves or unrelated runtime files during cleanup.
- Validate package hashes before installation.
- Perform update/rollback atomically.
- Keep driver installation outside DXVK package management.

## Versioning

The adapter contract will use semantic versioning once the first implementation is tested against at least one real Android runtime. Until then this document is a draft and consumers must not assume a stable ABI.


## Native Android contract

The primary Android recompiler integration does not load Windows PE DLLs. It links the native ARM64 static archives built from DXVK 2.6.2. The launcher passes the selected Vulkan driver's PFN_vkGetInstanceProcAddr and current ANativeWindow through the bridge declared in android/native/wsi_android.h. See [Native Android integration contract](INTEGRATION_NATIVE.md) for linker order, lifecycle and acceptance criteria.

The Windows x86/x64 DLL contract remains a separate optional target for Wine-compatible runtimes.
