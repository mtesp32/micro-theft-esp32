#pragma once
// All pins and tuning values live here.

// ---------- Display (GC9A01, 240x240, SPI) ---------------------------------
#define TFT_SCK   7
#define TFT_MOSI  6
#define TFT_CS    8
#define TFT_DC    4
#define TFT_RST   3
#define SPI_HZ    80000000UL   // lower to 40000000UL if the picture shows noise

// ---------- Rotary encoder (KY-040) ----------------------------------------
#define ENC_CLK   10
#define ENC_DT    5
#define ENC_SW    2
#define ENC_REVERSE 0          // 1 = swap left/right

// ---------- Display extras --------------------------------------------------
#define SHOW_FPS  0            // 1 = frame counter at the bottom of the screen
#define DEBUG_LOG 0            // 1 = print lane changes, hits and police to the serial port

// ---------- Intro -----------------------------------------------------------
#define INTRO_SPEED      1.3f  // grid and palm speed
#define LOADING_SECONDS  1.2f

// ---------- Start menu ------------------------------------------------------
#define MENU_SOON_SECONDS 1.5f   // how long "Coming soon" shows for settings

// ---------- Game ------------------------------------------------------------
#define ROAD_SPEED_START 140.0f   // px per second
#define ROAD_SPEED_MAX   280.0f
#define ROAD_SPEED_RAMP  3.0f     // px per second, added every second
#define SPAWN_START      1.3f     // seconds between cars at the start
#define SPAWN_MIN        0.45f
#define SPAWN_RAMP       0.015f   // seconds removed from the gap every second
#define TAXI_PERCENT     20       // share of taxis in normal traffic
#define FIRST_POLICE_MIN 1.5f     // first police warning comes at a random second in this range;
#define FIRST_POLICE_MAX 4.5f     // the car shows up ~1 s later (MAX 0 = off)
#define POLICE_AFTER     8.0f     // no random police before this many seconds
#define POLICE_CHANCE    0.12f    // chance per spawn
#define POLICE_PER_STAR  0.06f    // extra chance per wanted star
#define POLICE_WARNING   1.0f     // siren lights shown before police arrive
#define POLICE_SPEED_START 35.0f  // how fast police catch up at the start (px per second)
#define POLICE_SPEED_MAX   80.0f
#define POLICE_SPEED_RAMP  0.6f   // added every second
#define POLICE_GAP       40.0f    // police keep this distance behind a blocking car
#define YIELD_SPEED      70.0f    // how fast cars move out of the police lane
#define LANE_SLIDE       12.0f    // how fast your car slides to the next lane
#define MAX_STARS        5        // this many crashes ends the run (wanted)
#define SIREN_SECONDS    1.4f     // flashing lights before the wanted screen
#define CAUGHT_SECONDS   1.0f     // the catch stays on screen this long before the caught screen

// ---------- Coins -----------------------------------------------------------
#define COIN_GAP_MIN     2.0f     // seconds between coin rows, picked at random
#define COIN_GAP_MAX     4.5f     // between these two
#define COIN_ROW         3        // coins in a row
#define COIN_SPACING     36.0f    // px between coins in a row

// ---------- Stars on the road -----------------------------------------------
// A white star takes one wanted star away, a blue super star takes all of them.
// They only appear while you have wanted stars.
#define STAR_GAP_MIN     9.0f     // seconds between road stars, picked at random
#define STAR_GAP_MAX     16.0f    // between these two
#define SUPER_STAR_PERCENT 20     // share of road stars that are blue super stars

// ---------- 3D view ---------------------------------------------------------
#define VIEW_3D_DEFAULT  1        // view on the first start: 1 = chase camera (3D), 0 = top-down (2D)
#define SPEED_3D         2.0f     // the 3D road is this much faster and longer than the 2D one
#define AHEAD_3D         600.0f   // how far ahead cars and coins appear in 3D (game px)
#define CURVE_MAX        0.0016f  // how hard the 3D road bends (0 = straight)
