#!/usr/bin/env python3
"""Make the island of the city mode: src/world/island_data.h and assets/island.png.

The island is a coastline through a few points, beaches, districts and streets.
Change the values in the first part and run this again. It writes nothing when a
street would end nowhere or could not be reached.

Unit: cells, 64 x 64, x to the east and y to the south. There can be a street on
every 4th cell; the 3 x 3 cells between four streets are a block.

Needs numpy and Pillow: python3 -m pip install numpy pillow
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

# Points of the coast, joined by a smooth line.
COAST = [(20, 57), (9, 51), (5, 40), (6, 28), (5, 16), (12, 7), (24, 4), (36, 7), (48, 5), (58, 12), (60, 22), (58, 31),
         (50, 32), (43, 27), (36, 30), (34, 37), (36, 44), (43, 47), (50, 43), (57, 43), (61, 51), (56, 59), (44, 62), (32, 60)]
BEACHES = [(38, 37, 14, 3.2), (32, 6, 11, 2.6), (30, 61, 9, 2.2)]   # middle, radius and how wide the sand is
TOWERS = [(17, 25, 9.5), (46, 53, 5)]                              # districts with high houses: middle and radius
PARKS = [(4, 10), (4, 9), (5, 10), (5, 9), (10, 3), (7, 12), (5, 3)]   # blocks
BRIDGES = [((52, 28), (52, 44))]                                   # streets over water, from and to an intersection

SIZE, PERIOD, BLOCKS = 64, 4, 16
KINDS = '.HTP'                                                     # nothing, low houses, towers, park
ROOT = Path(__file__).resolve().parent.parent
HEADER, PICTURE = ROOT / 'src' / 'world' / 'island_data.h', ROOT / 'assets' / 'island.png'
COLORS = dict(sea=(29, 79, 168), shallow=(74, 148, 214), foam=(220, 240, 255), sand=(246, 217, 150), green=(92, 170, 110),
              street=(58, 52, 80), house=(214, 120, 170), tower=(128, 116, 178), park=(143, 227, 192))


def smooth(points, steps=14):
    p, line = np.array(points, float), []
    for i in range(len(p)):
        a, b, c, d = p[i - 1], p[i], p[(i + 1) % len(p)], p[(i + 2) % len(p)]
        for t in np.arange(steps) / steps:
            line.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(line)


def distance(line, x, y):
    """Distance to the coast; more than 0 on land."""
    best, inside = np.full(x.shape, 1e9), np.zeros(x.shape, bool)
    for (x0, y0), (x1, y1) in zip(line, np.roll(line, -1, 0)):
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy), 0, 1)
        best = np.minimum(best, np.hypot(x - x0 - t * dx, y - y0 - t * dy))
        with np.errstate(divide='ignore', invalid='ignore'):
            inside ^= ((y0 > y) != (y1 > y)) & (x < dx * (y - y0) / dy + x0)
    return np.where(inside, best, -best)


def fields(x, y):
    """Distance to the coast and to the end of the sand."""
    shore = distance(smooth(COAST), x, y)
    small_bays = 0.35 * np.sin((65 - y) * 0.9 + 1.3 * np.sin(x * 0.5)) * np.sin(x * 0.8 + 0.7)
    shore = shore + small_bays * (np.abs(shore) < 3)
    sand = np.full(x.shape, 0.2)
    for bx, by, radius, width in BEACHES:
        sand = np.maximum(sand, 0.2 + (width - 0.2) * np.clip(1.6 - 1.6 * np.hypot(x - bx, y - by) / radius, 0, 1))
    return shore, shore - sand


def build():
    corners = np.arange(SIZE + 1.0)
    shore, green = fields(*np.meshgrid(corners, corners))
    kind = np.zeros((BLOCKS, BLOCKS), int)
    for by in range(BLOCKS - 1):
        for bx in range(BLOCKS - 1):
            t = np.linspace(-0.1, 5.1, 14)
            a, b = fields(*np.meshgrid(bx * PERIOD + t, by * PERIOD + t))
            if a.min() > 0.3 and b.min() > -0.3:                   # the whole block is on dry land
                high = any(np.hypot(bx * PERIOD + 2.5 - x, by * PERIOD + 2.5 - y) < r for x, y, r in TOWERS)
                kind[by, bx] = 2 if high else 1
    for bx, by in PARKS:
        if kind[by, bx]:
            kind[by, bx] = 3
    east, south = np.zeros((BLOCKS, BLOCKS), bool), np.zeros((BLOCKS, BLOCKS), bool)   # a street from here to the next intersection?
    for by, bx in np.argwhere(kind):
        east[by, bx] = east[by + 1, bx] = south[by, bx] = south[by, bx + 1] = True
    for (x0, y0), (x1, y1) in BRIDGES:
        if y0 == y1:
            east[y0 // PERIOD, x0 // PERIOD:x1 // PERIOD] = True
        else:
            south[y0 // PERIOD:y1 // PERIOD, x0 // PERIOD] = True
    return dict(shore=shore, green=green, kind=kind, east=east, south=south)


def problems(island):
    east, south = island['east'], island['south']

    def arms(x, y):
        return {(x + 1, y): east[y, x], (x, y + 1): south[y, x],
                (x - 1, y): x > 0 and east[y, x - 1], (x, y - 1): y > 0 and south[y - 1, x]}

    crossings = {(x, y): [to for to, on in arms(x, y).items() if on] for y in range(BLOCKS) for x in range(BLOCKS)}
    crossings = {at: to for at, to in crossings.items() if to}
    todo = [next(iter(crossings))]
    reached = set(todo)
    while todo:
        for to in crossings[todo.pop()]:
            if to not in reached:
                reached.add(to)
                todo.append(to)
    found = [f'dead end at {at}' for at, to in crossings.items() if len(to) < 2]
    return found + [f'no way to {at}' for at in crossings if at not in reached]


def smallest_circle(shore):
    land = np.argwhere(shore > -0.9)[:, ::-1].astype(float)
    mid = (land.min(0) + land.max(0)) / 2
    for i in range(4000):                                          # moves toward the farthest point, less and less
        far = land[np.argmax(np.hypot(*(land - mid).T))]
        mid += (far - mid) / (i + 2)
    return *mid, np.hypot(*(land - mid).T).max()


def header(island):
    def rows(field):
        values = np.clip(np.round(field * 16), -127, 127).astype(int)
        return ',\n'.join('  ' + ','.join(map(str, row)) for row in values)

    def bits(streets):
        return ', '.join(hex(sum(int(on) << i for i, on in enumerate(row))) for row in streets)

    blocks = ',\n'.join('  "' + ''.join(KINDS[k] for k in row) + '"' for row in island['kind'])
    x, y, radius = smallest_circle(island['shore'])
    return f'''// Generated by tools/make_island.py - do not edit by hand.
#pragma once
#include <stdint.h>

namespace world {{

// What each block is: H = houses, T = towers, P = park.
const char *const BLOCKS[16] = {{
{blocks}}};
// A bit per intersection: there is a street from here to the next one.
const uint16_t STREETS_EAST[16] = {{{bits(island['east'])}}};
const uint16_t STREETS_SOUTH[16] = {{{bits(island['south'])}}};
const float LAND_X = {x:.2f}f, LAND_Y = {y:.2f}f, LAND_R = {radius:.2f}f;   // the smallest circle around the island

// Distance to the coast at every corner of a cell, 1/16 cell; less than 0 = sea.
const int8_t SHORE_DATA[65 * 65] = {{
{rows(island['shore'])}}};
// The same to where the sand ends; more than 0 = grass.
const int8_t GREEN_DATA[65 * 65] = {{
{rows(island['green'])}}};

}}  // namespace world
'''


def picture(island, scale=10):
    middle = (np.arange(SIZE * scale) + 0.5) / scale
    shore, green = fields(*np.meshgrid(middle, middle))
    image = np.zeros((SIZE * scale, SIZE * scale, 3), np.uint8)
    for limit, color in ((-99, 'sea'), (-0.8, 'shallow'), (-0.08, 'foam'), (0.05, 'sand')):
        image[shore > limit] = COLORS[color]
    image[(green > 0) & (shore > 0.05)] = COLORS['green']

    def box(x0, y0, x1, y1, color):
        image[y0 * scale:y1 * scale, x0 * scale:x1 * scale] = COLORS[color]

    for by in range(BLOCKS):
        for bx in range(BLOCKS):
            x, y, kind = bx * PERIOD, by * PERIOD, island['kind'][by, bx]
            if kind:
                box(x + 1, y + 1, x + 4, y + 4, ('house', 'tower', 'park')[kind - 1])
            if island['east'][by, bx]:
                box(x, y, x + 5, y + 1, 'street')
            if island['south'][by, bx]:
                box(x, y, x + 1, y + 5, 'street')
    return Image.fromarray(image)


if __name__ == '__main__':
    island = build()
    if found := problems(island):
        sys.exit('\n'.join(found))
    HEADER.write_text(header(island))
    picture(island).save(PICTURE, optimize=True)
    print('wrote', HEADER, 'and', PICTURE)
