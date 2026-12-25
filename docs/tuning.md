# Tuning

All values someone may want to change are in [`src/config.h`](../src/config.h), each with a comment.

## Free city

| Value | What it changes |
| --- | --- |
| `WORLD_SPEED`, `WORLD_SPEED_TURN` | How fast your car is, straight on and in turns |
| `WORLD_TRAFFIC`, `WORLD_PEOPLE` | How many cars and people are around you |
| `WORLD_STAR_SECONDS`, `WORLD_COP_EVERY` | How long a wanted star stays, and how quickly police cars follow each other |
| `WORLD_HITS`, `WORLD_HOLD_SECONDS` | When you are caught |
| `WORLD_DAY_SECONDS` | How long a day takes at normal speed |
| `WORLD_FPS` | Pictures per second |
| `WORLD_DEFAULT` | `1` = the free city is the first choice after *Play* |

More cars and people take more time per picture. The map itself is made by a script, see [`assets/`](../assets/README.md#the-island).

## Driving modes

Speed, traffic, police, coin, star and lane values. `VIEW_3D_DEFAULT` picks the camera on the first start: `1` is the 3D chase view, `0` the 2D top-down view. `PLACE_DEFAULT` and `TIME_DEFAULT` are the place and the time of day until someone picks others in *Settings*. `SPEED_3D` and `CURVE_MAX` set how fast the 3D road is and how hard it bends.

Set `SHOW_FPS` to `1` for a frame counter in every mode.

## Board and display

Two values belong to the board and are in [`src/boards/esp32c3_round.h`](../src/boards/esp32c3_round.h): if the picture shows noise, lower `SPI_HZ` to `40000000UL`, and if steering feels reversed, set `ENC_REVERSE` to `1`.

Each display has its own file in [`src/displays/`](../src/displays/) with its driver, its size and the layout the screens use on it. A board file names its display, so a second board with the same display reuses that file.

## Logo and text images

The logo and the text screens are pre-rendered images in `src/sprites.h`. Everything else is drawn in code each frame. To change the images, edit `tools/sprites.html` and run:

```sh
./tools/make_sprites.sh
```

This needs Google Chrome (or set `CHROME` to a Chromium binary) and Python 3.

The characters, the loading pictures and the island are drawn in code too. See all of them in [`assets/`](../assets/README.md).
