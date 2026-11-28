# -*- coding: utf-8 -*-
"""S030 超简约（黑白极简）静态壁纸与动态资源生成。

坐标全部写在 720 虚拟宽度坐标系里（screenWidth=720，虚拟高 1560），
落盘时统一乘以 SCALE=2 得到 1440×3120 的直板机壁纸资源。
"""
import math
import os
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1440, 3120
SCALE = 2

PAPER = (244, 244, 241, 255)
INK = (20, 20, 22, 255)
GRAY = (139, 139, 135, 255)
HAIR = (214, 214, 209, 255)


def px(v):
    return int(round(v * SCALE))


def canvas():
    im = Image.new("RGBA", (W, H), PAPER)
    return im, ImageDraw.Draw(im)


def circle(d, cx, cy, r, fill=None, outline=None, width=1):
    box = [px(cx - r), px(cy - r), px(cx + r), px(cy + r)]
    d.ellipse(box, fill=fill, outline=outline, width=max(1, px(width)) if outline else 0)


def hline(d, x1, y, x2, color=HAIR, width=1):
    d.rectangle([px(x1), px(y - width / 2), px(x2), px(y + width / 2)], fill=color)


def vline(d, x, y1, y2, color=HAIR, width=1):
    d.rectangle([px(x - width / 2), px(y1), px(x + width / 2), px(y2)], fill=color)


def square(d, cx, cy, size, color=INK):
    half = size / 2
    d.rectangle([px(cx - half), px(cy - half), px(cx + half), px(cy + half)], fill=color)


def lock_art(path, circle_shift=0.0):
    im, d = canvas()
    cx, cy, r = 564, 350 + circle_shift, 210
    circle(d, cx, cy, r, fill=INK)
    circle(d, cx, cy, 280, outline=HAIR, width=1)
    hline(d, 52, 620, 668)
    square(d, 52, 620, 11, INK)
    vline(d, 668, 620, 760)
    vline(d, 666, 700, 1010)
    hline(d, 54, 1080, 250)
    for i in range(3):
        square(d, 58 + i * 16, 1352, 8, INK)
    im.convert("RGB").save(path, quality=94, subsampling=0)


def home_art(path):
    im, d = canvas()
    circle(d, 800, 1490, 720, fill=INK)
    circle(d, 250, 300, 185, outline=HAIR, width=1)
    hline(d, 96, 1180, 340)
    vline(d, 96, 1180, 1330)
    for i in range(3):
        square(d, 104 + i * 26, 1330, 9, INK)
    im.convert("RGB").save(path, quality=94, subsampling=0)


def dash_ring(size, segments, dash_deg, gap_color=None, width=4):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pad = width + 2
    r = size // 2 - pad
    box = [size / 2 - r, size / 2 - r, size / 2 + r, size / 2 + r]
    step = 360.0 / segments
    for i in range(segments):
        start = i * step
        d.arc(box, start=start, end=start + dash_deg, fill=INK, width=width)
    return im


def orbit_ring_gif(path, size=960, frames=26, segments=48):
    out = []
    for f in range(frames):
        pulse = (math.sin(2 * math.pi * f / frames) + 1) / 2
        dash = 3.2 + 5.6 * pulse
        im = dash_ring(size, segments, dash, width=5)
        out.append(im.convert("P", palette=Image.ADAPTIVE, colors=8))
    out[0].save(path, save_all=True, append_images=out[1:], duration=110,
                loop=0, disposal=2, transparency=0, optimize=True)


def pulse_ring_gif(path, size=420, frames=24):
    out = []
    for f in range(frames):
        t = (math.sin(2 * math.pi * f / frames) + 1) / 2
        im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        r = size * (0.30 + 0.045 * t)
        box = [size / 2 - r, size / 2 - r, size / 2 + r, size / 2 + r]
        d.ellipse(box, outline=INK, width=4)
        out.append(im.convert("P", palette=Image.ADAPTIVE, colors=8))
    out[0].save(path, save_all=True, append_images=out[1:], duration=120,
                loop=0, disposal=2, transparency=0, optimize=True)


def dot_png(path, size=48):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse([0, 0, size - 1, size - 1], fill=INK)
    im.save(path)


def main():
    lock_res = os.path.join(ROOT, "lock", "base", "resources")
    home_res = os.path.join(ROOT, "home", "base", "resources")
    lock_art(os.path.join(lock_res, "lock_wallpaper_0.jpg"))
    lock_art(os.path.join(lock_res, "unlock_wallpaper_0.jpg"), circle_shift=42)
    home_art(os.path.join(home_res, "home_wallpaper_0.jpg"))
    orbit_ring_gif(os.path.join(lock_res, "orbit_ring.gif"))
    pulse_ring_gif(os.path.join(home_res, "pulse_ring.gif"))
    dot_png(os.path.join(home_res, "dot_ink.png"))

    for name in sorted(os.listdir(lock_res)) + sorted(os.listdir(home_res)):
        print(name)


if __name__ == "__main__":
    main()