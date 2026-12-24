#pragma once
// A car as something solid: what it touches, and what keeps it out of houses and
// water. It is two circles, one at each end.
#include "car.h"

namespace world {

struct Body {
  float x, y, h, c, s;       // place, heading and its cosine and sine
  float vx, vy, w;           // sliding and spinning after a hit
  float v;                   // driving
};
const float CR = 0.062f, COFF = 0.045f;   // radius of the circles, and how far each is from the middle

// Is a circle at x, y touched by the car?
inline bool touches(const Body &b, float x, float y, float r) {
  const float dx = x - b.x, dy = y - b.y;
  if (fabsf(dx) > 0.2f || fabsf(dy) > 0.2f) return false;
  const float along = constrain(dx * b.c + dy * b.s, -COFF, COFF), ex = dx - b.c * along, ey = dy - b.s * along;
  return ex * ex + ey * ey < (r + CR) * (r + CR);
}

// After a car was pushed out of something in the direction dx, dy: the player's
// car slides along (`cap`: highest speed that is left), any other car just loses
// the speed into it.
void loseSpeed(Body &b, float dx, float dy, float *cap) {
  const float into = -(b.vx * dx + b.vy * dy);
  if (into <= 0) return;
  if (cap) {
    const float v = fabsf(b.vx * b.c + b.vy * b.s), q = v > into ? into / v : 1;
    *cap = min(*cap, WORLD_SPEED * (1 - q * q));
  } else {
    b.vx += dx * into;
    b.vy += dy * into;
  }
}

void outOfHouses(Body &b, float *cap = nullptr) {
  const int mx = (int)floorf(b.x), my = (int)floorf(b.y);
  const float ux = b.x - mx, uy = b.y - my;
  for (int cy = my - (uy < 0.12f); cy <= my + (uy > 0.88f); cy++) for (int cx = mx - (ux < 0.12f); cx <= mx + (ux > 0.88f); cx++) {
    if (!houseAt(cx, cy)) continue;
    for (int e = -1; e <= 1; e += 2) {
      const float px = b.x + b.c * COFF * e, py = b.y + b.s * COFF * e;
      float dx = px - constrain(px, (float)cx, cx + 1.0f), dy = py - constrain(py, (float)cy, cy + 1.0f), push;
      const float d2 = dx * dx + dy * dy;
      if (d2 >= CR * CR) continue;
      if (d2 > 1e-8f) {
        const float d = sqrtf(d2);
        dx /= d;
        dy /= d;
        push = CR - d;
      } else {   // the middle is inside: out through the nearest side, but not into the next house
        auto shut = [&](int x, int y) { return houseAt(x, y) ? 9.0f : 0; };
        const float l = px - cx + shut(cx - 1, cy), r = cx + 1 - px + shut(cx + 1, cy);
        const float t = py - cy + shut(cx, cy - 1), d = cy + 1 - py + shut(cx, cy + 1), m = min(min(l, r), min(t, d));
        if (m > 2) continue;
        dx = m == l ? -1 : m == r ? 1 : 0;
        dy = dx ? 0 : m == t ? -1 : 1;
        push = m + CR;
      }
      b.x += dx * push;
      b.y += dy * push;
      loseSpeed(b, dx, dy, cap);
    }
  }
}

void outOfWater(Body &b, float *cap = nullptr) {   // at the coast and at the edge of a bridge
  const int cx = (int)floorf(b.x), cy = (int)floorf(b.y), here = cellAt(cx, cy);
  if (here == PLOT || here == GRASS || here == SANDY) return;
  for (int e = -1; e <= 1; e += 2) {
    const float px = b.x + b.c * COFF * e, py = b.y + b.s * COFF * e;
    if (!wet(px, py)) continue;
    float dx, dy, push;
    if (here < PLOT) {   // on a street: back onto it
      dx = constrain(px, cx + 0.01f, cx + 0.99f) - px;
      dy = constrain(py, cy + 0.01f, cy + 0.99f) - py;
      push = max(1e-4f, sqrtf(dx * dx + dy * dy));
      dx /= push;
      dy /= push;
    } else {
      push = DRY - shoreAt(px, py, &dx, &dy);
    }
    if (push < 0) continue;
    b.x += dx * push;
    b.y += dy * push;
    loseSpeed(b, dx, dy, cap);
  }
}

}  // namespace world
