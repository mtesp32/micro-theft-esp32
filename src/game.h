#pragma once
// The driving game, the loading screen and the wanted screen.
#include "config.h"
#include "gfxutil.h"
#include "sprites.h"

namespace game {

enum Type : uint8_t { CIV, TAXI, POLICE };
struct Car { float x, y, v; uint8_t type, col; bool alive; };

const int MAX_CARS = 12;
const int PLAYER_Y = 170;
const int ROAD_L = 66, ROAD_W = 108;
const float LANES[3] = {86, 120, 154};

Car cars[MAX_CARS];
float px, targetX, scroll, t, spawnIn, flash, invuln, warn;
int stars;

void reset() {
  for (auto &c : cars) c.alive = false;
  px = targetX = 120;
  scroll = t = 0;
  spawnIn = 1.0f;
  flash = invuln = 0;
  warn = -1;
  stars = 0;
}

float roadSpeed() { return min(ROAD_SPEED_MAX, ROAD_SPEED_START + ROAD_SPEED_RAMP * t); }
float frand(float a, float b) { return a + (b - a) * (esp_random() % 10000) / 10000.0f; }

Car *freeSlot() {
  for (auto &c : cars) if (!c.alive) return &c;
  return nullptr;
}
bool policeActive() {
  for (auto &c : cars) if (c.alive && c.type == POLICE) return true;
  return warn >= 0;
}

void spawnTraffic() {
  Car *c = freeSlot();
  if (!c) return;
  for (int tries = 0; tries < 3; tries++) {
    int lane = esp_random() % 3;
    bool free = true;
    for (auto &o : cars)
      if (o.alive && o.type != POLICE && fabsf(o.x - LANES[lane]) < 4 && o.y < 50) free = false;
    if (!free) continue;
    *c = {LANES[lane], -30, frand(55, 95),
          (uint8_t)((int)(esp_random() % 100) < TAXI_PERCENT ? TAXI : CIV),
          (uint8_t)(esp_random() % 3), true};
    return;
  }
}

void spawnPolice() {
  Car *c = freeSlot();
  if (c) *c = {constrain(px, 74.0f, 166.0f), 275, 0, POLICE, 0, true};
}

// Returns true when the police caught the player.
bool update(float dt, int clicks) {
  t += dt;
  float speed = roadSpeed();
  scroll += speed * dt;

  targetX = constrain(targetX + clicks * STEER_STEP, 74.0f, 166.0f);
  px += (targetX - px) * min(1.0f, dt * 14);

  spawnIn -= dt;
  if (spawnIn <= 0) {
    spawnIn = max(SPAWN_MIN, SPAWN_START - SPAWN_RAMP * t) * frand(0.8f, 1.2f);
    float chance = POLICE_CHANCE + stars * POLICE_PER_STAR;
    if (t > POLICE_AFTER && !policeActive() && frand(0, 1) < chance) warn = POLICE_WARNING;
    else spawnTraffic();
  }
  if (warn >= 0) {
    warn -= dt;
    if (warn < 0) spawnPolice();
  }

  for (auto &c : cars) {
    if (!c.alive) continue;
    if (c.type == POLICE) {
      c.y -= (POLICE_SPEED + t * 0.5f) * dt;
      float dx = px - c.x, step = (POLICE_STEER + t * 0.3f) * dt;
      c.x += constrain(dx, -step, step);
      if (c.y < -50) c.alive = false;
    } else {
      c.y += (speed - c.v) * dt;
      if (c.y > 280) c.alive = false;
    }
  }
  // A car that catches up with a slower one in its lane takes its speed.
  for (auto &a : cars)
    for (auto &b : cars)
      if (&a != &b && a.alive && b.alive && a.type != POLICE && b.type != POLICE &&
          fabsf(a.x - b.x) < 4 && a.y < b.y && b.y - a.y < 40)
        a.v = b.v;

  flash -= dt;
  invuln -= dt;
  for (auto &c : cars) {
    if (!c.alive || fabsf(c.x - px) >= 18 || fabsf(c.y - PLAYER_Y) >= 30) continue;
    if (c.type == POLICE) return true;
    if (invuln > 0) continue;
    stars = min(MAX_STARS, stars + 1);
    c.alive = false;
    flash = 0.25f;
    invuln = 0.6f;
  }
  return false;
}

// ---------- drawing --------------------------------------------------------
void lights(int x, int y, int h) {
  gfx->fillRect(x - 8, y - h, 4, 2, C(0xfff6b0));
  gfx->fillRect(x + 4, y - h, 4, 2, C(0xfff6b0));
  gfx->fillRect(x - 8, y + h - 2, 4, 2, C(0xff2a2a));
  gfx->fillRect(x + 4, y + h - 2, 4, 2, C(0xff2a2a));
}
void glass(int x, int y, uint16_t g) {
  gfx->fillRoundRect(x - 7, y - 9, 14, 7, 2, g);
  gfx->fillRect(x - 7, y + 7, 14, 4, g);
}
void drawCar(const Car &c, uint32_t ms) {
  int x = (int)c.x, y = (int)c.y;
  switch (c.type) {
    case CIV: {
      static const uint32_t cols[3] = {0x7fb3ff, 0xb7a6ff, 0x8fe3c0};
      gfx->fillRoundRect(x - 10, y - 17, 20, 34, 5, C(cols[c.col]));
      glass(x, y, C(0x1c2238));
      lights(x, y, 17);
      break;
    }
    case TAXI: {
      gfx->fillRoundRect(x - 10, y - 17, 20, 34, 5, C(0xffd34d));
      uint16_t k = C(0x111111);
      for (int i = -12; i < 12; i += 4) {
        gfx->fillRect(x - 10, y + i, 2, 2, k); gfx->fillRect(x - 8, y + i + 2, 2, 2, k);
        gfx->fillRect(x + 8, y + i, 2, 2, k);  gfx->fillRect(x + 6, y + i + 2, 2, 2, k);
      }
      glass(x, y, C(0x1a1a2a));
      gfx->fillRect(x - 6, y - 1, 12, 5, C(0xffffff));
      lights(x, y, 17);
      break;
    }
    case POLICE: {
      uint16_t white = C(0xf4f4f4), dark = C(0x2a2a33);
      gfx->fillRoundRect(x - 10, y - 17, 20, 34, 5, white);
      gfx->fillRoundRect(x - 10, y - 17, 20, 8, 5, dark);
      gfx->fillRoundRect(x - 10, y + 10, 20, 7, 4, dark);
      gfx->drawRoundRect(x - 10, y - 17, 20, 34, 5, C(0xffffff));
      glass(x, y, C(0x1a2a3a));
      bool a = (ms / 150) % 2;
      gfx->fillRect(x - 7, y - 1, 7, 3, a ? C(0xff2a40) : C(0x7a1020));
      gfx->fillRect(x, y - 1, 7, 3, a ? C(0x1a3a80) : C(0x2a7aff));
      break;
    }
  }
}
void drawPlayer(int x, int y) {
  gfx->fillRoundRect(x - 10, y - 17, 20, 34, 5, C(0xff3ea5));
  glass(x, y, C(0x2b0035));
  gfx->fillRect(x - 7, y - 2, 14, 8, C(0xe0308f));
  lights(x, y, 17);
}

void render(uint32_t ms) {
  gfx->fillScreen(C(0x14002e));
  int s = (int)scroll;
  uint16_t grid = C(0x3a1260);
  for (int k = 0; k < 11; k++) {
    int y = (k * 24 + s) % 264 - 24;
    gfx->writeFastHLine(0, y, ROAD_L - 4, grid);
    gfx->writeFastHLine(ROAD_L + ROAD_W + 4, y, 240 - (ROAD_L + ROAD_W + 4), grid);
  }
  for (int k = 0; k < 4; k++) {
    topPalm(36, (k * 80 + s) % 320 - 40, C(0x2a0a4a), C(0xff3ea5));
    topPalm(204, (k * 80 + 40 + s) % 320 - 40, C(0x2a0a4a), C(0xff3ea5));
  }
  gfx->fillRect(ROAD_L, 0, ROAD_W, 240, C(0x0a0014));
  gfx->fillRect(ROAD_L - 2, 0, 3, 240, C(0xff3ea5));
  gfx->fillRect(ROAD_L + ROAD_W - 1, 0, 3, 240, C(0xff3ea5));
  for (int y = s % 40 - 40; y < 240; y += 40) {
    gfx->fillRect(102, y, 2, 20, C(0x3ef0ff));
    gfx->fillRect(136, y, 2, 20, C(0x3ef0ff));
  }

  for (auto &c : cars) if (c.alive) drawCar(c, ms);
  if (invuln <= 0 || (ms / 80) % 2) drawPlayer((int)px, PLAYER_Y);

  if (warn >= 0 && (ms / 150) % 2) {               // sirens coming from behind
    int x = (int)constrain(px, 74.0f, 166.0f);
    gfx->fillRoundRect(x - 12, 224, 10, 5, 2, C(0xff2a40));
    gfx->fillRoundRect(x + 2, 224, 10, 5, 2, C(0x2a7aff));
  }
  for (int i = 0; i < MAX_STARS; i++)
    outlinedStar(80 + i * 20, 30, 9, i < stars ? C(0xffe066) : C(0x3a1a55), C(0x0a0014));
  if (flash > 0)
    for (int r = 114; r < 120; r++) gfx->drawCircle(120, 120, r, C(0xff2a40));
}

void renderLoading(float tm) {
  gfx->fillScreen(C(0x0c0018));
  drawSprite(SPR_LOADING, 100);
  gfx->drawRect(50, 122, 140, 12, C(0xff3ea5));
  gfx->drawRect(51, 123, 138, 10, C(0xff3ea5));
  gfx->fillRect(53, 125, (int)(134 * min(1.0f, tm / LOADING_SECONDS)), 6, C(0x3ef0ff));
  static const Sprite *jokes[3] = {&SPR_JOKE1, &SPR_JOKE2, &SPR_JOKE3};
  drawSprite(*jokes[(int)(tm / 0.75f) % 3], 156);
}

void renderOver(float tm) {
  gfx->fillScreen(C(0x14002e));
  drawSprite(SPR_WANTED, 74);
  for (int i = 0; i < MAX_STARS; i++) {
    bool on = i < stars && tm > i * 0.12f;
    outlinedStar(48 + i * 36, 118, 15, on ? C(0xffe066) : C(0x3a1a55), C(0x0a0014));
  }
  drawSprite(SPR_CAUGHT, 152);
  char buf[16];
  snprintf(buf, sizeof buf, "%d s", (int)t);
  gfx->setTextSize(2);
  gfx->setTextColor(C(0xffe066));
  int16_t bx, by; uint16_t bw, bh;
  gfx->getTextBounds(buf, 0, 0, &bx, &by, &bw, &bh);
  gfx->setCursor(120 - bw / 2, 168);
  gfx->print(buf);
  if (tm > 0.6f) drawSprite(SPR_RETRY, 198);
}

}  // namespace game
