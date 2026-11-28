import os
from PIL import Image, ImageEnhance, ImageDraw, ImageFilter
import random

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


def film_post(im, grain=0.0, vignette=0.0, warm=1.0):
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
        im = Image.blend(im, noise_rgb, grain * 0.18)
    if vignette > 0:
        mask = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(mask)
        d.ellipse([-W * 0.45, -H * 0.22, W * 1.45, H * 1.22], fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(W * 0.22))
        dark = Image.new("RGB", (W, H), (26, 22, 16))
        im = Image.composite(im, Image.blend(im, dark, vignette), mask)
    return im


lock = film_post(Image.open(LOCK_SRC), grain=1.0, vignette=0.42, warm=1.03)
home = film_post(Image.open(HOME_SRC), grain=1.0, vignette=0.30, warm=1.03)

lock.save(os.path.join(lock_res, "lock_wallpaper_0.jpg"), quality=92)
lock.save(os.path.join(lock_res, "unlock_wallpaper_0.jpg"), quality=90)
home.save(os.path.join(home_res, "home_wallpaper_0.jpg"), quality=92)
lock.save(os.path.join(prev, "cover.jpg"), quality=90)

# 桌面纯壁纸（用于总图第 1 列）
home.save(os.path.join(ROOT, "wallpaper_home.jpg"), quality=92)

# ---- 常驻颗粒浮动层：半透明颗粒贴图（比屏幕略大，便于位移循环）----
GW, GH = int(W * 1.16), int(H * 1.16)
grain_layer = Image.new("RGBA", (GW, GH), (0, 0, 0, 0))
gp = grain_layer.load()
random.seed(1997)
for y in range(GH):
    for x in range(GW):
        v = random.randint(0, 255)
        if v > 246:
            gp[x, y] = (255, 246, 226, 42)
        elif v < 12:
            gp[x, y] = (30, 24, 16, 46)
grain_layer = grain_layer.filter(ImageFilter.GaussianBlur(0.6))
grain_layer.save(os.path.join(lock_res, "grain_layer.png"), optimize=True)

# ---- 漏光扫过层：斜向橘红柔光条，透明底 ----
LW, LH = W, H
leak = Image.new("RGBA", (LW, LH), (0, 0, 0, 0))
ld = ImageDraw.Draw(leak)
for i in range(160):
    t = i / 160.0
    a = int(120 * (1 - abs(t - 0.5) * 2) ** 2)
    off = int(-LW * 0.25 + t * LW * 0.5)
    ld.line([(off, -200), (off + LW * 0.55, LH + 200)],
            fill=(255, 150, 84, a), width=int(LW * 0.30 / 160) + 2)
leak = leak.filter(ImageFilter.GaussianBlur(LW * 0.055))
leak.save(os.path.join(lock_res, "leak_glow.png"), optimize=True)

# ---- 日期戳装饰（'97 8 16 风格）用小图不需要，用 Text 实现 ----
print("lock", Image.open(os.path.join(lock_res, "lock_wallpaper_0.jpg")).size)
print("home", Image.open(os.path.join(home_res, "home_wallpaper_0.jpg")).size)
print("grain", grain_layer.size, "leak", leak.size)
