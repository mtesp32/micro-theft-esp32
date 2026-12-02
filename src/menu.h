#pragma once
// Start menu over the moving intro scene: turn to choose, press to confirm.
#include "config.h"
#include "gfxutil.h"
#include "sprites.h"
#include "intro.h"

namespace menu {

enum Item { PLAY, SETTINGS, COUNT };
enum Choice { NONE, START };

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
  soonUntil = T + MENU_SOON_SECONDS;   // settings have no options yet
  return NONE;
}

void render(float dt) {
  intro::renderScene(dt);
  const uint16_t panel = C(0x0a0014), pink = C(0xff3ea5);
  gfx->fillRoundRect(40, 74, 160, 112, 16, panel);
  gfx->drawRoundRect(40, 74, 160, 112, 16, pink);
  gfx->drawRoundRect(41, 75, 158, 110, 15, pink);

  const Sprite *items[COUNT] = {&SPR_MENU_PLAY, &SPR_MENU_SETTINGS};
  const int ys[COUNT] = {104, 144};
  for (int i = 0; i < COUNT; i++) {
    if (i == selected) gfx->fillRoundRect(54, ys[i] - 17, 132, 34, 17, pink);
    drawSprite(*items[i], ys[i]);
  }
  if (T < soonUntil) drawSprite(SPR_SOON, 172);
}

}  // namespace menu
