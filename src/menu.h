#pragma once
// Start menu over the moving intro scene, plus the How to play screen.
// Turn to choose, press to confirm.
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
    selected = constrain(selected + clicks, 0, COUNT - 1);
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
  const uint16_t panel = C(0x0a0014), pink = C(0xff3ea5);
  gfx->fillCircle(120, 120, 92, panel);
  gfx->drawCircle(120, 120, 92, pink);
  gfx->drawCircle(120, 120, 91, pink);

  const Sprite *items[COUNT] = {&SPR_MENU_PLAY, &SPR_MENU_HOWTO, &SPR_MENU_SETTINGS};
  const int ys[COUNT] = {88, 120, 152};
  for (int i = 0; i < COUNT; i++) {
    if (i == selected) gfx->fillRoundRect(52, ys[i] - 14, 136, 28, 14, pink);
    drawSprite(*items[i], ys[i]);
  }
  if (T < soonUntil) drawSprite(SPR_SOON, 184);
}

// The rules on one screen; press goes back to the menu.
void renderHowTo() {
  gfx->fillScreen(C(0x14002e));
  drawSprite(SPR_MENU_HOWTO, 50);
  gfx->drawFastHLine(70, 68, 100, C(0xff3ea5));
  drawSprite(SPR_HOW1, 84);
  drawSprite(SPR_HOW2, 102);
  drawSprite(SPR_HOW_COINS, 124);
  drawSprite(SPR_HOW3, 146);
  drawSprite(SPR_HOW4, 164);
  drawSprite(SPR_HOW5, 182);
  drawSprite(SPR_BACK, 208);
}

}  // namespace menu
