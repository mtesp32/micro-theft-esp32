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

// Start menu, one entry per screen shape (screen::Shape). All positions are
// measured from the middle of the screen.
struct Layout {
  int16_t listX, listY;      // middle of the first pill
  int16_t gap;               // from one pill to the next
  int16_t pillW, pillH;
  const Sprite *logo;        // small logo beside or above the list, or none
  int16_t logoX, logoY;
  int16_t noteX, noteY;      // "Coming soon"
};
const Layout LAYOUTS[3] = {
  {0, 0, 34, 144, 30, &SPR_LOGO_XXS, 0, -57, 0, 99},         // BIG: logo above the list
  {0, 12, 32, 131, 28, &SPR_LOGO_S, 0, -60, 0, 105},         // PORTRAIT: logo above the list
  {52, -35, 35, 130, 30, &SPR_LOGO_XS, -68, 0, -68, 53},     // LANDSCAPE: logo left of the list
};

// `battery` is the level in percent, or -1 on a board that has none to show.
void render(float dt, int battery) {
  intro::renderScene(dt);
  // Each item sits in its own pill over the scene: black, or pink when selected.
  const uint16_t black = C(0x0a0014), pink = C(0xff3ea5);
  const Sprite *items[COUNT] = {&SPR_MENU_PLAY, &SPR_MENU_HOWTO, &SPR_MENU_SETTINGS};
  const Layout &L = LAYOUTS[screen::shape()];
  const int cx = screen::cx, cy = screen::cy;
  if (L.logo) drawSprite(*L.logo, cy + L.logoY, L.logoX);
  for (int i = 0; i < COUNT; i++) {
    int y = cy + L.listY + i * L.gap;
    gfx->fillRoundRect(cx + L.listX - L.pillW / 2, y - L.pillH / 2, L.pillW, L.pillH, L.pillH / 2, i == selected ? pink : black);
    drawSprite(*items[i], y, L.listX);
  }
  if (battery >= 0) {   // top left corner; a round screen has none, so there it sits at the top
    if (screen::isRound) batteryIcon(cx - 11, 10, battery);
    else batteryIcon(5, 5, battery);
  }
  if (T < soonUntil) {
    gfx->fillRoundRect(cx + L.noteX - 48, cy + L.noteY - 11, 96, 22, 11, black);
    drawSprite(SPR_SOON, cy + L.noteY, L.noteX);
  }
}

// ---------- How to play -------------------------------------------------------
// The rules on one screen; press goes back to the menu. Each shape has its own
// list of lines: x from the middle of the screen, y as a screen row. A narrow
// screen gets the long line in two parts, a low one gets two columns.
struct HowLine { const Sprite *text; int16_t x, y; };
const Sprite &HOW_STEER = STEERS_BY_TILT ? SPR_HOW_TILT : SPR_HOW1;   // the board says how it steers
const HowLine HOW_BIG[] = {
  {&HOW_STEER, 0, 82}, {&SPR_HOW2, 0, 98}, {&SPR_HOW_COINS, 0, 118}, {&SPR_HOW_STARS, 0, 134},
  {&SPR_HOW3, 0, 154}, {&SPR_HOW4, 0, 170}, {&SPR_HOW5, 0, 186}, {&SPR_BACK, 0, 210}, {nullptr, 0, 0}};
const HowLine HOW_PORTRAIT[] = {
  {&HOW_STEER, 0, 60}, {&SPR_HOW2, 0, 76}, {&SPR_HOW_COINS, 0, 98}, {&SPR_HOW_STARS_A, 0, 114}, {&SPR_HOW_STARS_B, 0, 130},
  {&SPR_HOW3, 0, 152}, {&SPR_HOW4, 0, 168}, {&SPR_HOW5, 0, 184}, {&SPR_BACK, 0, 218}, {nullptr, 0, 0}};
const HowLine HOW_LANDSCAPE[] = {
  {&HOW_STEER, -61, 46}, {&SPR_HOW2, -61, 62}, {&SPR_HOW_COINS, -61, 80}, {&SPR_HOW_STARS_A, -61, 96}, {&SPR_HOW_STARS_B, -61, 112},
  {&SPR_HOW3, 57, 50}, {&SPR_HOW4, 57, 66}, {&SPR_HOW5, 57, 82}, {&SPR_BACK, 57, 112}, {nullptr, 0, 0}};
const HowLine *const HOW_LINES[3] = {HOW_BIG, HOW_PORTRAIT, HOW_LANDSCAPE};
const int16_t HOW_TITLE_Y[3] = {50, 22, 13};   // the line under the title follows 18 rows below

void renderHowTo() {
  gfx->fillScreen(C(0x14002e));
  const int titleY = HOW_TITLE_Y[screen::shape()];
  drawSprite(SPR_MENU_HOWTO, titleY);
  gfx->drawFastHLine(screen::cx - 50, titleY + 18, 100, C(0xff3ea5));
  for (const HowLine *l = HOW_LINES[screen::shape()]; l->text; l++) drawSprite(*l->text, l->y, l->x);
}

// ---------- View screen ------------------------------------------------------
// After Play the empty road runs in the view the run will use. This draws the
// small panel over it: the name of the view and how to get the other one.
struct ViewLayout {
  int16_t panelY, panelW, panelH;   // the panel hangs below the top edge
  int16_t nameX, nameY;             // name and hint, from the middle of the panel
  int16_t hintX, hintY;
  int16_t pressUp;                  // "press to start", above the bottom edge
};
const ViewLayout VIEWS[3] = {
  {36, 108, 64, 0, -8, 0, 18, 28},     // BIG: a round screen is narrow at the top, so the panel sits lower
  {16, 108, 64, 0, -8, 0, 18, 16},     // PORTRAIT
  {5, 152, 36, -46, 1, 22, 1, 11},     // LANDSCAPE: name and hint side by side
};

void renderView(bool is3d, float tm) {
  const ViewLayout &L = VIEWS[screen::shape()];
  const int x = screen::cx - L.panelW / 2, mid = L.panelY + L.panelH / 2;
  gfx->fillRoundRect(x, L.panelY, L.panelW, L.panelH, 10, C(0x0a0014));
  gfx->drawRoundRect(x, L.panelY, L.panelW, L.panelH, 10, C(0xff3ea5));
  drawSprite(is3d ? SPR_MODE_3D : SPR_MODE_2D, mid + L.nameY, L.nameX);
  const Sprite &hint = SCREEN_TURNS ? (is3d ? SPR_ROTATE_2D : SPR_ROTATE_3D) : (is3d ? SPR_TURN_2D : SPR_TURN_3D);
  drawSprite(hint, mid + L.hintY, L.hintX);
  if ((int)(tm * 2) % 2 == 0) drawSprite(SPR_PRESS_START, screen::h - L.pressUp);
}

}  // namespace menu
