<p align="center"><img src="docs/images/logo.png" alt="Micro Theft ESP32 logo" width="140"></p>

<h1 align="center">Micro Theft ESP32</h1>

<p align="center"><img src="docs/images/gameplay.gif" alt="The game in the 3D chase view and in the 2D top-down view" width="500"></p>

A tiny driving game for small ESP32 boards. It is built for a round 240×240 display with one rotary encoder, and also for an M5StickC Plus2 that you tilt to steer and for a round 2.1" display inside a knob. You see the road from behind the car (3D) or from above (2D).

A fan-made, non-commercial project. It is not affiliated with any game series.

- **Intro:** sunset, a moving grid and palm trees, then *press to start*.
- **Menu:** turn the knob to choose *Play*, *How to play* or *Settings* and press to confirm.
- **Settings:** choose where the 3D road runs (highway, beach or city) and the time of day (day, sunset or night). Press to change a value. The road behind the menu shows it at once, and the game remembers it.
- **View:** after *Play*, the empty road runs in the 3D or the 2D view. Turn the knob to switch and press to start. The game remembers your choice.
- **Loading:** three random pictures with characters from the city. Press to skip them.
- **Game:** turn the knob to change lanes and collect the gold coins. Hitting a car gives you a wanted star. A white star on the road takes one wanted star away, and the rarer blue star takes all of them. Police cars flash their lights, come from behind and take your lane, and traffic moves out of their way. If one hits you, you're caught. Press the knob to pause, then choose *Resume*, *Restart* or *Exit*.
- **End:** caught by the police, or *wanted* after 5 stars. The screen shows your stars, your coins and how long you lasted. Turn to choose *Retry* or *Menu*.

Traffic and police get faster over time, and the more stars you have, the more often police show up.

## Parts

| Part | Notes |
| --- | --- |
| ESP32-C3 board | Any board with USB |
| GC9A01 round display | 1.28" or 1.54", 240×240, SPI |
| KY-040 rotary encoder | With push button |
| Jumper wires | About 12 |
| USB cable | Must carry data, not only power |

## Wiring

| Display | ESP32-C3 |  | Encoder | ESP32-C3 |
| --- | --- | --- | --- | --- |
| SCL / SCK | 7 |  | CLK | 10 |
| SDA / MOSI | 6 |  | DT | 5 |
| CS | 8 |  | SW | 2 |
| DC | 4 |  | + | 3V3 |
| RST | 3 |  | GND | GND |
| VCC | 3V3 |  |  |  |
| GND | GND |  |  |  |

If your display has a `BLK` (backlight) pin, connect it to 3V3. You can change the pins in the board file, [`src/boards/esp32c3_round.h`](src/boards/esp32c3_round.h).

## Build and flash

You need the ESP32 board package and one library. Install them once. They are not part of this repository.

Tested with board package **esp32 3.3.11** and **GFX Library for Arduino 1.6.7**.

### Arduino IDE

1. *Tools → Board → Boards Manager*: install **esp32** by Espressif.
2. *Tools → Manage Libraries*: install **GFX Library for Arduino** by moononournation.
3. Open `micro-theft-esp32.ino`.
4. *Tools*: set the board to **ESP32C3 Dev Module** and *USB CDC On Boot* to **Enabled**, then choose your port.
5. Click **Upload**.

### arduino-cli

Install [arduino-cli](https://arduino.github.io/arduino-cli/), then run in this folder:

```sh
arduino-cli core install esp32:esp32@3.3.11
arduino-cli lib install "GFX Library for Arduino@1.6.7"
arduino-cli compile .
arduino-cli upload -p /dev/cu.usbmodem1101 .
```

`sketch.yaml` sets the board, so no `--fqbn` is needed. Use your own port (`ls /dev/cu.*` on macOS, Device Manager on Windows). If the board won't take an upload, hold **BOOT** while you plug it in.

## M5StickC Plus2

The same game builds for an M5StickC Plus2. It needs no wiring.

- **Menus:** the side button moves up, the power button moves down and the front button confirms.
- **Game:** turn the stick left or right, like a steering wheel, to change lanes. The front button pauses.
- **View:** hold the stick upright for the 2D view, or turn it onto its left side for the 3D view. The screen after *Play* shows the view you get. During a run the view stays.
- **Battery:** the start menu shows the battery level.

In the Arduino IDE, set the board to **M5StickCPlus2**. With arduino-cli:

```sh
arduino-cli compile --fqbn esp32:esp32:m5stack_stickc_plus2 .
arduino-cli upload --fqbn esp32:esp32:m5stack_stickc_plus2 -p /dev/cu.usbserial-0001 .
```

The board file is chosen from that setting, so no code changes. Its pins and tilt values are in [`src/boards/m5stickc_plus2.h`](src/boards/m5stickc_plus2.h). If the picture is upside down or the tilt is reversed, that file has a switch for each.

## Round 2.1" knob display

The same game builds for an ESP32-S3 board with a round 2.1" display (480×480, ST7701S) inside a ring that turns and presses. It needs no wiring.

- **Menus and game:** turn the ring and push the display, like the knob of the round board.
- **Picture:** the game draws 240×240 pixels and shows each one as 2×2.

In the Arduino IDE, set the board to **ESP32S3 Dev Module** and *USB CDC On Boot* to **Enabled**. With arduino-cli:

```sh
arduino-cli compile --fqbn esp32:esp32:esp32s3:CDCOnBoot=cdc .
arduino-cli upload --fqbn esp32:esp32:esp32s3:CDCOnBoot=cdc -p /dev/cu.usbmodem1101 .
```

Boards of this kind differ in their pins. Compare yours with [`src/boards/esp32s3_round_knob.h`](src/boards/esp32s3_round_knob.h) before you flash. If steering feels reversed, that file has a switch for it.

## Tuning

Speed, traffic, police, coin, star and lane values are all in [`src/config.h`](src/config.h). `VIEW_3D_DEFAULT` picks the camera on the first start: `1` is the 3D chase view, `0` the 2D top-down view. `PLACE_DEFAULT` and `TIME_DEFAULT` are the place and the time of day until someone picks others in *Settings*. `SPEED_3D` and `CURVE_MAX` set how fast the 3D road is and how hard it bends. Set `SHOW_FPS` to `1` for a frame counter.

Two values belong to the board and are in [`src/boards/esp32c3_round.h`](src/boards/esp32c3_round.h): if the picture shows noise, lower `SPI_HZ` to `40000000UL`, and if steering feels reversed, set `ENC_REVERSE` to `1`.

Each display has its own file in [`src/displays/`](src/displays/) with its driver, its size and the layout the screens use on it. A board file names its display, so a second board with the same display reuses that file.

## Logo and text images

The logo and the text screens are pre-rendered images in `src/sprites.h`. Everything else is drawn in code each frame. To change the images, edit `tools/sprites.html` and run:

```sh
./tools/make_sprites.sh
```

This needs Google Chrome (or set `CHROME` to a Chromium binary) and Python 3.

The loading pictures and the characters of the coming city mode are drawn in code too. See all of them in [`assets/`](assets/README.md).

## Contributing

Ideas and bug reports are welcome as issues. For bigger changes, open an issue first.

## Credits

The game uses these projects. They are installed separately and not included here.

| Project | Used for | License |
| --- | --- | --- |
| [GFX Library for Arduino](https://github.com/moononournation/Arduino_GFX) | Drawing on the display | BSD |
| [Arduino core for the ESP32](https://github.com/espressif/arduino-esp32) | Board support | LGPL-2.1 |

## License

MIT, see [LICENSE](LICENSE).
