# -*- coding: utf-8 -*-
"""S028 独立插画·森林：第三方应用兜底底板 other_icons 生成（512×512）。"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "icons", "other_icons")
S = 512


def rounded_mask(size=S, radius=0.22):
    im = Image.new("L", (size, size), 0)
    ImageDraw.Draw(im).rounded_rectangle([0, 0, size - 1, size - 1],
                                         radius=int(size * radius), fill=255)
    return im


def background():
    rng = random.Random(28)
    base = Image.new("RGBA", (S, S), (22, 48, 31, 255))
    d = ImageDraw.Draw(base)

    # 柔和天光渐变
    for y in range(S):
        t = y / (S - 1)
        r = int(24 + 46 * (1 - t) ** 2)
        g = int(52 + 82 * (1 - t) ** 2)
        b = int(34 + 44 * (1 - t) ** 2)
        d.line([(0, y), (S, y)], fill=(r, g, b, 255))

    # 远景树影
    for i in range(14):
        x = rng.uniform(-20, S + 20)
        w = rng.uniform(26, 70)
        top = rng.uniform(-40, 120)
        shade = rng.randint(10, 22)
        d.rectangle([x, top, x + w, S], fill=(shade + 6, shade + 26, shade + 12, 255))
    base = base.filter(ImageFilter.GaussianBlur(6))

    d = ImageDraw.Draw(base)
    # 苔藓地面
    ground = int(S * 0.80)
    d.rectangle([0, ground, S, S], fill=(30, 62, 40, 255))
    for i in range(90):
        x = rng.uniform(0, S)
        y = rng.uniform(ground - 14, S)
        r = rng.uniform(3, 11)
        c = (rng.randint(38, 72), rng.randint(80, 122), rng.randint(48, 78), 255)
        d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=c)

    # 蕨叶剪影
    for cx, cy, scale, flip in ((78, S - 96, 1.0, 1), (S - 66, S - 120, 0.85, -1)):
        for k in range(7):
            ang = math.radians(-72 + k * 20)
            length = 96 * scale * (0.7 + 0.3 * math.cos(k))
            x2 = cx + flip * math.cos(ang) * length * 1.15
            y2 = cy + math.sin(ang) * length
            d.line([(cx, cy), (x2, y2)], fill=(46, 86, 54, 255), width=max(2, int(6 * scale)))
            for j in range(1, 5):
                t = j / 5.0
                px = cx + (x2 - cx) * t
                py = cy + (y2 - cy) * t
                rr = 9 * scale * (1 - t * 0.5)
                d.ellipse([px - rr, py - rr * 0.6, px + rr, py + rr * 0.6], fill=(52, 96, 60, 255))

    # 暖金光斑
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([S * 0.28, -S * 0.16, S * 0.92, S * 0.46], fill=(255, 226, 158, 66))
    glow = glow.filter(ImageFilter.GaussianBlur(46))
    base = Image.alpha_composite(base, glow)

    base.putalpha(rounded_mask())
    base.save(os.path.join(OUT, "background.png"))


def main():
    os.makedirs(OUT, exist_ok=True)
    background()
    Image.new("RGBA", (S, S), (0, 0, 0, 0)).save(os.path.join(OUT, "foreground.png"))
    print("other_icons written")


if __name__ == "__main__":
    main()
