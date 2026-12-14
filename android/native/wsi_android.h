#pragma once

#include <android/native_window.h>
#include <vulkan/vulkan.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

// The caller retains its own ANativeWindow reference. DXVK acquires its own
// reference until the next call or process teardown.
void dxvkAndroidSetWindow(ANativeWindow* window);
void* dxvkAndroidGetWindowHandle(void);
void dxvkAndroidSetRenderSize(uint32_t width, uint32_t height);
void dxvkAndroidSetInstanceProcAddr(PFN_vkGetInstanceProcAddr entry);
PFN_vkGetInstanceProcAddr dxvkAndroidGetInstanceProcAddr(void);

#ifdef __cplusplus
}
#endif
