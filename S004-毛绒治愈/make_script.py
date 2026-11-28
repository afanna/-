import json, os

BASE = r"D:\down\主题生成物\S004-毛绒治愈"
SW, SH = 540, 1170

COCOA = "#4A3122"   # 深可可棕：主文字
MILK = "#3F2919"    # 奶咖：副文字
BLUSH = "#F3C9C4"   # 奶粉点缀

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
            "attributes": {"format": "HH:mm", "size": "104", "color": COCOA,
                           "x": str(SW // 2), "y": "300", "align": "center"},
            "childNodes": [],
        },
        {
            "nodeName": "DateTime",
            "attributes": {"format": "M月d日 EEEE", "size": "30", "color": MILK,
                           "x": str(SW // 2), "y": "432", "align": "center"},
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
    "id": "plush_cozy_20261127",
    "origin": "online",
    "title": "$t:common_description_title",
    "description": "$t:common_description_description",
    "specVersion": "7.0",
    "version": 1,
    "apiVersion": 5,
}

i18n_zh = {
    "common_description_title": "毛绒治愈",
    "common_description_description": "软乎乎的毛绒小熊与毛线球的治愈系主题，奶油粉奶白配色，含壁纸、锁屏与毛绒质感图标",
}
i18n_en = {
    "common_description_title": "Plush Cozy",
    "common_description_description": "A soft plush theme with a cuddly teddy bear and yarn balls, in creamy pastel tones across lock screen, wallpaper and plush icons",
}


def dump(obj, rel):
    p = os.path.join(BASE, rel.replace("/", os.sep))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
    print(p)


dump(lock, "lock/base/script.json")
dump(lock_manifest, "lock/manifest.json")
dump(home, "home/base/script.json")
dump(home_manifest, "home/manifest.json")
dump(description, "description.json")
dump(i18n_zh, "i18n/zh.json")
dump(i18n_en, "i18n/en.json")
