# -*- coding: utf-8 -*-
"""S005 复古胶片：正式 script.json、manifest、description、i18n"""
import json
import os

ROOT = r"D:\down\主题生成物\S005-复古胶片"
PROJ = os.path.join(ROOT, "project")

SW, SH = 1080, 2340


def node(name, attrs, children=None):
    d = {"nodeName": name, "attributes": {k: str(v) for k, v in attrs.items()}}
    if children:
        d["childNodes"] = children
    return d


# ---------- 锁屏 ----------
content = [
    node("Image", {"name": "bg", "x": 0, "y": 0, "w": "#w", "h": "#h",
                   "src": "lock_wallpaper_0.jpg", "isBackground": "true",
                   "scaleType": "center_crop"}),

    # 常驻微颗粒浮动（循环氛围层）
    node("Image", {"name": "grain", "x": -86, "y": -187, "w": 1253, "h": 2714,
                   "src": "grain_layer.png", "alpha": 62}, [
        node("PositionAnimation", {"delay": 0, "repeat": 0}, [
            node("Position", {"x": -86, "y": -187, "time": 0}),
            node("Position", {"x": -46, "y": -152, "time": 9000}),
            node("Position", {"x": -86, "y": -187, "time": 18000}),
        ]),
    ]),

    # 点击触发的漏光扫过
    node("Image", {"name": "leak", "x": 0, "y": 0, "w": "#w", "h": "#h",
                   "src": "leak_glow.png", "alpha": 0}, [
        node("AlphaAnimation", {"delay": 0, "repeat": 1}, [
            node("Alpha", {"a": 0, "time": 0}),
            node("Alpha", {"a": 158, "time": 420}),
            node("Alpha", {"a": 0, "time": 1200}),
        ]),
    ]),

    # 时间：大号奶油白
    node("DateTime", {"name": "tm", "format": "HH:mm", "size": 176,
                      "color": "#F7EBD7", "x": 540, "y": 505, "align": "center"}),
    # 时间与日期之间的细装饰线
    node("Rectangle", {"name": "rule", "x": 430, "y": 726, "w": 220, "h": 3,
                       "fillColor": "#C08A4A", "alpha": 150}),
    # 日期
    node("DateTime", {"name": "dt", "format": "M月d日 EEEE", "size": 46,
                      "color": "#EFE0C8", "x": 540, "y": 764, "align": "center"}),

    # 九十年代胶片相机日期戳（装饰，不替代系统时间）
    node("Text", {"name": "stamp", "text": "'97  8  16", "size": 40,
                  "color": "#E0763C", "x": 962, "y": 1930,
                  "textalign": "right", "rotation": -3, "shadowDx": 1,
                  "shadowDy": 1, "shadowRadius": 2, "shadowColor": "#3A1C0C"}),
]

lock_children = [
    node("Group", {"name": "content", "x": 0, "y": 0, "w": SW, "h": SH}, content),

    # 显影遮罩：亮屏时从暗到清
    node("Image", {"name": "veil", "x": 0, "y": 0, "w": "#w", "h": "#h",
                   "src": "veil.png", "alpha": 0}, [
        node("AlphaAnimation", {"delay": 0, "repeat": 1}, [
            node("Alpha", {"a": 210, "time": 0}),
            node("Alpha", {"a": 0, "time": 820}),
        ]),
    ]),

    # 点击区（避开底部解锁与快捷工具区）
    node("Button", {"x": 0, "y": 300, "w": SW, "h": 1180}, [
        node("Trigger", {"action": "click"}, [
            node("Command", {"target": "leak.animation", "value": "play"}),
        ]),
    ]),

    # 上滑解锁
    node("Unlocker", {"name": "unlocker", "bounceInitSpeed": 2000,
                      "bounceAcceleration": 3000}, [
        node("StartPoint", {"x": 0, "y": 1880, "w": SW, "h": 460}),
        node("EndPoint", {"x": 0, "y": 300, "w": SW, "h": 460}),
    ]),

    # 亮屏触发显影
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
        node("Image", {"name": "bg", "x": 0, "y": 0, "w": "#w", "h": "#h",
                       "src": "home_wallpaper_0.jpg", "isBackground": "true",
                       "scaleType": "center_crop"}),
        # 桌面也保留极轻的颗粒层，与锁屏同源
        node("Image", {"name": "grain", "x": -86, "y": -187, "w": 1253, "h": 2714,
                       "src": "home_grain.png", "alpha": 40}, [
            node("PositionAnimation", {"delay": 0, "repeat": 0}, [
                node("Position", {"x": -86, "y": -187, "time": 0}),
                node("Position", {"x": -52, "y": -160, "time": 11000}),
                node("Position", {"x": -86, "y": -187, "time": 22000}),
            ]),
        ]),
    ],
}
os.makedirs(os.path.join(PROJ, "home", "base"), exist_ok=True)
with open(os.path.join(PROJ, "home", "base", "script.json"), "w", encoding="utf-8") as f:
    json.dump(home_script, f, ensure_ascii=False, indent=2)

# ---------- manifests ----------
with open(os.path.join(PROJ, "lock", "manifest.json"), "w", encoding="utf-8") as f:
    json.dump({
        "type": "script",
        "image": {"src": "unlock_wallpaper_0.jpg"},
        "clockVisible": False,
        "quickToolsVisible": True,
        "formVisible": False,
        "wallpaperTouchable": True,
    }, f, ensure_ascii=False, indent=2)

with open(os.path.join(PROJ, "home", "manifest.json"), "w", encoding="utf-8") as f:
    json.dump({
        "type": "script",
        "image": {"src": "home_wallpaper_0.jpg"},
        "wallpaperTouchable": False,
    }, f, ensure_ascii=False, indent=2)

# ---------- description / i18n ----------
with open(os.path.join(PROJ, "description.json"), "w", encoding="utf-8") as f:
    json.dump({
        "id": "20261127S005RETROFILM",
        "origin": "online",
        "title": "$t:common_description_title",
        "description": "$t:common_description_description",
        "specVersion": "7.0",
        "version": 1,
        "apiVersion": 5,
    }, f, ensure_ascii=False, indent=2)

os.makedirs(os.path.join(PROJ, "i18n"), exist_ok=True)
for lang, title, desc in [
    ("zh", "拾光·胶片",
     "上世纪九十年代胶片摄影的怀旧质感：暖琥珀色调、细密颗粒与柔和漏光，含互动锁屏、桌面壁纸与整套图标。"),
    ("en", "Film Memory",
     "A nostalgic 1990s film-photography feel with warm amber tones, fine grain and soft light leaks: interactive lock screen, wallpaper and a full icon set."),
]:
    with open(os.path.join(PROJ, "i18n", lang + ".json"), "w", encoding="utf-8") as f:
        json.dump({
            "common_description_title": title,
            "common_description_description": desc,
        }, f, ensure_ascii=False, indent=2)

# ---------- animation intents ----------
with open(os.path.join(PROJ, "animation_intents.json"), "w", encoding="utf-8") as f:
    json.dump({"grain": "loop"}, f, ensure_ascii=False, indent=2)

print("lock script bytes:", os.path.getsize(os.path.join(PROJ, "lock", "base", "script.json")))
