import json, os

BASE = r"D:\down\主题生成物\S008-国风建筑"
SW, SH = 540, 1170

GOLD = "#E8C766"       # 琉璃金（时间）
PALE = "#F3E4C2"       # 暖米金（日期）
DEEP = "#C9A227"       # 暗金

# 画面比例（1440x3120 壁纸按 center_crop 缩放到 540 宽）
# 檐口高光带在 y≈0.36 → 421；其上方 0.04~0.32 为暗区，放日期时间
TIME_X, TIME_Y, TIME_SIZE = 486, 132, 96
DATE_X, DATE_Y, DATE_SIZE = 486, 262, 26
RULE_Y = 318
EAVE_GLOW_Y = 356   # eave_glow.png 高 130，垂直中心压在檐口高光上


def lock_nodes():
    nodes = [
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
        # 檐口金色流光：横向柔光带左右往复
        {
            "nodeName": "Image",
            "attributes": {"name": "eaveGlow", "src": "eave_glow.png",
                           "x": "0", "y": str(EAVE_GLOW_Y), "w": str(SW), "h": "130",
                           "alpha": "150"},
            "childNodes": [
                {
                    "nodeName": "PositionAnimation",
                    "attributes": {"delay": "0", "repeat": "0"},
                    "childNodes": [
                        {"nodeName": "Position", "attributes": {"x": "-46", "y": "0", "time": "0"}, "childNodes": []},
                        {"nodeName": "Position", "attributes": {"x": "46", "y": "0", "time": "4500"}, "childNodes": []},
                        {"nodeName": "Position", "attributes": {"x": "-46", "y": "0", "time": "9000"}, "childNodes": []},
                    ],
                },
            ],
        },
        # 时间后方的金色光晕（呼吸）
        {
            "nodeName": "Image",
            "attributes": {"name": "haloA", "src": "halo_0.png",
                           "x": "236", "y": "34", "w": "300", "h": "300", "alpha": "90"},
            "childNodes": [
                {
                    "nodeName": "AlphaAnimation",
                    "attributes": {"delay": "0", "repeat": "0"},
                    "childNodes": [
                        {"nodeName": "Alpha", "attributes": {"time": "0", "a": "90"}, "childNodes": []},
                        {"nodeName": "Alpha", "attributes": {"time": "3000", "a": "150"}, "childNodes": []},
                        {"nodeName": "Alpha", "attributes": {"time": "6000", "a": "90"}, "childNodes": []},
                    ],
                },
            ],
        },
        {
            "nodeName": "Image",
            "attributes": {"name": "haloB", "src": "halo_1.png",
                           "x": "300", "y": "196", "w": "220", "h": "220", "alpha": "70"},
            "childNodes": [
                {
                    "nodeName": "AlphaAnimation",
                    "attributes": {"delay": "1200", "repeat": "0"},
                    "childNodes": [
                        {"nodeName": "Alpha", "attributes": {"time": "0", "a": "110"}, "childNodes": []},
                        {"nodeName": "Alpha", "attributes": {"time": "3000", "a": "55"}, "childNodes": []},
                        {"nodeName": "Alpha", "attributes": {"time": "6000", "a": "110"}, "childNodes": []},
                    ],
                },
            ],
        },
        # 时间：描金大号
        {
            "nodeName": "DateTime",
            "attributes": {"format": "HH:mm", "size": str(TIME_SIZE), "color": GOLD,
                           "x": str(TIME_X), "y": str(TIME_Y), "align": "right"},
            "childNodes": [],
        },
        # 日期：暖米金小号
        {
            "nodeName": "DateTime",
            "attributes": {"format": "M月d日 EEEE", "size": str(DATE_SIZE), "color": PALE,
                           "x": str(DATE_X), "y": str(DATE_Y), "align": "right"},
            "childNodes": [],
        },
        # 金色分隔细线，呼应檐线
        {
            "nodeName": "Rectangle",
            "attributes": {"x": "330", "y": str(RULE_Y), "w": "156", "h": "2",
                           "fillColor": DEEP},
            "childNodes": [],
        },
    ]

    resume = {
        "nodeName": "ExternalCommands",
        "attributes": {},
        "childNodes": [
            {
                "nodeName": "Trigger",
                "attributes": {"action": "resume"},
                "childNodes": [
                    {"nodeName": "Command", "attributes": {"target": "eaveGlow.animation", "value": "play"}, "childNodes": []},
                    {"nodeName": "Command", "attributes": {"target": "haloA.animation", "value": "play"}, "childNodes": []},
                    {"nodeName": "Command", "attributes": {"target": "haloB.animation", "value": "play"}, "childNodes": []},
                ],
            },
            {
                "nodeName": "Trigger",
                "attributes": {"action": "pause"},
                "childNodes": [
                    {"nodeName": "Command", "attributes": {"target": "eaveGlow.animation", "value": "stop"}, "childNodes": []},
                    {"nodeName": "Command", "attributes": {"target": "haloA.animation", "value": "stop"}, "childNodes": []},
                    {"nodeName": "Command", "attributes": {"target": "haloB.animation", "value": "stop"}, "childNodes": []},
                ],
            },
        ],
    }

    return {
        "nodeName": "Lockscreen",
        "attributes": {"screenWidth": str(SW), "frameRate": "60", "vibrate": "false"},
        "childNodes": [resume] + nodes,
    }


home = {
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
    "id": "palace_redwall_gold_20261127",
    "origin": "online",
    "title": "$t:common_description_title",
    "description": "$t:common_description_description",
    "specVersion": "7.0",
    "version": 1,
    "apiVersion": 5,
}

i18n_zh = {
    "common_description_title": "故宫红墙·金瓦檐",
    "common_description_description": "故宫宫墙红与金色琉璃瓦屋檐的古典主题，锁屏有檐口流光与金色光晕，含壁纸、锁屏与描金图标",
}
i18n_en = {
    "common_description_title": "Palace Red Wall",
    "common_description_description": "Classical Forbidden City theme with vermilion palace walls and golden glazed eaves, glowing eave light on the lock screen, plus wallpaper and gilded icons",
}

animation_intents = {"eaveGlow": "loop", "haloA": "loop", "haloB": "loop"}


def dump(obj, rel):
    p = os.path.join(BASE, rel.replace("/", os.sep))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
    print(rel, os.path.getsize(p))


dump(lock_nodes(), "lock/base/script.json")
dump(home, "home/base/script.json")
dump(lock_manifest, "lock/manifest.json")
dump(home_manifest, "home/manifest.json")
dump(description, "description.json")
dump(i18n_zh, "i18n/zh.json")
dump(i18n_en, "i18n/en.json")
dump(animation_intents, "animation_intents.json")
