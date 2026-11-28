import json, os

BASE = r"D:\down\主题生成物\S002-中式水墨"
SW, SH = 540, 1170

INK = "#1A1D22"      # 浓墨
MID = "#3D4349"      # 中墨
LIGHT = "#6E767E"    # 淡墨
CINNABAR = "#A8382A" # 朱砂

# 题款区：屏幕右侧竖向留白（对应 1440 宽图上 x≈0.56~0.98，y≈0.56~0.74 的宣纸区）
AXIS_X = 432

lock = {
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
        # 时间：题款位置，浓墨
        {
            "nodeName": "DateTime",
            "attributes": {"format": "HH:mm", "size": "78", "color": INK,
                           "x": str(AXIS_X), "y": "660", "align": "left"},
            "childNodes": [],
        },
        # 日期：时间下方一行，中墨
        {
            "nodeName": "DateTime",
            "attributes": {"format": "M月d日 EEEE", "size": "26", "color": MID,
                           "x": str(AXIS_X), "y": "772", "align": "left"},
            "childNodes": [],
        },
        # 朱砂闲章：方寸小印，作点缀
        {
            "nodeName": "Rectangle",
            "attributes": {"x": str(AXIS_X), "y": "824", "w": "34", "h": "34",
                           "fillColor": CINNABAR, "cornerRadius": "2,2"},
            "childNodes": [],
        },
    ],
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
    "id": "ink_landscape_20261127",
    "origin": "online",
    "title": "$t:common_description_title",
    "description": "$t:common_description_description",
    "specVersion": "7.0",
    "version": 1,
    "apiVersion": 5,
}

i18n_zh = {
    "common_description_title": "中式水墨",
    "common_description_description": "远山薄雾一叶小舟的水墨山水主题，浓墨重彩，含壁纸、锁屏与水墨线描图标",
}
i18n_en = {
    "common_description_title": "Ink Landscape",
    "common_description_description": "A Chinese ink-wash landscape with distant mountains, drifting mist and a lone boat, across lock screen, wallpaper and icons",
}


def dump(obj, rel):
    p = os.path.join(BASE, rel.replace("/", os.sep))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
    print(p, os.path.getsize(p))


dump(lock, "lock/base/script.json")
dump(home, "home/base/script.json")
dump(lock_manifest, "lock/manifest.json")
dump(home_manifest, "home/manifest.json")
dump(description, "description.json")
dump(i18n_zh, "i18n/zh.json")
dump(i18n_en, "i18n/en.json")
