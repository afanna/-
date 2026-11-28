import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
THEME = ROOT / "theme"
W, H = 1440, 3120
VW = 1080
VH = int(VW * H / W)  # 2340
SCALE = W / VW  # 1.3333

NAVY = "#274A57"
DEEP = "#1F3F4C"
MINT = "#3FA394"
SKY = "#3F8FD0"
MANGO = "#E39A1E"
CORAL = "#E4633F"
GRAPE = "#8A6BC8"
LEAF = "#5FA83C"


def node(name, attrs, children=None):
    return {"nodeName": name, "attributes": attrs, "childNodes": children or []}


def save_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def fit_wallpaper(src, out):
    """等比缩到 1440 宽，顶部用取样的天空色延展到 1440×3120，避免裁掉两侧主体。"""
    im = Image.open(src).convert("RGB")
    new_w = W
    new_h = int(round(im.height * W / im.width))
    im = im.resize((new_w, new_h), Image.LANCZOS)
    canvas = Image.new("RGB", (W, H))
    top_strip = im.crop((0, 0, W, max(4, new_h // 40))).resize((1, 1), Image.LANCZOS).getpixel((0, 0))
    canvas.paste(Image.new("RGB", (W, H), top_strip), (0, 0))
    y0 = H - new_h
    canvas.paste(im, (0, y0))
    # 接缝柔化：在拼接线附近做 90px 的渐变过渡
    band = 90
    if y0 > band:
        top_part = canvas.crop((0, y0 - band, W, y0))
        blend = Image.blend(top_part, Image.new("RGB", top_part.size, top_strip), 0.0)
        canvas.paste(blend, (0, y0 - band))
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out, quality=95, subsampling=0)
    return canvas


def rounded_cloud(size, color=(255, 255, 255, 242), outline=(214, 240, 252, 255)):
    w, h = size
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    blobs = [
        (0.06, 0.52, 0.24),
        (0.30, 0.34, 0.30),
        (0.56, 0.30, 0.28),
        (0.80, 0.52, 0.22),
    ]
    for cx, cy, r in blobs:
        d.ellipse((w * cx - w * r, h * cy - w * r, w * cx + w * r, h * cy + w * r),
                  fill=outline)
    for cx, cy, r in blobs:
        rr = w * r * 0.92
        d.ellipse((w * cx - rr, h * cy - rr, w * cx + rr, h * cy + rr), fill=color)
    d.rounded_rectangle((w * 0.10, h * 0.52, w * 0.90, h * 0.80), radius=h * 0.14, fill=outline)
    d.rounded_rectangle((w * 0.12, h * 0.50, w * 0.88, h * 0.76), radius=h * 0.13, fill=color)
    return im


def leaf_shape(size, color=(143, 212, 106, 250), outline=(78, 140, 62, 255)):
    w, h = size
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(w * 0.5, h * 0.02), (w * 0.96, h * 0.46), (w * 0.5, h * 0.98), (w * 0.04, h * 0.46)],
              fill=outline)
    d.polygon([(w * 0.5, h * 0.09), (w * 0.88, h * 0.46), (w * 0.5, h * 0.88), (w * 0.12, h * 0.46)],
              fill=color)
    d.line([(w * 0.5, h * 0.14), (w * 0.5, h * 0.84)], fill=(78, 140, 62, 200), width=max(2, int(w * 0.05)))
    return im


def sparkle_shape(size, color=(255, 246, 205, 255)):
    w, h = size
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = w / 2
    pts = [(c, 0), (c + w * 0.14, c - h * 0.14), (w, c), (c + w * 0.14, c + h * 0.14),
           (c, h), (c - w * 0.14, c + h * 0.14), (0, c), (c - w * 0.14, c - h * 0.14)]
    d.polygon(pts, fill=color)
    return im


def egg_shape(size, color=(255, 249, 232, 255), outline=(226, 205, 168, 255), spot=(239, 122, 90, 255)):
    w, h = size
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, w - 1, h - 1), fill=outline)
    d.ellipse((w * 0.06, h * 0.05, w * 0.94, h * 0.95), fill=color)
    for cx, cy, r in [(0.34, 0.42, 0.10), (0.62, 0.34, 0.08), (0.56, 0.66, 0.11), (0.30, 0.70, 0.07)]:
        d.ellipse((w * (cx - r), h * (cy - r * 1.2), w * (cx + r), h * (cy + r * 1.2)), fill=spot)
    return im


def build_deco():
    res = THEME / "lock/base/resources"
    res.mkdir(parents=True, exist_ok=True)
    items = {}
    specs = {
        "deco_cloud_a.png": lambda: rounded_cloud((int(300 * SCALE), int(150 * SCALE))),
        "deco_cloud_b.png": lambda: rounded_cloud((int(230 * SCALE), int(116 * SCALE))),
        "deco_leaf_a.png": lambda: leaf_shape((int(58 * SCALE), int(92 * SCALE))),
        "deco_leaf_b.png": lambda: leaf_shape((int(46 * SCALE), int(72 * SCALE)), (255, 214, 120, 250), (206, 158, 62, 255)),
        "deco_sparkle_a.png": lambda: sparkle_shape((int(46 * SCALE), int(46 * SCALE))),
        "deco_egg.png": lambda: egg_shape((int(96 * SCALE), int(120 * SCALE))),
    }
    for name, maker in specs.items():
        im = maker()
        im.save(res / name)
        items[name] = im.size
    return items


def deco_layers(home=False):
    """返回装饰节点：云朵缓慢左右漂移，叶片轻摆，星点明暗呼吸。"""
    cloud_y = 300 if not home else 210
    nodes = [
        node("Image", {"name": "cloud_a", "src": "deco_cloud_a.png", "x": "60", "y": str(cloud_y),
                       "w": "300", "h": "150", "scaleType": "fill"}, [
            node("PositionAnimation", {"delay": "0", "repeat": "0"}, [
                node("Position", {"x": "60", "y": str(cloud_y), "time": "0"}),
                node("Position", {"x": "130", "y": str(cloud_y), "time": "7000"}),
                node("Position", {"x": "60", "y": str(cloud_y), "time": "14000"}),
            ])
        ]),
        node("Image", {"name": "cloud_b", "src": "deco_cloud_b.png", "x": "660", "y": str(cloud_y + 150),
                       "w": "230", "h": "116", "scaleType": "fill"}, [
            node("PositionAnimation", {"delay": "0", "repeat": "0"}, [
                node("Position", {"x": "660", "y": str(cloud_y + 150), "time": "0"}),
                node("Position", {"x": "590", "y": str(cloud_y + 150), "time": "8000"}),
                node("Position", {"x": "660", "y": str(cloud_y + 150), "time": "16000"}),
            ])
        ]),
    ]
    leaf_y = 960 if not home else 760
    for name, src, x, y, w, h, angle in [
        ("leaf_a", "deco_leaf_a.png", 120, leaf_y, 58, 92, 10),
        ("leaf_b", "deco_leaf_b.png", 900, leaf_y + 60, 46, 72, -12),
        ("leaf_c", "deco_leaf_a.png", 760, leaf_y + 250, 46, 72, 8),
    ]:
        nodes.append(node("Image", {
            "name": name, "src": src, "x": str(x), "y": str(y), "w": str(w), "h": str(h),
            "scaleType": "fill", "pivotX": str(w // 2), "pivotY": "0"}, [
            node("RotationAnimation", {"delay": "0", "repeat": "0"}, [
                node("Rotation", {"angle": "0", "time": "0"}),
                node("Rotation", {"angle": str(angle), "time": "2600"}),
                node("Rotation", {"angle": "0", "time": "5200"}),
                node("Rotation", {"angle": str(-angle), "time": "7800"}),
                node("Rotation", {"angle": "0", "time": "10400"}),
            ])
        ]))
    spark_y = 820 if not home else 620
    for name, x, y, size in [("spark_a", 300, spark_y, 46), ("spark_b", 830, spark_y + 120, 34)]:
        nodes.append(node("Image", {
            "name": name, "src": "deco_sparkle_a.png", "x": str(x), "y": str(y),
            "w": str(size), "h": str(size), "scaleType": "fill"}, [
            node("AlphaAnimation", {"delay": "0", "repeat": "0"}, [
                node("Alpha", {"a": "70", "time": "0"}),
                node("Alpha", {"a": "255", "time": "1400"}),
                node("Alpha", {"a": "70", "time": "2800"}),
            ])
        ]))
    return nodes


def lock_script():
    children = [
        node("Image", {"src": "lock_wallpaper_0.jpg", "scaleType": "center_crop", "isBackground": "true"}),
    ]
    children += deco_layers(False)
    children += [
        node("DateTime", {"x": "540", "y": "470", "align": "center", "format": "HH:mm",
                          "size": "196", "color": NAVY}),
        node("DateTime", {"x": "540", "y": "700", "align": "center", "format": "M月d日 EEEE",
                          "size": "46", "color": "#274A57"}),
        node("Text", {"x": "540", "y": "772", "align": "center", "text": "恐龙探险乐园",
                      "size": "34", "color": "#2F5A66"}),
        node("Text", {"x": "540", "y": "2238", "align": "center", "text": "上滑解锁",
                      "size": "30", "color": "#1F3F4C"}),
        node("Unlocker", {"name": "dino_unlock", "bounceInitSpeed": "100", "bounceAcceleration": "10"}, [
            node("StartPoint", {"x": "0", "y": "1800", "w": "1080", "h": "540"}),
            node("EndPoint", {"x": "0", "y": "120", "w": "1080", "h": "1680"}),
        ]),
    ]
    return node("Lockscreen", {"screenWidth": str(VW), "frameRate": "30"}, children)


def home_script():
    children = [
        node("Image", {"src": "home_wallpaper_0.jpg", "scaleType": "center_crop", "isBackground": "true"}),
    ]
    children += deco_layers(True)
    return node("Wallpaper", {"screenWidth": str(VW), "frameRate": "30"}, children)


def make_metadata(lock_png):
    cover = THEME / "preview/base"
    cover.mkdir(parents=True, exist_ok=True)
    with Image.open(lock_png) as im:
        im.resize((540, 1170), Image.LANCZOS).convert("RGB").save(cover / "cover.jpg", quality=93)
    bundle = "com.huawei.hmos.settings"
    bg = Image.open(THEME / f"icons/{bundle}/background.png").convert("RGBA")
    fg = Image.open(THEME / f"icons/{bundle}/foreground.png").convert("RGBA")
    icon = Image.alpha_composite(bg, fg).convert("RGB")
    icon.resize((158, 158), Image.LANCZOS).save(cover / "cover_icons.jpg", quality=93)

    save_json(THEME / "description.json", {
        "id": "local.dino.park.s024",
        "origin": "online",
        "title": "$t:common_description_title",
        "description": "$t:common_description_description",
        "specVersion": "7.0",
        "apiVersion": 5,
        "version": 1,
        "interactive": ["lock", "home"],
    })
    for lang, title, desc in [
        ("zh-CN", "恐龙探险乐园", "薄荷绿小霸王龙陪你探险的儿童恐龙主题，含动态锁屏、动态壁纸与明快图标。"),
        ("en", "Dino Adventure Park", "A cheerful kid-friendly dinosaur theme with a mint T-Rex, gentle motion and bright icons."),
    ]:
        save_json(THEME / f"i18n/{lang}.json",
                  {"common_description_title": title, "common_description_description": desc})
    save_json(THEME / "animation_intents.json", {
        "cloud_a": "loop", "cloud_b": "loop", "leaf_a": "loop", "leaf_b": "loop",
        "leaf_c": "loop", "spark_a": "loop", "spark_b": "loop",
        "lock": {"nodes": ["cloud_a", "cloud_b", "leaf_a", "leaf_b", "leaf_c", "spark_a", "spark_b"],
                 "type": "dsl_attribute_animation", "loop": True, "sound": False},
        "home": {"nodes": ["cloud_a", "cloud_b", "leaf_a", "leaf_b", "leaf_c", "spark_a", "spark_b"],
                 "type": "dsl_attribute_animation", "loop": True, "sound": False},
    })


def main():
    lock_src = sorted((ROOT / "assets/generated/lock").glob("*.jpg"))[0]
    home_src = sorted((ROOT / "assets/generated/home").glob("*.jpg"))[0]
    (ROOT / "静态背景").mkdir(exist_ok=True)
    (ROOT / "动态背景").mkdir(exist_ok=True)
    (THEME / "lock/base/resources").mkdir(parents=True, exist_ok=True)
    (THEME / "home/base/resources").mkdir(parents=True, exist_ok=True)
    lock_img = fit_wallpaper(lock_src, ROOT / "静态背景/锁屏_恐龙探险乐园.png")
    home_img = fit_wallpaper(home_src, ROOT / "静态背景/桌面_恐龙探险乐园.png")
    lock_img.save(THEME / "lock/base/resources/lock_wallpaper_0.jpg", quality=95, subsampling=0)
    lock_img.save(THEME / "lock/base/resources/unlock_wallpaper_0.jpg", quality=95, subsampling=0)
    home_img.save(THEME / "home/base/resources/home_wallpaper_0.jpg", quality=95, subsampling=0)

    deco = build_deco()
    for name in deco:
        src = THEME / "lock/base/resources" / name
        dst = THEME / "home/base/resources" / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(src.read_bytes())

    save_json(THEME / "lock/base/script.json", lock_script())
    save_json(THEME / "home/base/script.json", home_script())
    save_json(THEME / "lock/manifest.json", {
        "type": "script", "image": {"src": "unlock_wallpaper_0.jpg"},
        "clockVisible": False, "quickToolsVisible": True, "quickToolsIconColor": "#2E4A5A",
        "formVisible": False, "wallpaperTouchable": True,
    })
    save_json(THEME / "home/manifest.json", {
        "type": "script", "image": {"src": "home_wallpaper_0.jpg"}, "wallpaperTouchable": False,
    })
    make_metadata(ROOT / "静态背景/锁屏_恐龙探险乐园.png")
    print(json.dumps({"virtual": [VW, VH], "deco": deco}, ensure_ascii=False))


if __name__ == "__main__":
    main()
