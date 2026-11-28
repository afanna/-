"""S006 商务办公：壁纸、锁屏/桌面 DSL、元数据与图标清单生成。"""
import json
import os
import shutil

from PIL import Image

OUT = r"D:\down\主题生成物\S006-商务办公"
SKILL = r"C:\Users\afan\AppData\Roaming\xiaoyiWorkDebug\users\0da15bd2dffe198c\xiaoyiwork\agent\workspace\skills\harmonyos-theme-lockscreen-win"

W, H = 1440, 3120
SW = 540

NAVY = "#1B2A3A"
GRAPHITE = "#4A525C"
HAIRLINE = "#C3CBD5"
TILE = "#F0F2F5"


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(stops, width=W, height=H):
    stops = sorted(stops)
    rows = []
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
        rows.append(c)
    im = Image.new("RGB", (width, height))
    px = im.load()
    for y, c in enumerate(rows):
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


def save(im, rel, quality=95):
    p = os.path.join(OUT, rel.replace("/", os.sep))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    im.save(p, quality=quality)
    print("saved", rel, im.size)


def dump(obj, rel):
    p = os.path.join(OUT, rel.replace("/", os.sep))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
    print("saved", rel)


# ---------- 壁纸 ----------
lock = vgrad([
    (0.00, (241, 244, 248)),
    (0.30, (235, 239, 244)),
    (0.66, (223, 228, 234)),
    (1.00, (210, 216, 223)),
])
lock = add_grain(lock, 2)

home = vgrad([
    (0.00, (244, 246, 249)),
    (0.50, (239, 242, 246)),
    (1.00, (231, 235, 240)),
])
home = add_grain(home, 2)

save(lock, "lock/base/resources/lock_wallpaper_0.jpg")
save(lock, "lock/base/resources/unlock_wallpaper_0.jpg")
save(home, "home/base/resources/home_wallpaper_0.jpg")
save(home, "preview/base/cover.jpg")

# ---------- 锁屏 DSL ----------
AXIS_X = 78
TIME_Y = 470
DATE_Y = 646
DIV_Y = 716
DIV_W = 264


def alpha_anim(name, start, end, delay):
    return {
        "nodeName": "AlphaAnimation",
        "attributes": {"delay": str(delay), "repeat": "1"},
        "childNodes": [
            {"nodeName": "Alpha", "attributes": {"a": str(start), "time": "0"}, "childNodes": []},
            {"nodeName": "Alpha", "attributes": {"a": str(end), "time": str(700)}, "childNodes": []},
        ],
    }


def pos_anim(dy, delay):
    return {
        "nodeName": "PositionAnimation",
        "attributes": {"delay": str(delay), "repeat": "1"},
        "childNodes": [
            {"nodeName": "Position", "attributes": {"x": "0", "y": str(dy), "time": "0"}, "childNodes": []},
            {"nodeName": "Position", "attributes": {"x": "0", "y": "0", "time": "800"}, "childNodes": []},
        ],
    }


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
            "attributes": {"name": "lockTime", "format": "HH:mm", "size": "132", "color": NAVY,
                           "x": str(AXIS_X), "y": str(TIME_Y), "align": "left"},
            "childNodes": [alpha_anim("lockTime", 0, 255, 0), pos_anim(12, 0)],
        },
        {
            "nodeName": "DateTime",
            "attributes": {"name": "lockDate", "format": "M月d日 EEEE", "size": "30", "color": GRAPHITE,
                           "x": str(AXIS_X), "y": str(DATE_Y), "align": "left"},
            "childNodes": [alpha_anim("lockDate", 0, 255, 120), pos_anim(12, 120)],
        },
        {
            "nodeName": "Rectangle",
            "attributes": {"name": "lockRule", "x": str(AXIS_X), "y": str(DIV_Y),
                           "w": str(DIV_W), "h": "2", "fillColor": HAIRLINE, "alpha": "255"},
            "childNodes": [
                {
                    "nodeName": "SizeAnimation",
                    "attributes": {"delay": "360", "repeat": "1"},
                    "childNodes": [
                        {"nodeName": "Size", "attributes": {"w": "0", "h": "2", "time": "0"}, "childNodes": []},
                        {"nodeName": "Size", "attributes": {"w": str(DIV_W), "h": "2", "time": "620"}, "childNodes": []},
                    ],
                }
            ],
        },
        {
            "nodeName": "ExternalCommands",
            "attributes": {},
            "childNodes": [
                {
                    "nodeName": "Trigger",
                    "attributes": {"action": "resume"},
                    "childNodes": [
                        {"nodeName": "Command", "attributes": {"target": "lockTime.animation", "value": "play"}, "childNodes": []},
                        {"nodeName": "Command", "attributes": {"target": "lockDate.animation", "value": "play"}, "childNodes": []},
                        {"nodeName": "Command", "attributes": {"target": "lockRule.animation", "value": "play"}, "childNodes": []},
                    ],
                },
                {
                    "nodeName": "Trigger",
                    "attributes": {"action": "pause"},
                    "childNodes": [
                        {"nodeName": "Command", "attributes": {"target": "lockTime.animation", "value": "stop"}, "childNodes": []},
                        {"nodeName": "Command", "attributes": {"target": "lockDate.animation", "value": "stop"}, "childNodes": []},
                        {"nodeName": "Command", "attributes": {"target": "lockRule.animation", "value": "stop"}, "childNodes": []},
                    ],
                },
            ],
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

dump(lock_script, "lock/base/script.json")
dump(home_script, "home/base/script.json")
dump(lock_manifest, "lock/manifest.json")
dump(home_manifest, "home/manifest.json")

# ---------- 元信息 ----------
dump({
    "id": "business_office_20261127",
    "origin": "online",
    "title": "$t:common_description_title",
    "description": "$t:common_description_description",
    "specVersion": "7.0",
    "version": 1,
    "apiVersion": 5,
}, "description.json")

dump({"common_description_title": "商务办公",
      "common_description_description": "深藏青与浅雾灰的商务主题，克制的左对齐排版与单色线性图标，适合上班使用"},
     "i18n/zh.json")
dump({"common_description_title": "Business Office",
      "common_description_description": "A composed business theme in navy and mist grey, with restrained left-aligned typography and monoline icons"},
     "i18n/en.json")

# ---------- 图标清单 ----------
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
        "porcelain_dark": NAVY,
    },
    "glyph": {
        "kind": "line",
        "color": NAVY,
        "fill": 0.56,
        "line_ratio": 0.05,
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
    item = {"name": s["name"], "bundle": s["bundle"], "desc": s["desc"], "class": "A",
            "procedural": "assets/procedural/" + s["spec"]}
    if s.get("entry"):
        item["entry"] = s["entry"]
    icons.append(item)
dump({"style": style, "icons": icons}, "icons.json")

os.makedirs(os.path.join(OUT, "assets", "procedural"), exist_ok=True)
for name in os.listdir(os.path.join(SKILL, "assets", "procedural")):
    if name.endswith(".json"):
        shutil.copy(os.path.join(SKILL, "assets", "procedural", name),
                    os.path.join(OUT, "assets", "procedural", name))

dst = os.path.join(OUT, "icons")
os.makedirs(dst, exist_ok=True)
shutil.copy(os.path.join(SKILL, "assets", "native", "icons", "icon_mask.svg"),
            os.path.join(dst, "icon_mask.svg"))

# other_icons：第三方兜底，浅灰圆角底板 + 全透明前景
other = os.path.join(dst, "other_icons")
os.makedirs(other, exist_ok=True)
shutil.copy(os.path.join(SKILL, "assets", "native", "icons", "other_icons", "icon_mask.png"),
            os.path.join(other, "icon_mask.png"))
print("done")
