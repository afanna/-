import os
from PIL import Image, ImageOps, ImageDraw, ImageFilter

BASE = r"D:\down\主题生成物\S003-赛博朋克"
LOCK_SRC = BASE + r"\assets\gen\20261127_171312_904_H4_generated.jpg"
HOME_SRC = BASE + r"\assets\gen\20261127_171403_993_Kf_generated.jpg"
W, H = 1440, 3120


def fit(path):
    im = Image.open(path).convert("RGB")
    return ImageOps.fit(im, (W, H), method=Image.LANCZOS, centering=(0.5, 0.5))


def night_haze(im, strength=0.6):
    """暗部补极淡青蓝/洋红夜空雾气，避免大片纯黑发闷；仍保持图标可读。"""
    w, h = im.size
    glow = Image.new("RGB", (w, h), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-int(w * 0.5), -int(h * 0.24), int(w * 1.5), int(h * 0.44)], fill=(10, 42, 58))
    gd.ellipse([int(w * 0.18), int(h * 0.08), int(w * 1.35), int(h * 0.54)], fill=(36, 8, 32))
    glow = glow.filter(ImageFilter.GaussianBlur(120))

    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    md.rectangle([0, 0, w, int(h * 0.56)], fill=int(255 * strength))
    mask = mask.filter(ImageFilter.GaussianBlur(70))

    out = Image.composite(glow, im, mask)
    return Image.blend(im, out, 0.85)


def save(im, rel, quality=94):
    p = os.path.join(BASE, rel.replace("/", os.sep))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    im.save(p, quality=quality)
    print(p, im.size, os.path.getsize(p))


lock = fit(LOCK_SRC)
save(lock, "lock/base/resources/lock_wallpaper_0.jpg")
save(lock, "lock/base/resources/unlock_wallpaper_0.jpg")
save(lock, "preview/base/cover.jpg")

home = night_haze(fit(HOME_SRC))
save(home, "home/base/resources/home_wallpaper_0.jpg")


def report(im, label):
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
    print(label, "flat %.3f" % (best / h))
    for i in range(10):
        seg = rows[int(i * h / 10):int((i + 1) * h / 10)]
        print("   %2d%% mean %5.1f std %5.1f" % (i * 10, sum(s[0] for s in seg) / len(seg),
                                                  sum(s[1] for s in seg) / len(seg)))


report(lock, "LOCK")
report(home, "HOME")
