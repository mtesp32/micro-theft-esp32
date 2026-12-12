#pragma once
// Board: ESP32-C3 with a round GC9A01 display (240x240, SPI) and a KY-040
// rotary encoder. Turning the knob gives the clicks, pushing it the press.
#include <Arduino_GFX_Library.h>

// ---------- Screen ----------------------------------------------------------
#define SCREEN_W     240
#define SCREEN_H     240
#define SCREEN_ROUND 1         // 1 = the corners are cut off
#define SCREEN_TURNS 0         // the view is picked with the knob
#define STEERS_BY_TILT 0

// ---------- Display ---------------------------------------------------------
#define TFT_SCK   7
#define TFT_MOSI  6
#define TFT_CS    8
#define TFT_DC    4
#define TFT_RST   3
#define SPI_HZ    80000000UL   // lower to 40000000UL if the picture shows noise

// ---------- Rotary encoder --------------------------------------------------
#define ENC_CLK   10
#define ENC_DT    5
#define ENC_SW    2
#define ENC_REVERSE 0          // 1 = swap left/right

namespace board {

Arduino_DataBus *bus = new Arduino_ESP32SPI(TFT_DC, TFT_CS, TFT_SCK, TFT_MOSI, GFX_NOT_DEFINED);
Arduino_GFX *panel = new Arduino_GC9A01(bus, TFT_RST, 0, true);
Arduino_Canvas *canvas = new Arduino_Canvas(SCREEN_W, SCREEN_H, panel);   // full frame, sent once per frame

// Encoder: interrupt-driven, one click per detent.
DRAM_ATTR static const int8_t QENC[16] = {0, -1, 1, 0, 1, 0, 0, -1, -1, 0, 0, 1, 0, 1, -1, 0};
volatile int32_t encDelta = 0;
static volatile uint8_t encState = 0;

void IRAM_ATTR encISR() {
  static int8_t acc = 0;
  encState = ((encState << 2) | (digitalRead(ENC_CLK) << 1) | digitalRead(ENC_DT)) & 0x0F;
  int8_t s = QENC[encState];
  if (s == 0) return;
  acc += s;
  if (acc >= 4) { encDelta++; acc = 0; }
  if (acc <= -4) { encDelta--; acc = 0; }
}

void begin() {
  if (!canvas->begin(SPI_HZ)) Serial.println("display init failed");
  canvas->fillScreen(0);

  pinMode(ENC_CLK, INPUT_PULLUP);
  pinMode(ENC_DT, INPUT_PULLUP);
  pinMode(ENC_SW, INPUT_PULLUP);
  encState = (digitalRead(ENC_CLK) << 1) | digitalRead(ENC_DT);
  attachInterrupt(digitalPinToInterrupt(ENC_CLK), encISR, CHANGE);
  attachInterrupt(digitalPinToInterrupt(ENC_DT), encISR, CHANGE);
}

int takeClicks() {
  noInterrupts();
  int32_t d = encDelta;
  encDelta = 0;
  interrupts();
  return ENC_REVERSE ? -d : d;
}

bool takePress() {
  static int last = HIGH;
  static uint32_t tLast = 0;
  int sw = digitalRead(ENC_SW);
  bool pressed = sw == LOW && last == HIGH && millis() - tLast > 200;
  if (pressed) tLast = millis();
  last = sw;
  return pressed;
}

bool update(bool mayTurn) { return false; }   // nothing to read: the knob works by interrupt
int wantedLane() { return -1; }               // the knob steers by clicks
int batteryPercent() { return -1; }           // no battery to measure

void show() { canvas->flush(); }

}  // namespace board

Arduino_GFX *gfx = board::canvas;
