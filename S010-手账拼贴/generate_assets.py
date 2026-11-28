# -*- coding: utf-8 -*-
"""生成手账风纸张壁纸与贴纸素材（纯本地绘制，不调用生图）。"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageChops

random.seed(20261127)

ROOT = Path(__file__).resolve().parent
RES = ROOT / "lock" / "base" / "resources"
HOME_RES = ROOT / "home" / "base" / "resources"
for d in (RES, HOME_RES, ROOT / "preview" / "base"):
    d.mkdir(parents=True, exist_ok=True)

W, H = 1440, 3120
PAPER = (251, 246, 241)
RULE = (238, 222, 231)
MARGIN_LINE = (243, 197, 214)
PINK = (242, 167, 195)
PINK_DEEP = (217, 124, 154)
PURPLE = (176, 136, 217)
PURPLE_DEEP = (123, 78, 140)
CREAM = (253, 248, 243)


def paper_base(w=W, h=H, rule_gap=96, rule_alpha=255):
    base = Image.new("RGB", (w, h), PAPER)
    px = base.load()
    # 纸纤维细颗粒
    for _ in range(int(w * h / 90)):
        x = random.randrange(w)
        y = random.randrange(h)
        d = random.randint(-7, 5)
        r, g, b = px[x, y]
        px[x, y] = (max(0, min(255, r + d)), max(0, min(255, g + d)), max(0, min(255, b + d)))
    # 横向笔记线
    lines = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lines)
    y = 300
    while y < h:
        dl.line([(0, y), (w, y)], fill=RULE + (rule_alpha,), width=3)
        y += rule_gap
    # 左侧竖线
    dl.line([(150, 0), (150, h)], fill=MARGIN_LINE + (140,), width=3)
    base = Image.alpha_composite(base.convert("RGBA"), lines)

    # 柔和暖光渐变
    grad = Image.new("L", (1, h))
    for yy in range(h):
        grad.putpixel((0, yy), int(10 + 14 * (1 - yy / h)))
    warm = Image.new("RGBA", (w, h), (255, 244, 236, 0))
    warm.putalpha(grad.resize((w, h)))
    base = Image.alpha_composite(base, warm)

    # 纸页边缘内阴影
    edge = Image.new("L", (w, h), 0)
    de = ImageDraw.Draw(edge)
    de.rectangle([0, 0, w - 1, h - 1], outline=110, width=26)
    edge = edge.filter(ImageFilter.GaussianBlur(26))
    shade = Image.new("RGBA", (w, h), (214, 198, 190, 255))
    shade.putalpha(edge)
    base = Image.alpha_composite(base, shade)
    return base.convert("RGB")


def torn_edge_polygon(w, h, teeth=14, depth=16):
    pts = [(0, 0), (w, 0)]
    for i in range(teeth):
        x = w - (w / teeth) * i
        pts.append((x, h - random.randint(0, depth)))
        pts.append((x - w / teeth / 2, h - random.randint(depth // 2, depth)))
    pts.append((0, h - random.randint(0, depth)))
    return pts


def sticker_shadow(im, blur=10, offset=(0, 6), alpha=52):
    pad = blur * 3
    canvas = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    shadow = Image.new("RGBA", im.size, (120, 96, 104, alpha))
    shadow.putalpha(ImageChops.multiply(im.getchannel("A"), Image.new("L", im.size, alpha)))
    canvas.paste(shadow, (pad + offset[0], pad + offset[1]), shadow)
    canvas = canvas.filter(ImageFilter.GaussianBlur(blur))
    canvas.paste(im, (pad, pad), im)
    return canvas


def save(im, path, shadow=True):
    out = sticker_shadow(im) if shadow else im
    out.save(path)


def washi_tape(w, h):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, h], fill=(247, 201, 217, 205))
    for i in range(0, w, 46):
        d.polygon([(i, h), (i + 22, h), (i + 22 + h, 0), (i + h, 0)],
                  fill=(201, 167, 232, 120))
    # 撕边
    for x in range(0, w, 9):
        d.rectangle([x, 0, x + 5, random.randint(3, 11)], fill=(0, 0, 0, 0))
        d.rectangle([x, h - random.randint(3, 11), x + 5, h], fill=(0, 0, 0, 0))
    # 极细纹理
    for _ in range(int(w * h / 700)):
        x, y = random.randrange(w), random.randrange(h)
        d.point((x, y), fill=(255, 255, 255, 70))
    return im


def note_card(w, h):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon(torn_edge_polygon(w, h, 16, 18), fill=CREAM + (255,))
    d.line([(10, 8), (w - 10, 8)], fill=(232, 214, 220, 255), width=3)
    # 便签上的手账横线
    y = 78
    while y < h - 40:
        d.line([(34, y), (w - 34, y)], fill=(240, 224, 231, 255), width=3)
        y += 62
    # 顶部小胶带
    tape = washi_tape(int(w * 0.42), 46)
    tape = tape.rotate(-4, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(tape, (int(w * 0.3), -14))
    return im


def dashed_frame(w, h, r=54, dash=34, gap=22, color=PINK_DEEP, width=7):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def pts():
        seq = []
        # 上边
        x = r
        while x < w - r:
            seq.append((x, 0))
            x += 4
        # 右上圆角
        for a in range(-90, 1, 4):
            rad = math.radians(a)
            seq.append((w - r + r * math.cos(rad), r + r * math.sin(rad)))
        # 右边
        y = r
        while y < h - r:
            seq.append((w, y))
            y += 4
        for a in range(0, 91, 4):
            rad = math.radians(a)
            seq.append((w - r + r * math.cos(rad), h - r + r * math.sin(rad)))
        y = h - r
        while y > r:
            seq.append((w - 0, y)) if False else None
            y -= 4
        for a in range(90, 181, 4):
            rad = math.radians(a)
            seq.append((r + r * math.cos(rad), h - r + r * math.sin(rad)))
        x = r
        while x > r:
            x -= 4
        for a in range(180, 271, 4):
            rad = math.radians(a)
            seq.append((r + r * math.cos(rad), r + r * math.sin(rad)))
        return seq

    path = pts()
    step = dash + gap
    i = 0
    while i < len(path) - 1:
        seg = path[i:i + dash]
        if len(seg) > 1:
            d.line(seg, fill=color + (255,), width=width, joint="curve")
        i += step
    return im


def heart(size):
    im = Image.new("RGBA", (size * 3 // 2, size * 3 // 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = im.width / 2, im.height / 2
    s = size * 0.52
    pts = []
    for i in range(360):
        t = math.radians(i)
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * s / 16, cy + y * s / 16))
    d.polygon([(p[0] + 7, p[1] + 7) for p in pts], fill=(255, 255, 255, 255))
    d.polygon(pts, fill=PINK + (255,))
    d.polygon([(p[0], p[1]) for p in pts], outline=PINK_DEEP + (255,))
    return im


def star(size, color=PURPLE):
    im = Image.new("RGBA", (size * 3 // 2, size * 3 // 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = im.width / 2, im.height / 2
    r1, r2 = size * 0.52, size * 0.22
    pts = []
    for i in range(10):
        a = math.radians(-90 + i * 36)
        r = r1 if i % 2 == 0 else r2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon([(p[0] + 6, p[1] + 6) for p in pts], fill=(255, 255, 255, 255))
    d.polygon(pts, fill=color + (255,))
    return im


def flower(size):
    im = Image.new("RGBA", (size * 3 // 2, size * 3 // 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = im.width / 2, im.height / 2
    pr = size * 0.27
    for i in range(5):
        a = math.radians(i * 72)
        px = cx + math.cos(a) * pr * 1.05
        py = cy + math.sin(a) * pr * 1.05
        d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=(255, 255, 255, 255))
    for i in range(5):
        a = math.radians(i * 72)
        px = cx + math.cos(a) * pr * 1.05
        py = cy + math.sin(a) * pr * 1.05
        d.ellipse([px - pr + 5, py - pr + 5, px + pr - 5, py + pr - 5], fill=PINK + (255,))
    d.ellipse([cx - pr * 0.55, cy - pr * 0.55, cx + pr * 0.55, cy + pr * 0.55],
              fill=(250, 222, 158, 255))
    return im


def dots(w, h):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(0.18, 0.24, 26), (0.52, 0.12, 15), (0.84, 0.30, 21),
           (0.30, 0.66, 18), (0.66, 0.62, 27), (0.90, 0.82, 14), (0.10, 0.90, 12)]
    for fx, fy, r in pts:
        x, y = fx * w, fy * h
        d.ellipse([x - r - 4, y - r - 4, x + r + 4, y + r + 4], fill=(255, 255, 255, 255))
        d.ellipse([x - r, y - r, x + r, y + r], fill=PURPLE + (230,))
    return im


def bow(size):
    im = Image.new("RGBA", (size * 3 // 2, size * 3 // 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = im.width / 2, im.height / 2
    r = size * 0.3
    for sign in (-1, 1):
        d.polygon([(cx, cy), (cx + sign * r * 1.5, cy - r * 0.85),
                   (cx + sign * r * 1.6, cy + r * 0.5)], fill=(255, 255, 255, 255))
        d.polygon([(cx, cy), (cx + sign * r * 1.35, cy - r * 0.75),
                   (cx + sign * r * 1.45, cy + r * 0.4)], fill=PINK + (255,))
    d.ellipse([cx - r * 0.32, cy - r * 0.32, cx + r * 0.32, cy + r * 0.32],
              fill=PINK_DEEP + (255,))
    return im


def build_lock_wallpaper():
    base = paper_base()
    # 淡粉色大圆点作背景留白
    deco = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(deco)
    dd.ellipse([W - 420, 300, W - 120, 600], fill=(247, 214, 228, 70))
    dd.ellipse([-140, H - 620, 220, H - 260], fill=(201, 167, 232, 46))
    base = Image.alpha_composite(base.convert("RGBA"), deco)
    return base.convert("RGB")


def build_home_wallpaper():
    base = paper_base(rule_alpha=170)
    deco = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(deco)
    dd.ellipse([W - 300, 120, W + 100, 520], fill=(247, 214, 228, 60))
    dd.ellipse([-160, H - 520, 240, H - 120], fill=(201, 167, 232, 40))
    base = Image.alpha_composite(base.convert("RGBA"), deco)
    # 右下角贴纸簇（烘焙进壁纸）
    cluster = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    t = washi_tape(620, 150).rotate(-16, expand=True, resample=Image.BICUBIC)
    cluster.alpha_composite(sticker_shadow(t, 8, (0, 4), 40), (W - 780, H - 1180))
    n = note_card(520, 360)
    n2 = n.rotate(4, expand=True, resample=Image.BICUBIC)
    cluster.alpha_composite(sticker_shadow(n2, 10, (0, 5), 46), (W - 700, H - 980))
    h_ = heart(210)
    cluster.alpha_composite(sticker_shadow(h_), (W - 300, H - 620))
    f_ = flower(180)
    cluster.alpha_composite(sticker_shadow(f_), (W - 880, H - 520))
    s_ = star(170)
    cluster.alpha_composite(sticker_shadow(s_), (W - 520, H - 430))
    b_ = bow(190)
    cluster.alpha_composite(sticker_shadow(b_), (W - 1010, H - 880))
    base = Image.alpha_composite(base.convert("RGBA"), cluster)
    return base.convert("RGB")


def main():
    lock_wp = build_lock_wallpaper()
    lock_wp.save(RES / "lock_wallpaper_0.jpg", quality=93)
    lock_wp.save(RES / "lock_wallpaper_1.jpg", quality=93)
    lock_wp.save(RES / "unlock_wallpaper_0.jpg", quality=90)
    home_wp = build_home_wallpaper()
    home_wp.save(HOME_RES / "home_wallpaper_0.jpg", quality=93)
    home_wp.save(ROOT / "preview" / "base" / "cover.jpg", quality=90)

    save(washi_tape(840, 220), RES / "sticker_tape.png")
    save(note_card(800, 560), RES / "sticker_note.png")
    save(dashed_frame(1640, 1080), RES / "sticker_frame.png", shadow=False)
    save(heart(260), RES / "sticker_heart.png")
    save(star(240), RES / "sticker_star.png")
    save(flower(220), RES / "sticker_flower.png")
    save(dots(400, 280), RES / "sticker_dots.png")
    save(washi_tape(440, 140), RES / "sticker_tape_corner.png")
    save(bow(220), RES / "sticker_bow.png")

    print("assets ok")
    for p in sorted(RES.glob("*")) + sorted(HOME_RES.glob("*")):
        with Image.open(p) as im:
            print(p.name, im.size)


if __name__ == "__main__":
    main()
