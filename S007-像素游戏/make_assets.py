# -*- coding: utf-8 -*-
"""S007 像素游戏主题资源生成：像素壁纸、勇者/金币/星星精灵、像素数字、图标 glyph、遮罩。

全部使用硬边矩形绘制（无抗锯齿），符合 8-bit 像素风格。
"""
import json
import math
import os
import random
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
PKG = ROOT / "PixelQuest"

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


def grid_canvas(cols, rows, cell, bg=(0, 0, 0, 0)):
    im = Image.new("RGBA", (cols * cell, rows * cell), bg)
    return im, im.load(), cell


def put(px, cell, x, y, color):
    if x < 0 or y < 0:
        return
    for dy in range(cell):
        for dx in range(cell):
            px[x * cell + dx, y * cell + dy] = color


def fill_rect(px, cell, x, y, w, h, color):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            put(px, cell, xx, yy, color)


def disc(px, cell, cx, cy, r, color):
    for yy in range(int(cy - r), int(cy + r) + 1):
        for xx in range(int(cx - r), int(cx + r) + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                put(px, cell, xx, yy, color)


def sky_bands(px, cell, cols, rows, top_row, bottom_row):
    span = bottom_row - top_row
    for y in range(top_row, bottom_row):
        t = (y - top_row) / max(1, span - 1)
        if t < 0.45:
            c = SKY_TOP
        elif t < 0.72:
            c = SKY_MID
        else:
            c = SKY_LOW
        for x in range(cols):
            put(px, cell, x, y, c)
    # 像素级条带渐变：每 8 行插一条略亮的过渡行，制造老式调色板感
    for y in range(top_row, bottom_row, 8):
        t = (y - top_row) / max(1, span - 1)
        c = SKY_MID if t < 0.6 else SKY_LOW
        for x in range(0, cols, 3):
            put(px, cell, x, y, c)


def draw_stars(px, cell, rng, cols, y_from, y_to, count, avoid=None):
    for _ in range(count):
        x = rng.randrange(1, cols - 1)
        y = rng.randrange(y_from, y_to)
        if avoid and avoid(x, y):
            continue
        c = rng.choice([(255, 255, 255), (196, 220, 255), (255, 226, 150), (150, 200, 230)])
        put(px, cell, x, y, c)
        if rng.random() < 0.25:
            put(px, cell, x + 1, y, c)
        if rng.random() < 0.12:
            put(px, cell, x, y + 1, c)


def draw_moon(px, cell, cx, cy, r):
    disc(px, cell, cx, cy, r, MOON)
    disc(px, cell, cx - r * 0.3, cy - r * 0.3, r * 0.18, MOON_DIM)
    disc(px, cell, cx + r * 0.32, cy + r * 0.2, r * 0.22, MOON_DIM)
    disc(px, cell, cx + r * 0.05, cy + r * 0.45, r * 0.12, MOON_DIM)


def draw_ridge(px, cell, cols, base_row, height, color, seed, step=6):
    rng = random.Random(seed)
    heights = []
    x = 0
    while x < cols:
        heights.append(rng.randint(int(height * 0.35), height))
        x += step
    heights.append(heights[-1])
    for i, h in enumerate(heights):
        x0 = i * step
        for xx in range(x0, min(cols, x0 + step)):
            top = base_row - h
            for yy in range(top, base_row):
                put(px, cell, xx, yy, color)


def draw_ground(px, cell, cols, rows, top_row):
    fill_rect(px, cell, 0, top_row, cols, rows - top_row, GROUND)
    # 顶边一条亮边
    fill_rect(px, cell, 0, top_row, cols, 1, GROUND_LIGHT)
    brick_w, brick_h = 18, 9
    for by in range(top_row, rows, brick_h):
        offset = 0 if ((by - top_row) // brick_h) % 2 == 0 else brick_w // 2
        for bx in range(-brick_w, cols + brick_w, brick_w):
            x0 = bx + offset
            fill_rect(px, cell, x0, by, brick_w, 1, MORTAR)
            fill_rect(px, cell, x0, by, 1, brick_h, MORTAR)
    # 霓虹草叶
    rng = random.Random(7)
    for x in range(0, cols, 9):
        if rng.random() < 0.45:
            put(px, cell, x, top_row - 1, NEON)
            put(px, cell, x + 1, top_row - 2, NEON)
            put(px, cell, x - 1, top_row - 1, (60, 170, 140))


def build_lock_wallpaper():
    cols, rows, cell = 360, 780, 4
    im, px, cell = grid_canvas(cols, rows, cell, SKY_TOP)
    sky_bands(px, cell, cols, rows, 0, 700)
    draw_moon(px, cell, 292, 96, 24)
    draw_stars(px, cell, random.Random(11), cols, 12, 640, 320,
               avoid=lambda x, y: (x - 292) ** 2 + (y - 96) ** 2 < 34 ** 2)
    draw_ridge(px, cell, cols, 660, 150, MTN_FAR, 3)
    draw_ridge(px, cell, cols, 700, 95, MTN_NEAR, 5)
    draw_ground(px, cell, cols, rows, 640)
    im = im.resize((1440, 3120), Image.NEAREST).convert("RGB")
    return im


def draw_hero(px, cell, ox, oy, breathe=0):
    """20x22 网格内的 Q 版像素勇者；breathe=1 时整体下移 1 格。"""
    oy += breathe

    def r(x, y, w, h, c):
        fill_rect(px, cell, ox + x, oy + y, w, h, c)

    # 头盔 + 红缨
    r(8, 0, 2, 1, RED)
    r(7, 1, 4, 1, RED)
    r(5, 2, 10, 1, DARK)
    r(5, 3, 10, 1, STEEL)
    r(5, 4, 10, 2, STEEL)
    r(6, 6, 8, 2, NEON)
    r(5, 8, 10, 1, STEEL)
    r(5, 9, 10, 1, DARK)
    # 躯干
    r(4, 10, 12, 1, ARMOR_L)
    r(4, 11, 12, 4, ARMOR)
    r(5, 15, 10, 1, GOLD)
    r(5, 16, 10, 2, ARMOR)
    r(4, 18, 12, 1, DARK)
    # 手臂
    r(2, 11, 2, 5, ARMOR_L)
    r(16, 11, 2, 5, ARMOR_L)
    r(2, 16, 2, 1, STEEL)
    r(16, 16, 2, 1, STEEL)
    # 腿
    r(6, 19, 3, 2, DARK)
    r(11, 19, 3, 2, DARK)
    r(5, 21, 4, 1, STEEL)
    r(11, 21, 4, 1, STEEL)


def build_hero(frame):
    cell = 20
    im, px, _ = grid_canvas(20, 23, cell)
    draw_hero(px, cell, 0, 0, breathe=frame)
    return im


def build_coin():
    cell = 8
    im, px, _ = grid_canvas(10, 10, cell)
    disc(px, cell, 4.5, 4.5, 3.6, GOLD)
    disc(px, cell, 4.5, 4.5, 2.2, (255, 236, 160))
    fill_rect(px, cell, 4, 3, 2, 5, (208, 152, 34))
    put(px, cell, 1, 2, (255, 248, 200))
    return im


def build_spark():
    cell = 8
    im, px, _ = grid_canvas(10, 10, cell)
    fill_rect(px, cell, 4, 0, 2, 10, WHITE)
    fill_rect(px, cell, 0, 4, 10, 2, WHITE)
    fill_rect(px, cell, 3, 3, 4, 4, (255, 255, 210))
    return im


def build_star():
    cell = 8
    im, px, _ = grid_canvas(6, 6, cell)
    fill_rect(px, cell, 2, 0, 2, 6, (255, 255, 255))
    fill_rect(px, cell, 0, 2, 6, 2, (255, 255, 255))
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
}


def build_digit(ch, name):
    cell = 12
    rows = DIGITS[ch]
    im, px, _ = grid_canvas(3, 7, cell)
    for y, line in enumerate(rows):
        for x, bit in enumerate(line):
            if bit == "1":
                put(px, cell, x, y, GOLD)
    # 像素描边：下方与右侧加暗影
    for y, line in enumerate(rows):
        for x, bit in enumerate(line):
            if bit == "1":
                if y + 1 >= len(rows) or rows[y + 1][x] == "0":
                    put(px, cell, x, y + 1, (120, 82, 20))
    return im


# ---------------- 图标 glyph ----------------
GP = (76, 224, 179)
GS = (110, 147, 232)
GA = (255, 204, 68)
GW = (242, 246, 255)
GD = (26, 34, 56)
GR = (255, 92, 122)


def frame(px, cell):
    for i in range(1, 15):
        put(px, cell, i, 1, GP)
        put(px, cell, i, 14, GP)
        put(px, cell, 1, i, GP)
        put(px, cell, 14, i, GP)


def glyph(draw_fn):
    cell = 16
    im, px, _ = grid_canvas(16, 16, cell)
    frame(px, cell)
    draw_fn(px, cell)
    return im


def g_settings(px, c):
    disc(px, c, 7.5, 7.5, 4.2, GS)
    disc(px, c, 7.5, 7.5, 1.8, GD)
    for dx, dy in ((0, -6), (0, 6), (-6, 0), (6, 0)):
        fill_rect(px, c, int(7 + dx), int(7 + dy), 2, 2, GS)


def g_camera(px, c):
    fill_rect(px, c, 2, 4, 12, 9, GS)
    fill_rect(px, c, 5, 2, 5, 2, GS)
    disc(px, c, 8, 8, 3.2, GD)
    disc(px, c, 8, 8, 1.6, GW)
    fill_rect(px, c, 3, 5, 2, 1, GA)


def g_photos(px, c):
    fill_rect(px, c, 2, 3, 12, 10, GS)
    fill_rect(px, c, 3, 4, 10, 8, GD)
    disc(px, c, 5, 6, 1.2, GA)
    for i, h in enumerate((1, 2, 3, 4, 3, 2)):
        fill_rect(px, c, 3 + i, 12 - h, 1, h, GP)


def g_browser(px, c):
    disc(px, c, 7.5, 7.5, 5.5, GS)
    disc(px, c, 7.5, 7.5, 4.2, GD)
    fill_rect(px, c, 7, 3, 2, 5, GP)
    fill_rect(px, c, 8, 7, 2, 5, GA)
    put(px, c, 8, 7, GW)


def g_clock(px, c):
    disc(px, c, 7.5, 7.5, 5.5, GS)
    disc(px, c, 7.5, 7.5, 4.2, GD)
    fill_rect(px, c, 7, 4, 2, 4, GW)
    fill_rect(px, c, 8, 7, 3, 2, GW)


def g_calendar(px, c):
    fill_rect(px, c, 2, 3, 12, 10, GW)
    fill_rect(px, c, 2, 3, 12, 3, GR)
    for x in (4, 9):
        fill_rect(px, c, x, 1, 2, 3, GS)
    for yy in (8, 11):
        for xx in (4, 6, 8, 10):
            put(px, c, xx, yy, GD)


def g_notepad(px, c):
    fill_rect(px, c, 3, 2, 9, 12, GW)
    for y in (5, 7, 9, 11):
        fill_rect(px, c, 5, y, 5, 1, GD)
    fill_rect(px, c, 10, 8, 2, 5, GA)
    put(px, c, 10, 13, GW)


def g_files(px, c):
    fill_rect(px, c, 2, 4, 5, 2, GS)
    fill_rect(px, c, 2, 5, 12, 8, GS)
    fill_rect(px, c, 3, 7, 10, 5, GD)


def g_email(px, c):
    fill_rect(px, c, 2, 4, 12, 9, GW)
    for i in range(5):
        put(px, c, 2 + i, 4 + i, GD)
        put(px, c, 13 - i, 4 + i, GD)
    fill_rect(px, c, 2, 4, 12, 1, GS)


def g_mms(px, c):
    fill_rect(px, c, 2, 3, 12, 8, GS)
    fill_rect(px, c, 4, 11, 3, 2, GS)
    for x in (5, 8, 11):
        fill_rect(px, c, x, 6, 2, 2, GW)


def g_contacts(px, c):
    fill_rect(px, c, 4, 2, 8, 3, GS)
    fill_rect(px, c, 3, 4, 10, 2, GS)
    fill_rect(px, c, 4, 6, 3, 7, GS)
    fill_rect(px, c, 9, 6, 3, 7, GS)
    fill_rect(px, c, 4, 12, 8, 2, GS)


def g_person(px, c):
    disc(px, c, 7.5, 5, 2.8, GS)
    fill_rect(px, c, 3, 9, 10, 5, GS)
    fill_rect(px, c, 2, 13, 12, 2, GS)


def g_calculator(px, c):
    fill_rect(px, c, 3, 2, 10, 12, GS)
    fill_rect(px, c, 4, 3, 8, 3, GD)
    for yy in (8, 10, 12):
        for xx in (4, 6, 8, 10):
            put(px, c, xx, yy, GD)
            put(px, c, xx + 1, yy, GD)


def g_mic(px, c):
    fill_rect(px, c, 6, 2, 4, 7, GS)
    fill_rect(px, c, 5, 4, 6, 3, GW)
    fill_rect(px, c, 3, 9, 1, 3, GS)
    fill_rect(px, c, 12, 9, 1, 3, GS)
    fill_rect(px, c, 3, 11, 10, 1, GS)
    fill_rect(px, c, 7, 12, 2, 2, GS)


def g_remote(px, c):
    fill_rect(px, c, 5, 1, 6, 14, GS)
    disc(px, c, 8, 4, 1.2, GR)
    for yy in (7, 9, 11):
        fill_rect(px, c, 6, yy, 4, 1, GD)
    fill_rect(px, c, 6, 13, 4, 1, GP)


def g_gamepad(px, c):
    fill_rect(px, c, 2, 5, 12, 6, GS)
    fill_rect(px, c, 1, 6, 2, 4, GS)
    fill_rect(px, c, 13, 6, 2, 4, GS)
    fill_rect(px, c, 4, 7, 3, 1, GD)
    fill_rect(px, c, 5, 6, 1, 3, GD)
    put(px, c, 10, 7, GR)
    put(px, c, 12, 8, GA)


def g_wallet(px, c):
    fill_rect(px, c, 2, 4, 12, 9, GS)
    fill_rect(px, c, 2, 4, 12, 2, GA)
    fill_rect(px, c, 9, 7, 5, 4, GD)
    fill_rect(px, c, 11, 8, 2, 2, GA)


def g_bag(px, c):
    fill_rect(px, c, 3, 5, 10, 9, GS)
    fill_rect(px, c, 5, 2, 1, 3, GS)
    fill_rect(px, c, 10, 2, 1, 3, GS)
    fill_rect(px, c, 6, 1, 4, 1, GS)
    fill_rect(px, c, 7, 7, 2, 4, GP)


def g_store(px, c):
    fill_rect(px, c, 2, 6, 12, 8, GS)
    fill_rect(px, c, 1, 3, 14, 3, GA)
    for x in (2, 6, 10):
        fill_rect(px, c, x, 3, 2, 3, GD)
    fill_rect(px, c, 6, 9, 4, 5, GD)


def g_brush(px, c):
    fill_rect(px, c, 9, 2, 4, 3, GW)
    for i in range(6):
        fill_rect(px, c, 8 - i, 5 + i, 3, 2, GS)
    fill_rect(px, c, 2, 11, 3, 3, GP)


def g_clapper(px, c):
    fill_rect(px, c, 2, 6, 12, 8, GS)
    fill_rect(px, c, 2, 3, 12, 3, GW)
    for x in (3, 6, 9):
        fill_rect(px, c, x, 3, 2, 3, GD)
    fill_rect(px, c, 4, 8, 3, 2, GP)


def g_note(px, c):
    fill_rect(px, c, 9, 2, 2, 8, GS)
    fill_rect(px, c, 9, 2, 4, 2, GS)
    disc(px, c, 6, 11, 2.6, GS)
    fill_rect(px, c, 8, 9, 3, 3, GS)


def g_book(px, c):
    fill_rect(px, c, 3, 2, 10, 12, GS)
    fill_rect(px, c, 3, 2, 2, 12, GD)
    for y in (5, 7, 9):
        fill_rect(px, c, 6, y, 5, 1, GW)
    fill_rect(px, c, 3, 13, 10, 1, GA)


def g_joystick(px, c):
    disc(px, c, 7.5, 10, 4.2, GS)
    disc(px, c, 7.5, 10, 2.4, GD)
    fill_rect(px, c, 7, 2, 2, 6, GS)
    disc(px, c, 8, 2, 1.6, GR)
    put(px, c, 5, 9, GA)
    put(px, c, 10, 11, GP)


def g_heart(px, c):
    disc(px, c, 5.5, 6, 2.6, GR)
    disc(px, c, 9.5, 6, 2.6, GR)
    for i in range(6):
        fill_rect(px, c, 3 + i, 7 + i, 10 - 2 * i, 1, GR)
    put(px, c, 5, 5, (255, 170, 190))


def g_video(px, c):
    fill_rect(px, c, 2, 5, 8, 7, GS)
    fill_rect(px, c, 10, 6, 3, 2, GS)
    fill_rect(px, c, 10, 9, 3, 2, GS)
    fill_rect(px, c, 11, 8, 1, 1, GS)
    disc(px, c, 6, 8.5, 1.6, GD)


def g_house(px, c):
    for i in range(6):
        fill_rect(px, c, 2 + i, 2 + i, 12 - 2 * i, 1, GP)
    fill_rect(px, c, 3, 8, 10, 6, GS)
    fill_rect(px, c, 6, 10, 4, 4, GD)
    fill_rect(px, c, 4, 9, 2, 2, GA)


def g_smiley(px, c):
    disc(px, c, 7.5, 7.5, 5.5, GS)
    fill_rect(px, c, 5, 6, 1, 2, GD)
    fill_rect(px, c, 9, 6, 1, 2, GD)
    fill_rect(px, c, 5, 10, 5, 1, GD)
    put(px, c, 4, 10, GD)
    put(px, c, 10, 10, GD)


def g_cloud(px, c):
    disc(px, c, 6, 8, 3.0, GW)
    disc(px, c, 9.5, 7.5, 2.6, GW)
    disc(px, c, 8, 9.5, 2.8, GW)
    fill_rect(px, c, 4, 9, 8, 2, GW)
    fill_rect(px, c, 5, 11, 1, 2, GS)
    fill_rect(px, c, 9, 11, 1, 2, GS)


def g_clone(px, c):
    fill_rect(px, c, 2, 3, 7, 7, GS)
    fill_rect(px, c, 7, 6, 7, 7, GP)
    fill_rect(px, c, 3, 4, 5, 1, GD)
    fill_rect(px, c, 9, 8, 3, 1, GD)


def g_bulb(px, c):
    disc(px, c, 7.5, 6, 4.0, GA)
    fill_rect(px, c, 6, 10, 4, 3, GS)
    fill_rect(px, c, 6, 13, 4, 1, GS)
    put(px, c, 5, 4, GW)


def g_pin(px, c):
    disc(px, c, 7.5, 6, 3.6, GR)
    disc(px, c, 7.5, 6, 1.4, GW)
    for i in range(4):
        fill_rect(px, c, 6 + i // 2, 9 + i, 3 - (i // 2) * 2, 1, GR)


def g_weather(px, c):
    disc(px, c, 5, 5, 2.6, GA)
    disc(px, c, 9.5, 9, 2.6, GW)
    disc(px, c, 6.5, 9.5, 2.2, GW)
    fill_rect(px, c, 5, 10, 7, 2, GW)
    fill_rect(px, c, 4, 12, 1, 2, GS)
    fill_rect(px, c, 9, 12, 1, 2, GS)


def g_compass(px, c):
    disc(px, c, 7.5, 7.5, 5.5, GS)
    disc(px, c, 7.5, 7.5, 4.4, GD)
    for i in range(5):
        put(px, c, 7 + i // 3, 3 + i, GW)
    fill_rect(px, c, 8, 4, 1, 5, GR)
    fill_rect(px, c, 7, 8, 1, 4, GW)


def g_sim(px, c):
    fill_rect(px, c, 3, 2, 10, 12, GS)
    fill_rect(px, c, 10, 2, 3, 3, GD)
    for y in (6, 8, 10):
        fill_rect(px, c, 5, y, 6, 1, GA)


def g_headphones(px, c):
    for i in range(5):
        put(px, c, 4 + i, 4 - min(i, 3), GS)
        put(px, c, 11 - i, 4 - min(i, 3), GS)
    fill_rect(px, c, 6, 1, 4, 1, GS)
    fill_rect(px, c, 3, 8, 3, 5, GS)
    fill_rect(px, c, 10, 8, 3, 5, GS)
    fill_rect(px, c, 4, 9, 1, 3, GP)
    fill_rect(px, c, 11, 9, 1, 3, GP)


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
    ("contacts", "com.ohos.contacts", "电话·听筒", g_contacts),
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


def build_glyphs():
    out = ROOT / "glyphs"
    out.mkdir(parents=True, exist_ok=True)
    for name, _bundle, _desc, fn in GLYPHS:
        glyph(fn).save(out / f"{name}.png")


def stepped_mask(size, color):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = im.load()
    s = size / 256.0
    pts = [(0, 32), (8, 32), (8, 16), (16, 16), (16, 8), (32, 8), (32, 0),
           (224, 0), (224, 8), (240, 8), (240, 16), (248, 16), (248, 32), (256, 32),
           (256, 224), (248, 224), (248, 240), (240, 240), (240, 248), (224, 248),
           (224, 256), (32, 256), (32, 248), (16, 248), (16, 240), (8, 240), (8, 224), (0, 224)]
    scaled = [(int(round(x * s)), int(round(y * s))) for x, y in pts]
    from PIL import ImageDraw
    ImageDraw.Draw(im).polygon(scaled, fill=color)
    return im


MASK_SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">
  <path fill="#000000" d="M0,32 L8,32 L8,16 L16,16 L16,8 L32,8 L32,0 L224,0 L224,8 L240,8 L240,16 L248,16 L248,32 L256,32 L256,224 L248,224 L248,240 L240,240 L240,248 L224,248 L224,256 L32,256 L32,248 L16,248 L16,240 L8,240 L8,224 L0,224 Z"/>
</svg>
"""


def build_masks():
    icons = PKG / "icons"
    other = icons / "other_icons"
    other.mkdir(parents=True, exist_ok=True)
    (icons / "icon_mask.svg").write_text(MASK_SVG, encoding="utf-8")
    stepped_mask(512, (0, 0, 0, 255)).save(other / "icon_mask.png")
    stepped_mask(512, (11, 16, 38, 255)).save(other / "background.png")
    fg = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    from PIL import ImageDraw
    d = ImageDraw.Draw(fg)
    d.rectangle([64, 64, 447, 447], outline=GP + (255,), width=16)
    d.rectangle([192, 192, 319, 319], fill=GP + (255,))
    d.rectangle([256, 128, 287, 192], fill=GP + (255,))
    fg.save(other / "foreground.png")
    (other / "pattern.json").write_text(json.dumps({
        "icon_mask": {"size": {"width": 512, "height": 512},
                      "location": {"x": 0, "y": 0}},
        "background": {"count": 1},
    }, ensure_ascii=False, indent=2), encoding="utf-8")


def build_home_wallpaper():
    cols, rows, cell = 360, 780, 4
    im, px, cell = grid_canvas(cols, rows, cell, SKY_TOP)
    sky_bands(px, cell, cols, rows, 0, 760)
    draw_moon(px, cell, 292, 70, 20)
    draw_stars(px, cell, random.Random(23), cols, 10, 700, 260,
               avoid=lambda x, y: (x - 292) ** 2 + (y - 70) ** 2 < 30 ** 2)
    draw_ridge(px, cell, cols, 720, 120, MTN_FAR, 13)
    draw_ridge(px, cell, cols, 750, 70, MTN_NEAR, 17)
    draw_ground(px, cell, cols, rows, 700)
    # 右下角的小勇者（烘焙进壁纸，桌面静态陪伴角色）
    draw_hero(px, cell, 268, 690 - 10)
    im = im.resize((1440, 3120), Image.NEAREST).convert("RGB")
    return im


def main():
    lock_res = PKG / "lock" / "base" / "resources"
    home_res = PKG / "home" / "base" / "resources"
    lock_res.mkdir(parents=True, exist_ok=True)
    home_res.mkdir(parents=True, exist_ok=True)

    lock_wp = build_lock_wallpaper()
    lock_wp.save(lock_res / "lock_wallpaper_0.jpg", quality=95)
    lock_wp.save(lock_res / "unlock_wallpaper_0.jpg", quality=95)
    build_home_wallpaper().save(home_res / "home_wallpaper_0.jpg", quality=95)

    build_hero(0).save(lock_res / "hero_0.png")
    build_hero(1).save(lock_res / "hero_1.png")
    build_coin().save(lock_res / "coin.png")
    build_spark().save(lock_res / "spark.png")
    build_star().save(lock_res / "star.png")
    for ch in "0123456789":
        build_digit(ch, ch).save(lock_res / f"num_{ch}.png")
    build_digit(":" , "colon").save(lock_res / "num_colon.png")

    build_glyphs()
    build_masks()
    print("assets ok")


if __name__ == "__main__":
    main()
