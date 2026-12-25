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

## Other boards

The game also runs on an M5StickC Plus2 and on a round 2.1" knob display. How to flash them: [`docs/boards.md`](docs/boards.md).

## Change it

Speed, traffic, police and coins: [`docs/tuning.md`](docs/tuning.md). Characters, loading pictures and the island: [`assets/`](assets/README.md).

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
