# -*- coding: utf-8 -*-
"""S028 独立插画·森林：壁纸裁切 + 动态分层资源生成。

虚拟坐标系：screenWidth=720，虚拟高 1560；落盘 SCALE=2 -> 1440×3120。
"""
import glob
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
W, H = 1440, 3120
VW, VH = 720, 1560


def newest(folder):
    files = sorted(glob.glob(os.path.join(ASSETS, folder, "*")), key=os.path.getmtime)
    if not files:
        raise SystemExit("缺少生成图：" + folder)
    return files[-1]


def grade(im):
    """统一色阶：压暗林地、抬高雾绿中间调、轻微暖化高光。"""
    a = np.asarray(im.convert("RGB")).astype(np.float32) / 255.0
    a = np.clip((a - 0.5) * 1.08 + 0.5, 0, 1)
    a[..., 0] *= 1.02
    a[..., 2] *= 0.99
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def wallpaper(src, dst):
    im = Image.open(src).convert("RGB")
    target = W / H
    w, h = im.size
    if w / h > target:
        nw = int(h * target)
        im = im.crop(((w - nw) // 2, 0, (w + nw) // 2, h))
    else:
        nh = int(w / target)
        top = int((h - nh) * 0.42)
        im = im.crop((0, top, w, top + nh))
    im = im.resize((W, H), Image.LANCZOS)
    grade(im).save(dst, quality=94, subsampling=0)
    return dst


def seamless_fog(w=2160, h=900, scale=28, blur=26, seed=7):
    """横向无缝的柔雾纹理（白雾，带 alpha）。"""
    rng = np.random.default_rng(seed)
    low = rng.random((max(2, h // scale), max(2, w // scale))).astype(np.float32)
    small = Image.fromarray((low * 255).astype(np.uint8), "L").resize((w, h), Image.BICUBIC)
    tile = Image.new("L", (w * 3, h))
    for i in range(3):
        tile.paste(small, (i * w, 0))
    tile = tile.filter(ImageFilter.GaussianBlur(blur))
    tile = tile.crop((w, 0, w * 2, h))
    arr = np.asarray(tile).astype(np.float32)
    arr = (arr - arr.min()) / max(1.0, arr.max() - arr.min())
    arr = np.clip((arr - 0.25) / 0.75, 0, 1) ** 1.3
    alpha = (arr * 190).astype(np.uint8)
    rgb = np.zeros((h, w, 3), np.uint8)
    rgb[..., 0] = 236
    rgb[..., 1] = 245
    rgb[..., 2] = 232
    out = Image.fromarray(np.dstack([rgb, alpha]), "RGBA")
    return out


def fog_band(path, w, h, alpha_scale=1.0, seed=7, blur=26, scale=28):
    im = seamless_fog(w=w, h=h, scale=scale, blur=blur, seed=seed)
    a = np.asarray(im.getchannel("A")).astype(np.float32) * alpha_scale
    im.putalpha(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    im.save(path)


def firefly(path, size=64, color=(255, 233, 168)):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = im.load()
    c = size / 2.0
    for y in range(size):
        for x in range(size):
            d = math.hypot(x + 0.5 - c, y + 0.5 - c) / (size / 2.0)
            if d >= 1:
                continue
            v = (1 - d) ** 2.2
            px[x, y] = (color[0], color[1], color[2], int(255 * v))
    im.save(path)


def leaf(path, w=110, h=150, color=(122, 156, 92), vein=(88, 118, 66)):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(w / 2, 4)]
    for i in range(1, 24):
        t = i / 24.0
        y = 4 + t * (h - 8)
        half = math.sin(math.pi * t) ** 0.75 * (w / 2 - 6)
        pts.append((w / 2 + half, y))
    for i in range(23, 0, -1):
        t = i / 24.0
        y = 4 + t * (h - 8)
        half = math.sin(math.pi * t) ** 0.75 * (w / 2 - 6)
        pts.append((w / 2 - half, y))
    d.polygon(pts, fill=color + (255,))
    d.line([(w / 2, 8), (w / 2, h - 12)], fill=vein + (255,), width=3)
    for i in range(1, 6):
        t = i / 6.0
        y = 8 + t * (h - 24)
        half = math.sin(math.pi * t) ** 0.75 * (w / 2 - 12)
        d.line([(w / 2, y), (w / 2 + half * 0.85, y + 10)], fill=vein + (200,), width=2)
        d.line([(w / 2, y), (w / 2 - half * 0.85, y + 10)], fill=vein + (200,), width=2)
    im = im.filter(ImageFilter.SMOOTH)
    im.save(path)


def beam(path, w=900, h=1600):
    """左上斜射光带：柔白暖光，两端渐隐。"""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    arr = np.zeros((h, w, 4), np.uint8)
    xs = np.arange(w)[None, :]
    ys = np.arange(h)[:, None]
    center = w * 0.5 + (ys - h * 0.5) * 0.55
    width = w * 0.16
    prof = np.exp(-((xs - center) ** 2) / (2 * width ** 2))
    fall = np.clip(1.0 - ys / float(h), 0, 1) ** 1.5
    arr[..., 0] = 255
    arr[..., 1] = 240
    arr[..., 2] = 200
    arr[..., 3] = np.clip(prof * fall * 120, 0, 255).astype(np.uint8)
    im = Image.fromarray(arr, "RGBA").filter(ImageFilter.GaussianBlur(18))
    im.save(path)


def light_spot(path, size=520, color=(255, 238, 196)):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    arr = np.zeros((size, size, 4), np.uint8)
    xs = np.arange(size)[None, :] - size / 2
    ys = np.arange(size)[:, None] - size / 2
    d = np.sqrt(xs ** 2 + ys ** 2) / (size / 2)
    arr[..., 0], arr[..., 1], arr[..., 2] = color
    arr[..., 3] = np.clip((np.clip(1 - d, 0, 1) ** 2.0) * 150, 0, 255).astype(np.uint8)
    Image.fromarray(arr, "RGBA").filter(ImageFilter.GaussianBlur(6)).save(path)


def main():
    lock_res = os.path.join(ROOT, "lock", "base", "resources")
    home_res = os.path.join(ROOT, "home", "base", "resources")
    for d in (lock_res, home_res, os.path.join(ROOT, "static"), os.path.join(ROOT, "motion")):
        os.makedirs(d, exist_ok=True)

    lock_src = newest("gen_lock2")
    home_src = newest("gen_home2")
    wallpaper(lock_src, os.path.join(lock_res, "lock_wallpaper_0.jpg"))
    wallpaper(lock_src, os.path.join(lock_res, "unlock_wallpaper_0.jpg"))
    wallpaper(home_src, os.path.join(home_res, "home_wallpaper_0.jpg"))
    wallpaper(lock_src, os.path.join(ROOT, "static", "锁屏_森林晨雾.png"))
    wallpaper(home_src, os.path.join(ROOT, "static", "桌面_林间天光.png"))

    fog_band(os.path.join(lock_res, "fog_far.png"), 2160, 760, 0.95, seed=11, blur=30)
    fog_band(os.path.join(lock_res, "fog_mid.png"), 2160, 620, 0.85, seed=23, blur=22)
    fog_band(os.path.join(lock_res, "fog_near.png"), 2160, 480, 0.75, seed=37, blur=16)
    firefly(os.path.join(lock_res, "firefly.png"))
    beam(os.path.join(lock_res, "beam.png"))

    fog_band(os.path.join(home_res, "fog_ground.png"), 2160, 520, 0.7, seed=41, blur=20)
    leaf(os.path.join(home_res, "leaf_a.png"), 110, 150, (128, 162, 96), (92, 122, 70))
    leaf(os.path.join(home_res, "leaf_b.png"), 92, 128, (168, 142, 78), (124, 100, 52))
    light_spot(os.path.join(home_res, "spot.png"))

    for name in sorted(os.listdir(lock_res)) + sorted(os.listdir(home_res)):
        print(name)


if __name__ == "__main__":
    main()
