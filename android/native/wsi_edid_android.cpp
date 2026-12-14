#include "wsi_edid.h"

namespace dxvk::wsi {

std::optional<WsiDisplayMetadata> parseColorimetryInfo(const WsiEdidData&) {
  return std::nullopt;
}

}
