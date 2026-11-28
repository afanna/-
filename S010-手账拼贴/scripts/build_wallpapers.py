# -*- coding: utf-8 -*-
"""少女手账主题：纸面壁纸、贴纸素材、静态图与动态 MP4（纯本地绘制）。"""
import math
import random
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont, ImageEnhance

import imageio_ffmpeg

random.seed(20261128)

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
LOCK_RES = ROOT / "theme_source" / "lock" / "base" / "resources"
HOME_RES = ROOT / "theme_source" / "home" / "base" / "resources"
PREVIEW_BASE = ROOT / "theme_source" / "preview" / "base"
PREVIEW = ROOT / "preview"
for d in (ASSETS, LOCK_RES, HOME_RES, PREVIEW_BASE, PREVIEW, PREVIEW_BASE / "detail"):
    d.mkdir(parents=True, exist_ok=True)

W, H = 1440, 3120
PAPER = (252, 247, 241)
PAPER_DEEP = (243, 233, 224)
RULE = (233, 216, 224)
MARGIN_LINE = (240, 178, 199)
PINK = (244, 172, 198)
PINK_DEEP = (214, 118, 152)
PINK_SOFT = (250, 219, 229)
PURPLE = (183, 154, 220)
PURPLE_DEEP = (126, 96, 165)
CREAM = (255, 250, 245)
BUTTER = (250, 226, 158)
INK = (86, 63, 58)
INK_SOFT = (126, 101, 94)

FONT_DIR = Path("C:/Windows/Fonts")
HAND = FONT_DIR / "segoepr.ttf"
HAND_CN = FONT_DIR / "STXINGKA.TTF"
KAI = FONT_DIR / "simkai.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(str(path), size)
    except Exception:
        return ImageFont.load_default()


# ---------------------------------------------------------------- 纸张
def paper_base(w=W, h=H, rule_gap=94, rule_alpha=200, margin=True, fibers=True):
    base = Image.new("RGB", (w, h), PAPER)
    px = base.load()
    if fibers:
        for _ in range(int(w * h / 70)):
            x, y = random.randrange(w), random.randrange(h)
            d = random.randint(-6, 5)
            r, g, b = px[x, y]
            px[x, y] = (max(0, min(255, r + d)), max(0, min(255, g + d)),
                        max(0, min(255, b + d)))
    # 纸张纤维丝（细短浅色线条）
    fib = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    df = ImageDraw.Draw(fib)
    for _ in range(int(w * h / 5200)):
        x, y = random.randrange(w), random.randrange(h)
        ln = random.randint(8, 34)
        a = random.uniform(-0.35, 0.35)
        df.line([(x, y), (x + ln * math.cos(a), y + ln * math.sin(a))],
                fill=(255, 252, 246, random.randint(30, 70)), width=1)
    base = Image.alpha_composite(base.convert("RGBA"), fib)

    # 笔记横线（手绘感：轻微起伏 + 端点虚化）
    lines = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lines)
    y = 150
    idx = 0
    while y < h:
        pts = []
        x = 0
        while x <= w:
            pts.append((x, y + math.sin(x / 260.0 + idx * 1.7) * 1.6))
            x += 40
        dl.line(pts, fill=RULE + (rule_alpha,), width=3)
        y += rule_gap
        idx += 1
    if margin:
        dl.line([(168, 0), (168, h)], fill=MARGIN_LINE + (150,), width=3)
        dl.line([(176, 0), (176, h)], fill=MARGIN_LINE + (60,), width=2)
    base = Image.alpha_composite(base, lines)

    # 暖光渐变
    grad = Image.new("L", (1, h))
    for yy in range(h):
        grad.putpixel((0, yy), int(8 + 16 * (1 - yy / h)))
    warm = Image.new("RGBA", (w, h), (255, 243, 232, 0))
    warm.putalpha(grad.resize((w, h)))
    base = Image.alpha_composite(base, warm)

    # 页边内阴影
    edge = Image.new("L", (w, h), 0)
    de = ImageDraw.Draw(edge)
    de.rectangle([0, 0, w - 1, h - 1], outline=120, width=30)
    edge = edge.filter(ImageFilter.GaussianBlur(30))
    shade = Image.new("RGBA", (w, h), (206, 186, 176, 255))
    shade.putalpha(edge)
    base = Image.alpha_composite(base, shade)

    # 随机浅色水渍，增加真实纸感
    blot = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    db = ImageDraw.Draw(blot)
    for _ in range(7):
        cx, cy = random.randrange(w), random.randrange(h)
        rx, ry = random.randint(120, 320), random.randint(100, 260)
        db.ellipse([cx - rx, cy - ry, cx + rx, cy + ry],
                   fill=(238, 222, 210, random.randint(12, 26)))
    blot = blot.filter(ImageFilter.GaussianBlur(46))
    base = Image.alpha_composite(base, blot)
    return base.convert("RGB")


def sticker_shadow(im, blur=12, offset=(0, 7), alpha=58):
    pad = blur * 3
    canvas = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    shadow = Image.new("RGBA", im.size, (128, 100, 106, alpha))
    shadow.putalpha(ImageChops.multiply(im.getchannel("A"), Image.new("L", im.size, alpha)))
    canvas.paste(shadow, (pad + offset[0], pad + offset[1]), shadow)
    canvas = canvas.filter(ImageFilter.GaussianBlur(blur))
    canvas.paste(im, (pad, pad), im)
    return canvas


def paste_sticker(target, im, pos, rotate=0, shadow=True):
    if rotate:
        im = im.rotate(rotate, expand=True, resample=Image.BICUBIC)
    if shadow:
        im = sticker_shadow(im)
    target.alpha_composite(im, (int(pos[0]), int(pos[1])))
    return target


# ---------------------------------------------------------------- 贴纸
def washi_tape(w, h, base_color=(247, 201, 217), stripe=(205, 172, 233), alpha=210):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, h], fill=base_color + (alpha,))
    for i in range(-h, w, 54):
        d.polygon([(i, h), (i + 26, h), (i + 26 + h, 0), (i + h, 0)],
                  fill=stripe + (int(alpha * 0.55),))
    # 撕边
    for x in range(0, w, 8):
        d.rectangle([x, 0, x + 5, random.randint(3, 12)], fill=(0, 0, 0, 0))
        d.rectangle([x, h - random.randint(3, 12), x + 5, h], fill=(0, 0, 0, 0))
    for _ in range(int(w * h / 600)):
        x, y = random.randrange(w), random.randrange(h)
        d.point((x, y), fill=(255, 255, 255, 75))
    return im


def note_card(w, h, with_tape=True, rotate_tape=-5):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(0, 0), (w, 0)]
    teeth = max(10, w // 46)
    for i in range(teeth):
        x = w - (w / teeth) * i
        pts.append((x, h - random.randint(0, 16)))
        pts.append((x - w / teeth / 2, h - random.randint(6, 16)))
    pts.append((0, h - random.randint(0, 16)))
    d.polygon(pts, fill=CREAM + (255,))
    # 便签横线
    y = 90
    while y < h - 60:
        d.line([(46, y), (w - 46, y)], fill=(242, 228, 233, 255), width=3)
        y += 66
    # 右上折角
    d.polygon([(w - 74, 0), (w, 0), (w, 74)], fill=(240, 227, 220, 255))
    d.line([(w - 74, 0), (w - 74, 74), (w, 74)], fill=(224, 206, 198, 255), width=3)
    if with_tape:
        tape = washi_tape(int(w * 0.44), 52)
        tape = tape.rotate(rotate_tape, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(tape, (int(w * 0.29), -20))
    return im


def polaroid(w, h, inner_draw=None):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, h], fill=(255, 253, 250, 255))
    pad = int(w * 0.075)
    box = [pad, pad, w - pad, h - int(h * 0.20)]
    d.rectangle(box, fill=(250, 240, 236, 255))
    if inner_draw:
        layer = inner_draw(box[2] - box[0], box[3] - box[1])
        im.alpha_composite(layer, (box[0], box[1]))
    d.rectangle([0, 0, w - 1, h - 1], outline=(232, 219, 212, 255), width=3)
    return im


def heart(size, color=PINK, outline=PINK_DEEP):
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
    d.polygon([(p[0] + 8, p[1] + 8) for p in pts], fill=(255, 255, 255, 210))
    d.polygon(pts, fill=color + (255,))
    d.line(pts + [pts[0]], fill=outline + (255,), width=6, joint="curve")
    return im


def star(size, color=BUTTER, outline=(214, 172, 96)):
    im = Image.new("RGBA", (size * 3 // 2, size * 3 // 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = im.width / 2, im.height / 2
    r1, r2 = size * 0.52, size * 0.23
    pts = []
    for i in range(10):
        a = math.radians(-90 + i * 36)
        r = r1 if i % 2 == 0 else r2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon([(p[0] + 7, p[1] + 7) for p in pts], fill=(255, 255, 255, 200))
    d.polygon(pts, fill=color + (255,))
    d.line(pts + [pts[0]], fill=outline + (255,), width=5, joint="curve")
    return im


def flower(size):
    im = Image.new("RGBA", (size * 3 // 2, size * 3 // 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = im.width / 2, im.height / 2
    pr = size * 0.26
    for i in range(5):
        a = math.radians(i * 72 - 90)
        px = cx + math.cos(a) * pr * 1.06
        py = cy + math.sin(a) * pr * 1.06
        d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=(255, 255, 255, 235))
    for i in range(5):
        a = math.radians(i * 72 - 90)
        px = cx + math.cos(a) * pr * 1.06
        py = cy + math.sin(a) * pr * 1.06
        d.ellipse([px - pr + 6, py - pr + 6, px + pr - 6, py + pr - 6], fill=PINK + (255,))
        d.ellipse([px - pr + 6, py - pr + 6, px + pr - 6, py + pr - 6],
                  outline=PINK_DEEP + (190,), width=4)
    d.ellipse([cx - pr * 0.5, cy - pr * 0.5, cx + pr * 0.5, cy + pr * 0.5],
              fill=BUTTER + (255,), outline=(214, 172, 96, 220), width=4)
    return im


def bow(size):
    im = Image.new("RGBA", (size * 3 // 2, size * 3 // 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = im.width / 2, im.height / 2
    r = size * 0.3
    for sign in (-1, 1):
        d.polygon([(cx, cy), (cx + sign * r * 1.55, cy - r * 0.9),
                   (cx + sign * r * 1.62, cy + r * 0.55)], fill=(255, 255, 255, 230))
    for sign in (-1, 1):
        d.polygon([(cx, cy), (cx + sign * r * 1.4, cy - r * 0.8),
                   (cx + sign * r * 1.46, cy + r * 0.45)], fill=PURPLE + (255,))
        d.line([(cx, cy), (cx + sign * r * 1.4, cy - r * 0.8)],
               fill=PURPLE_DEEP + (220,), width=5)
    d.ellipse([cx - r * 0.34, cy - r * 0.34, cx + r * 0.34, cy + r * 0.34],
              fill=PINK_DEEP + (255,))
    return im


def dots(w, h, color=PURPLE):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(0.18, 0.24, 24), (0.52, 0.12, 14), (0.84, 0.30, 19),
           (0.30, 0.66, 16), (0.66, 0.62, 24), (0.90, 0.82, 13), (0.10, 0.90, 11)]
    for fx, fy, r in pts:
        x, y = fx * w, fy * h
        d.ellipse([x - r - 5, y - r - 5, x + r + 5, y + r + 5], fill=(255, 255, 255, 235))
        d.ellipse([x - r, y - r, x + r, y + r], fill=color + (215,))
    return im


def sparkle(size, color=BUTTER):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = size / 2
    for wdt, ln in ((size * 0.10, size * 0.98), (size * 0.05, size * 0.62)):
        d.polygon([(c, c - ln / 2), (c + wdt, c), (c, c + ln / 2), (c - wdt, c)],
                  fill=color + (235,))
        d.polygon([(c - ln / 2, c), (c, c + wdt), (c + ln / 2, c), (c, c - wdt)],
                  fill=color + (235,))
    return im


def wavy_line(w, color=PINK_DEEP, width=6, amp=5, waves=6):
    im = Image.new("RGBA", (w, 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(x, 30 + math.sin(x / w * math.tau * waves) * amp) for x in range(0, w, 4)]
    d.line(pts, fill=color + (255,), width=width, joint="curve")
    return im


def dashed_frame(w, h, r=56, dash=30, gap=20, color=PINK_DEEP, width=6):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    seq = []
    step = 4
    x = r
    while x < w - r:
        seq.append((x, 0)); x += step
    for a in range(-90, 1, step):
        rad = math.radians(a)
        seq.append((w - r + r * math.cos(rad), r + r * math.sin(rad)))
    y = r
    while y < h - r:
        seq.append((w, y)); y += step
    for a in range(0, 91, step):
        rad = math.radians(a)
        seq.append((w - r + r * math.cos(rad), h - r + r * math.sin(rad)))
    x = w - r
    while x > r:
        seq.append((x, h)); x -= step
    for a in range(90, 181, step):
        rad = math.radians(a)
        seq.append((r + r * math.cos(rad), h - r + r * math.sin(rad)))
    y = h - r
    while y > r:
        seq.append((0, y)); y -= step
    for a in range(180, 271, step):
        rad = math.radians(a)
        seq.append((r + r * math.cos(rad), r + r * math.sin(rad)))
    i = 0
    while i < len(seq) - 1:
        seg = seq[i:i + dash]
        if len(seg) > 1:
            d.line(seg, fill=color + (255,), width=width, joint="curve")
        i += dash + gap
    return im


def handwriting(text, size, color=INK, f=HAND):
    fnt = font(f, size)
    tmp = Image.new("RGBA", (10, 10))
    box = ImageDraw.Draw(tmp).textbbox((0, 0), text, font=fnt)
    im = Image.new("RGBA", (box[2] - box[0] + 12, box[3] - box[1] + 12), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((6 - box[0], 6 - box[1]), text, font=fnt, fill=color + (255,))
    return im


# ---------------------------------------------------------------- 构图
LOCK_FLOAT = (
    ("heart", 250, (1040, 1330), 8, 16, 1.0, 0.0),
    ("star", 180, (1140, 1080), 6, 22, 1.5, 1.1),
    ("flower", 210, (196, 1580), -6, 14, 1.2, 2.2),
    ("bow", 230, (930, 1700), -9, 18, 0.9, 3.4),
    ("sparkle", 120, (620, 1190), 0, 26, 1.8, 4.1),
)

HOME_FLOAT = (
    ("heart", 150, (1150, 210), 9, 12, 1.1, 0.6),
    ("star", 160, (960, 2180), 7, 16, 1.3, 2.0),
    ("flower", 190, (110, 2450), -5, 12, 0.9, 3.1),
    ("bow", 190, (330, 2640), -8, 14, 1.4, 4.6),
    ("sparkle", 96, (640, 2250), 0, 20, 1.7, 5.2),
)

SPRITE_FACTORY = {
    "heart": lambda s: heart(s),
    "star": lambda s: star(s),
    "flower": lambda s: flower(s),
    "bow": lambda s: bow(s),
    "sparkle": lambda s: sparkle(s),
}


def build_lock_wallpaper(with_float=True):
    base = paper_base(rule_alpha=205)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # 页眉和纸胶带 + 手写标签
    tape = washi_tape(660, 152)
    paste_sticker(layer, tape, (330, 236), rotate=-3)
    label = handwriting("my diary  ♡", 92, INK_SOFT)
    paste_sticker(layer, label, (452, 268), rotate=-3, shadow=False)

    # 时间/日期区域（y 480~1150）保持干净
    # 日期下方的装饰性手绘波浪线
    paste_sticker(layer, wavy_line(560, PINK_DEEP, 6, 5, 5), (440, 962), shadow=False)
    paste_sticker(layer, sparkle(72), (372, 968))
    paste_sticker(layer, sparkle(60), (1010, 1000))

    # 中部便签主视觉
    card = note_card(790, 560)
    paste_sticker(layer, card, (300, 1240), rotate=2.5)

    tape2 = washi_tape(430, 96, base_color=(214, 231, 238), stripe=(176, 205, 220))
    paste_sticker(layer, tape2, (860, 1150), rotate=-14)

    if with_float:
        for name, size, pos, rot, *_ in LOCK_FLOAT:
            paste_sticker(layer, SPRITE_FACTORY[name](size), pos, rotate=rot)
    paste_sticker(layer, dots(420, 300), (100, 1130), rotate=0)

    # 便签上的手写小字
    note = handwriting("today is a\nsweet day ~", 74, INK_SOFT)
    paste_sticker(layer, note, (368, 1360), rotate=2.5, shadow=False)

    # 拍立得（内含手绘爱心）
    def inner(w, h):
        canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        g = Image.new("RGBA", (w, h), (250, 240, 236, 255))
        gd = ImageDraw.Draw(g)
        for i in range(0, h, 26):
            gd.line([(0, i), (w, i)], fill=(246, 233, 229, 255), width=2)
        hh = heart(int(min(w, h) * 0.52))
        g.alpha_composite(hh, ((w - hh.width) // 2, (h - hh.height) // 2))
        return g

    pol = polaroid(440, 500, inner)
    paste_sticker(layer, pol, (760, 1980), rotate=-6)

    # 左下角小胶带
    tape3 = washi_tape(360, 110, base_color=(250, 226, 158), stripe=(243, 203, 118))
    paste_sticker(layer, tape3, (120, 2300), rotate=12)

    # 底部手绘虚线
    paste_sticker(layer, wavy_line(980, PINK_DEEP, 6, 4, 8), (230, 2540), shadow=False)
    paste_sticker(layer, sparkle(96), (1190, 2560))
    paste_sticker(layer, sparkle(76), (250, 2620))

    base = Image.alpha_composite(base.convert("RGBA"), layer)
    return base.convert("RGB")


def build_home_wallpaper(with_float=True):
    base = paper_base(rule_alpha=120, rule_gap=112)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    tape = washi_tape(360, 118)
    paste_sticker(layer, tape, (96, 176), rotate=-7)
    paste_sticker(layer, dots(320, 240), (1030, 380), rotate=0)

    # 底部贴纸簇，避开图标区
    card = note_card(600, 400, rotate_tape=-6)
    paste_sticker(layer, card, (700, 2320), rotate=4)
    tape2 = washi_tape(330, 92, base_color=(214, 231, 238), stripe=(176, 205, 220))
    paste_sticker(layer, tape2, (250, 2240), rotate=-12)
    if with_float:
        for name, size, pos, rot, *_ in HOME_FLOAT:
            paste_sticker(layer, SPRITE_FACTORY[name](size), pos, rotate=rot)
    paste_sticker(layer, wavy_line(560, PINK_DEEP, 5, 4, 5), (760, 2760), shadow=False)

    base = Image.alpha_composite(base.convert("RGBA"), layer)
    return base.convert("RGB")


# ---------------------------------------------------------------- 动态
def make_video(base, out, sprites, duration=8, fps=24, vw=720, vh=1560, seed=7):
    """sprites: [(rgba小图, x, y, amp, cycles, phase)]；轻浮动 + 柔光扫过 + 星点飘落"""
    rnd = random.Random(seed)
    small = base.convert("RGB").resize((vw, vh), Image.Resampling.LANCZOS)
    sprite_list = [(s.resize((max(1, s.width * vw // W), max(1, s.height * vw // W)),
                             Image.Resampling.LANCZOS), x * vw // W, y * vw // W,
                    amp * vw / W, cyc, ph) for (s, x, y, amp, cyc, ph) in sprites]
    # 飘落星点
    flakes = [(rnd.uniform(0, 1), rnd.uniform(0, 1), rnd.uniform(0.02, 0.05),
               rnd.uniform(10, 22), rnd.uniform(0, 1)) for _ in range(16)]
    flake_imgs = [sparkle(int(s), BUTTER if i % 3 else PINK) for i, (_, _, _, s, _) in enumerate(flakes)]
    yy, xx = np.mgrid[0:vh, 0:vw].astype(np.float32)
    xx /= vw
    yy /= vh
    diag = xx * 0.62 + yy * 0.5

    total = duration * fps
    writer = imageio_ffmpeg.write_frames(
        str(out), (vw, vh), fps=fps, codec="libx264", quality=8, pix_fmt_in="rgb24",
        macro_block_size=1, ffmpeg_log_level="error",
        output_params=["-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "19",
                       "-movflags", "+faststart", "-an"])
    writer.send(None)
    try:
        for i in range(total):
            p = i / total
            frame = small.copy()
            for s, sx, sy, amp, cyc, ph in sprite_list:
                dy = math.sin(math.tau * (p * cyc) + ph) * amp
                dx = math.cos(math.tau * (p * cyc * 0.6) + ph) * amp * 0.35
                frame.paste(s, (int(sx + dx), int(sy + dy)), s)
            arr = np.asarray(frame, dtype=np.float32)
            center = -0.25 + 1.5 * p
            band = np.exp(-((diag - center) / 0.10) ** 2)[..., None]
            arr = np.clip(arr * (0.985 + 0.10 * band) + 16 * band, 0, 255)
            out_im = Image.fromarray(arr.astype(np.uint8))
            for k, (fx, fy, spd, size, ph) in enumerate(flakes):
                fy2 = (fy + spd * (i / fps)) % 1.0
                fx2 = fx + math.sin(math.tau * (p * 1.2 + ph)) * 0.012
                sp = flake_imgs[k]
                out_im.paste(sp, (int(fx2 * vw), int(fy2 * vh)), sp)
            writer.send(out_im.tobytes())
    finally:
        writer.close()


def float_sprites(spec):
    return [(sticker_shadow(SPRITE_FACTORY[name](size)), pos[0], pos[1], amp, cyc, ph)
            for name, size, pos, _rot, amp, cyc, ph in spec]


def main():
    lock = build_lock_wallpaper(with_float=True)
    home = build_home_wallpaper(with_float=True)

    lock.save(ASSETS / "lock_static.png", optimize=True)
    home.save(ASSETS / "home_static.png", optimize=True)
    lock.save(LOCK_RES / "lock_wallpaper_0.jpg", quality=94, subsampling=0)
    lock.save(LOCK_RES / "lock_wallpaper_1.jpg", quality=94, subsampling=0)
    lock.save(LOCK_RES / "unlock_wallpaper_0.jpg", quality=92, subsampling=0)
    home.save(HOME_RES / "home_wallpaper_0.jpg", quality=94, subsampling=0)

    # 动态视频：底图不含浮动贴纸，贴纸在每帧按浮动轨迹叠加
    make_video(build_lock_wallpaper(with_float=False), ASSETS / "lock_dynamic.mp4",
               float_sprites(LOCK_FLOAT), seed=11)
    make_video(build_home_wallpaper(with_float=False), ASSETS / "home_dynamic.mp4",
               float_sprites(HOME_FLOAT), seed=23)

    print("wallpapers ok")
    for p in (ASSETS / "lock_static.png", ASSETS / "home_static.png",
              ASSETS / "lock_dynamic.mp4", ASSETS / "home_dynamic.mp4"):
        print(p.name, p.stat().st_size)


if __name__ == "__main__":
    main()
