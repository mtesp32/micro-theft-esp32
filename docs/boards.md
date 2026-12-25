# Other boards

The game also runs on these two boards. The board file is chosen from the board you build for, so no code changes. Install the board package and the library first, as described in the [main README](../README.md#build-and-flash).

They have the driving modes. The free city needs a 240×240 display that is sent in the background, so for now it only runs on the round board.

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

The pins and tilt values are in [`src/boards/m5stickc_plus2.h`](../src/boards/m5stickc_plus2.h). If the picture is upside down or the tilt is reversed, that file has a switch for each.

## Round 2.1" knob display

The same game builds for an ESP32-S3 board with a round 2.1" display (480×480, ST7701S) inside a ring that turns and presses. It needs no wiring.

- **Menus and game:** turn the ring and push the display, like the knob of the round board.
- **Picture:** the game draws 240×240 pixels and shows each one as 2×2.

In the Arduino IDE, set the board to **ESP32S3 Dev Module** and *USB CDC On Boot* to **Enabled**. With arduino-cli:

```sh
arduino-cli compile --fqbn esp32:esp32:esp32s3:CDCOnBoot=cdc .
arduino-cli upload --fqbn esp32:esp32:esp32s3:CDCOnBoot=cdc -p /dev/cu.usbmodem1101 .
```

Boards of this kind differ in their pins. Compare yours with [`src/boards/esp32s3_round_knob.h`](../src/boards/esp32s3_round_knob.h) before you flash. If steering feels reversed, that file has a switch for it.
