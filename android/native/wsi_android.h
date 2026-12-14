#pragma once

#include <android/native_window.h>
#include <vulkan/vulkan.h>

#ifdef __cplusplus
extern "C" {
#endif

// The caller retains its own ANativeWindow reference. DXVK acquires its own
// reference until the next call or process teardown.
void dxvkAndroidSetWindow(ANativeWindow* window);
void dxvkAndroidSetInstanceProcAddr(PFN_vkGetInstanceProcAddr entry);
PFN_vkGetInstanceProcAddr dxvkAndroidGetInstanceProcAddr(void);

#ifdef __cplusplus
}
#endif
