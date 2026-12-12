#pragma once
// Start menu over the moving intro scene, the How to play screen and the panel
// of the view screen. Turn to choose, press to confirm. Every list goes around
// at its ends.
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

// ---------- View screen ------------------------------------------------------
// After Play the empty road runs in the view the run will use. This draws the
// small panel over it: the name of the view and how to get the other one.
const int VIEW_PANEL_Y = 36, VIEW_PANEL_W = 108, VIEW_PANEL_H = 64;   // the panel hangs below the top edge
const int VIEW_NAME_DY = -8, VIEW_HINT_DY = 18;                       // rows, from the middle of the panel
const int VIEW_PRESS_UP = 28;                                         // "press to start", above the bottom edge

void renderView(bool is3d, float tm) {
  const int mid = VIEW_PANEL_Y + VIEW_PANEL_H / 2;
  gfx->fillRoundRect(screen::cx - VIEW_PANEL_W / 2, VIEW_PANEL_Y, VIEW_PANEL_W, VIEW_PANEL_H, 10, C(0x0a0014));
  gfx->drawRoundRect(screen::cx - VIEW_PANEL_W / 2, VIEW_PANEL_Y, VIEW_PANEL_W, VIEW_PANEL_H, 10, C(0xff3ea5));
  drawSprite(is3d ? SPR_MODE_3D : SPR_MODE_2D, mid + VIEW_NAME_DY);
  drawSprite(is3d ? SPR_TURN_2D : SPR_TURN_3D, mid + VIEW_HINT_DY);
  if ((int)(tm * 2) % 2 == 0) drawSprite(SPR_PRESS_START, screen::h - VIEW_PRESS_UP);
}

}  // namespace menu
