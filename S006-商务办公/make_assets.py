import json
import os
import shutil

from PIL import Image

OUT = r"D:\down\主题生成物\S006-商务办公"
SKILL = r"C:\Users\afan\AppData\Roaming\xiaoyiWorkDebug\users\0da15bd2dffe198c\xiaoyiwork\agent\workspace\skills\harmonyos-theme-lockscreen-win"

W, H = 1440, 3120

NAVY = "#1B2A3A"
GRAPHITE = "#4A525C"
TILE = "#F0F2F5"


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(stops, width=W, height=H):
    im = Image.new("RGB", (width, height))
    px = im.load()
    stops = sorted(stops)
    for y in range(height):
        t = y / (height - 1)
        c = stops[-1][1]
        for i in range(len(stops) - 1):
            t0, c0 = stops[i]
            t1, c1 = stops[i + 1]
            if t0 <= t <= t1:
                local = 0 if t1 == t0 else (t - t0) / (t1 - t0)
                c = lerp(c0, c1, local)
                break
        for x in range(width):
            px[x, y] = c
    return im


def add_grain(im, amount=2):
    px = im.load()
    w, h = im.size
    seq = [(i * 1103515245 + 12345) & 0xFF for i in range(4096)]
    k = 0
    for y in range(h):
        for x in range(w):
            n = (seq[k & 4095] % (amount * 2 + 1)) - amount
            k += 1
            r, g, b = px[x, y]
            px[x, y] = (max(0, min(255, r + n)), max(0, min(255, g + n)), max(0, min(255, b + n)))
    return im


lock = vgrad([
    (0.00, (240, 243, 247)),
    (0.30, (234, 238, 243)),
    (0.66, (222, 227, 233)),
    (1.00, (209, 215, 222)),
])
lock = add_grain(lock, 2)

home = vgrad([
    (0.00, (243, 245, 248)),
    (0.50, (238, 241, 245)),
    (1.00, (230, 234, 239)),
])
home = add_grain(home, 2)


def save(im, rel, quality=95):
    p = os.path.join(OUT, rel.replace("/", os.sep))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    im.save(p, quality=quality)
    print(p, im.size, os.path.getsize(p))


save(lock, "lock/base/resources/lock_wallpaper_0.jpg")
save(lock, "lock/base/resources/unlock_wallpaper_0.jpg")
save(lock, "preview/base/cover.jpg")
save(home, "home/base/resources/home_wallpaper_0.jpg")

# ---- script.json ----
SW = 540
AXIS_X = 78
TIME_Y = 452
DATE_Y = 634

lock_script = {
    "nodeName": "Lockscreen",
    "attributes": {"screenWidth": str(SW), "frameRate": "60", "vibrate": "false"},
    "childNodes": [
        {
            "nodeName": "Image",
            "attributes": {
                "src": "lock_wallpaper_0.jpg",
                "isFullScreenNode": "true",
                "isBackground": "true",
                "scaleType": "center_crop",
            },
            "childNodes": [],
        },
        {
            "nodeName": "DateTime",
            "attributes": {"format": "HH:mm", "size": "132", "color": NAVY,
                           "x": str(AXIS_X), "y": str(TIME_Y), "align": "left"},
            "childNodes": [],
        },
        {
            "nodeName": "DateTime",
            "attributes": {"format": "M月d日 EEEE", "size": "30", "color": GRAPHITE,
                           "x": str(AXIS_X), "y": str(DATE_Y), "align": "left"},
            "childNodes": [],
        },
    ],
}

home_script = {
    "nodeName": "Wallpaper",
    "attributes": {"screenWidth": str(SW)},
    "childNodes": [
        {
            "nodeName": "Image",
            "attributes": {
                "src": "home_wallpaper_0.jpg",
                "isFullScreenNode": "true",
                "isBackground": "true",
                "scaleType": "center_crop",
            },
            "childNodes": [],
        },
    ],
}

lock_manifest = {
    "type": "script",
    "image": {"src": "lock_wallpaper_0.jpg"},
    "clockVisible": False,
    "quickToolsVisible": True,
    "formVisible": False,
    "wallpaperTouchable": False,
}

home_manifest = {
    "type": "script",
    "image": {"src": "home_wallpaper_0.jpg"},
    "permissions": [],
    "wallpaperTouchable": False,
}

description = {
    "id": "business_office_20261127",
    "origin": "online",
    "title": "$t:common_description_title",
    "description": "$t:common_description_description",
    "specVersion": "7.0",
    "version": 1,
    "apiVersion": 5,
}

i18n_zh = {
    "common_description_title": "商务办公",
    "common_description_description": "深藏青与浅雾灰的商务主题，克制的左对齐排版与单色线性图标，适合上班使用",
}
i18n_en = {
    "common_description_title": "Business Office",
    "common_description_description": "A composed business theme in navy and mist grey, with restrained left-aligned typography and monoline icons",
}


def dump(obj, rel):
    p = os.path.join(OUT, rel.replace("/", os.sep))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
    print(p, os.path.getsize(p))


dump(lock_script, "lock/base/script.json")
dump(home_script, "home/base/script.json")
dump(lock_manifest, "lock/manifest.json")
dump(home_manifest, "home/manifest.json")
dump(description, "description.json")
dump(i18n_zh, "i18n/zh.json")
dump(i18n_en, "i18n/en.json")

# ---- icons.json：分层路线 + 程序化 glyph，统一深藏青 ----
style = {
    "id": "business-office-v1",
    "route": "layered",
    "palette": {
        "background": TILE,
        "primary": NAVY,
        "secondary": NAVY,
        "accent": NAVY,
        "highlight": NAVY,
        "info": NAVY,
        "success": NAVY,
        "surface": TILE,
        "porcelain": NAVY,
        "porcelain_dark": GRAPHITE,
    },
    "glyph": {
        "kind": "line",
        "color": NAVY,
        "fill": 0.56,
        "line_ratio": 0.045,
        "line_max_cover": 0.62,
        "palette_tolerance": 120,
        "fill_tolerance": 0.25,
    },
    "background": {"kind": "solid", "color": TILE},
    "negative": ["文字", "汉字", "字母", "数字", "标签", "水印", "阴影", "渐变", "多色"],
    "prompt": "商务单色线性图标，深藏青细线，几何精确，留白充足，无渐变无装饰",
}

idx = json.load(open(os.path.join(SKILL, "assets", "procedural", "index.json"), encoding="utf-8"))

icons = []
for s in idx["specs"]:
    item = {
        "name": s["name"],
        "bundle": s["bundle"],
        "desc": s["desc"],
        "class": "A",
        "procedural": "assets/procedural/" + s["spec"],
    }
    if s.get("entry"):
        item["entry"] = s["entry"]
    icons.append(item)

with open(os.path.join(OUT, "icons.json"), "w", encoding="utf-8") as f:
    json.dump({"style": style, "icons": icons}, f, ensure_ascii=False, indent=2)
print("icons:", len(icons))

os.makedirs(os.path.join(OUT, "assets", "procedural"), exist_ok=True)
for name in os.listdir(os.path.join(SKILL, "assets", "procedural")):
    if name.endswith(".json"):
        shutil.copy(os.path.join(SKILL, "assets", "procedural", name),
                    os.path.join(OUT, "assets", "procedural", name))

dst = os.path.join(OUT, "icons")
os.makedirs(dst, exist_ok=True)
shutil.copy(os.path.join(SKILL, "assets", "native", "icons", "icon_mask.svg"),
            os.path.join(dst, "icon_mask.svg"))
os.makedirs(os.path.join(dst, "other_icons"), exist_ok=True)
shutil.copy(os.path.join(SKILL, "assets", "native", "icons", "other_icons", "icon_mask.png"),
            os.path.join(dst, "other_icons", "icon_mask.png"))
print("native mask copied")
