# Micro Theft ESP32: agent guide

Instructions for any AI coding agent working in this repository. Read this file fully before changing anything.

Format: embedded: Arduino sketch for three boards: an ESP32-C3 with a round 240×240 GC9A01 display and a KY-040 rotary encoder, an M5StickC Plus2 (135×240 display, three buttons, tilt sensor), and an ESP32-S3 with a round 480×480 ST7701S display inside a knob. Requirements: a fan-made, non-commercial driving game, with a free city on the round 240×240 board and a road on all boards; no backend, no accounts, runs offline on the board.

## Commands

Uses [arduino-cli](https://arduino.github.io/arduino-cli/). The board is set in `sketch.yaml`.

```sh
arduino-cli core install esp32:esp32@3.3.11              # board package, once
arduino-cli lib install "GFX Library for Arduino@1.6.7"  # display library, once
arduino-cli compile .                                     # build for the round board
arduino-cli compile --fqbn esp32:esp32:m5stack_stickc_plus2 .   # build for the stick
arduino-cli compile --fqbn esp32:esp32:esp32s3:CDCOnBoot=cdc .  # build for the knob display
arduino-cli upload -p <port> .                            # flash, e.g. /dev/cu.usbmodem1101
./tools/make_sprites.sh                                   # regenerate src/sprites.h (needs Chrome and python3)
python3 tools/make_characters.py                          # regenerate the characters in assets/ and src/world/people_art.h (needs Pillow)
python3 tools/make_island.py                              # regenerate the island in assets/ and src/world/island_data.h (needs numpy, Pillow)
```

There are no automated tests. Check changes by compiling for all three boards and playing on the board.

## Architecture

- `micro-theft-esp32.ino`: the screen state machine (`src/mode.h`) and the frame loop. Every frame is drawn into an off-screen canvas and sent to the display once.
- `src/board.h`, `src/boards/`: one file per board with its pins and its input. It names its display. Every board gives the game the same things, listed in `board.h`: the canvas `gfx`, clicks (steps left or right), a press and `board::show()`. A board may also ask for a lane directly (tilt) and turn its screen between upright and lying. `board.h` includes the file for the board the sketch is built for.
- `src/inputs/`: input parts that more than one board has, such as the knob. A board file defines the pins and includes the file.
- `src/displays/`: one file per display with its driver, its size and shape, and the layout the screens use on it, upright and lying. Two boards with the same display include the same file. A display may have more pixels than the game draws: the 480×480 one shows every pixel as 2×2.
- `src/displays/background_sender.h`: sends the frames of a 240×240 SPI display in the background, so the game can draw the next one meanwhile. It takes over the bus after the library has started the display. For a frame with one byte per pixel it looks up the colors on the way.
- `src/config.h`: the values someone tunes: speeds, chances, timings and limits. Layout and camera constants, such as lane positions, the horizon and hit zones, stay in the file that uses them.
- `src/gfxutil.h`: the screen as the display file describes it (`screen::w`, `h`, `cx`, `cy`, `isRound`, `lying`), colors and drawing helpers (curves, palms, stars). Screens center themselves on `screen::cx` and fill `screen::w` by `screen::h`. Where a layout must differ between screens, it is a table with one entry per `screen::Shape` (big, small upright, small on its side), and the drawing code stays the same. The 3D camera, the intro scene, the menus and the end screen have such tables. The display file picks the entry; the size of the screen never does. For a new display, name a layout that fits in its file, or add an entry to each table, instead of writing a second version of a screen.
- `src/game.h`: the game rules, plus the top-down (2D) view, the marks along the edge and the end screens. The rules know nothing about the camera except `stretch`, which makes the 3D road faster and longer.
- `src/hud.h`: the row at the top while playing, wanted stars and coins. Every mode uses it.
- `src/view3d.h`: the chase-camera (3D) view. It only draws: it reads the state in `game.h` and never changes it.
- `src/city.h`: the place the 3D road runs through, the open highway or a street in the city, and the time of day there. It says which house stands where and what it looks like, worked out from the position along the road, and knows nothing about the camera. `view3d.h` draws it. A new kind of street or a new time of day is one more row in its tables. After changing the time, call `view3d::layout()`.
- `src/intro.h`, `src/menu.h`: the other screens. Each lives in its own namespace and is header-only, included from the `.ino` in order. The menu draws over the intro's moving scene (`intro::renderScene`). The view screen after Play shows what will be played, with a panel from `menu.h` on top. The pause menu is a list of images, and the settings screen a list of `menu::Line`: a name, a value and the names of its choices. A new setting is one more line; the drawing stays the same.
- `src/world/`: the free city, namespace `world`. Its headers build on each other:
  - `base.h`, `island.h`, `island_data.h`: units, colors and the map. The map is generated by `tools/make_island.py`; never edit it by hand.
  - `light.h`: the clock, the weather, and with them every color of the city.
  - `car.h`, `bodies.h`, `roadside.h`, `crashes.h`: your car, and what happens when things touch.
  - `traffic.h`: the other cars.
  - `people.h`, `people_art.h`: the people. The art is generated by `tools/make_characters.py`.
  - `police.h`: wanted stars and the police.
  - `coins.h`: coins on the streets and from people.
  - `scene.h`, `shapes.h`, `things.h`: the drawing. It writes one byte per pixel, a place in the color table. The inner loops use whole numbers only, because the chip has no float hardware.
  - `map.h`: the small and the big map.
  - `hud.h`: what is drawn on top of the picture.
  - `settings.h`: its lines for the settings screen.
  - `canvas.h`: lets the menus draw into the same picture through `gfx`.
  - `world.h`: begin, one step, one picture. The main file uses only this one and `settings.h`.
- Memory: the two frames of the city, with one byte per pixel, lie in the memory of the one 16-bit frame that everything else draws into. The main file calls `fullFrame()` or `cityFrame()` before drawing.
- `src/sprite.h`, `src/sprites.h`: pre-rendered logo and text images in flash. `sprites.h` is generated by `tools/make_sprites.sh` from `tools/sprites.html`; never edit it by hand.
- `assets/`: a page that shows the characters, the island and the loading pictures. They are generated by the scripts in `tools/`, which hold the recipes.
- Headers may include `config.h`, `gfxutil.h`, `hud.h` and `sprites.h`. Screens do not include each other, except `menu.h`, which reuses the intro scene, and `view3d.h`, which draws the game state and the city. `menu.h` also reads and changes the choices in `city.h`, for the settings. Only the `.ino` includes `board.h`: screens and rules never read a pin.

## Rules

- Check that a file, function or type exists before using its name. Read the source first.
- Warn before writing code that breaks the architecture described above.
- Write American English in code, comments and docs.
- No fixed values in code. This includes links, contact details and anything personal to the project or its owner. Pins go in the board file, the driver and size of a display in its display file, and tuning values in `src/config.h`; layout and camera constants are named at the top of the file that uses them. The width, height and center of the screen come from `screen::`, never from a number.
- Keep private context out of commits, comments and docs: no personal information, names, business reasons or third-party brands.
- Do not push without the maintainer's confirmation.

## Commits

Format: `<emoji> <type>(<scope>): <subject>`

```text
✨ feat(export): add pdf download
🐛 fix(search): keep results in typed order
📝 docs(readme): shorten setup steps
```

- One task is one commit. Subject: lowercase, imperative, at most 50 characters.
- Add a body only for a complex change. End AI-written commits with co-author lines.
- Use only the listed emojis and types. The full list and the scopes are in [.github/commit-instructions.md](.github/commit-instructions.md).

## Branches

Work on the current branch. Create a branch only when asked. Delete a local branch once it is merged or pushed and no longer needed, unless the maintainer wants to keep it. Keep this text unless the project has its own branch flow.
