# -*- coding: utf-8 -*-
"""S005 复古胶片：壁纸与动效层资源
- 锁屏/桌面共用同一胶片调色：暖琥珀、颗粒、暗角、顶部与底部胶片式压暗
- 颗粒层低分辨率量化 alpha，控制包体积；引擎放大后呈粗颗粒，更接近胶片
"""
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = r"D:\down\主题生成物\S005-复古胶片"
RAW = os.path.join(ROOT, "raw")
PROJ = os.path.join(ROOT, "project")

LOCK_SRC = os.path.join(RAW, "20261127_171150_524_aw_generated.png")
HOME_SRC = os.path.join(RAW, "20261127_171251_440_4R_generated.png")

W, H = 1440, 3120

lock_res = os.path.join(PROJ, "lock", "base", "resources")
home_res = os.path.join(PROJ, "home", "base", "resources")
prev = os.path.join(PROJ, "preview", "base")
for d in (lock_res, home_res, prev, os.path.join(prev, "detail")):
    os.makedirs(d, exist_ok=True)


def film_post(im, grain=1.0, vignette=0.42, warm=1.03, top_burn=0.0, bottom_burn=0.0):
    im = im.convert("RGB").resize((W, H), Image.LANCZOS)
    if warm != 1.0:
        r, g, b = im.split()
        r = r.point(lambda v: min(255, int(v * warm)))
        b = b.point(lambda v: max(0, int(v * (2 - warm) * 0.98)))
        im = Image.merge("RGB", (r, g, b))
    if grain > 0:
        noise = Image.effect_noise((W, H), 18).convert("L")
        noise = noise.point(lambda v: 128 + int((v - 128) * grain))
        noise_rgb = Image.merge("RGB", (noise, noise, noise))
        im = Image.blend(im, noise_rgb, grain * 0.16)
    if vignette > 0:
        mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).ellipse(
            [-W * 0.45, -H * 0.22, W * 1.45, H * 1.22], fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(W * 0.22))
        dark = Image.new("RGB", (W, H), (26, 22, 16))
        im = Image.composite(im, Image.blend(im, dark, vignette), mask)
    if top_burn > 0 or bottom_burn > 0:
        grad = Image.new("L", (1, H), 0)
        gp = grad.load()
        for y in range(H):
            t = y / (H - 1)
            a = 0.0
            if top_burn > 0 and t < 0.16:
                a = top_burn * (1 - t / 0.16) ** 1.2
            if bottom_burn > 0 and t > 0.80:
                a = max(a, bottom_burn * ((t - 0.80) / 0.20) ** 1.3)
            gp[0, y] = int(255 * a)
        grad = grad.resize((W, H))
        dark = Image.new("RGB", (W, H), (24, 20, 15))
        im = Image.composite(dark, im, grad)
    return im


lock = film_post(Image.open(LOCK_SRC), vignette=0.42, top_burn=0.24, bottom_burn=0.40)
home = film_post(Image.open(HOME_SRC), vignette=0.26, top_burn=0.10, bottom_burn=0.30)

lock.save(os.path.join(lock_res, "lock_wallpaper_0.jpg"), quality=92)
lock.save(os.path.join(lock_res, "unlock_wallpaper_0.jpg"), quality=90)
home.save(os.path.join(home_res, "home_wallpaper_0.jpg"), quality=92)
lock.save(os.path.join(prev, "cover.jpg"), quality=90)
home.save(os.path.join(ROOT, "wallpaper_home.jpg"), quality=92)
lock.save(os.path.join(ROOT, "wallpaper_lock.jpg"), quality=92)

# ---- 颗粒浮动层（低分辨率 + 量化 alpha，控制体积）----
GW, GH = 570, 1235
noise = np.asarray(Image.effect_noise((GW, GH), 52), dtype=np.int16)
alpha_levels = np.array([0, 0, 0, 0, 20, 36, 56], dtype=np.uint8)
idx = np.clip((noise - 34) // 20, 0, 6).astype(np.uint8)
alpha = alpha_levels[idx]
tone = (noise > 132).astype(np.uint8)
rgb = np.where(tone[..., None] == 1,
               np.array([255, 245, 224], dtype=np.uint8),
               np.array([36, 28, 18], dtype=np.uint8))
rgba = np.dstack([rgb, alpha]).astype(np.uint8)
grain_layer = Image.fromarray(rgba, "RGBA").filter(ImageFilter.GaussianBlur(0.4))
grain_layer.save(os.path.join(lock_res, "grain_layer.png"), optimize=True)

# ---- 漏光层：斜向橘红柔光 ----
leak = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ld = ImageDraw.Draw(leak)
for i in range(160):
    t = i / 160.0
    a = int(130 * (1 - abs(t - 0.5) * 2) ** 2)
    off = int(-W * 0.25 + t * W * 0.55)
    ld.line([(off, -220), (off + W * 0.5, H + 220)],
            fill=(255, 152, 86, a), width=int(W * 0.32 / 160) + 2)
leak = leak.filter(ImageFilter.GaussianBlur(W * 0.05))
leak.save(os.path.join(lock_res, "leak_glow.png"), optimize=True)

# ---- 显影遮罩（亮屏渐显）----
Image.new("RGB", (8, 8), (24, 20, 15)).save(os.path.join(lock_res, "veil.png"))

for name in ("lock_wallpaper_0.jpg", "unlock_wallpaper_0.jpg", "grain_layer.png",
             "leak_glow.png", "veil.png"):
    p = os.path.join(lock_res, name)
    print(f"{name:22s} {os.path.getsize(p) / 1024 / 1024:.2f} MB")

# ---- 日期时间区域对比度预检（对齐 quality_gate 取样框）----
gray = np.asarray(lock.convert("L"), dtype=float)


def box_mean(x, y, size, sw=1080):
    scale = W / sw
    half = size * 2.2
    x0, y0 = int((x - half) * scale), int(y * scale)
    x1, y1 = int((x + half) * scale), int((y + size * 1.4) * scale)
    return gray[max(0, y0):min(H, y1), max(0, x0):min(W, x1)].mean()


print("time bg mean", round(box_mean(540, 430, 176), 1))
print("date bg mean", round(box_mean(540, 700, 48), 1))
