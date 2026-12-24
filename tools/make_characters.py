#!/usr/bin/env python3
"""Draw the characters: src/world/people_art.h for the game and the pictures in assets/.

Every character is a recipe: skin, hair, clothes and a few extras. The functions
below know how to draw each part from the front, the side and the back, so a new
character is one more entry in CHARACTERS. A picture is 16 x 20 pixels.

Needs Pillow: python3 -m pip install pillow
"""
import re
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 16, 20
ASSETS = Path(__file__).resolve().parent.parent / 'assets'
WORLD = ASSETS.parent / 'src' / 'world'

PALE, TAN, BROWN, DARK_BROWN = 0xffd0a8, 0xe8a878, 0xb06c40, 0x7a4628   # skin
BLACK, WHITE, GOLD = 0x140a1e, 0xffffff, 0xffd84a

CHARACTERS = {
    'You, the driver': dict(skin=TAN, hair=0x3a1c10, shades=BLACK, top=0xff3ea5, shirt=WHITE, legs=0x35456a, shoes=WHITE),
    'Tourist': dict(skin=PALE, hair=0xc88040, straw_hat=0xffe9a0, mouth='smile', top=0x3ef0ff, dots=0xffe066, camera=True,
                    legs=0xe8d0a0, shorts=True, shoes=0x7a4628),
    'Skater': dict(skin=BROWN, hair=BLACK, cap=0xffd34d, top=0x7657d8, legs=0x3f4f7a, shorts=True, shoes=0xff5e5e),
    'Office worker': dict(skin=TAN, hair=0x5a3a20, top=0x5a6a9a, shirt=WHITE, tie=0xff3e5e, bag=0x9a5a2a, legs=0x4a5a88),
    'Jogger': dict(skin=DARK_BROWN, hair=0x1e1018, style='tail', band=0x3ef0ff, lashes=True, top=0xff7a3e,
                   legs=0x3a2a6a, shorts=True, shoes=0x8fffc0),
    'Grandma': dict(skin=PALE, hair=0xd8d0e8, style='bun', glasses=0x5a4a7a, lashes=True, mouth='smile', top=0xb77ad8, dress=True,
                    bag=0xff7ac8, legs=0xb77ad8, shoes=0x6a3a5a),
    'Punk': dict(skin=PALE, hair=0x50ff90, style='mohawk', top=0x4a4458, shirt=WHITE, belt=0xffe066, legs=0x8a2a4a, shoes=0x2a2030),
    'Disco dancer': dict(skin=DARK_BROWN, hair=0x4a2418, style='afro', shades=0xff7ac8, top=0xffe066, belt=0xff3ea5,
                         legs=WHITE, shoes=0xff7ac8),
    'Shopper': dict(skin=BROWN, hair=0x6a2c18, style='curly', lashes=True, mouth='lips', top=0x8fe3c0, dress=True, bag=GOLD,
                    legs=0x8fe3c0, shoes=WHITE),
    'Fisherman': dict(skin=TAN, hair=0xb8b0b8, beard=0xe8e4ee, cap=0x4a9ac8, top=0xffb03e, stripe=WHITE, legs=0x4a5a6a, shoes=0xffe066),
    'Surfer': dict(skin=TAN, hair=GOLD, style='long', mouth='smile', top=0x3f8cff, stripe=WHITE, legs=0xff5e5e, shorts=True, shoes=TAN),
    'Police officer': dict(skin=BROWN, hair=BLACK, police_hat=0x3a5ae0, top=0x3a5ae0, badge=GOLD, belt=BLACK, legs=0x2a3a90),
    'Doctor': dict(skin=BROWN, hair=0x2a1420, style='bob', lashes=True, mouth='lips', top=WHITE, shirt=0x5ad0c0, coat=True,
                   stethoscope=0x5a5a78, legs=0x3a9a94, shoes=WHITE),
    'Bank clerk': dict(skin=PALE, hair=0xa8442a, style='bun', glasses=0xa03050, lashes=True, mouth='lips', top=0x5a68c8, shirt=WHITE,
                       dress=True, bag=0x9a5a2a, legs=0x5a68c8, shoes=0x2a2050),
    'Builder': dict(skin=TAN, hair=0x6a2c18, mustache=0x6a2c18, helmet=0xffd34d, top=0xff7a3e, stripe=0xf4ffa0,
                    legs=0x4a5a88, shoes=0x9a5a2a),
    'Student': dict(skin=PALE, hair=0x5a2c1c, style='long', band=0xff3ea5, lashes=True, mouth='lips', top=0xf0dcc0, backpack=0xe0508a,
                    legs=0x35b8a6, skirt=True, shoes=WHITE),
    'Police officer 2': dict(skin=PALE, hair=0xd08a3a, style='tail', police_hat=0x3a5ae0, lashes=True, mouth='lips', top=0x3a5ae0,
                             badge=GOLD, belt=BLACK, legs=0x2a3a90),
    'Roller skater': dict(skin=DARK_BROWN, hair=0x3a1c2a, style='braids', tips=0xff3ea5, headphones=0x3ef0ff, lashes=True, mouth='lips',
                          top=0xff5ea8, stripe=0xffe066, legs=0x7657d8, shorts=True, shoes=WHITE),
}
FROM_ALL_SIDES = ['You, the driver', 'Tourist', 'Doctor', 'Builder', 'Student', 'Roller skater']


def darker(color, by=0.72):
    return sum(int((color >> shift & 255) * by) << shift for shift in (16, 8, 0))


class Picture:
    def __init__(self):
        self.image = Image.new('RGBA', (WIDTH, HEIGHT), (0, 0, 0, 0))

    def box(self, x0, y0, x1, y1, color):
        """Fill a rectangle; both corners are part of it."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < WIDTH and 0 <= y < HEIGHT:
                    self.image.putpixel((x, y), (color >> 16 & 255, color >> 8 & 255, color & 255, 255))

    def dots(self, places, color):
        for x, y in places:
            self.box(x, y, x, y, color)


def draw_legs(p, who, view, step):
    legs, shoes, top = who['legs'], who.get('shoes', BLACK), who['top']
    dress, skirt = 'dress' in who, 'skirt' in who
    bare = dress or skirt or 'shorts' in who
    skin = who['skin'] if bare else legs
    if view == 'side':
        for x, y in ([(6, 17), (8, 17)], [(4, 17), (10, 17)], [(6, 16), (8, 17)])[step]:
            p.box(x, 16, x + 1, y, skin)
            p.box(x, y + 1, x + 2, y + 1, shoes)
        p.box(5, 15, 10, 15 if dress else 16, top if dress else legs)
        return
    for x, lifted in ((5, step == 1), (9, step == 2)):
        y = 16 if lifted else 17
        p.box(x, 16, x + 1, y, skin)
        p.box(x, y + 1, x + 1, y + 1, shoes)
    p.box(5, 15, 10, 15, top if dress else legs)
    if dress or skirt:
        p.box(4, 16, 11, 16, top if dress else legs)
    elif bare:
        p.box(5, 16, 6, 16, legs)
        p.box(9, 16, 10, 16, legs)


def draw_body(p, who, view, step):
    top, skin = who['top'], who['skin']
    front, side = view == 'front', view == 'side'
    p.box(5, 11, 10, 14, top)
    if side:
        x = (7, 9, 6)[step]
        p.box(x, 12, x + 1, 13, darker(top))
        p.box(x, 14, x + 1, 14, skin)
    else:                                              # the arms swing against the legs
        for x, up in ((3, step == 1), (11, step == 2)):
            p.box(x, 11 + up, x + 1, 13, top)
            p.box(x, 14 - up, x + 1, 14 - up, skin)
    if 'shirt' in who and front:
        p.box(7, 11, 8, 14, who['shirt'])
    if 'dots' in who:
        p.dots([(5, 12), (7, 11), (9, 13), (6, 14), (10, 11)] + ([] if side else [(3, 12), (12, 13)]), who['dots'])
    if 'tie' in who and front:
        p.box(7, 11, 8, 11, WHITE)
        p.box(7, 12, 7, 14, who['tie'])
    if 'stripe' in who:
        p.box(5 if side else 3, 13, 10 if side else 12, 13, who['stripe'])
    if 'coat' in who:                                  # open, reaches over the hips
        if side:
            p.box(5, 15, 10, 16, top)
        elif front:
            p.box(4, 14, 5, 16, top)
            p.box(10, 14, 11, 16, top)
        else:
            p.box(4, 14, 11, 16, top)
    if 'stethoscope' in who and front:
        p.dots([(6, 11), (9, 11), (6, 12), (9, 12), (7, 13), (8, 13), (8, 14)], who['stethoscope'])
    if 'backpack' in who:
        color = who['backpack']
        if side:
            p.box(2, 11, 4, 14, color)
        elif front:
            p.box(5, 11, 5, 13, color)
            p.box(10, 11, 10, 13, color)
        else:
            p.box(5, 11, 10, 14, color)
            p.box(6, 13, 9, 13, darker(color))
    if 'badge' in who and front:
        p.dots([(9, 12)], who['badge'])
    if 'belt' in who:
        p.box(5, 15, 10, 15, who['belt'])
    if 'bag' in who:
        x = 8 if side else 12 if front else 1
        p.box(x, 14, x + (3 if side else 2), 16, who['bag'])
    if 'camera' in who and front:
        p.box(6, 13, 9, 14, BLACK)
        p.box(7, 13, 8, 13, 0x7fd4ff)


def draw_face(p, who, view, out):
    skin = who['skin']
    p.box(3, 3, 12, 9, skin)
    p.box(4, 2, 11, 10, skin)
    if view == 'front':
        p.box(5, 6, 5, 7, BLACK)
        p.box(10, 6, 10, 7, BLACK)
        if 'lashes' in who:
            p.dots([(4, 6), (11, 6)], BLACK)
        if who.get('mouth') == 'smile':
            p.box(6, 9, 9, 9, 0xc4404e)
        elif who.get('mouth') == 'lips':
            p.box(7, 9, 8, 9, 0xe0306a)
        if out:                                        # knocked out: crosses for eyes
            for x in (5, 10):
                p.box(x, 6, x, 7, skin)
                p.dots([(x - 1, 6), (x + 1, 6), (x, 7), (x - 1, 8), (x + 1, 8)], BLACK)
    elif view == 'side':
        p.box(10, 6, 10, 7, BLACK)
        p.dots([(13, 7)], skin)                        # nose
    if 'beard' in who:
        if view == 'front':
            p.box(3, 8, 12, 9, who['beard'])
            p.box(4, 10, 11, 10, who['beard'])
            p.box(7, 8, 8, 8, darker(skin, 0.6))
        elif view == 'side':
            p.box(8, 8, 12, 9, who['beard'])
            p.box(7, 10, 11, 10, who['beard'])
    if 'mustache' in who and view != 'back':
        p.box(9 if view == 'side' else 5, 9, 12 if view == 'side' else 10, 9, who['mustache'])


def draw_hair(p, who, view):
    color, style = who['hair'], who.get('style', 'short')
    front, side, back = view == 'front', view == 'side', view == 'back'
    if style in ('short', 'long', 'bun', 'tail', 'bob', 'braids'):
        hat = 'cap' in who or 'police_hat' in who or 'helmet' in who
        p.box(4, 1, 11, 2, color)
        p.box(3, 2, 12, 4, color)
        if front:
            for x in (3, 12):
                p.box(x, 5, x, 5 if hat else 6, color)
            if style != 'bun' and 'band' not in who and not hat:
                p.box(4, 5, 6, 5, color)
        elif back:
            p.box(3, 3, 12, 8, color)
            p.box(4, 9, 11, 9, color)
        else:
            p.box(3, 4, 6, 8, color)
            p.box(10, 4, 11, 4, color)
    if style in ('long', 'bob'):
        top, end = (4, 12) if style == 'long' else (3, 9)
        if front:
            p.box(2, top, 3, end, color)
            p.box(12, top, 13, end, color)
        elif back:
            p.box(2, top, 13, end, color)
            if style == 'bob':
                p.box(4, 10, 11, 10, color)
        else:
            p.box(2, top, 6, end, color)
    elif style == 'braids':
        for x in (2, 13) if front else (4, 5, 10, 11) if back else (4, 5):
            p.box(x, 5 if front else 8, x, 11, color)
            p.box(x, 12, x, 13, who.get('tips', color))
    elif style == 'bun':
        if side:
            p.box(3, 0, 6, 1, color)
        else:
            p.box(6, 0, 9, 0, color)
    elif style == 'tail':
        if back:
            p.box(7, 9, 8, 13, darker(color))
        elif side:
            p.box(1, 4, 3, 5, color)
            p.box(0, 6, 1, 9, color)
        else:
            p.box(13, 4, 13, 7, color)
    elif style == 'mohawk':
        shaved = darker(who['skin'], 0.82)
        if back:
            p.box(3, 3, 12, 6, shaved)
            p.box(7, 0, 8, 9, color)
        elif side:
            p.box(3, 3, 7, 6, shaved)
            p.box(5, 0, 11, 0, color)
            p.box(3, 1, 10, 1, color)
            p.box(2, 2, 4, 2, color)
            p.box(1, 3, 2, 7, color)
        else:
            p.box(7, 0, 8, 4, color)
            p.box(6, 1, 9, 2, color)
    elif style == 'afro':
        p.box(3, 0, 12, 3, color)
        p.box(1, 2, 3, 8, color)
        p.box(2, 1, 13, 4, color)
        if side:
            p.box(1, 2, 7, 8, color)
        else:
            p.box(12, 2, 14, 8, color)
        if back:
            p.box(1, 2, 14, 8, color)
            p.box(3, 9, 12, 9, color)
    elif style == 'curly':
        p.dots([(3, 1), (5, 0), (7, 1), (9, 0), (11, 1), (2, 3), (13, 3), (2, 5), (13, 5)], color)
        p.box(3, 2, 12, 4, color)
        p.box(4, 1, 11, 1, color)
        if back:
            p.box(2, 2, 13, 9, color)
        elif side:
            p.box(2, 3, 6, 9, color)
        else:
            p.box(2, 4, 3, 9, color)
            p.box(12, 4, 13, 9, color)


def draw_headwear(p, who, view):
    front, side = view == 'front', view == 'side'
    if 'cap' in who:
        color = who['cap']
        p.box(4, 1, 11, 1, color)
        p.box(3, 2, 12, 4, color)
        if front:
            p.box(3, 4, 12, 4, darker(color, 0.6))
        elif side:
            p.box(10, 4, 15, 4, darker(color, 0.6))
    if 'police_hat' in who:
        color = who['police_hat']
        p.box(3, 0, 12, 0, color)
        p.box(2, 1, 13, 2, color)
        p.box(3, 3, 12, 3, darker(color, 0.6))
        p.box(3, 4, 12, 4, BLACK if front else darker(color, 0.6))
        if front:
            p.box(7, 1, 8, 2, GOLD)
        elif side:
            p.box(10, 4, 15, 4, BLACK)
            p.box(12, 1, 12, 2, GOLD)
    if 'helmet' in who:
        color = who['helmet']
        p.box(4, 0, 11, 0, color)
        p.box(3, 1, 12, 3, color)
        p.box(7, 0, 8, 2, darker(color, 0.85))
        p.box(3 if side else 2, 4, 15 if side else 13, 4, darker(color, 0.7))
    if 'headphones' in who:
        color = who['headphones']
        p.box(4, 0, 11, 0, color)
        if side:
            p.box(6, 1, 7, 4, color)
            p.box(5, 5, 8, 8, color)
        else:
            p.box(2, 2, 2, 4, color)
            p.box(13, 2, 13, 4, color)
            p.box(1, 5, 2, 8, color)
            p.box(13, 5, 14, 8, color)
            p.dots([(3, 1), (12, 1)], color)
    if 'straw_hat' in who:
        p.box(4, 0, 11, 2, who['straw_hat'])
        p.box(4, 3, 11, 3, 0xff3ea5)
        p.box(1, 4, 14, 4, who['straw_hat'])
    if 'band' in who:
        p.box(3, 4, 12, 4, who['band'])
    if 'shades' in who:
        color = who['shades']
        if front:
            p.box(3, 6, 12, 6, color)
            p.box(4, 7, 6, 7, color)
            p.box(9, 7, 11, 7, color)
        elif side:
            p.box(6, 6, 12, 6, color)
            p.box(9, 7, 11, 7, color)
    if 'glasses' in who and front:
        p.dots([(4, 6), (6, 6), (9, 6), (11, 6), (4, 7), (6, 7), (9, 7), (11, 7), (7, 6), (8, 6)], who['glasses'])


def draw(who, view='front', step=0, out=False):
    """One picture. view: 'front', 'side' (looks right) or 'back'; step: 0 stands, 1 and 2 walk; out: knocked out."""
    p = Picture()
    draw_legs(p, who, view, step)
    draw_body(p, who, view, step)
    draw_face(p, who, view, out)
    draw_hair(p, who, view)
    draw_headwear(p, who, view)
    return p.image


BACKGROUND, CARD = (30, 24, 44), (46, 30, 72)


def paste(sheet, image, center, bottom, scale):
    big = image.resize((image.width * scale, image.height * scale), Image.Resampling.NEAREST)
    sheet.paste(big, (center - big.width // 2, bottom - big.height), big)


def all_characters():
    columns, card_w, card_h, scale = 6, 310, 360, 14
    rows = -(-len(CHARACTERS) // columns)
    sheet = Image.new('RGB', (columns * card_w + 20, rows * card_h + 20), BACKGROUND)
    pen, font = ImageDraw.Draw(sheet), ImageFont.load_default(26)
    for i, (name, who) in enumerate(CHARACTERS.items()):
        x, y = 10 + i % columns * card_w, 10 + i // columns * card_h
        pen.rounded_rectangle((x + 5, y + 5, x + card_w - 6, y + card_h - 6), 14, fill=CARD)
        paste(sheet, draw(who), x + card_w // 2, y + 18 + HEIGHT * scale, scale)
        pen.text((x + card_w // 2, y + 324), name, font=font, fill='white', anchor='mm')
    return sheet


def from_all_sides():
    left, column, row, head, scale = 200, 215, 205, 60, 9
    views = {
        'Front': dict(), 'Walking': dict(step=1), 'Next step': dict(step=2), 'Side': dict(view='side'),
        'Side, walking': dict(view='side', step=1), 'Back': dict(view='back'), 'Hit': dict(out=True),
    }
    sheet = Image.new('RGB', (left + len(views) * column, head + len(FROM_ALL_SIDES) * row), BACKGROUND)
    pen, font = ImageDraw.Draw(sheet), ImageFont.load_default(24)
    for j, title in enumerate(views):
        pen.text((left + j * column + column // 2, 32), title, font=font, fill='white', anchor='mm')
    for i, name in enumerate(FROM_ALL_SIDES):
        pen.text((16, head + i * row + row // 2), name, font=font, fill='white', anchor='lm')
        for j, how in enumerate(views.values()):
            image = draw(CHARACTERS[name], **how)
            if how.get('out'):
                image = image.rotate(90, expand=True)
            paste(sheet, image, left + j * column + column // 2, head + i * row + 190, scale)
    return sheet


# ---------- For the game ----------------------------------------------------------
# One picture has 4 bits per pixel, without the last row, which is always empty.
# Every character has its own 15 colors; each one is a place in the color table of
# the city. The city uses most of the 256 places; the characters get the rest and
# share the fixed colors of the cars and signs.
FRAMES = [dict(), dict(step=1), dict(step=2), dict(view='side'), dict(view='side', step=1),
          dict(view='back'), dict(view='back', step=1), dict(view='back', step=2), dict(out=True)]
NAMES = {'P_FRONT': 0, 'P_SIDE': 3, 'P_BACK': 5, 'P_OUT': 8}                      # where each kind of picture begins
SPECIAL = {'P_JOGGER': 'Jogger', 'P_SKATER': 'Roller skater', 'P_POLICE1': 'Police officer', 'P_POLICE2': 'Police officer 2'}
ROWS = HEIGHT - 1
FREE = [*range(32, 48), 67, *range(226, 230), *range(252, 256)]                   # places nobody else uses (src/world/base.h)
FIRST_FIXED = 230                                                                 # C_PINK there


def difference(a, b):
    return sum(k * ((a >> s & 255) - (b >> s & 255)) ** 2 for k, s in ((3, 16), (5, 8), (2, 0)))


def pixel_color(pixel):
    return pixel[0] << 16 | pixel[1] << 8 | pixel[2] if pixel[3] else None


def choose_colors(pictures):
    """The best new colors for the free places, and for every color of the pictures its place."""
    fixed = re.search(r'FIXED_COLORS\[\] = \{(.*?)\};', (WORLD / 'light.h').read_text(), re.S).group(1)
    fixed = [int(c, 16) for c in re.findall(r'0x[0-9a-f]+', fixed)]
    count = Counter(pixel_color(image.getpixel((x, y))) for images in pictures for image in images for y in range(HEIGHT) for x in range(WIDTH))
    del count[None]
    error = {c: min(difference(c, f) for f in fixed) for c in count}
    new = []
    for _ in FREE:                                         # always add the color that helps most
        def gain(n):
            return sum((error[c] - min(error[c], difference(c, n))) * count[c] ** .5 for c in count)
        new.append(max(count, key=gain))
        error = {c: min(error[c], difference(c, new[-1])) for c in count}
    table = [(c, FIRST_FIXED + i) for i, c in enumerate(fixed)] + list(zip(new, FREE))
    return new, {c: min(table, key=lambda t: difference(c, t[0]))[1] for c in count}


def pack(images, place):
    """The colors of one character and its pictures, two pixels per byte."""
    palette, frames = [0], []                              # 0 = nothing
    for image in images:
        numbers = []
        for y in range(ROWS):
            for x in range(WIDTH):
                color = pixel_color(image.getpixel((x, y)))
                slot = 0 if color is None else place[color]
                if slot not in palette:
                    palette.append(slot)
                numbers.append(palette.index(slot))
        frames.append([a | b << 4 for a, b in zip(numbers[::2], numbers[1::2])])
    assert len(palette) <= 16, 'too many colors'
    return palette + [0] * (16 - len(palette)), frames


def header():
    pictures = [[draw(who, **how) for how in FRAMES] for who in CHARACTERS.values()]
    new, place = choose_colors(pictures)
    packed = [pack(images, place) for images in pictures]
    names = list(CHARACTERS)

    def braces(rows, indent='  '):
        return ',\n'.join(f"{indent}{{{', '.join(map(str, row))}}}" for row in rows)

    art = ',\n'.join('  {\n' + braces(frames, '    ') + '}' for _, frames in packed)
    frame_names = ', '.join(f'{name} = {i}' for name, i in NAMES.items())
    special = ', '.join(f'{name} = {names.index(who)}' for name, who in SPECIAL.items())
    return f'''// Generated by tools/make_characters.py - do not edit by hand.
#pragma once
#include <stdint.h>

namespace world {{

const int PEOPLE = {len(names)}, P_FRAMES = {len(FRAMES)}, P_W = {WIDTH}, P_H = {ROWS};
enum {{ {frame_names} }};   // the first picture of each kind
enum {{ {special} }};
// Colors that only the characters use, and their places in the color table.
const int P_COLORS = {len(FREE)};
const uint8_t P_SLOT[P_COLORS] = {{{', '.join(map(str, FREE))}}};
const uint32_t P_RGB[P_COLORS] = {{{', '.join(f'0x{c:06x}' for c in new)}}};
// The colors of each character; 0 = nothing.
const uint8_t P_PAL[PEOPLE][16] = {{
{braces(colors for colors, _ in packed)}}};
// Two pixels per byte, the left one in the lower half.
const uint8_t P_ART[PEOPLE][P_FRAMES][P_W / 2 * P_H] = {{
{art}}};

}}  // namespace world
'''


if __name__ == '__main__':
    WORLD.mkdir(exist_ok=True)
    (WORLD / 'people_art.h').write_text(header())
    ASSETS.mkdir(exist_ok=True)
    all_characters().save(ASSETS / 'characters.png', optimize=True)
    from_all_sides().save(ASSETS / 'characters-sides.png', optimize=True)
