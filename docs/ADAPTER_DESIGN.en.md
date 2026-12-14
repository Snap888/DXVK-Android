# Android runtime adapter design

**Status: design specification; API not implemented.** This document defines a safe future Kotlin/Android adapter. It does not claim that the adapter has already been integrated into Far Cry or any other game port.

## Responsibilities

The adapter manages the lifecycle of DXVK Windows DLLs inside one selected Wine-compatible runtime:

1. Obtain a pinned package version from a trusted source.
2. Validate archive structure, JSON manifest, guest architecture, and each file's SHA-256.
3. Stage files on the same filesystem as the target directory.
4. Verify staged files.
5. Activate the package through a runtime-specific override mechanism.
6. Preserve a complete rollback path.
7. Isolate configuration, logs, and shader cache per game.

The adapter does not install Vulkan drivers, modify the system loader, launch Windows processes, or implement Wine/Box64.

## Components

| Component | Responsibility |
|---|---|
| PackageRepository | Retrieve a package and metadata from a pinned repository/URL |
| ManifestVerifier | Validate version, architecture, file set, and SHA-256 |
| RuntimeDescriptor | Describe prefix, DLL path, override API, and runtime capabilities |
| DllStager | Prepare an isolated staging directory |
| ActivationBackend | Apply native DLL overrides through the selected runtime API |
| RollbackManager | Restore the previous DLL set and override state |
| GameProfileStore | Store DXVK version and per-game paths |
| DiagnosticsExporter | Collect manifest, DXVK logs, and runtime/driver metadata |

## Per-game profile

Each game needs an independent profile containing:

- gameId — stable internal application identifier;
- runtimeId and runtimeVersion;
- prefixId — prefix identity, not a global hard-coded path;
- guestArchitecture — x86 or x64;
- dxvkVersion and packageRevision;
- dllTarget — DLL directory in the selected runtime;
- configPath, logDirectory, cacheDirectory;
- activationState — inactive, staging, active, or rollback-required.

Never infer guestArchitecture from Android Build.SUPPORTED_ABIS. Windows guest process architecture and Android host ABI are separate.

## Installation transaction

Recommended sequence:

1. Lock the game profile to prevent concurrent installation.
2. Ensure the game and runtime processes are stopped.
3. Validate the archive; reject absolute paths, .., symlinks, and entries escaping staging.
4. Verify manifest and SHA-256 before writing to the active directory.
5. Copy only manifest-listed DLLs allowed by the selected API profile.
6. Recheck sizes and SHA-256 in staging.
7. Back up current DLLs and override state into a versioned backup.
8. Activate staging through the selected runtime backend.
9. Read back the overrides and verify they were applied.
10. Mark the profile active only after verification; otherwise restore the backup.

Atomic rename is only available within one filesystem. If a runtime requires changes in multiple directories, use a transaction journal and reversible steps; do not describe that operation as atomic.

## Rollback

Rollback must restore both DLL files and override state. If either restoration step fails, mark the profile rollback-required, not active. Keep backups until a successful launch and explicit stability confirmation.

## Archive security

- Canonicalize and validate every archive entry path.
- Reject ../, absolute paths, case-insensitive duplicate names, and unexpected extensions.
- Limit file count and total uncompressed size.
- Verify hashes before activation.
- Never execute archive contents.
- Never load arbitrary DLLs from untrusted sources.
- Never extract directly into the game directory.

## Runtime backend

Wine-compatible runtimes may use different DLL directories and override mechanisms. ActivationBackend must therefore be an interface, not a collection of guessed paths. Each backend must declare supported operations, validate prefix availability, and provide a safe restore operation.

If a runtime exposes no documented override mechanism, the adapter must report the configuration as unsupported and must not modify the prefix speculatively.

## Configuration and cache isolation

Configuration, logs, and shader cache paths belong to the individual game profile. Do not share one global dxvk.conf or cache across games/runtime versions. Never clean user saves or unrelated runtime files.

## Diagnostics

An exported report may include:
- DXVK version and SHA-256 of staged/loaded DLLs;
- x86/x64 guest architecture;
- runtime/Wine version;
- Vulkan device, driver name, and driver version when reliably exposed by the runtime;
- DXVK configuration with secrets removed;
- recent DXVK logs.

Never include passwords, tokens, personal file inventories, or save-game contents.

## Acceptance criteria

Before the adapter can be declared ready, automated tests must cover corrupt archives, wrong architecture, invalid hashes, insufficient storage, interrupted copy, activation backend failure, and rollback. Then run an integration test on a real Android runtime: load the DLLs, create a Vulkan device, present a frame, and verify a second launch after rollback.

Until these checks pass, this document remains a specification.
