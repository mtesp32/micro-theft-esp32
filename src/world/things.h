#pragma once
// Everything that stands or moves in the scene, drawn from far to near.
#include "shapes.h"
#include "traffic.h"

namespace world {

// ---------- From far to near -------------------------------------------------------------
enum Kind : uint8_t { T_PALM, T_LAMP, T_CAR, T_BODY, T_FALLEN, T_PERSON, T_COIN, T_DROP, T_ME };
struct Thing {
  int32_t z, x, wx, wy;    // as the camera sees it, and its place in 1/4096 cell
  Kind kind;
  uint8_t idx;
  int16_t c, s;            // where it points to, 2.14
};
const int MOST_THINGS = 110;
Thing things[MOST_THINGS];
uint8_t farFirst[MOST_THINGS];
int thingCount = 0;

// Adds a thing if the camera can see it. `spare`: how much larger it is than others.
void addThing(int32_t wx, int32_t wy, Kind kind, uint8_t idx = 0, int c = 0, int s = 0, int32_t spare = 0) {
  if (abs(wx - eye.X) > 40000 || abs(wy - eye.Y) > 40000) return;   // too far for the whole-number math
  int32_t x, z;
  toView(wx, wy, x, z);
  if (z < 820 - spare || z > 26600 || thingCount >= MOST_THINGS || abs(x) > z * 37 / 32 + 1430 + spare) return;
  int i = thingCount;
  for (; i > 0 && things[farFirst[i - 1]].z < z; i--) farFirst[i] = farFirst[i - 1];
  farFirst[i] = thingCount;
  things[thingCount++] = {z, x, wx, wy, kind, idx, (int16_t)c, (int16_t)s};
}
inline void addAt(float x, float y, Kind kind, uint8_t idx) { addThing((int32_t)(x * 4096), (int32_t)(y * 4096), kind, idx); }

void addRoadside() {   // what stands and lies around a point ahead of the camera
  const int R = 5, ex = (int)floorf(eye.x + eye.c * 3.5f), ey = (int)floorf(eye.y + eye.s * 3.5f);
  for (int cy = ey - R; cy <= ey + R; cy++) for (int cx = ex - R; cx <= ex + R; cx++) {
    if (!hasThings(cx, cy)) continue;
    int32_t x, z;
    toView(cx * 4096 + 2048, cy * 4096 + 2048, x, z);
    if (z < -2048 || z > 28800 || abs(x) > max<int32_t>(z, 0) * 37 / 32 + 4600) continue;
    for (int k = 0; k < 2; k++) {   // both sides of the street
      const Roadside r = roadside(cx, cy, k);
      if (r.post) addThing(r.postX, r.postY, r.lamp ? T_LAMP : T_PALM);
      if (r.car) addThing(r.carX, r.carY, T_CAR, r.paint, r.c * 16384, r.s * 16384);
    }
  }
}

// A car that is not the player's. Far away it is a colored box.
void drawOther(const Thing &t, int32_t k, int sx, int base, int z8) {
  const Body *b = t.kind == T_BODY ? &bodies[t.idx] : nullptr;
  const Paint &paint = PAINTS[b ? b->paint : t.idx];
  if (k >= 8500) {
    drawCar(t.wx, t.wy, t.c, t.s, paint, {b && b->mode == DRIVES && b->brake});
    return;
  }
  const int half = max<int>(1, k * 18 >> 16), top = base - (k * 26 >> 16) - 1;
  rect(sx - half, top, sx + half + 1, base, paint.body, z8);
}

HOT void drawThing(const Thing &t) {
  if (t.kind == T_FALLEN) {
    drawFallen(fallen[t.idx]);
    return;
  }
  const int32_t k = (F << 20) / t.z;   // px per cell, 24.8
  const int sx = W / 2 + t.x * F / t.z, base = groundRowAt(t.z) + 1, z8 = t.z >> 4;
  switch (t.kind) {
    case T_PALM: drawPalm(sx, base, k, z8, t.z > 8192 ? C_PALMF : C_PALM); break;
    case T_LAMP: drawLamp(sx, base, k, z8); break;
    case T_ME: drawCar(t.wx, t.wy, t.c, t.s, PAINTS[0], {braking}); break;
    default: drawOther(t, k, sx, base, z8);
  }
}

void drawThings() {
  thingCount = 0;
  addRoadside();
  for (int i = 0; i < BODIES; i++) {
    const Body &b = bodies[i];
    if (b.mode) addThing((int32_t)(b.x * 4096), (int32_t)(b.y * 4096), T_BODY, i, (int)(b.c * 16384), (int)(b.s * 16384));
  }
  for (int i = 0; i < FALLEN; i++) if (fallen[i].used) {
    const Fallen &f = fallen[i];
    const float mid = f.a > 0.5f ? 0.25f : 0;   // lying: its middle
    addThing((int32_t)((f.x + f.dx * mid) * 4096), (int32_t)((f.y + f.dy * mid) * 4096), T_FALLEN, i, 0, 0, 1000);
  }
  addThing((int32_t)(me.x * 4096), (int32_t)(me.y * 4096), T_ME, 0, (int)(cosf(me.h) * 16384), (int)(sinf(me.h) * 16384), 400);
  for (int i = 0; i < thingCount; i++) drawThing(things[farFirst[i]]);
}

}  // namespace world
