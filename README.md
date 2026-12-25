<p align="center"><img src="docs/images/logo.png" alt="Micro Theft ESP32 logo" width="140"></p>

<h1 align="center">Micro Theft ESP32</h1>

<p align="center">A tiny open city for tiny devices. Steal nothing, crash everything.</p>

<p align="center"><img src="docs/images/city.gif" alt="Driving through the free city, followed by the police" width="400"></p>

<p align="center"><img src="docs/images/loading.png" alt="Three loading pictures: a grandma in your car, a police officer with a donut, a tourist with a shark" width="830"></p>

Drive freely through a 3D city on an ESP32-C3 with a round 240×240 display and one knob. Everything is drawn in code, at 30 pictures per second.

A fan-made, non-commercial project. It is not affiliated with any game series.

## The city

- **An island to explore:** streets, houses, parks, beaches and a bridge, with a small map on the screen and a big one in the pause menu.
- **Day and night:** the sun rises and sets, and clouds, rain and storms come and go.
- **People and traffic:** 18 characters walk around and wait for cars before they cross. Hit someone and they drop coins.
- **Wanted stars:** one police car per star. The third hit means you're caught.

Turn the knob to steer, press it to pause. *Settings* changes the time of day, its speed, the weather and the maps, and the game remembers it.

## Driving modes

Three lanes, more and more traffic, and the police behind you. See the road from behind the car or from above. After *Play*, turn the knob to choose between the city and these two.

<p align="center"><img src="docs/images/drive-3d.png" alt="The road from behind the car, with a police car" width="220">&nbsp;&nbsp;<img src="docs/images/drive-2d.png" alt="The road from above" width="220"></p>

Collect the coins and change lanes to stay out of trouble. Hitting a car gives you a wanted star, and 5 stars end the run. So does the police. A white star on the road takes one wanted star away, and the rarer blue one takes all of them.

## Build your own

| Part | Notes |
| --- | --- |
| ESP32-C3 board | Any board with USB |
| GC9A01 round display | 1.28" or 1.54", 240×240, SPI |
| KY-040 rotary encoder | With push button |
| Jumper wires | About 12 |
| USB cable | Must carry data, not only power |

### Wiring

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

### Build and flash

You need the ESP32 board package and one library. Install them once. They are not part of this repository.

Tested with board package **esp32 3.3.11** and **GFX Library for Arduino 1.6.7**.

#### Arduino IDE

1. *Tools → Board → Boards Manager*: install **esp32** by Espressif.
2. *Tools → Manage Libraries*: install **GFX Library for Arduino** by moononournation.
3. Open `micro-theft-esp32.ino`.
4. *Tools*: set the board to **ESP32C3 Dev Module** and *USB CDC On Boot* to **Enabled**, then choose your port.
5. Click **Upload**.

#### arduino-cli

Install [arduino-cli](https://arduino.github.io/arduino-cli/), then run in this folder:

```sh
arduino-cli core install esp32:esp32@3.3.11
arduino-cli lib install "GFX Library for Arduino@1.6.7"
arduino-cli compile .
arduino-cli upload -p /dev/cu.usbmodem1101 .
```

`sketch.yaml` sets the board, so no `--fqbn` is needed. Use your own port (`ls /dev/cu.*` on macOS, Device Manager on Windows). If the board won't take an upload, hold **BOOT** while you plug it in.

## Other boards

The driving modes also run on an M5StickC Plus2, which you tilt to steer, and on a round 2.1" knob display. How to flash them: [`docs/boards.md`](docs/boards.md).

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
