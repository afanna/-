# -*- coding: utf-8 -*-
"""S028 独立插画·森林：锁屏与桌面的正式 script.json 生成（一次性脚本）。

虚拟坐标：screenWidth=720，虚拟高 1560；资源落盘为 1440×3120。
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VW, VH = 720, 1560


def img(name, src, x, y, w, h, extra=None, anim=None):
    a = {"name": name, "src": src, "x": str(x), "y": str(y), "w": str(w), "h": str(h)}
    if extra:
        a.update(extra)
    node = {"nodeName": "Image", "attributes": a, "childNodes": anim or []}
    return node


def pos_anim(frames, delay=0, repeat=0):
    return {
        "nodeName": "PositionAnimation",
        "attributes": {"delay": str(delay), "repeat": str(repeat)},
        "childNodes": [
            {"nodeName": "Position", "attributes": {"x": str(x), "y": str(y), "time": str(t)},
             "childNodes": []} for x, y, t in frames
        ],
    }


def alpha_anim(frames, delay=0, repeat=0):
    return {
        "nodeName": "AlphaAnimation",
        "attributes": {"delay": str(delay), "repeat": str(repeat)},
        "childNodes": [
            {"nodeName": "Alpha", "attributes": {"a": str(a), "time": str(t)}, "childNodes": []}
            for a, t in frames
        ],
    }


def rot_anim(frames, delay=0, repeat=0):
    return {
        "nodeName": "RotationAnimation",
        "attributes": {"delay": str(delay), "repeat": str(repeat)},
        "childNodes": [
            {"nodeName": "Rotation", "attributes": {"angle": str(ang), "time": str(t)},
             "childNodes": []} for ang, t in frames
        ],
    }


FOG_TILE = 1080  # 雾带在虚拟坐标下的显示宽度，等于其横向无缝周期


def fog_pair(name, src, y, h, speed_ms, alpha):
    """两条同图错位铺满，各自左移一个周期后无缝衔接。"""
    nodes = []
    for i in range(2):
        x0 = i * FOG_TILE
        nodes.append(img(
            "%s_%d" % (name, i), src, x0, y, FOG_TILE, h,
            extra={"alpha": str(alpha)},
            anim=[pos_anim([(x0, y, 0), (x0 - FOG_TILE, y, speed_ms)], delay=0, repeat=0)],
        ))
    return nodes


def fireflies():
    spots = [
        (96, 690, 42, 5200, 0), (196, 905, 30, 6100, 700), (612, 742, 36, 5600, 1400),
        (520, 940, 26, 6600, 300), (300, 640, 34, 5900, 2100), (660, 1060, 28, 7000, 900),
        (140, 1080, 32, 6300, 2600), (420, 800, 24, 5400, 3300), (250, 1180, 34, 6800, 1800),
        (580, 1210, 26, 6200, 4000), (470, 1105, 22, 7200, 3000), (120, 860, 26, 5800, 4600),
    ]
    nodes = []
    for i, (x, y, size, dur, delay) in enumerate(spots):
        nodes.append(img(
            "firefly_%02d" % i, "firefly.png", x, y, size, size,
            extra={"alpha": "0"},
            anim=[
                pos_anim([(x, y, 0), (x + 10, y - 46, dur // 2), (x, y - 92, dur)], repeat=0),
                alpha_anim([(0, 0), (230, dur // 6), (60, dur // 2), (235, dur * 5 // 6), (0, dur)],
                           delay=delay, repeat=0),
            ],
        ))
    return nodes


def build_lock():
    nodes = [
        img("bg", "lock_wallpaper_0.jpg", 0, 0, VW, VH,
            extra={"isBackground": "true", "scaleType": "center_crop"}),
        img("sunBeam", "beam.png", -150, -60, 900, 1600,
            extra={"alpha": "0"},
            anim=[alpha_anim([(70, 0), (128, 5200), (78, 10400)], repeat=0)]),
    ]
    nodes += fog_pair("fogFar", "fog_far.png", 300, 380, 76000, 150)
    nodes += fog_pair("fogMid", "fog_mid.png", 470, 310, 48000, 130)
    nodes += fog_pair("fogNear", "fog_near.png", 690, 240, 30000, 105)
    nodes += fireflies()
    nodes += [
        {
            "nodeName": "DateTime",
            "attributes": {
                "name": "clockText", "format": "HH:mm", "size": "176", "color": "#1C3B2C",
                "x": "62", "y": "470", "align": "left", "alignV": "top",
            },
            "childNodes": [],
        },
        {
            "nodeName": "DateTime",
            "attributes": {
                "name": "dateText", "format": "M月d日 EEEE", "size": "30", "color": "#24483A",
                "x": "66", "y": "700", "align": "left", "alignV": "top",
            },
            "childNodes": [],
        },
        {
            "nodeName": "Text",
            "attributes": {
                "name": "hintText", "text": "上滑解锁", "size": "20", "color": "#E9F1E2",
                "x": "360", "y": "1440", "align": "center", "alignV": "top",
                "textalign": "center",
            },
            "childNodes": [],
        },
        {
            "nodeName": "Button",
            "attributes": {"name": "unlockZone", "x": "0", "y": "1250", "w": str(VW), "h": "310"},
            "childNodes": [
                {
                    "nodeName": "Trigger",
                    "attributes": {"action": "click"},
                    "childNodes": [
                        {"nodeName": "ExternCommand", "attributes": {"command": "unlock"}}
                    ],
                }
            ],
        },
    ]
    return {"nodeName": "Lockscreen",
            "attributes": {"screenWidth": str(VW), "frameRate": "60", "vibrate": "false"},
            "childNodes": nodes}


def build_home():
    nodes = [
        img("bg", "home_wallpaper_0.jpg", 0, 0, VW, VH,
            extra={"isBackground": "true", "scaleType": "center_crop"}),
        img("lightSpot", "spot.png", 430, 210, 470, 470,
            extra={"alpha": "0"},
            anim=[alpha_anim([(60, 0), (120, 4600), (70, 9200)], repeat=0)]),
    ]
    nodes += fog_pair("fogGround", "fog_ground.png", 980, 300, 42000, 110)

    leaves = [
        ("leafA", "leaf_a.png", 640, 150, 84, 114, 10200, 0, 26),
        ("leafB", "leaf_b.png", 560, 90, 66, 92, 11800, 1500, -20),
        ("leafC", "leaf_a.png", 700, 430, 58, 80, 13400, 3400, 34),
        ("leafD", "leaf_b.png", 470, 560, 48, 66, 12600, 6200, -30),
    ]
    for name, src, x, y, w, h, dur, delay, spin in leaves:
        nodes.append(img(
            name, src, x, y, w, h, extra={"alpha": "0"},
            anim=[
                pos_anim([(x, y, 0), (x - 260, y + 300, dur // 2), (x - 470, y + 560, dur)],
                         delay=delay, repeat=0),
                rot_anim([(0, 0), (spin, dur // 2), (spin * 2, dur)], delay=delay, repeat=0),
                alpha_anim([(0, 0), (215, 900), (215, dur - 1200), (0, dur)],
                           delay=delay, repeat=0),
            ],
        ))
    return {"nodeName": "Wallpaper",
            "attributes": {"screenWidth": str(VW), "frameRate": "60"},
            "childNodes": nodes}


def main():
    lock_dir = os.path.join(ROOT, "lock", "base")
    home_dir = os.path.join(ROOT, "home", "base")
    os.makedirs(lock_dir, exist_ok=True)
    os.makedirs(home_dir, exist_ok=True)

    with open(os.path.join(lock_dir, "script.json"), "w", encoding="utf-8") as f:
        json.dump(build_lock(), f, ensure_ascii=False, indent=2)
    with open(os.path.join(home_dir, "script.json"), "w", encoding="utf-8") as f:
        json.dump(build_home(), f, ensure_ascii=False, indent=2)

    lock_manifest = {
        "type": "script",
        "image": {"src": "unlock_wallpaper_0.jpg"},
        "clockVisible": False,
        "quickToolsVisible": True,
        "formVisible": False,
        "wallpaperTouchable": True,
    }
    with open(os.path.join(ROOT, "lock", "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(lock_manifest, f, ensure_ascii=False, indent=2)

    home_manifest = {
        "type": "script",
        "image": {"src": "home_wallpaper_0.jpg"},
        "wallpaperTouchable": False,
        "permissions": [],
    }
    with open(os.path.join(ROOT, "home", "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(home_manifest, f, ensure_ascii=False, indent=2)
    print("scripts written")


if __name__ == "__main__":
    main()
