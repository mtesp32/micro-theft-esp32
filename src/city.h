#pragma once
// The place the road runs through: the open highway or a street in the city.
// This file says which houses stand where and what they look like; a view draws
// them. Everything is worked out from the position along the road, so nothing is
// stored and the same house comes back every time.
#include "config.h"
#include "gfxutil.h"

namespace city {

enum Place : uint8_t { HIGHWAY, BEACH, CITY, PLACES };
int place = PLACE_DEFAULT;

// Measures in game px. A block is a side street and the houses up to the next one.
const float BLOCK = 600;
const float STREET = 105;                    // width of a side street
const int   LOTS = 4;                        // houses per block on each side
const float LOT = (BLOCK - STREET) / LOTS;   // length of a house along the road
const float DEPTH = 240;                     // how far a house reaches away from the road
const float SIDEWALK = 25;                   // from the edge of the road to the houses
const float FLOOR = 24;                      // height of one floor
const float ROOF = 14;                       // height of the wall above the top floor
const int   BAYS = 5;                        // windows next to each other on a front
const int   END_BAYS = 10;                   // and on the end at a side street

struct Style {
  uint8_t floorsMin, floorsMax;
  uint32_t wall[4];
  uint32_t trim[3];     // line along the roof
  uint32_t window[3];   // lit windows
  uint8_t lit;          // how many windows are lit, out of 128
  uint8_t trimOneIn;    // one house in this many has a roof line
  bool shops;           // shop windows and an awning at street level
  bool palms, lamps;    // what stands on the sidewalk
};
const Style STYLES[PLACES] = {
  {},                                                                                                    // HIGHWAY: no houses
  {2, 4, {0xb0486f, 0xb86a50, 0x3f8c88, 0x7657a8}, {0x3ef0ff, 0xff7ac8, 0xffe066}, {0xffe9a0, 0xffd84a, 0xffb36b},
   70, 1, true, true, false},                                                                            // BEACH
  {6, 15, {0x1d0f45, 0x2a1258, 0x15123f, 0x331050}, {0xff3ea5, 0x3ef0ff, 0x8a5cff}, {0xffd84a, 0xffe9a0, 0x7fd4ff},
   58, 4, false, false, true},                                                                           // CITY
};

inline bool hasHouses() { return place != HIGHWAY; }
inline const Style &style() { return STYLES[place]; }

struct House {
  uint32_t seed;     // a fixed random number: picks the colors and the lit windows
  int floors;
  float height;
};

// `side` is -1 on the left of the road and 1 on the right.
inline House houseAt(long block, int side, int lot) {
  uint32_t h = (uint32_t)(block * LOTS * 2 + lot * 2 + (side > 0)) * 2654435761u;
  h ^= h >> 15;
  h *= 2246822519u;
  h ^= h >> 13;
  const Style &s = style();
  int floors = s.floorsMin + h % (s.floorsMax - s.floorsMin + 1);
  return {h, floors, floors * FLOOR + ROOF};
}

// A fixed random number for window number n of a house: is it lit, and in which color.
inline uint32_t windowAt(const House &h, int n) {
  uint32_t r = (h.seed ^ (uint32_t)n) * 2654435761u;
  r ^= r >> 15;
  r *= 2246822519u;
  return r ^ (r >> 13);
}

}  // namespace city
