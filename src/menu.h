#pragma once
// Start menu over the moving intro scene, the How to play screen and the mode picker.
// Turn to choose, press to confirm. Every list goes around at its ends.
#include "config.h"
#include "gfxutil.h"
#include "sprites.h"
#include "intro.h"

namespace menu {

enum Item { PLAY, HOW_TO, SETTINGS, COUNT };
enum Choice { NONE, START, SHOW_HOW_TO };

int selected = PLAY;
float soonUntil = 0;   // "Coming soon" note stays until this time
float T = 0;

void reset() {
  selected = PLAY;
  soonUntil = 0;
  T = 0;
}

Choice update(float dt, int clicks, bool press) {
  T += dt;
  if (clicks) {
    selected = wrapIndex(selected + clicks, COUNT);
    soonUntil = 0;
  }
  if (!press) return NONE;
  if (selected == PLAY) return START;
  if (selected == HOW_TO) return SHOW_HOW_TO;
  soonUntil = T + MENU_SOON_SECONDS;   // settings have no options yet
  return NONE;
}

void render(float dt) {
  intro::renderScene(dt);
  // Each item sits in its own pill over the scene: black, or pink when selected.
  const uint16_t black = C(0x0a0014), pink = C(0xff3ea5);
  const Sprite *items[COUNT] = {&SPR_MENU_PLAY, &SPR_MENU_HOWTO, &SPR_MENU_SETTINGS};
  const int ys[COUNT] = {84, 120, 156};
  for (int i = 0; i < COUNT; i++) {
    gfx->fillRoundRect(screen::cx - 72, ys[i] - 15, 144, 30, 15, i == selected ? pink : black);
    drawSprite(*items[i], ys[i]);
  }
  if (T < soonUntil) {
    gfx->fillRoundRect(screen::cx - 48, 180, 96, 22, 11, black);
    drawSprite(SPR_SOON, 191);
  }
}

// The rules on one screen; press goes back to the menu.
void renderHowTo() {
  gfx->fillScreen(C(0x14002e));
  drawSprite(SPR_MENU_HOWTO, 50);
  gfx->drawFastHLine(screen::cx - 50, 68, 100, C(0xff3ea5));
  drawSprite(SPR_HOW1, 82);
  drawSprite(SPR_HOW2, 98);
  drawSprite(SPR_HOW_COINS, 118);
  drawSprite(SPR_HOW_STARS, 134);
  drawSprite(SPR_HOW3, 154);
  drawSprite(SPR_HOW4, 170);
  drawSprite(SPR_HOW5, 186);
  drawSprite(SPR_BACK, 210);
}

// ---------- Mode picker: one round slide per camera ------------------------
const int SLIDE_GAP = 150, SLIDE_Y = 104, SLIDE_R = 53;
int modeSel = 0;      // 0 = 3D, 1 = 2D
float modePos = 0;    // where the row of slides is, eased toward modeSel

void openModes(bool is3d) {
  modeSel = is3d ? 0 : 1;
  modePos = modeSel;
}

// Returns true when the choice is confirmed.
bool updateModes(float dt, int clicks, bool press) {
  if (clicks) modeSel = wrapIndex(modeSel + clicks, 2);
  modePos += (modeSel - modePos) * min(1.0f, dt * 10);
  return press;
}

// Small picture of the chase view: sunset, road to the horizon, the car from behind.
void iconChase(int cx, int cy) {
  static const uint32_t sky[4] = {0x6a1470, 0xb8288c, 0xff4f96, 0xff8a52};
  for (int i = 0; i < 4; i++) gfx->fillRect(cx - 53, cy - 53 + i * 13, 106, 13, C(sky[i]));
  gfx->fillCircle(cx, cy - 16, 15, C(0xffe066));
  gfx->fillRect(cx - 53, cy - 1, 106, 54, C(0x14002e));
  gfx->fillTriangle(cx - 3, cy - 1, cx + 3, cy - 1, cx + 42, cy + 53, C(0x0a0014));
  gfx->fillTriangle(cx - 3, cy - 1, cx - 42, cy + 53, cx + 42, cy + 53, C(0x0a0014));
  gfx->drawLine(cx - 3, cy - 1, cx - 42, cy + 53, C(0xff3ea5));
  gfx->drawLine(cx + 3, cy - 1, cx + 42, cy + 53, C(0xff3ea5));
  for (int side = -1; side <= 1; side += 2) {
    gfx->drawLine(cx + side * 3, cy + 10, cx + side * 6, cy + 20, C(0x3ef0ff));
    gfx->drawLine(cx + side * 9, cy + 32, cx + side * 14, cy + 52, C(0x3ef0ff));
  }
  gfx->fillRoundRect(cx - 11, cy + 26, 22, 10, 2, C(0xff3ea5));
  gfx->fillRoundRect(cx - 8, cy + 19, 16, 8, 2, C(0xe0308f));
  gfx->fillRect(cx - 6, cy + 21, 12, 4, C(0x2b0035));
  gfx->fillRect(cx - 10, cy + 28, 4, 2, C(0xff2a2a));
  gfx->fillRect(cx + 6, cy + 28, 4, 2, C(0xff2a2a));
}

// Small picture of the top-down view: three lanes, cars and a coin from above.
void iconTop(int cx, int cy) {
  gfx->fillRect(cx - 53, cy - 53, 106, 106, C(0x14002e));
  gfx->fillRect(cx - 30, cy - 53, 60, 106, C(0x0a0014));
  gfx->fillRect(cx - 32, cy - 53, 2, 106, C(0xff3ea5));
  gfx->fillRect(cx + 30, cy - 53, 2, 106, C(0xff3ea5));
  for (int y = cy - 46; y < cy + 53; y += 26) {
    gfx->fillRect(cx - 11, y, 2, 12, C(0x3ef0ff));
    gfx->fillRect(cx + 9, y, 2, 12, C(0x3ef0ff));
  }
  gfx->fillRoundRect(cx - 27, cy - 34, 14, 24, 4, C(0x7fb3ff));
  gfx->fillRect(cx - 25, cy - 28, 10, 5, C(0x1c2238));
  gfx->fillRoundRect(cx - 7, cy + 10, 14, 24, 4, C(0xff3ea5));
  gfx->fillRect(cx - 5, cy + 16, 10, 5, C(0x2b0035));
  gfx->fillCircle(cx + 20, cy - 4, 5, C(0xc98a00));
  gfx->fillCircle(cx + 20, cy - 4, 3, C(0xffd84a));
}

void renderModes() {
  const uint16_t bg = C(0x14002e);
  gfx->fillScreen(bg);
  for (int i = 0; i < 2; i++) {
    int cx = screen::cx + (int)((i - modePos) * SLIDE_GAP);
    if (i == 0) iconChase(cx, SLIDE_Y);
    else iconTop(cx, SLIDE_Y);
    gfx->fillArc(cx, SLIDE_Y, SLIDE_R + 26, SLIDE_R, 0, 360, bg);   // trims the picture to a circle
    uint16_t ring = i == modeSel ? C(0xff3ea5) : C(0x7d5fa0);
    gfx->drawCircle(cx, SLIDE_Y, SLIDE_R, ring);
    gfx->drawCircle(cx, SLIDE_Y, SLIDE_R + 1, ring);
    drawSprite(i == 0 ? SPR_MODE_3D : SPR_MODE_2D, 180, cx - screen::cx);
  }
  drawSprite(SPR_MODE_TITLE, 30);   // last, so no slide's trim covers it
  for (int i = 0; i < 2; i++) gfx->fillCircle(screen::cx - 8 + i * 16, 210, 3, i == modeSel ? C(0xff3ea5) : C(0x7d5fa0));
}

}  // namespace menu
