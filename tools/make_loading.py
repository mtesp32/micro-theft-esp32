#!/usr/bin/env python3
"""Draw the pictures of the loading screen: src/loading_art.h and assets/loading.png.

Every picture is a small scene with characters of the game (make_characters.py).
It is 120 x 87 cells; a big screen shows every cell as 2 x 2 pixels. To add one,
write a function that returns a Scene and add it to SCENES with its line of text.

Needs Pillow: python3 -m pip install pillow
"""
import math
import random
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from PIL import Image, ImageDraw, ImageFont

from make_characters import ASSETS, BACKGROUND, CHARACTERS, darker, draw

WIDTH, HEIGHT = 120, 87
HEADER = ASSETS.parent / 'src' / 'loading_art.h'

INK, WHITE, PINK, CYAN, GOLD, YELLOW = 0x140a1e, 0xffffff, 0xff3ea5, 0x3ef0ff, 0xffd84a, 0xffe066
ROSE, RED, BLUE, STEEL, WOOD, GLASS = 0xff7ac8, 0xff3e5e, 0x3f8cff, 0xc8c0dc, 0x9a5a2a, 0x3a2a5c
STREET, POLICE_BLUE, DARK_WOOD = 0x2c2440, 0x3a5ae0, 0x5a2c1c

# Skies: how far down (0 to 1) and the color there.
SUNSET = [(0, 0x2b0057), (.6, 0xff3ea5), (1.01, 0xff9a3e)]
DAY = [(0, 0x2f7bff), (.7, 0x8fd4ff), (1.01, 0xffd9c0)]
NIGHT = [(0, 0x0c0620), (.7, 0x3a1466), (1.01, 0x7a2a8a)]
STORM = [(0, 0x2a2440), (.7, 0x5a5478), (1.01, 0x8a86a4)]

# Letters for the speech bubbles.
LETTERS = {
    'Y': '101 101 010 010 010', 'O': '111 101 101 101 111', 'L': '100 100 100 100 111', 'B': '110 101 110 101 110',
    'I': '1 1 1 1 1', 'G': '111 100 101 101 111', 'N': '1001 1101 1011 1001 1001', 'E': '111 100 110 100 111',
    '!': '1 1 1 0 1', '?': '111 001 011 000 010', ' ': '0 0 0 0 0',
}
STAR = ['000010000', '000010000', '000111000', '111111111', '011111110', '001111100', '001111100', '011101110', '010000010']
HEART = ['0110110', '1111111', '1111111', '0111110', '0011100', '0001000']


def rgba(color):
    return color >> 16 & 255, color >> 8 & 255, color & 255, 255


def mix(a, b, t):
    return sum(int((a >> s & 255) + ((b >> s & 255) - (a >> s & 255)) * t) << s for s in (16, 8, 0))


class Scene:
    """A picture with a sky down to the horizon and things to put in front of it."""

    def __init__(self, sky, horizon, ground):
        self.image = Image.new('RGBA', (WIDTH, HEIGHT), rgba(ground))
        self.pen = ImageDraw.Draw(self.image)
        self.horizon = horizon
        for y in range(horizon):
            t = (y // 3 * 3) / horizon                 # three rows share a color
            k = max(i for i in range(len(sky) - 1) if t >= sky[i][0])
            (start, a), (end, b) = sky[k], sky[k + 1]
            self.box(0, y, WIDTH - 1, y, mix(a, b, (t - start) / (end - start)))

    @classmethod
    def on(cls, image):
        """The drawing functions for another picture, without a sky."""
        scene = cls.__new__(cls)
        scene.image, scene.pen = image, ImageDraw.Draw(image)
        return scene

    def box(self, x0, y0, x1, y1, color, edge=None):
        self.pen.rectangle((x0, y0, x1, y1), fill=rgba(color), outline=None if edge is None else rgba(edge))

    def shape(self, points, color, edge=None):
        self.pen.polygon(points, fill=rgba(color), outline=None if edge is None else rgba(edge))

    def oval(self, x0, y0, x1, y1, color, edge=None):
        self.pen.ellipse((x0, y0, x1, y1), fill=rgba(color), outline=None if edge is None else rgba(edge))

    def round_box(self, x0, y0, x1, y1, color, edge=INK, radius=3):
        self.pen.rounded_rectangle((x0, y0, x1, y1), radius, fill=rgba(color), outline=rgba(edge))

    def line(self, points, color, width=1):
        self.pen.line(points, fill=rgba(color), width=width)

    def bits(self, rows, x, y, color, scale=1):
        for j, row in enumerate(rows):
            for i, bit in enumerate(row):
                if bit == '1':
                    self.box(x + i * scale, y + j * scale, x + i * scale + scale - 1, y + j * scale + scale - 1, color)

    def paste(self, image, x, y):
        layer = Image.new('RGBA', self.image.size)
        layer.paste(image, (round(x), round(y)))
        self.image.alpha_composite(layer)

    def sun(self, x, y, radius, top=YELLOW, bottom=0xff5e9a):
        for dy in range(-radius, min(radius + 1, self.horizon - y)):
            low = int(dy - radius * .15)
            if low > 0 and low % 5 == 0:
                continue                               # stripes across the lower half
            half = int((radius * radius - dy * dy) ** .5)
            self.box(x - half, y + dy, x + half, y + dy, mix(top, bottom, ((dy + radius) // 3 * 3) / (2 * radius)))

    def skyline(self, color, seed, highest, windows):
        dice, x = random.Random(seed), 0
        while x < WIDTH:
            wide, high = dice.randint(7, 13), dice.randint(5, highest)
            self.box(x, self.horizon - high, x + wide - 1, self.horizon - 1, color)
            for wx in range(x + 2, x + wide - 2, 3):
                for wy in range(self.horizon - high + 2, self.horizon - 2, 3):
                    if dice.random() < .45:
                        self.box(wx, wy, wx, wy, windows)
            x += wide

    def palm(self, x, y, high, lean, color):
        for i in range(high):
            left = x + round(lean * (i / high) ** 2)
            self.box(left, y - i, left + 1, y - i, color)
        for angle, long in ((-2.9, 12), (-2.3, 12), (-1.6, 9), (-.85, 12), (-.25, 12), (.35, 10), (2.8, 10)):
            for i in range(long):
                t = i / long
                px, py = round(x + lean + math.cos(angle) * i), round(y - high + math.sin(angle) * i * .7 + t * t * 6.6)
                self.box(px, py, px + 1, py + (t < .7), color)

    def coin(self, x, y, radius=2):
        self.oval(x - radius, y - radius, x + radius, y + radius, GOLD, INK)
        self.box(x, y - radius + 2, x, y + radius - 2, 0xc88a1e)

    def says(self, text, x, y, mouth):
        """A speech bubble with its upper left corner at x, y that points to the mouth."""
        glyphs = [LETTERS[letter].split() for letter in text]
        wide = sum(len(g[0]) + 1 for g in glyphs) + 7
        self.round_box(x, y, x + wide, y + 12, WHITE)
        self.shape([(x + 5, y + 12), (x + 10, y + 12), mouth], WHITE, INK)
        self.line([(x + 6, y + 12), (x + 9, y + 12)], WHITE)
        at = x + 4
        for g in glyphs:
            self.bits(g, at, y + 4, INK)
            at += len(g[0]) + 1


class Figure:
    """A character in a pose: changed in its own 16 x 20 pixels, then made bigger with an edge."""
    ROOM = 8                                           # around the character, for arms and hats

    def __init__(self, name, view='front', step=0):
        who = CHARACTERS[name]
        self.top, self.skin = who['top'], who['skin']
        self.image = Image.new('RGBA', (16 + 2 * self.ROOM, 20 + 2 * self.ROOM))
        self.image.alpha_composite(draw(who, view, step), (self.ROOM, self.ROOM))

    def box(self, x0, y0, x1, y1, color):              # color None: take away what is there
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.image.putpixel((x + self.ROOM, y + self.ROOM), (0, 0, 0, 0) if color is None else rgba(color))
        return self

    def arm(self, left, *parts):
        """Replaces the hanging arm on one side of the picture with boxes."""
        self.box(*((3, 11, 4, 14) if left else (11, 11, 12, 14)), None)
        for part in parts:
            self.box(*part)
        return self

    def grin(self, y=9):
        return self.box(5, y, 10, y, INK).box(6, y, 9, y, WHITE)

    def put(self, scene, x, y, scale, rows=None):
        """x, y: where the 16 x 20 picture starts; rows: only so many from the top."""
        image = self.image if rows is None else self.image.crop((0, 0, self.image.width, self.ROOM + rows))
        big = image.resize((image.width * scale, image.height * scale), Image.Resampling.NEAREST)
        edge = Image.new('RGBA', big.size, rgba(INK))
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                scene.paste(Image.composite(edge, Image.new('RGBA', big.size), big.getchannel('A')),
                            x - self.ROOM * scale + dx, y - self.ROOM * scale + dy)
        scene.paste(big, x - self.ROOM * scale, y - self.ROOM * scale)


def car_from_side(color, police=False, taxi=False):
    """80 x 36 cells, drives to the right."""
    image = Image.new('RGBA', (80, 36))
    car = Scene.on(image)
    car.shape([(3, 16), (6, 14), (20, 13), (29, 4), (51, 4), (61, 13), (74, 16), (76, 19), (76, 26), (3, 26)], color, INK)
    for window, shine in (([(24, 13), (31, 6), (39, 6), (39, 13)], [(33, 7), (28, 12)]),
                          ([(42, 13), (42, 6), (50, 6), (57, 13)], [(51, 8), (47, 12)])):
        car.shape(window, 0x2a1840)
        car.line(shine, 0x7f6aa8)
    car.box(4, 22, 75, 25, darker(color, .7))
    car.box(72, 17, 75, 19, YELLOW)
    car.box(3, 17, 5, 19, RED)
    if police:
        car.box(24, 14, 57, 21, WHITE)
    if taxi:
        for x in range(8, 74, 6):
            car.box(x, 22, x + 2, 23, INK)
            car.box(x + 3, 24, x + 5, 25, INK)
    car.line([(40, 14), (40, 21)], darker(WHITE if police else color, .7))
    for x in (17, 61):
        car.oval(x - 7, 19, x + 7, 33, INK)
        car.oval(x - 3, 23, x + 3, 29, STEEL)
        car.box(x, 26, x, 26, INK)
    return image


def grandma():
    s = Scene(SUNSET, 52, STREET)
    s.sun(60, 40, 22)
    s.skyline(0x5a1450, 3, 12, 0xff9a3e)
    s.shape([(52, 52), (68, 52), (150, 120), (-30, 120)], 0x3a3050)
    s.palm(14, 62, 34, 3, 0x3a0c40)
    s.palm(104, 62, 34, -3, 0x3a0c40)
    light = mix(PINK, WHITE, .18)
    for x in (30, 81):                                 # wheels
        s.box(x, 76, x + 9, 86, INK)
    s.shape([(36, 54), (43, 36), (77, 36), (84, 54)], PINK, INK)
    s.shape([(40, 53), (45, 39), (75, 39), (80, 53)], GLASS, INK)
    Figure('Grandma').box(3, 8, 12, 10, 0xffd0a8).box(5, 8, 10, 9, INK).box(6, 8, 9, 8, WHITE).put(s, 43, 26, 2, rows=12)
    s.pen.arc((46, 49, 74, 63), 185, 355, fill=rgba(INK), width=2)       # steering wheel and hands
    s.box(45, 50, 49, 53, 0xffd0a8)
    s.box(71, 50, 75, 53, 0xffd0a8)
    s.shape([(34, 54), (86, 54), (92, 66), (28, 66)], light, INK)
    s.box(27, 66, 93, 82, PINK, INK)
    s.box(46, 70, 74, 77, INK)
    for x in range(48, 74, 4):
        s.box(x, 71, x + 1, 76, 0x5a4a7a)
    for x in (30, 78):
        s.box(x, 69, x + 12, 77, INK)
        s.box(x + 1, 70, x + 11, 76, YELLOW)
    s.box(27, 81, 93, 84, darker(PINK, .7))
    for x, long in ((8, 14), (3, 10), (12, 12)):       # it goes fast
        s.box(x, 70 + long // 2, x + long, 70 + long // 2, WHITE)
        s.box(119 - x - long, 70 + long // 2, 119 - x, 70 + long // 2, WHITE)
    s.says('YOLO!', 76, 13, (76, 33))
    return s


def donut_break():
    s = Scene(NIGHT, 60, STREET)
    s.skyline(0x1e0c3a, 5, 28, GOLD)
    s.box(0, 60, 119, 63, 0xb6a8d0)
    s.paste(car_from_side(POLICE_BLUE, police=True), 38, 46)
    s.box(74, 47, 80, 49, RED)
    s.box(81, 47, 87, 49, BLUE)
    you = Figure('You, the driver', 'side', 1)         # on tiptoe, with the money
    you.box(6, 12, 11, 13, you.top).box(12, 12, 13, 13, you.skin).put(s, 4, 29, 3)
    s.box(45, 62, 51, 66, 0x9a7a3a, INK)
    s.oval(39, 65, 57, 84, 0x9a7a3a, INK)
    s.coin(48, 75, 4)
    officer = Figure('Police officer')
    officer.arm(False, (11, 11, 13, 13, officer.top), (13, 13, 14, 14, officer.skin))
    for x in (4, 9):                                   # eyes closed, happy
        officer.box(x, 6, x + 2, 7, officer.skin).box(x, 7, x + 2, 7, INK).box(x + 1, 6, x + 1, 6, INK).box(x + 1, 7, x + 1, 7, officer.skin)
    officer.box(6, 9, 9, 9, WHITE).put(s, 55, 29, 3)
    donut = Image.new('RGBA', (WIDTH, HEIGHT))         # in the hand, with a bite taken out
    d = Scene.on(donut)
    d.oval(90, 59, 108, 77, 0xd89850, INK)
    d.oval(91, 60, 107, 74, ROSE)
    d.oval(97, 65, 102, 70, 0x6a3a5a, INK)
    for x, y, color in ((94, 63, CYAN), (99, 62, YELLOW), (104, 71, WHITE), (100, 72, 0x7657d8), (93, 68, YELLOW), (96, 72, CYAN)):
        d.box(x, y, x + 1, y, color)
    d.oval(102, 55, 112, 65, INK)
    d.pen.ellipse((103, 54, 113, 64), fill=(0, 0, 0, 0))
    s.paste(donut, 0, 0)
    s.box(91, 70, 95, 75, officer.skin, INK)           # thumb
    for i in range(5):                                 # wanted, and nobody cares
        x = 32 + i * 12
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            s.bits(STAR, x + dx, 10 + dy, INK)
        s.bits(STAR, x, 10, GOLD)
    return s


def tourist():
    s = Scene(DAY, 46, 0x2a7fd0)
    s.sun(46, 20, 9, 0xfff2b0, GOLD)
    for i in range(9):
        s.box(i * 31 % 110, 50 + i * 3, i * 31 % 110 + 9, 50 + i * 3, 0x7fd4ff)
    s.shape([(66, 86), (68, 44), (78, 26), (92, 20), (104, 28), (110, 46), (112, 86)], 0x6a86a8, INK)    # shark
    s.shape([(98, 26), (112, 14), (112, 40)], 0x587294, INK)
    s.shape([(70, 86), (72, 58), (100, 56), (104, 86)], 0xd8e4f0)
    s.shape([(70, 60), (72, 42), (84, 36), (100, 42), (102, 58), (86, 66)], 0x8a1e3c, INK)
    for i in range(5):
        top = 39 if i == 2 else 41
        s.shape([(73 + i * 6, top), (78 + i * 6, top), (75 + i * 6, 47)], WHITE)
        s.shape([(72 + i * 6, 62), (77 + i * 6, 62), (75 + i * 6, 56)], WHITE)
    for x, y in ((77, 29), (94, 28)):
        s.box(x, y, x + 4, y + 4, WHITE)
        s.box(x + 1, y + 1, x + 3, y + 4, INK)
    for x in range(56, 120, 8):
        s.oval(x, 74, x + 10, 82, 0xe8f8ff)
    s.shape([(0, 78), (60, 76), (120, 82), (120, 90), (0, 90)], 0xffdf9a)
    s.line([(24, 54), (18, 42)], 0x5a4a7a, 2)
    who = Figure('Tourist')
    who.arm(True, (1, 9, 4, 11, who.top), (-1, 7, 1, 9, who.top), (-2, 6, -1, 7, who.skin)).grin().put(s, 28, 34, 3)
    s.round_box(9, 27, 24, 44, INK, radius=2)          # the picture on the phone
    s.box(11, 29, 22, 41, 0x8fd4ff)
    s.box(13, 34, 17, 39, 0xffd0a8)
    s.box(12, 33, 18, 33, 0xffe9a0)
    s.box(13, 31, 17, 32, 0xffe9a0)
    s.box(19, 32, 22, 41, 0x6a86a8)
    s.box(19, 36, 22, 38, 0x8a1e3c)
    for x in (14, 16):
        s.box(x, 35, x, 36, INK)
    return s


def fisherman():
    s = Scene(SUNSET, 60, 0x4a2a8a)
    s.sun(82, 50, 20)
    for i in range(12):
        s.box(50 + i * 23 % 60, 63 + i * 2, 60 + i * 23 % 60, 63 + i * 2, ROSE if i % 3 else YELLOW)
    s.box(0, 80, 52, 84, WOOD)
    s.box(0, 85, 52, 86, DARK_WOOD)
    for x in range(6, 52, 9):
        s.box(x, 80, x, 84, 0x7a4628)
    s.paste(car_from_side(PINK).rotate(58, expand=True, resample=Image.Resampling.NEAREST), 46, 16)
    s.line([(42, 54), (50, 30), (60, 15), (74, 11)], DARK_WOOD, 2)
    s.line([(74, 11), (103, 32)], WHITE)
    for x, y in ((66, 76), (72, 82), (88, 80), (80, 78), (97, 70), (62, 66)):
        s.box(x, y, x + 1, y + 3, CYAN)
    s.shape([(107, 44), (115, 39), (115, 49)], 0xffb03e, INK)            # a fish leaves the car
    s.oval(96, 38, 110, 49, 0xffb03e, INK)
    s.box(99, 42, 100, 43, INK)
    who = Figure('Fisherman')
    who.arm(False, (11, 10, 13, 11, who.top), (13, 9, 14, 10, who.skin)).arm(True, (3, 11, 4, 12, who.top))
    who.box(5, 12, 11, 12, who.top).box(5, 5, 5, 7, INK).box(10, 5, 10, 7, INK).put(s, 2, 23, 3)
    s.says('BIG ONE!', 30, 5, (32, 24))
    return s


def builder():
    s = Scene(SUNSET, 74, STREET)
    for y in range(0, 74, 6):                          # the part of the sky that is still missing
        for x in range(0, WIDTH, 6):
            if x > 62 + round(math.sin(y * .35) * 5):
                s.box(x, y, x + 5, min(y + 5, 73), 0x3a3252 if (x + y) // 6 % 2 else 0x2a2440)
    s.sun(30, 46, 17)
    s.skyline(0x5a1450, 9, 13, 0xffb03e)
    s.box(70, 60, 119, 73, 0x2a2440)                   # and houses that are only a plan
    for x in range(72, 119, 8):
        s.line([(x, 73), (x, 60 - x % 5)], CYAN)
    for y in (62, 68):
        s.line([(70, y), (119, y)], CYAN)
    for x in (56, 100):
        s.box(x, 62, x + 2, 86, WOOD)
    s.box(50, 70, 108, 73, 0xc88040)
    s.box(50, 74, 108, 74, 0x7a4628)
    s.line([(58, 90), (100, 75)], WOOD, 2)
    who = Figure('Builder')
    who.arm(True, (1, 9, 4, 10, who.top), (0, 7, 2, 9, who.top), (0, 6, 1, 7, who.skin)).put(s, 62, 15, 3)
    s.line([(64, 38), (56, 22)], STEEL, 2)
    s.box(44, 14, 62, 21, 0xff5ea8, INK)
    s.box(47, 22, 48, 27, 0xff5ea8)
    s.box(55, 22, 55, 25, 0xff5ea8)
    s.shape([(98, 60), (110, 60), (108, 70), (100, 70)], STEEL, INK)
    s.box(99, 60, 109, 62, 0xff5ea8)
    s.shape([(16, 92), (24, 74), (32, 92)], 0xff7a3e, INK)
    s.box(20, 82, 28, 85, WHITE)
    return s


def dancer():
    s = Scene(NIGHT, 74, STREET)
    s.skyline(0x1e0c3a, 12, 26, ROSE)
    for angle, color in ((-60, 0x5a2070), (-34, 0x33429a), (-10, 0x8a2c70), (14, 0x2c6a90), (38, 0x6a3496), (62, 0x33429a)):
        a, b = (math.radians(angle + side) for side in (-5, 5))
        s.shape([(60, 12)] + [(60 + math.sin(t) * 130, min(73, 12 + math.cos(t) * 130)) for t in (a, b)], color)
    s.box(0, 74, 119, 86, STREET)
    s.paste(car_from_side(POLICE_BLUE, police=True).resize((100, 45), Image.Resampling.NEAREST), 12, 52)
    s.box(43, 53, 58, 57, RED)
    s.box(59, 53, 74, 57, BLUE)
    s.box(59, 0, 60, 4, STEEL)
    s.oval(50, 3, 69, 20, STEEL, INK)
    for y in range(5, 19, 4):
        for x in range(53, 68, 4):
            s.box(x, y, x + 1, y + 1, (WHITE, CYAN, ROSE, 0x8a86a4)[(x * 3 + y) // 4 % 4])
    who = Figure('Disco dancer', step=1)
    who.arm(False, (11, 10, 13, 11, who.top), (13, 7, 14, 9, who.top), (14, 5, 15, 6, who.skin))
    who.arm(True, (2, 12, 4, 13, who.top), (1, 14, 2, 15, who.skin)).grin().put(s, 40, 16, 2)
    for x, y in ((22, 28), (92, 22), (100, 44), (14, 46)):               # music
        s.oval(x, y + 6, x + 4, y + 9, YELLOW)
        s.box(x + 4, y, x + 4, y + 8, YELLOW)
        s.box(x + 4, y, x + 7, y + 1, YELLOW)
    return s


def doctor():
    s = Scene([(0, 0x9adfe0), (1.01, 0xd8f4ee)], 72, 0x5a86a0)
    for y in range(12, 72, 12):
        s.box(0, y, 119, y, 0x7cc8cc)
    for x in range(5, 120, 12):
        s.box(x, 0, x, 71, 0x7cc8cc)
    s.box(6, 42, 9, 86, STEEL)                         # bed
    s.box(8, 62, 78, 78, WHITE)
    s.round_box(8, 48, 30, 64, WHITE, 0xa8b8d0, 4)
    red = 0xff5e5e                                     # the patient
    s.shape([(18, 46), (24, 32), (52, 32), (58, 46)], red, INK)
    s.shape([(22, 45), (27, 35), (49, 35), (54, 45)], GLASS, INK)
    for x in (27, 42):
        s.box(x, 39, x + 7, 41, WHITE)
        s.box(x + 3, 41, x + 5, 42, INK)
    s.round_box(11, 45, 65, 66, red, radius=4)
    s.box(15, 49, 24, 55, YELLOW)
    s.box(52, 49, 61, 55, YELLOW)
    s.box(29, 52, 47, 59, INK)
    for x in range(31, 47, 3):
        s.box(x, 53, x, 58, 0x8a7aa8)
    s.line([(45, 56), (60, 63)], WHITE, 2)             # thermometer
    s.box(59, 62, 62, 65, RED)
    s.shape([(24, 34), (26, 28), (50, 28), (52, 34)], WHITE, INK)        # bandage
    for x in (28, 36, 44):
        s.line([(x, 33), (x + 4, 29)], 0xc8d4e0)
    s.shape([(4, 66), (78, 62), (80, 86), (4, 88)], 0x5ad0c0, INK)
    s.shape([(4, 66), (78, 62), (78, 67), (4, 71)], WHITE)
    for x in range(10, 76, 14):
        s.box(x, 74, x + 5, 79, 0x3aa89a)
    who = Figure('Doctor')
    who.arm(True, (0, 11, 4, 12, WHITE), (-1, 11, -1, 12, who.skin)).put(s, 67, 29, 3)
    s.oval(57, 60, 64, 67, STEEL, INK)
    s.line([(64, 63), (84, 68)], 0x5a5a78)
    s.box(58, 6, 82, 24, WHITE, 0xa8b8d0)              # its pulse
    s.bits(HEART, 63, 9, PINK, 2)
    s.line([(60, 16), (66, 16), (68, 12), (71, 20), (73, 16), (80, 16)], INK)
    return s


def bank_clerk():
    s = Scene([(0, 0x4a3a6a), (1.01, 0x6a5488)], 76, 0x8a6a5a)
    for y in range(8, 76, 11):
        s.box(0, y, 119, y, 0x3e3058)
    s.box(0, 76, 119, 78, 0x5a4048)
    s.oval(4, 12, 74, 82, 0x8a86a4, INK)               # the open vault
    s.oval(10, 18, 68, 76, 0x1c1230, INK)
    for i in range(10):
        x, y = round(39 + math.cos(i * math.pi / 5) * 32), round(47 + math.sin(i * math.pi / 5) * 32)
        s.oval(x - 2, y - 2, x + 1, y + 1, STEEL)
    for y in (44, 62):
        s.box(17, y, 61, y + 1, 0x5a4a7a)
    for i in (0, 5, 10):                               # cobweb
        s.pen.arc((14 - i, 22 - i, 26 + i, 34 + i), 0, 90, fill=rgba(0x9a90b8))
    for points in ([(18, 26), (34, 42)], [(20, 28), (22, 44)], [(20, 26), (38, 30)]):
        s.line(points, 0x9a90b8)
    s.coin(26, 58, 3)                                  # the last coin
    s.shape([(44, 36), (38, 30), (39, 39)], 0xd8d0e8, INK)               # moth
    s.shape([(44, 36), (50, 30), (49, 39)], 0xd8d0e8, INK)
    s.box(43, 34, 45, 41, 0x9a7a5a)
    for x, y in ((40, 45), (37, 49), (39, 53), (43, 55)):
        s.box(x, y, x, y, 0xd8d0e8)
    who = Figure('Bank clerk').box(12, 14, 14, 16, None)                 # without the bag
    who.arm(True, (1, 11, 4, 12, who.top), (0, 9, 1, 11, who.skin))
    who.arm(False, (11, 11, 14, 12, who.top), (14, 9, 15, 11, who.skin))
    who.box(6, 9, 9, 9, INK).box(4, 5, 6, 5, 0xa8442a).box(9, 5, 11, 5, 0xa8442a).put(s, 60, 29, 3)
    s.says('???', 82, 11, (88, 29))
    return s


def surfer():
    s = Scene(STORM, 62, 0x2a5fae)
    s.skyline(0x3a3458, 21, 24, GOLD)
    s.shape([(0, 74), (24, 62), (52, 72), (84, 58), (120, 70), (120, 90), (0, 90)], 0x2f7fd0)
    s.shape([(0, 88), (30, 80), (70, 90), (120, 78), (120, 90), (0, 90)], 0x2a68ba)
    s.paste(car_from_side(0xffd34d, taxi=True).rotate(10, Image.Resampling.NEAREST, expand=True), 18, 46)
    s.shape([(34, 59), (26, 53), (42, 54), (76, 48), (88, 40), (84, 51), (64, 57)], ROSE, INK)
    s.line([(38, 57), (81, 48)], WHITE)
    who = Figure('Surfer', 'side', 1)
    who.box(9, 11, 14, 12, who.top).box(15, 11, 16, 12, who.skin).box(0, 11, 5, 12, who.top).box(-2, 11, -1, 12, who.skin)
    who.box(9, 9, 11, 9, 0xc4404e).put(s, 44, 16, 2)
    for x, y in ((14, 76), (20, 82), (30, 86), (92, 74), (98, 68), (104, 74), (44, 88), (62, 88), (80, 84)):
        s.oval(x, y, x + 8, y + 6, WHITE)
        s.oval(x + 5, y - 3, x + 10, y + 2, 0xbfe6ff)
    dice = random.Random(4)
    for _ in range(38):
        x, y = dice.randint(0, 119), dice.randint(0, 80)
        s.line([(x, y), (x - 2, y + 5)], 0xa8c8f0)
    s.shape([(92, 12), (84, 28), (90, 28), (86, 42), (100, 23), (93, 23), (98, 12)], YELLOW, INK)
    return s


SCENES = [
    (grandma, 'Grandma borrowed your car'), (donut_break, '5 stars? After this donut.'), (tourist, 'Best holiday ever!'),
    (fisherman, 'Catch of the day: your car'), (builder, 'Painting the sky, please wait'), (dancer, 'Siren on, party on'),
    (doctor, 'Your car needs some rest'), (bank_clerk, 'You stole everything. Again.'), (surfer, 'No waves? No problem.'),
]


def small_font():
    try:
        return ImageFont.truetype('Helvetica', 12, index=1)
    except OSError:
        return ImageFont.load_default(12)


def packed_picture(image):
    """Runs of cells in one color, row by row, and the colors in RGB565.

    Low 6 bits: number of the color. High 2 bits: length of the run minus 1, or 3 when the next byte is the length.
    """
    cells = [image.getpixel((x, y)) for y in range(HEIGHT) for x in range(WIDTH)]
    cells = [(r >> 3) << 11 | (g >> 2) << 5 | b >> 3 for r, g, b, _ in cells]
    colors = sorted(set(cells))
    assert len(colors) <= 64, 'too many colors in one picture'
    runs = []
    for i, cell in enumerate(cells):
        if i % WIDTH and runs[-1][0] == cell:
            runs[-1][1] += 1
        else:
            runs.append([cell, 1])
    data = []
    for color, length in runs:
        number = colors.index(color)
        data += [number | (length - 1) << 6] if length <= 3 else [number | 3 << 6, length]
    return colors, data


def packed_line(text):
    """A line of text with 2 bits per pixel; also the column of the space where it can be cut into two lines."""
    font = small_font()
    left, _, right, _ = font.getbbox(text)
    ascent, descent = font.getmetrics()
    wide, high = -(-(right - left) // 4) * 4, ascent + descent
    image = Image.new('L', (wide, high))
    ImageDraw.Draw(image).text((-left, 0), text, font=font, fill=255)
    levels = [min(3, (image.getpixel((x, y)) + 42) // 85) for y in range(high) for x in range(wide)]
    data = [sum(levels[i + k] << (2 * k) for k in range(4)) for i in range(0, len(levels), 4)]
    spaces = [i for i, letter in enumerate(text) if letter == ' ']
    cuts = [round(font.getlength(text[:i]) + font.getlength(' ') / 2) - left for i in spaces]
    return wide, high, min(cuts, key=lambda cut: abs(cut - wide / 2)), data


def array(kind, name, values, form=str):
    lines, line = [], ' '
    for value in values:
        item = f' {form(value)},'
        if len(line) + len(item) > 118:
            lines.append(line)
            line = ' '
        line += item
    return f'const {kind} {name}[] = {{\n' + '\n'.join(lines + [line]) + '\n};\n'


def header(pictures):
    out = ['#pragma once', '// Generated by tools/make_loading.py - do not edit.', '#include <stdint.h>', '', 'namespace loading {', '',
           f'const int PIC_W = {WIDTH}, PIC_H = {HEIGHT};   // cells', '',
           '// runs: low 6 bits = number of the color, high 2 bits = length minus 1, or 3: the next byte is the length.',
           '// A run ends with its row. text: 2 bits per pixel, the first one in the low bits.',
           'struct Picture {', '  const uint16_t *colors;     // RGB565', '  const uint8_t *runs, *text;',
           '  uint8_t colorCount, textW, textH, textCut;   // textCut: column where the text can be cut into two lines', '};', '']
    rows, size = [], 0
    for (make, text), image in zip(SCENES, pictures):
        name = make.__name__.upper()
        colors, runs = packed_picture(image)
        wide, high, cut, bits = packed_line(text)
        size += 2 * len(colors) + len(runs) + len(bits) + 16
        out += [f'// {text}', array('uint16_t', f'{name}_COLORS', colors, lambda c: f'0x{c:04X}') + array('uint8_t', f'{name}_RUNS', runs)
                + array('uint8_t', f'{name}_TEXT', bits)]
        rows.append(f'  {{{name}_COLORS, {name}_RUNS, {name}_TEXT, {len(colors)}, {wide}, {high}, {cut}}},')
    out += [f'const int PICTURES = {len(rows)};', 'const Picture ALL[PICTURES] = {', *rows, '};', '', '}  // namespace loading', '']
    return '\n'.join(out), size


def overview(pictures):
    columns, scale, gap, label = 3, 4, 20, 44
    card_w, card_h = WIDTH * scale, HEIGHT * scale + label
    rows = -(-len(pictures) // columns)
    sheet = Image.new('RGB', (columns * (card_w + gap) + gap, rows * (card_h + gap) + gap), BACKGROUND)
    pen, font = ImageDraw.Draw(sheet), ImageFont.load_default(24)
    for i, ((_, text), image) in enumerate(zip(SCENES, pictures)):
        x, y = gap + i % columns * (card_w + gap), gap + i // columns * (card_h + gap)
        sheet.paste(image.convert('RGB').resize((card_w, HEIGHT * scale), Image.Resampling.NEAREST), (x, y))
        pen.text((x + card_w // 2, y + HEIGHT * scale + label // 2), text, font=font, fill='white', anchor='mm')
    return sheet


if __name__ == '__main__':
    drawn = [make().image for make, _ in SCENES]
    code, used = header(drawn)
    HEADER.write_text(code)
    overview(drawn).save(ASSETS / 'loading.png', optimize=True)
    print(f'{len(drawn)} pictures, {used / 1024:.1f} KB in the program')
