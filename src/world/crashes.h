#pragma once
// Everything that runs into something.
#include "roadside.h"

namespace world {

void bumps() {
  Body p = {};   // the player's car
  p.x = me.x;
  p.y = me.y;
  p.c = cosf(me.h);
  p.s = sinf(me.h);
  p.vx = p.c * me.v;
  p.vy = p.s * me.v;
  const int mx = (int)floorf(me.x), my = (int)floorf(me.y);
  bool broke = false;
  for (int cy = my - 1; cy <= my + 1; cy++) for (int cx = mx - 1; cx <= mx + 1; cx++) broke |= hitRoadside(p, cx, cy);
  if (broke) {
    p.vx *= 0.7f;
    p.vy *= 0.7f;
  }
  me.v = p.vx * p.c + p.vy * p.s;
  float cap = 9;
  outOfHouses(p, &cap);
  outOfWater(p, &cap);
  if (!closed(p.x, p.y)) {
    good = {p.x, p.y};
  } else {
    p.x = good.x;
    p.y = good.y;
  }
  me.x = p.x;
  me.y = p.y;
  me.v = constrain(me.v, -cap, cap);
}

}  // namespace world
