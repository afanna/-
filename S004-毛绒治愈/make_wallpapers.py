import os
from PIL import Image, ImageOps

BASE = r"D:\down\主题生成物\S004-毛绒治愈"
LOCK_SRC = os.path.join(BASE, r"assets\gen\lock_src.jpg\20261127_171026_398_Si_generated.png")
HOME_SRC = os.path.join(BASE, r"assets\gen\home_src3\20261127_172257_900_jn_generated.png")
W, H = 1440, 3120


def fit(path):
    im = Image.open(path).convert("RGB")
    return ImageOps.fit(im, (W, H), method=Image.LANCZOS, centering=(0.5, 0.5))


def save(im, rel, quality=94):
    p = os.path.join(BASE, rel.replace("/", os.sep))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    im.save(p, quality=quality)
    print(p, im.size, os.path.getsize(p))


lock = fit(LOCK_SRC)
save(lock, "lock/base/resources/lock_wallpaper_0.jpg")
save(lock, "lock/base/resources/unlock_wallpaper_0.jpg")
save(lock, "preview/base/cover.jpg")
save(lock, "work/wallpaper.png")

home = fit(HOME_SRC)
save(home, "home/base/resources/home_wallpaper_0.jpg")
save(home, "work/home_wallpaper.png")
