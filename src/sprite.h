#pragma once
// Pre-rendered images (logo and text) stored in flash as RGB565.
#include "gfxutil.h"

#define SPRITE_KEY 0xF81F   // transparent colour in keyed sprites

struct Sprite {
  int16_t x, y, w, h;     // position as rendered (x absolute, y relative to dy)
  const uint16_t *px;
  bool keyed;             // true: SPRITE_KEY pixels are transparent
};

inline void drawSprite(const Sprite &s, int16_t dy = 0, int16_t dx = 0) {
  if (s.keyed)
    gfx->draw16bitRGBBitmapWithTranColor(s.x + dx, s.y + dy, (uint16_t *)s.px, SPRITE_KEY, s.w, s.h);
  else
    gfx->draw16bitRGBBitmap(s.x + dx, s.y + dy, (uint16_t *)s.px, s.w, s.h);
}
