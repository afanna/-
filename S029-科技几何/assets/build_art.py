# -*- coding: utf-8 -*-
"""S029 科技几何：静态壁纸与动态资源生成。

坐标写在 720 虚拟宽度坐标系（screenWidth=720，虚拟高 1560），
落盘统一乘 SCALE=2，得到 1440×3120 的直板机壁纸资源。
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1440, 3120
SCALE = 2
VW, VH = 720, 1560

DEEP = (5, 8, 15, 255)
GRID = (18, 30, 52, 255)
CYAN = (60, 240, 212, 255)
PURPLE = (110, 124, 255, 255)
WHITE = (232, 255, 251, 255)


def px(v):
    return int(round(v * SCALE))


def canvas():
    im = Image.new("RGBA", (W, H), DEEP)
    d = ImageDraw.Draw(im)
    step = 48
    for x in range(0, VW + 1, step):
        d.line([(px(x), 0), (px(x), H)], fill=GRID, width=1)
    for y in range(0, VH + 1, step):
        d.line([(0, px(y)), (W, px(y))], fill=GRID, width=1)
    return im


def glow(im, cx, cy, r, color, alpha=90, blur=90):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    c = (color[0], color[1], color[2], alpha)
    ld.ellipse([px(cx - r), px(cy - r), px(cx + r), px(cy + r)], fill=c)
    layer = layer.filter(ImageFilter.GaussianBlur(px(blur / SCALE * 2)))
    im.alpha_composite(layer)


def ring(d, cx, cy, r, color, width=2.0):
    d.ellipse([px(cx - r), px(cy - r), px(cx + r), px(cy + r)],
              outline=color, width=max(1, px(width)))


def hline(d, x1, x2, y, color, width=1.5):
    a, b = min(x1, x2), max(x1, x2)
    d.rectangle([px(a), px(y - width / 2), px(b), px(y + width / 2)], fill=color)


def vline(d, x, y1, y2, color, width=1.5):
    a, b = min(y1, y2), max(y1, y2)
    d.rectangle([px(x - width / 2), px(a), px(x + width / 2), px(b)], fill=color)


def square(d, cx, cy, size, color):
    h = size / 2
    d.rectangle([px(cx - h), px(cy - h), px(cx + h), px(cy + h)], fill=color)


def hexagon_points(cx, cy, r, rot=0.0):
    return [(cx + r * math.cos(math.radians(60 * i - 90 + rot)),
             cy + r * math.sin(math.radians(60 * i - 90 + rot))) for i in range(6)]


def hexagon(d, cx, cy, r, color, width=2.0):
    pts = [(px(x), px(y)) for x, y in hexagon_points(cx, cy, r)]
    d.line(pts + [pts[0]], fill=color, width=max(1, px(width)), joint="curve")


def triangle(d, cx, cy, r, color, width=2.0, rot=-90):
    pts = [(px(cx + r * math.cos(math.radians(120 * i + rot))),
            px(cy + r * math.sin(math.radians(120 * i + rot)))) for i in range(3)]
    d.line(pts + [pts[0]], fill=color, width=max(1, px(width)), joint="curve")


def corner_brackets(d, inset, arm, color, width=2.0):
    for sx, sy, dx, dy in ((1, 1, 1, 1), (-1, 1, -1, 1), (1, -1, 1, -1), (-1, -1, -1, -1)):
        x = inset if dx > 0 else VW - inset
        y = inset if dy > 0 else VH - inset
        hline(d, x, x + dx * arm, y, color, width)
        vline(d, x, y, y + dy * arm, color, width)


# ---------------- 锁屏 ----------------
RCX, RCY = 468, 420


def lock_art(path, shift=0.0):
    im = canvas()
    d = ImageDraw.Draw(im)
    cy = RCY + shift
    glow(im, RCX, cy, 260, CYAN, alpha=70, blur=120)
    ring(d, RCX, cy, 190, (60, 240, 212, 110), 2.0)
    hexagon(d, RCX, cy, 96, CYAN, 2.4)
    triangle(d, RCX, cy, 42, PURPLE, 2.0)
    square(d, RCX, cy, 9, WHITE)

    hline(d, 52, 668, 620, (60, 240, 212, 120), 1.2)
    square(d, 52, 620, 10, CYAN)
    vline(d, 668, 620, 780, (60, 240, 212, 90), 1.2)

    hline(d, 56, 300, 1330, (60, 240, 212, 150), 1.4)
    for i in range(3):
        square(d, 66 + i * 20, 1330, 8, CYAN)
    triangle(d, 596, 1276, 46, CYAN, 2.0)
    corner_brackets(d, 26, 34, (60, 240, 212, 110), 1.6)
    im.convert("RGB").save(path, quality=94, subsampling=0)


# ---------------- 桌面 ----------------
def home_art(path):
    im = canvas()
    d = ImageDraw.Draw(im)
    glow(im, 700, 1150, 290, PURPLE, alpha=48, blur=140)
    glow(im, 180, 320, 190, CYAN, alpha=44, blur=110)
    ring(d, 180, 320, 150, (60, 240, 212, 150), 1.8)
    hexagon(d, 700, 1150, 210, (60, 240, 212, 105), 1.8)
    hline(d, 96, 420, 1244, (60, 240, 212, 140), 1.4)
    for i in range(3):
        square(d, 108 + i * 24, 1244, 8, CYAN)
    vline(d, 96, 1244, 1330, (60, 240, 212, 90), 1.2)
    triangle(d, 520, 1332, 40, PURPLE, 1.8)
    corner_brackets(d, 26, 30, (60, 240, 212, 90), 1.4)
    im.convert("RGB").save(path, quality=94, subsampling=0)


# ---------------- 动态资源 ----------------
# GIF 用固定调色板：索引 0 透明、1 科技青、2 白青，避免自适应量化把青色压成杂色。
GIF_PALETTE = [0, 0, 0, 60, 240, 212, 232, 255, 251] + [0, 0, 0] * 253
IDX_CYAN, IDX_WHITE = 1, 2


def _save_gif(path, frames, duration):
    out = []
    for frame in frames:
        p = frame.convert("P")
        p.putpalette(GIF_PALETTE)
        out.append(p)
    out[0].save(path, save_all=True, append_images=out[1:], duration=duration,
                loop=0, disposal=2, transparency=0, optimize=True)


def _arc_index(d, box, start, end, index, width):
    d.arc(box, start=start, end=end, fill=index, width=width)


def orbit_ring_gif(path, size=1000, frames=30):
    """实心内环 + 虚线外环（长短呼吸）+ 三个轨道方点；DSL 里整体慢速自转。"""
    center = size / 2
    frames_im = []
    r_in = center * (190 / 250)
    r_out = center * (236 / 250)
    box_in = [center - r_in, center - r_in, center + r_in, center + r_in]
    box_out = [center - r_out, center - r_out, center + r_out, center + r_out]
    for f in range(frames):
        pulse = (math.sin(2 * math.pi * f / frames) + 1) / 2
        dash_deg = 2.6 + 4.4 * pulse
        im = Image.new("L", (size, size), 0)
        d = ImageDraw.Draw(im)
        d.ellipse(box_in, outline=IDX_CYAN, width=5)
        seg = 36
        step = 360.0 / seg
        for i in range(seg):
            start = i * step
            d.arc(box_out, start=start, end=start + dash_deg, fill=IDX_CYAN, width=5)
        for i in range(3):
            a = math.radians(i * 120 - 90)
            nx = center + r_out * math.cos(a)
            ny = center + r_out * math.sin(a)
            d.rectangle([nx - 9, ny - 9, nx + 9, ny + 9], fill=IDX_WHITE)
        frames_im.append(im)
    _save_gif(path, frames_im, 100)


def core_glow_gif(path, size=520, frames=28):
    """环心六边形外的呼吸光环，半径轻微起伏。"""
    center = size / 2
    frames_im = []
    for f in range(frames):
        t = (math.sin(2 * math.pi * f / frames) + 1) / 2
        im = Image.new("L", (size, size), 0)
        d = ImageDraw.Draw(im)
        r = center * (124 + 9 * t) / 250
        d.ellipse([center - r, center - r, center + r, center + r],
                  outline=IDX_CYAN, width=4)
        r2 = center * (140 + 6 * t) / 250
        d.ellipse([center - r2, center - r2, center + r2, center + r2],
                  outline=IDX_CYAN, width=2)
        frames_im.append(im)
    _save_gif(path, frames_im, 110)


def home_pulse_gif(path, size=420, frames=26):
    center = size / 2
    frames_im = []
    for f in range(frames):
        t = (math.sin(2 * math.pi * f / frames) + 1) / 2
        im = Image.new("L", (size, size), 0)
        d = ImageDraw.Draw(im)
        r = center * (0.86 + 0.06 * t)
        d.ellipse([center - r, center - r, center + r, center + r],
                  outline=IDX_CYAN, width=5)
        r2 = center * (0.94 + 0.04 * t)
        d.ellipse([center - r2, center - r2, center + r2, center + r2],
                  outline=IDX_CYAN, width=2)
        frames_im.append(im)
    _save_gif(path, frames_im, 120)


def hex_outline_png(path, size=560):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = size / 2
    r = c - 10
    pts = [(c + r * math.cos(math.radians(60 * i - 90)),
            c + r * math.sin(math.radians(60 * i - 90))) for i in range(6)]
    d.line(pts + [pts[0]], fill=(60, 240, 212, 190), width=4, joint="curve")
    ri = r * 0.62
    pts2 = [(c + ri * math.cos(math.radians(60 * i - 90)),
             c + ri * math.sin(math.radians(60 * i - 90))) for i in range(6)]
    d.line(pts2 + [pts2[0]], fill=(110, 124, 255, 150), width=3, joint="curve")
    im.save(path)


def dot_png(path, size=48, color=CYAN):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(im).rectangle([2, 2, size - 3, size - 3], fill=color)
    im.save(path)


def main():
    lock_res = os.path.join(ROOT, "lock", "base", "resources")
    home_res = os.path.join(ROOT, "home", "base", "resources")
    lock_art(os.path.join(lock_res, "lock_wallpaper_0.jpg"))
    lock_art(os.path.join(lock_res, "unlock_wallpaper_0.jpg"), shift=46)
    home_art(os.path.join(home_res, "home_wallpaper_0.jpg"))
    orbit_ring_gif(os.path.join(lock_res, "orbit_ring.gif"))
    core_glow_gif(os.path.join(lock_res, "core_glow.gif"))
    home_pulse_gif(os.path.join(home_res, "home_pulse.gif"))
    hex_outline_png(os.path.join(home_res, "hex_outline.png"))
    dot_png(os.path.join(home_res, "dot_cyan.png"))
    for name in sorted(os.listdir(lock_res)) + sorted(os.listdir(home_res)):
        print(name)


if __name__ == "__main__":
    main()
