#pragma once
// The board the game is built for. A board file holds the pins, sets up the
// screen and the input, and gives the game the same few things on every board:
//
//   SCREEN_W, SCREEN_H   size of the screen in px
//   SCREEN_ROUND         1 when its corners are cut off
//   gfx                  the frame every screen draws into
//   board::begin()       start the screen and the input
//   board::takeClicks()  steps left (-) or right (+) since the last call
//   board::takePress()   true once for every press
//   board::show()        send the finished frame to the screen
//
// For another board, add a file in boards/ and include it here instead.
#include "boards/esp32c3_round.h"
