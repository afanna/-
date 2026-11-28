import os
from PIL import Image, ImageOps

BASE = r"D:\down\主题生成物\S002-中式水墨"
LOCK_SRC = BASE + r"\assets\gen\20261127_164831_632_uh_generated.jpg"
HOME_SRC = BASE + r"\assets\gen\20261127_164853_141_zP_generated.jpg"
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

home = fit(HOME_SRC)
save(home, "home/base/resources/home_wallpaper_0.jpg")


def bands(im, label):
    g = im.convert("L").resize((160, 200))
    px = list(g.getdata())
    w, h = g.size
    rows = []
    for y in range(h):
        row = px[y * w:(y + 1) * w]
        m = sum(row) / w
        rows.append((m, (sum((v - m) ** 2 for v in row) / w) ** 0.5))
    best = run = 0
    for m, s in rows:
        if m < 10 and s < 3:
            run += 1
            best = max(best, run)
        else:
            run = 0
    print(label, "flat %.3f" % (best / h), "mean %.1f" % (sum(r[0] for r in rows) / h))
    for i in range(10):
        seg = rows[int(i * h / 10):int((i + 1) * h / 10)]
        print("   %2d%% mean %5.1f std %5.1f" % (i * 10, sum(s[0] for s in seg) / len(seg),
                                                  sum(s[1] for s in seg) / len(seg)))


bands(lock, "LOCK")
bands(home, "HOME")
