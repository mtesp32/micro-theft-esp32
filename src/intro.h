#pragma once
// Intro: sunset, moving grid, four palms walking along the outer grid lines, logo.
#include "config.h"
#include "gfxutil.h"
#include "sprites.h"

namespace intro {

const int HORIZON = 166;                 // horizon
const float QEND = 0.75f;           // palms leave the screen at this depth
const int SUN_Y = 118, SUN_R = 46;

uint16_t skyRow[HORIZON];
uint16_t sunRow[SUN_R * 2 + 1];
float T = 0;

void init() {
  static const Stop sky[] = {{0, 0x2b0057}, {0.6f, 0xff3ea5}, {1, 0xff9a3e}};
  for (int y = 0; y < HORIZON; y++) skyRow[y] = C(gradRGB(sky, 3, (float)y / HORIZON));
  for (int i = 0; i <= SUN_R * 2; i++) {
    int y = SUN_Y - SUN_R + i;
    uint16_t c = mix(0xffe066, 0xff5e9a, (float)i / (SUN_R * 2));
    for (int s = 0; s < 5; s++) {
      int ys = 124 + s * 8, th = (int)(1.5f + s * 0.8f + 0.5f);
      if (y >= ys && y < ys + th) c = C(0xff5ea8);
    }
    sunRow[i] = c;
  }
}

void reset() { T = 0; }

inline float ground() { return screen::h - HORIZON; }   // rows below the horizon
inline float rowY(float q) { return HORIZON + ground() * q * q; }
inline float lineX(int i, float y) { return screen::cx + i * 8 + i * 52 * (y - HORIZON) / ground(); }

// Sunset, moving grid and palms; shared by the intro and the start menu.
void renderScene(float dt) {
  T += dt;
  for (int y = 0; y < HORIZON; y++) gfx->writeFastHLine(0, y, screen::w, skyRow[y]);
  for (int i = 0; i <= SUN_R * 2; i++) {
    int dy = i - SUN_R, y = SUN_Y + dy;
    if (y >= HORIZON) break;
    int half = (int)sqrtf((float)(SUN_R * SUN_R - dy * dy));
    gfx->writeFastHLine(screen::cx - half, y, half * 2, sunRow[i]);
  }

  const uint16_t pink = C(0xff3ea5);
  gfx->fillRect(0, HORIZON, screen::w, screen::h - HORIZON, C(0x14002e));
  for (int i = -6; i <= 6; i++) gfx->drawLine(screen::cx + i * 8, HORIZON, lineX(i, screen::h), screen::h, pink);
  float o = fmodf(T * INTRO_SPEED, 1.0f);
  for (int k = 0; k < 6; k++) {
    float y = rowY((k + o) / 5);
    if (y <= screen::h) gfx->writeFastHLine(0, (int)y, screen::w, pink);
  }

  // Four palms: two depths x two sides, far ones first.
  float base = fmodf(T * INTRO_SPEED / 5, QEND);
  float qs[2] = {base, fmodf(base + QEND / 2, QEND)};
  if (qs[0] > qs[1]) { float t = qs[0]; qs[0] = qs[1]; qs[1] = t; }
  for (int p = 0; p < 2; p++) {
    float q = qs[p], t = q / QEND, y = rowY(q);
    uint32_t col = mixRGB(0x5a1450, 0x1a0428, min(1.0f, t * 2));
    if (q < 0.06f) col = mixRGB(0xff8a50, col, q / 0.06f);   // fade in at the horizon
    for (int side = -1; side <= 1; side += 2)
      palm(lineX(side * 6, y), y, side * (4 + 10 * t), 46 + 130 * t, C(col), 0.6f + 1.1f * t);
  }

}

void render(float dt) {
  renderScene(dt);
  drawSprite(SPR_LOGO);
  if (T > 1.2f && ((int)(T * 2) % 2 == 0)) drawSprite(SPR_PRESS_START, 212);
}

}  // namespace intro
