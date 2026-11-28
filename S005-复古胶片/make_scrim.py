# -*- coding: utf-8 -*-
"""生成锁屏顶部柔光暗化遮罩（scrim），并校验日期时间区域对比度。"""
import os

import numpy as np
from PIL import Image, ImageFilter

ROOT = r"D:\down\主题生成物\S005-复古胶片"
PROJ = os.path.join(ROOT, "project")
LOCK_RES = os.path.join(PROJ, "lock", "base", "resources")
W, H = 1440, 3120

lock_path = os.path.join(LOCK_RES, "lock_wallpaper_0.jpg")
lock = Image.open(lock_path).convert("RGB")


def build_scrim(strength=0.62, top_end=0.52):
    ys = np.arange(H) / (H - 1)
    a = np.zeros(H, dtype=float)
    band = ys < top_end
    a[band] = strength * (1 - ys[band] / top_end) ** 1.15
    # 底部轻压暗，让快捷工具图标区更沉
    low = ys > 0.80
    a[low] = np.maximum(a[low], 0.30 * ((ys[low] - 0.80) / 0.20) ** 1.4)
    xs = np.abs(np.arange(W) / (W - 1) - 0.5) * 2
    horiz = 1 - 0.35 * xs ** 2.2
    alpha = np.clip(a[:, None] * horiz[None, :], 0, 1)
    arr = np.zeros((H, W, 4), dtype=np.uint8)
    arr[..., 0], arr[..., 1], arr[..., 2] = 26, 21, 16
    arr[..., 3] = (alpha * 255).astype(np.uint8)
    im = Image.fromarray(arr, "RGBA").filter(ImageFilter.GaussianBlur(26))
    return im


def measure(bg):
    gray = np.asarray(bg.convert("L"), dtype=float)

    def box_mean(x, y, size, sw=1080):
        scale = W / sw
        half = size * 2.2
        x0, y0 = int((x - half) * scale), int(y * scale)
        x1, y1 = int((x + half) * scale), int((y + size * 1.4) * scale)
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(W, x1), min(H, y1)
        return gray[y0:y1, x0:x1].mean()

    return box_mean(540, 620, 176), box_mean(540, 840, 46)


best = None
for strength in np.arange(0.45, 0.95, 0.05):
    scrim = build_scrim(float(strength))
    comp = Image.alpha_composite(lock.convert("RGBA"), scrim).convert("RGB")
    t, d = measure(comp)
    print(f"strength={strength:.2f} time={t:.1f} date={d:.1f}")
    if t < 66 and d < 66:
        best = (float(strength), scrim)
        break

if best is None:
    raise SystemExit("无法通过 scrim 达到对比度要求")

strength, scrim = best
scrim.save(os.path.join(LOCK_RES, "scrim.png"), optimize=True)
print("chosen strength", strength, "scrim bytes", os.path.getsize(os.path.join(LOCK_RES, "scrim.png")))
