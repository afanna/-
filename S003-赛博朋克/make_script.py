import json, os, sys

BASE = r"D:\down\主题生成物\S003-赛博朋克"
SW, SH = 540, 1170

CYAN = "#00E0FF"
MAGENTA = "#FF2E97"
WHITE = "#DCE6F0"

# 锁屏时间居中偏上，叠在天幕暗区（对应 1440 图上 y≈0.14~0.33 的暗带）
TIME_Y = 452
DATE_Y = 596


def build_lock(animated):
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
    ]

    time_node = {
        "nodeName": "DateTime",
        "attributes": {"format": "HH:mm", "size": "128", "color": CYAN,
                       "x": str(SW // 2), "y": str(TIME_Y), "align": "center"},
        "childNodes": [],
    }

    if animated:
        # 霓虹呼吸：青蓝时间在 60% ~ 100% 亮度之间缓慢循环
        time_node["attributes"]["name"] = "neonClock"
        time_node["attributes"]["alpha"] = "255"
        time_node["childNodes"] = [
            {
                "nodeName": "AlphaAnimation",
                "attributes": {"delay": "0", "repeat": "0"},
                "childNodes": [
                    {"nodeName": "Alpha", "attributes": {"time": "0", "a": "255"}, "childNodes": []},
                    {"nodeName": "Alpha", "attributes": {"time": "1600", "a": "150"}, "childNodes": []},
                    {"nodeName": "Alpha", "attributes": {"time": "3200", "a": "255"}, "childNodes": []},
                ],
            }
        ]

    nodes.append(time_node)

    date_node = {
        "nodeName": "DateTime",
        "attributes": {"format": "M月d日 EEEE", "size": "28", "color": WHITE,
                       "x": str(SW // 2), "y": str(DATE_Y), "align": "center"},
        "childNodes": [],
    }
    if animated:
        date_node["attributes"]["name"] = "neonDate"
        date_node["childNodes"] = [
            {
                "nodeName": "AlphaAnimation",
                "attributes": {"delay": "400", "repeat": "0"},
                "childNodes": [
                    {"nodeName": "Alpha", "attributes": {"time": "0", "a": "255"}, "childNodes": []},
                    {"nodeName": "Alpha", "attributes": {"time": "1600", "a": "170"}, "childNodes": []},
                    {"nodeName": "Alpha", "attributes": {"time": "3200", "a": "255"}, "childNodes": []},
                ],
            }
        ]
    nodes.append(date_node)

    # 洋红分隔短线，做赛博界面感的点缀
    nodes.append({
        "nodeName": "Rectangle",
        "attributes": {"x": str(SW // 2 - 60), "y": str(DATE_Y + 66), "w": "120", "h": "2",
                       "fillColor": MAGENTA},
        "childNodes": [],
    })

    return {
        "nodeName": "Lockscreen",
        "attributes": {"screenWidth": str(SW), "frameRate": "60", "vibrate": "false"},
        "childNodes": nodes,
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


def description(version_id):
    return {
        "id": version_id,
        "origin": "online",
        "title": "$t:common_description_title",
        "description": "$t:common_description_description",
        "specVersion": "7.0",
        "version": 1,
        "apiVersion": 5,
    }


i18n_zh = {
    "common_description_title": "赛博朋克",
    "common_description_description": "青蓝与洋红霓虹交织的夜晚赛博朋克城市主题，含壁纸、锁屏与霓虹图标",
}
i18n_en = {
    "common_description_title": "Cyberpunk",
    "common_description_description": "A cyberpunk night city in cyan and magenta neon, with lock screen, wallpaper and neon icons",
}


def dump(obj, rel, base=BASE):
    p = os.path.join(base, rel.replace("/", os.sep))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
    print(p, os.path.getsize(p))


variant = sys.argv[1] if len(sys.argv) > 1 else "static"
base = BASE if variant == "static" else os.path.join(BASE, "animated")

dump(build_lock(variant == "animated"), "lock/base/script.json", base)
dump(home, "home/base/script.json", base)
dump(lock_manifest, "lock/manifest.json", base)
dump(home_manifest, "home/manifest.json", base)
dump(description("cyberpunk_static_20261127" if variant == "static" else "cyberpunk_animated_20261127"),
     "description.json", base)
dump(i18n_zh, "i18n/zh.json", base)
dump(i18n_en, "i18n/en.json", base)
print("variant:", variant)
