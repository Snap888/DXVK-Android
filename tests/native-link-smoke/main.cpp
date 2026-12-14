#include <d3d9.h>
#include <dxvk-android/wsi_android.h>

extern "C" __attribute__((visibility("default")))
int dxvk_android_link_smoke() {
  dxvkAndroidSetInstanceProcAddr(nullptr);
  dxvkAndroidSetWindow(nullptr);
  IDirect3D9* d3d = Direct3DCreate9(D3D_SDK_VERSION);
  if (d3d)
    d3d->Release();
  return d3d != nullptr;
}
