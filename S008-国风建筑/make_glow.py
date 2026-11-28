import os, math
from PIL import Image

BASE = r"D:\down\主题生成物\S008-国风建筑"
OUT = os.path.join(BASE, "lock", "base", "resources")
os.makedirs(OUT, exist_ok=True)


def hband(w, h, color=(255, 216, 130), peak=200, feather=0.55):
    """横向柔和光带：水平方向近乎均匀，竖直方向高斯衰减。"""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    cy = (h - 1) / 2
    sigma = h * feather / 2
    for y in range(h):
        dy = (y - cy) / sigma
        v = math.exp(-dy * dy)
        for x in range(w):
            px[x, y] = (color[0], color[1], color[2], int(peak * v))
    return im


def radial(size, color=(255, 220, 150), peak=170):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = im.load()
    c = (size - 1) / 2
    for y in range(size):
        for x in range(size):
            d = math.hypot(x - c, y - c) / c
            v = max(0.0, 1.0 - d) ** 2.2
            px[x, y] = (color[0], color[1], color[2], int(peak * v))
    return im


hband(540, 130).save(os.path.join(OUT, "eave_glow.png"))
radial(300).save(os.path.join(OUT, "halo_0.png"))
radial(220, peak=140).save(os.path.join(OUT, "halo_1.png"))
for f in ("eave_glow.png", "halo_0.png", "halo_1.png"):
    p = os.path.join(OUT, f)
    print(f, Image.open(p).size, os.path.getsize(p))
