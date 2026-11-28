# -*- coding: utf-8 -*-
"""S005 复古胶片 v3：壁纸压暗、颗粒层瘦身、漏光层与显影遮罩
- 锁屏上部烘焙柔和 scrim，保证日期时间与背景明暗拉开（对齐 quality_gate L07 取样框）
- 颗粒层降分辨率 + 量化 alpha，控制包体积
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = r"D:\down\主题生成物\S005-复古胶片"
RAW = os.path.join(ROOT, "raw")
PROJ = os.path.join(ROOT, "project")
LOCK_SRC = os.path.join(RAW, "20261127_171150_524_aw_generated.png")
HOME_SRC = os.path.join(RAW, "20261127_171251_440_4R_generated.png")

W, H = 1440, 3120
SW, SH = 1080, 2340
SCALE = W / SW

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
            if top_burn > 0 and t < 0.30:
                a = top_burn * (1 - t / 0.30) ** 1.1
            if bottom_burn > 0 and t > 0.80:
                a = max(a, bottom_burn * ((t - 0.80) / 0.20) ** 1.3)
            gp[0, y] = int(255 * a)
        grad = grad.resize((W, H))
        dark = Image.new("RGB", (W, H), (22, 18, 13))
        im = Image.composite(dark, im, grad)
    return im


lock = film_post(Image.open(LOCK_SRC), vignette=0.42, top_burn=0.34, bottom_burn=0.40)
home = film_post(Image.open(HOME_SRC), vignette=0.26, top_burn=0.10, bottom_burn=0.30)


def box_mean(im, x, y, size):
    gray = np.asarray(im.convert("L"), dtype=float)
    half = size * 2.2
    x0, y0 = int((x - half) * SCALE), int(y * SCALE)
    x1, y1 = int((x + half) * SCALE), int((y + size * 1.4) * SCALE)
    return gray[max(0, y0):min(H, y1), max(0, x0):min(W, x1)].mean()


def clock_scrim(im, strength):
    """在日期时间所在的画面上部烘焙一块柔和暗斑，像旧照片上的柔光压暗。"""
    xs = (np.arange(W) - 540 * SCALE) / (W * 0.62)
    ys = (np.arange(H) - 700 * SCALE) / (H * 0.22)
    g = np.exp(-(xs[None, :] ** 2 + ys[:, None] ** 2) * 2.2)
    a = np.clip(g * strength, 0, 1)
    arr = np.zeros((H, W, 4), dtype=np.uint8)
    arr[..., 0], arr[..., 1], arr[..., 2] = 24, 19, 14
    arr[..., 3] = (a * 255).astype(np.uint8)
    layer = Image.fromarray(arr, "RGBA").filter(ImageFilter.GaussianBlur(W * 0.02))
    return Image.alpha_composite(im.convert("RGBA"), layer).convert("RGB")


chosen = None
for s in np.arange(0.55, 0.96, 0.05):
    cand = clock_scrim(lock, float(s))
    t, d = box_mean(cand, 540, 520, 168), box_mean(cand, 540, 760, 46)
    print(f"scrim={s:.2f} time={t:.1f} date={d:.1f}")
    if t < 64 and d < 64:
        chosen = (float(s), cand)
        break
if chosen is None:
    raise SystemExit("clock scrim 无法达到对比度要求")
print("chosen scrim", chosen[0])
lock = chosen[1]

lock.save(os.path.join(lock_res, "lock_wallpaper_0.jpg"), quality=92)
lock.save(os.path.join(lock_res, "unlock_wallpaper_0.jpg"), quality=90)
home.save(os.path.join(home_res, "home_wallpaper_0.jpg"), quality=92)
lock.save(os.path.join(prev, "cover.jpg"), quality=90)
lock.save(os.path.join(ROOT, "wallpaper_lock.jpg"), quality=92)
home.save(os.path.join(ROOT, "wallpaper_home.jpg"), quality=92)

# ---- 颗粒浮动层：低分辨率 + 量化 alpha ----
GW, GH = 380, 823
noise = np.asarray(Image.effect_noise((GW, GH), 52), dtype=np.int16)
alpha_levels = np.array([0, 0, 0, 0, 22, 40, 62], dtype=np.uint8)
idx = np.clip((noise - 34) // 20, 0, 6).astype(np.uint8)
alpha = alpha_levels[idx]
tone = (noise > 132).astype(np.uint8)
rgb = np.where(tone[..., None] == 1,
               np.array([255, 245, 224], dtype=np.uint8),
               np.array([34, 26, 17], dtype=np.uint8))
rgba = np.dstack([rgb, alpha]).astype(np.uint8)
grain_layer = Image.fromarray(rgba, "RGBA")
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
