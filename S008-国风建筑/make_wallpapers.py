import os, glob
from PIL import Image, ImageOps, ImageDraw, ImageFilter, ImageEnhance

BASE = r"D:\down\主题生成物\S008-国风建筑"
W, H = 1440, 3120


def newest(prefix):
    files = sorted(glob.glob(os.path.join(BASE, "assets", "gen", prefix, "*.jpg")))
    return files[-1]


def fit(path, centering=(0.5, 0.5)):
    im = Image.open(path).convert("RGB")
    return ImageOps.fit(im, (W, H), method=Image.LANCZOS, centering=centering)


def vignette(im, strength=0.35):
    w, h = im.size
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    d.ellipse([-int(w * 0.30), -int(h * 0.10), int(w * 1.30), int(h * 1.10)], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(220))
    dark = ImageEnhance.Brightness(im).enhance(1.0 - strength)
    return Image.composite(im, dark, mask)


def warm(im, factor=1.05, contrast=1.04):
    im = ImageEnhance.Color(im).enhance(factor)
    return ImageEnhance.Contrast(im).enhance(contrast)


def top_shade(im, ratio=0.36, strength=0.30):
    """顶部压暗，给日期时间留出对比区。"""
    w, h = im.size
    ov = Image.new("RGB", (w, h), (0, 0, 0))
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    md.rectangle([0, 0, w, int(h * ratio)], fill=int(255 * strength))
    mask = mask.filter(ImageFilter.GaussianBlur(160))
    return Image.composite(ov, im, mask)


def save(im, rel, quality=95):
    p = os.path.join(BASE, rel.replace("/", os.sep))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    im.save(p, quality=quality, subsampling=1)
    print(rel, im.size, os.path.getsize(p))


lock = warm(top_shade(vignette(fit(newest("lock_raw2.png"), (0.5, 0.42))), 0.34, 0.34), 1.08, 1.05)
save(lock, "lock/base/resources/lock_wallpaper_0.jpg")
save(lock, "lock/base/resources/unlock_wallpaper_0.jpg")
save(lock, "preview/base/cover.jpg")

home = warm(top_shade(vignette(fit(newest("home_raw2.png"), (0.5, 0.5))), 0.26, 0.22), 1.04, 0.98)
home = ImageEnhance.Brightness(home).enhance(0.90)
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
