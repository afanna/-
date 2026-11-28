import json, os, shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(r"D:\小艺Work工作空间\20261128102755\S031-milky\S031-超简约")
SKILL = Path(r"C:\Users\afan\AppData\Roaming\xiaoyiWorkDebug\users\0da15bd2dffe198c\xiaoyiwork\agent\workspace\skills\harmonyos-theme-lockscreen-win")
W, H = 1440, 3120
VW, VH = 540, 1170

INK = "#4A423A"
INK_SOFT = "#5A5147"
GLYPH = "#A79C90"
ICON_BG = "#FDFBF7"


def lerp(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def gradient(stops, w=W, h=H):
    ys = np.linspace(0.0, 1.0, h)
    ts = [s[0] for s in stops]
    cols = np.array([s[1] for s in stops], dtype=np.float64)
    out = np.zeros((h, 3))
    for c in range(3):
        out[:, c] = np.interp(ys, ts, cols[:, c])
    arr = np.repeat(out[:, None, :], w, axis=1)
    return arr


def radial_glow(w, h, cx, cy, radius, color, peak):
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / radius
    a = np.clip(1.0 - d, 0.0, 1.0) ** 2.2 * peak
    rgba = np.zeros((h, w, 4), dtype=np.float64)
    rgba[:, :, 0] = color[0]
    rgba[:, :, 1] = color[1]
    rgba[:, :, 2] = color[2]
    rgba[:, :, 3] = a
    return Image.fromarray(rgba.round().astype(np.uint8), "RGBA")


def add_grain(arr, amount=1.6, seed=7):
    rng = np.random.default_rng(seed)
    n = rng.normal(0.0, amount, arr.shape[:2])[:, :, None]
    return np.clip(arr + n, 0, 255)


def save_jpg(arr, path, quality=95):
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(arr.round().astype(np.uint8), "RGB").save(path, quality=quality, subsampling=0)
    print(path, os.path.getsize(path))


def save_png(im, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)
    print(path, os.path.getsize(path))


# ---------- 静态壁纸 ----------
lock_arr = gradient([
    (0.00, (251, 248, 244)),
    (0.30, (250, 246, 241)),
    (0.62, (245, 239, 232)),
    (1.00, (241, 233, 224)),
])
lock_arr = add_grain(lock_arr, 1.5, 7)

home_arr = gradient([
    (0.00, (253, 251, 248)),
    (0.45, (251, 248, 243)),
    (1.00, (247, 242, 236)),
])
home_arr = add_grain(home_arr, 1.3, 11)

lock_png = Image.fromarray(lock_arr.round().astype(np.uint8), "RGB")
home_png = Image.fromarray(home_arr.round().astype(np.uint8), "RGB")

save_jpg(lock_arr, ROOT / "lock/base/resources/lock_wallpaper_0.jpg")
save_jpg(lock_arr, ROOT / "lock/base/resources/unlock_wallpaper_0.jpg")
save_jpg(home_arr, ROOT / "home/base/resources/home_wallpaper_0.jpg")
save_jpg(lock_arr, ROOT / "preview/base/cover.jpg")
save_png(lock_png, ROOT / "static_preview/lock_static.png")
save_png(home_png, ROOT / "static_preview/home_static.png")

# ---------- 呼吸光叠加层（动态背景用） ----------
lock_glow = radial_glow(W, H, W * 0.52, H * 0.34, W * 0.95, (255, 253, 249), 34)
lock_glow.save(ROOT / "lock/base/resources/glow_lock.png")
print("lock glow ok")
home_glow = radial_glow(W, H, W * 0.30, H * 0.72, W * 1.05, (255, 254, 251), 26)
home_glow.save(ROOT / "home/base/resources/glow_home.png")
print("home glow ok")

# ---------- 图标清单 ----------
idx = json.load(open(SKILL / "assets/procedural/index.json", encoding="utf-8"))
style = {
    "id": "milky-minimal-v1",
    "route": "procedural",
    "palette": {
        "background": ICON_BG,
        "primary": GLYPH,
        "secondary": GLYPH,
        "accent": GLYPH,
        "highlight": GLYPH,
        "info": GLYPH,
        "success": GLYPH,
        "surface": ICON_BG,
        "porcelain": GLYPH,
        "porcelain_dark": "#B9AFA4",
    },
    "glyph": {
        "kind": "line",
        "color": GLYPH,
        "fill": 0.54,
        "line_ratio": 0.042,
        "line_max_cover": 0.55,
        "palette_tolerance": 120,
        "fill_tolerance": 0.25,
    },
    "background": {"kind": "solid", "color": ICON_BG},
    "negative": ["文字", "汉字", "字母", "数字", "标签", "水印", "阴影", "渐变", "多色"],
    "prompt": "极简单色线性图标，淡褐灰细线，几何精确，留白充足，无渐变无装饰",
}

icons = []
dst_proc = ROOT / "assets/procedural"
dst_proc.mkdir(parents=True, exist_ok=True)
for spec in idx["specs"]:
    item = {
        "name": spec["name"],
        "bundle": spec["bundle"],
        "desc": spec["desc"],
        "class": "A",
        "procedural": f"assets/procedural/{spec['spec']}",
    }
    if spec.get("entry"):
        item["entry"] = spec["entry"]
    icons.append(item)
    shutil.copy(SKILL / "assets/procedural" / spec["spec"], dst_proc / spec["spec"])

(ROOT / "icons.json").write_text(
    json.dumps({"style": style, "icons": icons}, ensure_ascii=False, indent=2), encoding="utf-8")
print("icons:", len(icons))

# ---------- DSL ----------
def node(name, attrs, children=None):
    return {"nodeName": name, "attributes": attrs, "childNodes": children or []}


def breathe(node_name="glow", delay=0):
    return node("AlphaAnimation", {"repeat": "0", "delay": str(delay)}, [
        node("Alpha", {"a": "120", "time": "0"}),
        node("Alpha", {"a": "235", "time": "4000"}),
        node("Alpha", {"a": "120", "time": "8000"}),
    ])


lock = node("Lockscreen", {"screenWidth": str(VW), "frameRate": "30", "vibrate": "false"}, [
    node("Image", {"src": "lock_wallpaper_0.jpg", "isFullScreenNode": "true",
                   "isBackground": "true", "scaleType": "center_crop"}),
    node("Image", {"name": "lock_glow", "src": "glow_lock.png", "w": str(VW), "h": str(VH),
                   "x": "0", "y": "0", "scaleType": "fill"}, [breathe()]),
    node("DateTime", {"format": "HH:mm", "size": "168", "color": INK,
                      "x": str(VW // 2), "y": "330", "align": "center"}),
    node("DateTime", {"format": "M月d日 EEEE", "size": "34", "color": INK_SOFT,
                      "x": str(VW // 2), "y": "546", "align": "center"}),
    node("Text", {"text": "上滑解锁", "size": "24", "color": "#8B8076",
                  "x": str(VW // 2), "y": "1076", "align": "center"}),
    node("Unlocker", {"name": "milky_unlock", "bounceInitSpeed": "100",
                      "bounceAcceleration": "10"}, [
        node("StartPoint", {"x": "0", "y": str(int(VH * 0.78)), "w": str(VW), "h": str(int(VH * 0.22))}),
        node("EndPoint", {"x": "0", "y": "60", "w": str(VW), "h": str(int(VH * 0.86))}),
    ]),
])

home = node("Wallpaper", {"screenWidth": str(VW), "frameRate": "30"}, [
    node("Image", {"src": "home_wallpaper_0.jpg", "isFullScreenNode": "true",
                   "isBackground": "true", "scaleType": "center_crop"}),
    node("Image", {"name": "home_glow", "src": "glow_home.png", "w": str(VW), "h": str(VH),
                   "x": "0", "y": "0", "scaleType": "fill"}, [
        node("AlphaAnimation", {"repeat": "0", "delay": "0"}, [
            node("Alpha", {"a": "140", "time": "0"}),
            node("Alpha", {"a": "225", "time": "5000"}),
            node("Alpha", {"a": "140", "time": "10000"}),
        ]),
    ]),
])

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
    "id": "milky_pure_minimal_20261128",
    "origin": "online",
    "title": "$t:common_description_title",
    "description": "$t:common_description_description",
    "specVersion": "7.0",
    "version": 1,
    "apiVersion": 5,
}
i18n_zh = {
    "common_description_title": "超简约·奶白",
    "common_description_description": "整片奶白的纯色极简主题，几乎无图案，图标淡入纸面，锁屏与桌面带极轻的呼吸光",
}
i18n_en = {
    "common_description_title": "Pure Milky",
    "common_description_description": "An all-milky pure color minimal theme with almost no pattern, softly faded icons and a barely visible breathing glow",
}
intents = {
    "lock_glow": "loop",
    "lock": {"node": "lock_glow", "type": "alpha", "loop": True, "sound": False,
             "duration_seconds": 8, "fps": 15},
    "home": {"node": "home_glow", "type": "alpha", "loop": True, "sound": False,
             "duration_seconds": 10, "fps": 15},
}


def dump(obj, rel):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
    print(p, p.stat().st_size)


dump(lock, "lock/base/script.json")
dump(home, "home/base/script.json")
dump(lock_manifest, "lock/manifest.json")
dump(home_manifest, "home/manifest.json")
dump(description, "description.json")
dump(i18n_zh, "i18n/zh.json")
dump(i18n_en, "i18n/en.json")
dump(intents, "animation_intents.json")
