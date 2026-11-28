import json, os

OUT = r"D:\down\主题生成物\S001-极简主义"
SW, SH = 540, 1170
CHARCOAL = "#1C1E20"
GREY = "#5A5E63"

# 排版轴线：左对齐基准，时间与日期共用同一条竖线
AXIS_X = 78
TIME_Y = 470
DATE_Y = 662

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
        {
            "nodeName": "DateTime",
            "attributes": {"format": "HH:mm", "size": "132", "color": CHARCOAL,
                           "x": str(AXIS_X), "y": str(TIME_Y), "align": "left"},
            "childNodes": [],
        },
        {
            "nodeName": "DateTime",
            "attributes": {"format": "M月d日 EEEE", "size": "30", "color": GREY,
                           "x": str(AXIS_X), "y": str(DATE_Y), "align": "left"},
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
    "id": "minimal_cool_20261127",
    "origin": "online",
    "title": "$t:common_description_title",
    "description": "$t:common_description_description",
    "specVersion": "7.0",
    "version": 1,
    "apiVersion": 5,
}

i18n_zh = {
    "common_description_title": "极简主义",
    "common_description_description": "冷灰与炭黑的极简主题，大面积留白，锁屏、壁纸与图标统一克制",
}
i18n_en = {
    "common_description_title": "Minimalism",
    "common_description_description": "A minimal theme in cool grey and charcoal, with generous whitespace across lock screen, wallpaper and icons",
}


def dump(obj, rel):
    p = os.path.join(OUT, rel.replace("/", os.sep))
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
