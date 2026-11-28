import json, os
from PIL import Image

ROOT = r"D:\down\主题生成物\S005-复古胶片"
PROJ = os.path.join(ROOT, "project")
LOCK_RES = os.path.join(PROJ, "lock", "base", "resources")

# 亮屏渐显用的暗色遮罩
Image.new("RGB", (8, 8), (26, 22, 17)).save(os.path.join(LOCK_RES, "veil.png"))

SW = 1080
SH = 2340  # 1080 * 3120/1440


def node(name, attrs, children=None):
    d = {"nodeName": name, "attributes": {k: str(v) for k, v in attrs.items()}}
    if children:
        d["childNodes"] = children
    return d


# ---------- 锁屏 ----------
content = [
    # 背景壁纸
    node("Image", {"x": 0, "y": 0, "w": "#w", "h": "#h", "src": "lock_wallpaper_0.jpg",
                   "isBackground": "true", "scaleType": "center_crop"}),

    # 常驻颗粒层（缓慢漂移，循环）
    node("Image", {"name": "grain", "x": -86, "y": -187, "w": 1253, "h": 2714,
                   "src": "grain_layer.png", "alpha": 62}, [
        node("PositionAnimation", {"delay": 0, "repeat": 0}, [
            node("Position", {"x": -86, "y": -187, "time": 0}),
            node("Position", {"x": -46, "y": -150, "time": 9000}),
            node("Position", {"x": -86, "y": -187, "time": 18000}),
        ]),
    ]),

    # 漏光扫过层（点击触发）
    node("Image", {"name": "leak", "x": 0, "y": 0, "w": "#w", "h": "#h",
                   "src": "leak_glow.png", "alpha": 0}, [
        node("AlphaAnimation", {"delay": 0, "repeat": 1}, [
            node("Alpha", {"a": 0, "time": 0}),
            node("Alpha", {"a": 150, "time": 420}),
            node("Alpha", {"a": 0, "time": 1200}),
        ]),
    ]),

    # 时间
    node("DateTime", {"name": "tm", "format": "HH:mm", "size": 168, "color": "#F6EAD6",
                      "x": 0, "y": 430, "width": "#w", "align": "center"}),
    # 日期
    node("DateTime", {"name": "dt", "format": "M月d日 EEEE", "size": 44, "color": "#EFE0C8",
                      "x": 0, "y": 650, "width": "#w", "align": "center"}),

    # 九十年代胶片日期戳装饰
    node("Text", {"name": "stamp", "text": "'97  8  16", "size": 40, "color": "#E0763C",
                  "x": 0, "y": 1960, "width": "#w", "textalign": "right", "rotation": -3}),
]

lock_children = [
    node("Group", {"name": "content", "x": 0, "y": 0, "w": SW, "h": SH}, content),
    # 亮屏渐显遮罩
    node("Image", {"name": "veil", "x": 0, "y": 0, "w": "#w", "h": "#h",
                   "src": "veil.png", "alpha": 0}, [
        node("AlphaAnimation", {"delay": 0, "repeat": 1}, [
            node("Alpha", {"a": 205, "time": 0}),
            node("Alpha", {"a": 0, "time": 820}),
        ]),
    ]),
    # 点击区
    node("Button", {"x": 0, "y": 0, "w": "#w", "h": "#h"}, [
        node("Trigger", {"action": "click"}, [
            node("Command", {"target": "leak.animation", "value": "play"}),
        ]),
    ]),
    # 上滑解锁
    node("Unlocker", {"name": "unlocker", "bounceInitSpeed": 2000, "bounceAcceleration": 3000}, [
        node("StartPoint", {"x": 0, "y": 1900, "w": SW, "h": 440}),
        node("EndPoint", {"x": 0, "y": 200, "w": SW, "h": 440}),
    ]),
    # 亮屏触发
    node("ExternalCommands", {}, [
        node("Trigger", {"action": "resume"}, [
            node("Command", {"target": "veil.animation", "value": "play"}),
        ]),
    ]),
]

lock_script = {
    "nodeName": "Lockscreen",
    "attributes": {"screenWidth": str(SW), "frameRate": "60", "vibrate": "false"},
    "childNodes": lock_children,
}

os.makedirs(os.path.join(PROJ, "lock", "base"), exist_ok=True)
with open(os.path.join(PROJ, "lock", "base", "script.json"), "w", encoding="utf-8") as f:
    json.dump(lock_script, f, ensure_ascii=False, indent=2)

# ---------- 桌面 ----------
home_script = {
    "nodeName": "Wallpaper",
    "attributes": {"screenWidth": str(SW)},
    "childNodes": [
        node("Image", {"x": 0, "y": 0, "w": "#w", "h": "#h", "src": "home_wallpaper_0.jpg",
                       "isBackground": "true", "scaleType": "center_crop"}),
    ],
}
os.makedirs(os.path.join(PROJ, "home", "base"), exist_ok=True)
with open(os.path.join(PROJ, "home", "base", "script.json"), "w", encoding="utf-8") as f:
    json.dump(home_script, f, ensure_ascii=False, indent=2)

# ---------- manifests ----------
lock_manifest = {
    "type": "script",
    "image": {"src": "unlock_wallpaper_0.jpg"},
    "clockVisible": False,
    "quickToolsVisible": True,
    "formVisible": False,
    "wallpaperTouchable": True,
}
with open(os.path.join(PROJ, "lock", "manifest.json"), "w", encoding="utf-8") as f:
    json.dump(lock_manifest, f, ensure_ascii=False, indent=2)

home_manifest = {
    "type": "script",
    "image": {"src": "home_wallpaper_0.jpg"},
    "wallpaperTouchable": False,
}
with open(os.path.join(PROJ, "home", "manifest.json"), "w", encoding="utf-8") as f:
    json.dump(home_manifest, f, ensure_ascii=False, indent=2)

# ---------- description / i18n ----------
desc = {
    "id": "20261127S005RETROFILM",
    "origin": "online",
    "title": "$t:common_description_title",
    "description": "$t:common_description_description",
    "specVersion": "7.0",
    "version": 1,
    "apiVersion": 5,
}
with open(os.path.join(PROJ, "description.json"), "w", encoding="utf-8") as f:
    json.dump(desc, f, ensure_ascii=False, indent=2)

os.makedirs(os.path.join(PROJ, "i18n"), exist_ok=True)
for lang, title, d in [
    ("zh", "拾光·胶片", "上世纪九十年代胶片摄影的怀旧质感，暖琥珀色调、细密颗粒与柔和漏光，含锁屏、桌面壁纸与整套图标。"),
    ("en", "Film Memory", "Nostalgic 1990s film photography feel: warm amber tones, fine grain and soft light leaks, with lock screen, wallpaper and icons."),
]:
    with open(os.path.join(PROJ, "i18n", lang + ".json"), "w", encoding="utf-8") as f:
        json.dump({
            "common_description_title": title,
            "common_description_description": d,
        }, f, ensure_ascii=False, indent=2)

# ---------- animation intents ----------
with open(os.path.join(PROJ, "animation_intents.json"), "w", encoding="utf-8") as f:
    json.dump({"grain": "loop"}, f, ensure_ascii=False, indent=2)

print("script.json lock bytes:", os.path.getsize(os.path.join(PROJ, "lock", "base", "script.json")))
