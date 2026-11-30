# Micro Theft ESP

A tiny top-down driving game for a round 240×240 display, played with one rotary encoder.

- **Intro:** sunset, a moving grid and palm trees, then *press to start*.
- **Game:** turn the knob to change lanes. Hitting a car gives you a wanted star. Police cars flash their lights, come from behind and follow your lane, and traffic moves out of their way. If one hits you, you're caught.
- **End:** caught by the police, or *most wanted* after 5 stars. The screen shows your stars and how long you lasted. Press to retry.

Traffic and police get faster over time, and the more stars you have, the more often police show up. Set `SHOW_FPS` to `1` for a frame counter.

## Hardware

- ESP32-C3 board
- GC9A01 round display, 1.54" or 1.28", 240×240, SPI
- KY-040 rotary encoder with push button

| Display | ESP32-C3 |  | Encoder | ESP32-C3 |
| --- | --- | --- | --- | --- |
| SCL / SCK | 7 |  | CLK | 10 |
| SDA / MOSI | 6 |  | DT | 5 |
| CS | 8 |  | SW | 2 |
| DC | 4 |  | + | 3V3 |
| RST | 3 |  | GND | GND |
| VCC | 3V3 |  |  |  |
| GND | GND |  |  |  |

If your display has a `BLK` (backlight) pin, connect it to 3V3. You can change the pins in [`src/config.h`](src/config.h).

## Build and upload

**Arduino IDE**

1. Install the **esp32** board package by Espressif (Boards Manager).
2. Install **GFX Library for Arduino** by moononournation (Library Manager).
3. Open `micro-theft-esp.ino`, choose your ESP32-C3 board, set *USB CDC On Boot* to **Enabled**, and click Upload.

**arduino-cli**

```sh
arduino-cli compile --fqbn esp32:esp32:esp32c3:CDCOnBoot=cdc .
arduino-cli upload  --fqbn esp32:esp32:esp32c3:CDCOnBoot=cdc -p /dev/cu.usbmodem1101 .
```

Use your own port (`ls /dev/cu.*` on macOS). If the board won't take an upload, hold **BOOT** while you plug it in.

## Tuning

Speed, traffic, police and steering values are all in [`src/config.h`](src/config.h). If the picture shows noise, lower `SPI_HZ` to `40000000UL`. If steering feels reversed, set `ENC_REVERSE` to `1`.

## Logo and text images

The logo and the text screens are pre-rendered images in `src/sprites.h`. Everything else is drawn in code each frame. To change the images, edit `tools/sprites.html` and run:

```sh
./tools/make_sprites.sh
```

This needs Google Chrome (or set `CHROME` to a Chromium binary) and Python 3.

## License

MIT, see [LICENSE](LICENSE).
