# -*- coding: utf-8 -*-
"""S007 复古像素游戏主题：全部视觉资源生成（硬边像素，无抗锯齿）。

产出：
  src/lock/base/resources/  锁屏壁纸、勇者/金币/星星精灵、像素数字
  src/home/base/resources/  桌面壁纸
  src/icons/                像素底板 + 符号前景 + other_icons + icon_mask.svg
  素材/静态壁纸/            可直接使用的静态壁纸（1440×3120 / 2160×4680 无）
  素材/动态壁纸/            动态壁纸 GIF（星空闪烁 + 勇者呼吸）
  素材/图标总览/            图标总览图
"""
import json
import random
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
LOCK_RES = SRC / "lock" / "base" / "resources"
HOME_RES = SRC / "home" / "base" / "resources"
ICONS = SRC / "icons"
MAT_STATIC = ROOT / "素材" / "静态壁纸"
MAT_ANIM = ROOT / "素材" / "动态壁纸"
MAT_ICONS = ROOT / "素材" / "图标总览"

W, H = 1440, 3120
COLS, ROWS, CELL = 360, 780, 4  # 4px 像素颗粒，放大到 1440×3120

SKY_TOP = (7, 11, 28)
SKY_MID = (16, 26, 48)
SKY_LOW = (30, 44, 76)
MOON = (255, 233, 168)
MOON_DIM = (222, 198, 132)
MTN_FAR = (26, 36, 62)
MTN_NEAR = (14, 20, 38)
GROUND = (40, 32, 60)
GROUND_LIGHT = (54, 44, 82)
MORTAR = (24, 18, 40)
NEON = (76, 224, 179)
GOLD = (255, 204, 68)
RED = (255, 92, 122)
STEEL = (201, 214, 232)
ARMOR = (60, 111, 209)
ARMOR_L = (110, 147, 232)
DARK = (26, 34, 56)
WHITE = (242, 246, 255)


def grid(cols, rows, cell, bg=(0, 0, 0, 0)):
    BOUNDS[0], BOUNDS[1] = cols, rows
    im = Image.new("RGBA", (cols * cell, rows * cell), bg)
    return im, im.load(), cell


BOUNDS = [0, 0]  # 当前网格的 (cols, rows)，由 grid() 写入，避免越界


def put(px, cell, x, y, color):
    if x < 0 or y < 0 or x >= BOUNDS[0] or y >= BOUNDS[1]:
        return
    for dy in range(cell):
        for dx in range(cell):
            px[x * cell + dx, y * cell + dy] = color


def rect(px, cell, x, y, w, h, color):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            put(px, cell, xx, yy, color)


def disc(px, cell, cx, cy, r, color):
    for yy in range(int(cy - r), int(cy + r) + 1):
        for xx in range(int(cx - r), int(cx + r) + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                put(px, cell, xx, yy, color)


def sky(px, cell, cols, rows, top, bottom):
    span = bottom - top
    for y in range(top, bottom):
        t = (y - top) / max(1, span - 1)
        c = SKY_TOP if t < 0.42 else (SKY_MID if t < 0.72 else SKY_LOW)
        for x in range(cols):
            put(px, cell, x, y, c)
    for y in range(top, bottom, 8):
        t = (y - top) / max(1, span - 1)
        c = SKY_MID if t < 0.6 else SKY_LOW
        for x in range(0, cols, 3):
            put(px, cell, x, y, c)


def stars(px, cell, rng, cols, y0, y1, count, avoid=None):
    for _ in range(count):
        x = rng.randrange(1, cols - 1)
        y = rng.randrange(y0, y1)
        if avoid and avoid(x, y):
            continue
        c = rng.choice([(255, 255, 255), (196, 220, 255), (255, 226, 150), (150, 200, 230)])
        put(px, cell, x, y, c)
        if rng.random() < 0.25:
            put(px, cell, x + 1, y, c)
        if rng.random() < 0.12:
            put(px, cell, x, y + 1, c)


def moon(px, cell, cx, cy, r):
    disc(px, cell, cx, cy, r, MOON)
    disc(px, cell, cx - r * 0.3, cy - r * 0.3, r * 0.18, MOON_DIM)
    disc(px, cell, cx + r * 0.32, cy + r * 0.2, r * 0.22, MOON_DIM)
    disc(px, cell, cx + r * 0.05, cy + r * 0.45, r * 0.12, MOON_DIM)


def ridge(px, cell, cols, base_row, height, color, seed, step=6):
    rng = random.Random(seed)
    heights = []
    x = 0
    while x < cols:
        heights.append((x, rng.randrange(int(height * 0.25), height)))
        x += step
    for i, (sx, hgt) in enumerate(heights):
        ex = heights[i + 1][0] if i + 1 < len(heights) else cols
        for x in range(sx, min(ex, cols)):
            for y in range(base_row - hgt, base_row):
                put(px, cell, x, y, color)
        for y in range(base_row - hgt, base_row):
            put(px, cell, sx, y, color)


def ground(px, cell, cols, rows, top_row):
    rect(px, cell, 0, top_row, cols, rows - top_row, GROUND)
    rect(px, cell, 0, top_row, cols, 1, GROUND_LIGHT)
    bw, bh = 18, 9
    for by in range(top_row, rows, bh):
        offset = 0 if ((by - top_row) // bh) % 2 == 0 else bw // 2
        for bx in range(-bw, cols + bw, bw):
            x0 = bx + offset
            rect(px, cell, x0, by, bw, 1, MORTAR)
            rect(px, cell, x0, by, 1, bh, MORTAR)
    rng = random.Random(7)
    for x in range(0, cols, 9):
        if rng.random() < 0.45:
            put(px, cell, x, top_row - 1, NEON)
            put(px, cell, x + 1, top_row - 2, NEON)
            put(px, cell, x - 1, top_row - 1, (60, 170, 140))


def hero(px, cell, ox, oy, breathe=0):
    oy += breathe

    def r(x, y, w, h, c):
        rect(px, cell, ox + x, oy + y, w, h, c)

    r(8, 0, 2, 1, RED)
    r(7, 1, 4, 1, RED)
    r(5, 2, 10, 1, DARK)
    r(5, 3, 10, 1, STEEL)
    r(5, 4, 10, 2, STEEL)
    r(6, 6, 8, 2, NEON)
    r(5, 8, 10, 1, STEEL)
    r(5, 9, 10, 1, DARK)
    r(4, 10, 12, 1, ARMOR_L)
    r(4, 11, 12, 4, ARMOR)
    r(5, 15, 10, 1, GOLD)
    r(5, 16, 10, 2, ARMOR)
    r(4, 18, 12, 1, DARK)
    r(2, 11, 2, 5, ARMOR_L)
    r(16, 11, 2, 5, ARMOR_L)
    r(2, 16, 2, 1, STEEL)
    r(16, 16, 2, 1, STEEL)
    r(6, 19, 3, 2, DARK)
    r(11, 19, 3, 2, DARK)
    r(5, 21, 4, 1, STEEL)
    r(11, 21, 4, 1, STEEL)


def scene(hero_at=None, breathe=0, star_seed=11, extra_stars=0):
    im, px, cell = grid(COLS, ROWS, CELL, SKY_TOP)
    sky(px, cell, COLS, ROWS, 0, 700)
    moon(px, cell, 292, 96, 24)
    stars(px, cell, random.Random(star_seed), COLS, 12, 640, 320 + extra_stars,
          avoid=lambda x, y: (x - 292) ** 2 + (y - 96) ** 2 < 34 ** 2)
    ridge(px, cell, COLS, 660, 150, MTN_FAR, 3)
    ridge(px, cell, COLS, 700, 95, MTN_NEAR, 5)
    ground(px, cell, COLS, ROWS, 640)
    if hero_at:
        hero(px, cell, hero_at[0], hero_at[1], breathe=breathe)
    return im.resize((W, H), Image.NEAREST).convert("RGB")


def sprite_hero():
    cell = 10
    im, px, _ = grid(20, 23, cell)
    hero(px, cell, 0, 0)
    return im


def sprite_coin():
    cell = 8
    im, px, _ = grid(10, 10, cell)
    disc(px, cell, 4.5, 4.5, 3.6, GOLD)
    disc(px, cell, 4.5, 4.5, 2.2, (255, 236, 160))
    rect(px, cell, 4, 3, 2, 5, (208, 152, 34))
    put(px, cell, 1, 2, (255, 248, 200))
    return im


def sprite_star():
    cell = 8
    im, px, _ = grid(6, 6, cell)
    rect(px, cell, 2, 0, 2, 6, (255, 255, 255))
    rect(px, cell, 0, 2, 6, 2, (255, 255, 255))
    put(px, cell, 1, 1, (255, 240, 180))
    put(px, cell, 4, 4, (255, 240, 180))
    return im


DIGITS = {
    "0": ["111", "101", "101", "101", "101", "101", "111"],
    "1": ["010", "110", "010", "010", "010", "010", "111"],
    "2": ["111", "001", "001", "111", "100", "100", "111"],
    "3": ["111", "001", "001", "111", "001", "001", "111"],
    "4": ["101", "101", "101", "111", "001", "001", "001"],
    "5": ["111", "100", "100", "111", "001", "001", "111"],
    "6": ["111", "100", "100", "111", "101", "101", "111"],
    "7": ["111", "001", "001", "010", "010", "100", "100"],
    "8": ["111", "101", "101", "111", "101", "101", "111"],
    "9": ["111", "101", "101", "111", "001", "001", "111"],
    ":": ["000", "010", "010", "000", "010", "010", "000"],
    ".": ["000", "000", "000", "000", "000", "000", "010"],
}


def digit(ch):
    """5×9 网格（含 1 格描边留白），金色字 + 深色像素描边。"""
    cell = 16
    rows = DIGITS[ch]
    im, px, _ = grid(5, 9, cell)
    glyph = set()
    for y, line in enumerate(rows):
        for x, bit in enumerate(line):
            if bit == "1":
                glyph.add((x + 1, y + 1))
    for (x, y) in glyph:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            if (x + dx, y + dy) not in glyph:
                put(px, cell, x + dx, y + dy, (58, 40, 8))
    for (x, y) in glyph:
        put(px, cell, x, y, GOLD)
    # 顶部高光
    for (x, y) in glyph:
        if (x, y - 1) not in glyph:
            put(px, cell, x, y, (255, 236, 170))
    return im


# ---------------- 图标 ----------------
GP = (76, 224, 179)
GS = (110, 147, 232)
GA = (255, 204, 68)
GW = (242, 246, 255)
GD = (26, 34, 56)
GR = (255, 92, 122)


def g_settings(px, c):
    rect(px, c, 6, 1, 4, 3, GS)
    rect(px, c, 6, 12, 4, 3, GS)
    rect(px, c, 1, 6, 3, 4, GS)
    rect(px, c, 12, 6, 3, 4, GS)
    disc(px, c, 7.5, 7.5, 4.6, GS)
    disc(px, c, 7.5, 7.5, 2.0, GD)


def g_camera(px, c):
    rect(px, c, 2, 5, 12, 8, GS)
    rect(px, c, 5, 3, 5, 2, GS)
    disc(px, c, 8, 9, 3.0, GD)
    disc(px, c, 8, 9, 1.6, GA)
    rect(px, c, 11, 6, 2, 1, GA)


def g_photos(px, c):
    rect(px, c, 2, 3, 12, 10, GW)
    rect(px, c, 3, 4, 10, 8, GS)
    rect(px, c, 3, 9, 10, 3, GD)
    rect(px, c, 5, 6, 2, 2, GA)
    rect(px, c, 4, 8, 3, 2, GD)
    rect(px, c, 9, 7, 4, 3, GD)


def g_browser(px, c):
    disc(px, c, 7.5, 7.5, 5.6, GS)
    disc(px, c, 7.5, 7.5, 4.2, GD)
    rect(px, c, 7, 3, 2, 5, GP)
    rect(px, c, 8, 7, 2, 5, GA)
    put(px, c, 8, 7, GW)


def g_clock(px, c):
    disc(px, c, 7.5, 7.5, 5.6, GS)
    disc(px, c, 7.5, 7.5, 4.2, GD)
    rect(px, c, 7, 4, 2, 4, GW)
    rect(px, c, 8, 7, 3, 2, GW)


def g_calendar(px, c):
    rect(px, c, 2, 3, 12, 10, GW)
    rect(px, c, 2, 3, 12, 3, GR)
    rect(px, c, 4, 1, 2, 3, GS)
    rect(px, c, 10, 1, 2, 3, GS)
    for yy in (8, 11):
        for xx in (4, 6, 8, 10):
            put(px, c, xx, yy, GD)


def g_notepad(px, c):
    rect(px, c, 3, 2, 9, 12, GW)
    for y in (5, 7, 9, 11):
        rect(px, c, 5, y, 5, 1, GD)
    rect(px, c, 10, 8, 2, 5, GA)
    put(px, c, 10, 13, GW)


def g_files(px, c):
    rect(px, c, 2, 4, 5, 2, GS)
    rect(px, c, 2, 5, 12, 8, GS)
    rect(px, c, 3, 7, 10, 5, GD)


def g_email(px, c):
    rect(px, c, 2, 4, 12, 9, GW)
    for i in range(5):
        put(px, c, 2 + i, 4 + i, GD)
        put(px, c, 13 - i, 4 + i, GD)
    rect(px, c, 2, 4, 12, 1, GS)


def g_mms(px, c):
    rect(px, c, 2, 3, 12, 8, GS)
    rect(px, c, 4, 11, 3, 2, GS)
    for x in (5, 8, 11):
        rect(px, c, x, 6, 2, 2, GW)


def g_phone(px, c):
    rect(px, c, 3, 2, 3, 4, GS)
    rect(px, c, 10, 2, 3, 4, GS)
    rect(px, c, 4, 5, 8, 4, GS)
    rect(px, c, 5, 9, 6, 4, GS)
    rect(px, c, 6, 13, 4, 2, GS)


def g_person(px, c):
    disc(px, c, 7.5, 5, 2.8, GS)
    rect(px, c, 3, 9, 10, 5, GS)
    rect(px, c, 2, 13, 12, 2, GS)


def g_calculator(px, c):
    rect(px, c, 3, 2, 10, 12, GS)
    rect(px, c, 4, 3, 8, 3, GD)
    for yy in (8, 10, 12):
        for xx in (4, 6, 8, 10):
            rect(px, c, xx, yy, 2, 1, GD)


def g_mic(px, c):
    rect(px, c, 6, 2, 4, 7, GS)
    rect(px, c, 5, 4, 6, 3, GW)
    rect(px, c, 3, 9, 1, 3, GS)
    rect(px, c, 12, 9, 1, 3, GS)
    rect(px, c, 3, 11, 10, 1, GS)
    rect(px, c, 7, 12, 2, 2, GS)


def g_remote(px, c):
    rect(px, c, 5, 1, 6, 14, GS)
    disc(px, c, 8, 4, 1.2, GR)
    for yy in (7, 9, 11):
        rect(px, c, 6, yy, 4, 1, GD)
    rect(px, c, 6, 13, 4, 1, GP)


def g_gamepad(px, c):
    rect(px, c, 2, 5, 12, 6, GS)
    rect(px, c, 1, 6, 2, 4, GS)
    rect(px, c, 13, 6, 2, 4, GS)
    rect(px, c, 4, 7, 3, 1, GD)
    rect(px, c, 5, 6, 1, 3, GD)
    put(px, c, 10, 7, GR)
    put(px, c, 12, 8, GA)


def g_wallet(px, c):
    rect(px, c, 2, 4, 12, 9, GS)
    rect(px, c, 2, 4, 12, 2, GA)
    rect(px, c, 9, 7, 5, 4, GD)
    rect(px, c, 11, 8, 2, 2, GA)


def g_bag(px, c):
    rect(px, c, 3, 5, 10, 9, GS)
    rect(px, c, 5, 2, 1, 3, GS)
    rect(px, c, 10, 2, 1, 3, GS)
    rect(px, c, 6, 1, 4, 1, GS)
    rect(px, c, 7, 7, 2, 4, GP)


def g_store(px, c):
    rect(px, c, 2, 6, 12, 8, GS)
    rect(px, c, 1, 3, 14, 3, GA)
    for x in (2, 6, 10):
        rect(px, c, x, 3, 2, 3, GD)
    rect(px, c, 6, 9, 4, 5, GD)


def g_brush(px, c):
    rect(px, c, 9, 2, 4, 3, GW)
    for i in range(6):
        rect(px, c, 8 - i, 5 + i, 3, 2, GS)
    rect(px, c, 2, 11, 3, 3, GP)


def g_clapper(px, c):
    rect(px, c, 2, 6, 12, 8, GS)
    rect(px, c, 2, 3, 12, 3, GW)
    for x in (3, 6, 9):
        rect(px, c, x, 3, 2, 3, GD)
    rect(px, c, 4, 8, 3, 2, GP)


def g_note(px, c):
    rect(px, c, 9, 2, 2, 8, GS)
    rect(px, c, 9, 2, 4, 2, GS)
    disc(px, c, 8, 10, 2.2, GS)
    rect(px, c, 5, 4, 2, 1, GS)


def g_book(px, c):
    rect(px, c, 2, 3, 5, 10, GW)
    rect(px, c, 9, 3, 5, 10, GW)
    rect(px, c, 2, 3, 5, 1, GS)
    rect(px, c, 9, 3, 5, 1, GS)
    rect(px, c, 7, 3, 2, 10, GD)


def g_joystick(px, c):
    rect(px, c, 6, 2, 4, 2, GR)
    rect(px, c, 7, 4, 2, 6, GS)
    disc(px, c, 7.5, 7.5, 2.2, GD)
    rect(px, c, 3, 11, 10, 3, GS)
    rect(px, c, 5, 12, 2, 1, GW)


def g_heart(px, c):
    rect(px, c, 2, 4, 4, 3, GR)
    rect(px, c, 10, 4, 4, 3, GR)
    rect(px, c, 3, 6, 10, 3, GR)
    rect(px, c, 4, 9, 8, 2, GR)
    rect(px, c, 6, 11, 4, 2, GR)
    rect(px, c, 7, 12, 2, 1, GR)
    rect(px, c, 3, 4, 2, 1, (255, 160, 178))


def g_video(px, c):
    rect(px, c, 2, 4, 9, 8, GS)
    rect(px, c, 11, 6, 3, 4, GS)
    disc(px, c, 6, 8, 1.6, GD)


def g_house(px, c):
    rect(px, c, 4, 2, 8, 3, GS)
    rect(px, c, 3, 4, 10, 2, GS)
    rect(px, c, 2, 6, 12, 7, GS)
    rect(px, c, 6, 9, 4, 4, GD)
    put(px, c, 3, 7, GP)
    put(px, c, 12, 7, GP)


def g_smiley(px, c):
    disc(px, c, 7.5, 7.5, 5.6, GS)
    disc(px, c, 7.5, 7.5, 4.2, GD)
    put(px, c, 5, 6, GW)
    put(px, c, 9, 6, GW)
    for x in (5, 6, 7, 8, 9):
        put(px, c, x, 9, GW)
    put(px, c, 4, 8, GW)
    put(px, c, 10, 8, GW)


def g_cloud(px, c):
    disc(px, c, 6, 8, 3.0, GS)
    disc(px, c, 10, 7, 3.4, GS)
    rect(px, c, 3, 8, 11, 3, GS)
    rect(px, c, 4, 10, 9, 1, GD)


def g_clone(px, c):
    rect(px, c, 2, 3, 6, 9, GS)
    rect(px, c, 8, 5, 6, 9, GS)
    rect(px, c, 3, 4, 4, 7, GD)
    rect(px, c, 9, 6, 4, 7, GD)
    rect(px, c, 6, 7, 2, 1, GP)
    put(px, c, 7, 8, GP)


def g_bulb(px, c):
    disc(px, c, 7.5, 6, 3.6, GA)
    rect(px, c, 5, 9, 5, 2, GA)
    rect(px, c, 6, 11, 3, 1, GS)
    rect(px, c, 6, 12, 3, 1, GS)
    put(px, c, 6, 4, (255, 248, 200))


def g_pin(px, c):
    disc(px, c, 7.5, 6, 3.6, GS)
    disc(px, c, 7.5, 6, 1.4, GD)
    rect(px, c, 6, 9, 4, 2, GS)
    rect(px, c, 7, 11, 2, 3, GS)


def g_weather(px, c):
    disc(px, c, 6, 6, 3.0, GA)
    for dx, dy in ((0, -5), (0, 5), (-5, 0), (5, 0)):
        rect(px, c, 6 + dx - 1, 6 + dy, 2, 1, GA)
    disc(px, c, 10, 10, 3.0, GW)
    rect(px, c, 7, 10, 7, 3, GW)


def g_compass(px, c):
    disc(px, c, 7.5, 7.5, 5.6, GS)
    disc(px, c, 7.5, 7.5, 4.4, GD)
    rect(px, c, 7, 4, 2, 4, GR)
    rect(px, c, 7, 8, 2, 4, GW)


def g_sim(px, c):
    rect(px, c, 4, 2, 8, 12, GS)
    rect(px, c, 8, 2, 4, 3, GD)
    rect(px, c, 6, 7, 4, 4, GA)
    rect(px, c, 7, 8, 2, 2, GD)


def g_headphones(px, c):
    for x in range(3, 13):
        put(px, c, x, 3, GS)
        put(px, c, x, 4, GS)
    rect(px, c, 2, 4, 2, 4, GS)
    rect(px, c, 12, 4, 2, 4, GS)
    rect(px, c, 1, 8, 4, 5, GS)
    rect(px, c, 11, 8, 4, 5, GS)
    rect(px, c, 2, 9, 2, 3, GD)
    rect(px, c, 12, 9, 2, 3, GD)


def g_cube(px, c):
    rect(px, c, 4, 4, 8, 8, GS)
    rect(px, c, 5, 5, 6, 2, GP)
    rect(px, c, 5, 9, 6, 2, GD)


GLYPHS = [
    ("settings", "com.huawei.hmos.settings", "设置·像素齿轮", g_settings),
    ("camera", "com.huawei.hmos.camera", "相机·机身与镜头", g_camera),
    ("photos", "com.huawei.hmos.photos", "图库·相框与山", g_photos),
    ("browser", "com.huawei.hmos.browser", "浏览器·罗盘", g_browser),
    ("clock", "com.huawei.hmos.clock", "时钟·钟面指针", g_clock),
    ("calendar", "com.huawei.hmos.calendar", "日历·日历牌", g_calendar),
    ("notepad", "com.huawei.hmos.notepad", "备忘录·便签与笔", g_notepad),
    ("files", "com.huawei.hmos.files", "文件·文件夹", g_files),
    ("email", "com.huawei.hmos.email", "邮件·信封", g_email),
    ("mms", "com.ohos.mms", "信息·对话气泡", g_mms),
    ("contacts", "com.ohos.contacts", "电话·听筒", g_phone),
    ("contact_entry", "com.ohos.contacts", "联系人·像素头像", g_person),
    ("calculator", "com.huawei.hmos.calculator", "计算器·按键格", g_calculator),
    ("soundrecorder", "com.huawei.hmos.soundrecorder", "录音机·麦克风", g_mic),
    ("remotecontroller", "com.huawei.hmos.remotecontroller", "遥控·遥控器", g_remote),
    ("litegames", "com.huawei.hmsapp.litegames", "小游戏·手柄", g_gamepad),
    ("wallet", "com.huawei.hmos.wallet", "钱包·钱夹与金币", g_wallet),
    ("vmall", "com.huawei.hmos.vmall", "商城·购物袋", g_bag),
    ("appgallery", "com.huawei.hmsapp.appgallery", "应用市场·店铺", g_store),
    ("thememanager", "com.huawei.hmsapp.thememanager", "主题·画笔", g_brush),
    ("himovie", "com.huawei.hmsapp.himovie", "视频·场记板", g_clapper),
    ("music", "com.huawei.hmsapp.music", "音乐·音符", g_note),
    ("books", "com.huawei.hmsapp.books", "阅读·书本", g_book),
    ("gamecenter", "com.huawei.hmsapp.gamecenter", "游戏中心·摇杆", g_joystick),
    ("health", "com.huawei.hmos.health", "健康·心形", g_heart),
    ("meetime", "com.huawei.hmos.meetime", "畅连·摄像机", g_video),
    ("ailife", "com.huawei.hmos.ailife", "智慧生活·小屋", g_house),
    ("myhuawei", "com.huawei.hmos.myhuawei", "我的华为·笑脸", g_smiley),
    ("clouddrive", "com.huawei.hmos.clouddrive", "云空间·云朵", g_cloud),
    ("dataclone", "com.huawei.hmos.dataclone", "手机克隆·双机", g_clone),
    ("tips", "com.huawei.hmos.tips", "玩机技巧·灯泡", g_bulb),
    ("finddevice", "com.huawei.hmos.finddevice", "查找设备·定位针", g_pin),
    ("totemweather", "com.huawei.hmsapp.totemweather", "天气·太阳与云", g_weather),
    ("compass", "com.huawei.hmsapp.compass", "指南针·指针", g_compass),
    ("simtoolkits", "com.huawei.hmos.simtoolkits", "SIM 卡工具·卡", g_sim),
    ("hiskytone", "com.huawei.hmos.hiskytone", "耳机·头戴耳机", g_headphones),
]


def glyph_img(fn, size=256, cell_px=None):
    cell = cell_px or max(4, size // 16)
    im, px, _ = grid(16, 16, cell)
    fn(px, cell)
    if im.size != (size, size):
        im = im.resize((size, size), Image.NEAREST)
    return im


STEP_PTS = [(0, 32), (8, 32), (8, 16), (16, 16), (16, 8), (32, 8), (32, 0),
            (224, 0), (224, 8), (240, 8), (240, 16), (248, 16), (248, 32), (256, 32),
            (256, 224), (248, 224), (248, 240), (240, 240), (240, 248), (224, 248),
            (224, 256), (32, 256), (32, 248), (16, 248), (16, 240), (8, 240),
            (8, 224), (0, 224)]


def stepped_plate(size, fill, border=None, border_w=0):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = size / 256.0
    pts = [(round(x * s), round(y * s)) for x, y in STEP_PTS]
    d.polygon(pts, fill=fill)
    if border and border_w:
        d.line(pts + [pts[0]], fill=border, width=max(1, round(border_w * s)), joint="curve")
    return im


def build_icon(bundle_rel, fn, size=256):
    plate = stepped_plate(size, (13, 20, 42, 255), GP + (255,), border_w=3)
    # 底板上的像素星点
    d = ImageDraw.Draw(plate)
    step = size // 32
    for (gx, gy) in ((4, 5), (26, 7), (6, 26), (24, 25), (16, 3)):
        d.rectangle([gx * step, gy * step, gx * step + step - 1, gy * step + step - 1],
                    fill=(40, 62, 108, 255))
    fg = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    glyph = glyph_img(fn, size=size)
    fg.alpha_composite(glyph, (0, 0))
    out = ICONS / bundle_rel
    out.mkdir(parents=True, exist_ok=True)
    plate.save(out / "background.png")
    fg.save(out / "foreground.png")
    return out


MASK_SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">
  <path fill="#000000" d="M0,32 L8,32 L8,16 L16,16 L16,8 L32,8 L32,0 L224,0 L224,8 L240,8 L240,16 L248,16 L248,32 L256,32 L256,224 L248,224 L248,240 L240,240 L240,248 L224,248 L224,256 L32,256 L32,248 L16,248 L16,240 L8,240 L8,224 L0,224 Z"/>
</svg>
"""


def build_icons():
    manifest = []
    for name, bundle, desc, fn in GLYPHS:
        rel = Path(bundle)
        if name == "contact_entry":
            rel = rel / "com.ohos.contacts.EntryAbility"
        build_icon(rel, fn, 256)
        manifest.append({"name": name, "bundle": bundle, "desc": desc,
                         "entry": "com.ohos.contacts.EntryAbility" if name == "contact_entry" else "",
                         "class": "B"})
    # other_icons 第三方兜底
    other = ICONS / "other_icons"
    other.mkdir(parents=True, exist_ok=True)
    stepped_plate(512, (13, 20, 42, 255), GP + (255,), border_w=6).save(other / "background.png")
    fg = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    fg.alpha_composite(glyph_img(g_cube, size=512), (0, 0))
    fg.save(other / "foreground.png")
    stepped_plate(512, (0, 0, 0, 255)).save(other / "icon_mask.png")
    (other / "pattern.json").write_text(json.dumps({
        "icon_mask": {"size": {"width": 512, "height": 512}, "location": {"x": 0, "y": 0}},
        "background": {"count": 1},
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    (ICONS / "icon_mask.svg").write_text(MASK_SVG, encoding="utf-8")
    (ICONS / ".." / "icons_manifest.json").write_text(
        json.dumps({"style": {"id": "pixel-quest", "route": "layered",
                              "palette": {"background": "#0D142A", "primary": "#4CE0B3",
                                          "secondary": "#6E93E8", "accent": "#FFCC44"},
                              "glyph": {"kind": "fill", "color": "#6E93E8"},
                              "background": {"kind": "solid", "color": "#0D142A"}},
                    "icons": manifest}, ensure_ascii=False, indent=2), encoding="utf-8")


def build_preview_assets():
    cover = scene(hero_at=(170, 560), star_seed=31)
    cover = cover.resize((720, 1560), Image.LANCZOS)
    cover.save(SRC / "preview" / "base" / "cover.jpg", quality=92)
    detail_dir = SRC / "preview" / "base" / "detail"
    detail_dir.mkdir(parents=True, exist_ok=True)
    for i, seed in enumerate((41, 43, 47)):
        im = scene(hero_at=(170, 560), star_seed=seed).resize((720, 1560), Image.LANCZOS)
        im.save(detail_dir / f"detail_{i}.jpg", quality=90)
    # 图标总览封面 158×158
    sheet_bg = stepped_plate(158, (10, 16, 34, 255))
    small = glyph_img(g_gamepad, size=110)
    sheet_bg.alpha_composite(small, (24, 24))
    sheet_bg.convert("RGB").save(SRC / "preview" / "base" / "cover_icons.jpg", quality=95)


def build_material_sheets():
    # 静态壁纸成品
    lock_static = scene()
    lock_static.save(MAT_STATIC / "像素世界-锁屏壁纸-1440x3120.png")
    lock_static.save(MAT_STATIC / "像素世界-锁屏壁纸-1440x3120.jpg", quality=95)
    home_static = scene(hero_at=(268, 680), star_seed=23)
    home_static.save(MAT_STATIC / "像素世界-桌面壁纸-1440x3120.png")
    home_static.save(MAT_STATIC / "像素世界-桌面壁纸-1440x3120.jpg", quality=95)
    # 动态壁纸 GIF：星空闪烁 + 勇者呼吸
    gif_frames = []
    for i in range(8):
        im = scene(hero_at=(170, 560), breathe=(1 if i % 4 >= 2 else 0),
                   star_seed=11, extra_stars=i * 6)
        gif_frames.append(im.resize((540, 1170), Image.LANCZOS)
                          .quantize(colors=48, method=Image.MEDIANCUT))
    gif_frames[0].save(MAT_ANIM / "像素世界-动态壁纸.gif", save_all=True,
                       append_images=gif_frames[1:], duration=180, loop=0,
                       optimize=True)
    # 图标总览
    cols, rows = 6, 6
    cell = 200
    pad = 24
    label_h = 0
    sheet = Image.new("RGB", (cols * (cell + pad) + pad, rows * (cell + pad) + pad), (8, 12, 26))
    for idx, (name, bundle, desc, fn) in enumerate(GLYPHS):
        if idx >= cols * rows:
            break
        rel = Path(bundle)
        if name == "contact_entry":
            rel = rel / "com.ohos.contacts.EntryAbility"
        bg = Image.open(ICONS / rel / "background.png").convert("RGBA")
        fg = Image.open(ICONS / rel / "foreground.png").convert("RGBA")
        icon = Image.alpha_composite(bg, fg).resize((cell, cell), Image.LANCZOS)
        cx = pad + (idx % cols) * (cell + pad)
        cy = pad + (idx // cols) * (cell + pad)
        sheet.paste(icon, (cx, cy), icon)
    sheet.save(MAT_ICONS / "像素图标总览.png")


def main():
    for p in (LOCK_RES, HOME_RES, ICONS, MAT_STATIC, MAT_ANIM, MAT_ICONS,
              SRC / "preview" / "base"):
        p.mkdir(parents=True, exist_ok=True)

    lock_bg = scene()
    lock_bg.save(LOCK_RES / "lock_wallpaper_0.jpg", quality=95)
    lock_bg.save(LOCK_RES / "unlock_wallpaper_0.jpg", quality=95)
    scene(hero_at=(268, 680), star_seed=23).save(HOME_RES / "home_wallpaper_0.jpg", quality=95)

    sprite_hero().save(LOCK_RES / "hero.png")
    sprite_coin().save(LOCK_RES / "coin.png")
    sprite_star().save(LOCK_RES / "star.png")
    for ch in "0123456789":
        digit(ch).save(LOCK_RES / f"num_{ch}.png")
    digit(":").save(LOCK_RES / "num_colon.png")
    digit(".").save(LOCK_RES / "num_dot.png")

    build_icons()
    build_preview_assets()
    build_material_sheets()
    print("assets ok")


if __name__ == "__main__":
    main()
