# DXVK Android runtime smoke test

This NativeActivity APK exercises the native SDK on a real Android device.

It uses the system Android Vulkan loader (libvulkan.so), passes its
vkGetInstanceProcAddr to DXVK, sets the ANativeWindow, creates a D3D9 device,
and repeatedly clears/presents a solid-color frame. It does not load a game or
test Turnip custom-loader injection.

## Expected success log

Filter logcat for DXVK-Android-Smoke. A successful test contains:
- "D3D9 device created successfully"
- repeated "present OK" messages

Errors are logged with HRESULT values for loader, D3D9 device creation and
present failures.

## Manual test

1. Download the dxvk-android-runtime-smoke APK from the GitHub Actions artifact.
2. Install it on an ARM64 Android device (minimum API 26).
3. Launch "DXVK Android Smoke Test" in landscape.
4. Keep it running for at least 2 minutes, then rotate/leave/relaunch if the
   device permits.
5. Capture logs:

~~~sh
adb logcat -c
adb shell am start -n org.snap888.dxvkandroidsmoke/android.app.NativeActivity
adb logcat -d -s DXVK-Android-Smoke
~~~

The APK tests the system Vulkan loader only. A passing result is not a game
compatibility guarantee and does not validate custom Turnip driver selection.
