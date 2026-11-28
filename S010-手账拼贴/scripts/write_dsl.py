# -*- coding: utf-8 -*-
"""组装锁屏与桌面的 script.json / manifest.json（字段依据 Wiki 快照）。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "theme_source"

SCREEN_W = 1080
INK = "#FF46302B"
INK_SOFT = "#FF553B34"
PINK_DEEP = "#FFD67698"


def alpha_fade_in(duration=8000):
    """静态兜底图在视频首帧就绪前淡出。"""
    return [{
        "nodeName": "AlphaAnimation",
        "attributes": {"repeat": "1"},
        "childNodes": [
            {"nodeName": "Alpha", "attributes": {"a": "0", "time": "0"}, "childNodes": []},
            {"nodeName": "Alpha", "attributes": {"a": "0", "time": str(duration - 100)}, "childNodes": []},
            {"nodeName": "Alpha", "attributes": {"a": "255", "time": str(duration)}, "childNodes": []},
        ],
    }]


def background_image(src):
    return {
        "nodeName": "Image",
        "attributes": {
            "name": "lockFallback",
            "x": "0", "y": "0", "w": "#w", "h": "#h",
            "src": src,
            "scaleType": "center_crop",
            "isBackground": "true",
        },
        "childNodes": alpha_fade_in(),
    }


def background_video(src, name="lockMotion"):
    return {
        "nodeName": "Video",
        "attributes": {
            "name": name,
            "x": "0", "y": "0", "w": "#w", "h": "#h",
            "src": src,
            "play": "true",
            "looping": "true",
            "sound": "0",
            "scaleType": "center_crop",
            "isBackground": "true",
        },
        "childNodes": [],
    }


def lock_script():
    return {
        "nodeName": "Lockscreen",
        "attributes": {
            "screenWidth": str(SCREEN_W),
            "frameRate": "30",
            "vibrate": "false",
        },
        "childNodes": [
            background_image("lock_wallpaper_0.jpg"),
            background_video("lock_dynamic.mp4", "lockMotion"),

            # 页眉手写标签旁的细竖线
            {"nodeName": "Rectangle", "attributes": {
                "x": "96", "y": "196", "w": "5", "h": "96",
                "cornerRadius": "2,2", "fillColor": "#FFE6A9C2"}, "childNodes": []},

            # 时间与日期（对应纸面 y 330~700 的干净区域）
            {"nodeName": "DateTime", "attributes": {
                "name": "mainTime", "x": "540", "y": "322",
                "format": "HH:mm", "size": "196", "color": INK, "align": "center"},
             "childNodes": []},
            {"nodeName": "DateTime", "attributes": {
                "name": "mainDate", "x": "540", "y": "566",
                "format": "M月d日 EEEE", "size": "44", "color": INK_SOFT, "align": "center"},
             "childNodes": []},

            # 日期下的手绘虚线
            {"nodeName": "Line", "attributes": {
                "x": "352", "y": "666", "x1": "728", "y1": "666",
                "weight": "4", "strokeColor": PINK_DEEP, "cap": "semicircle",
                "dottedLine": "16,14"}, "childNodes": []},

            # 便签上方的手写提示
            {"nodeName": "Text", "attributes": {
                "x": "540", "y": "880", "w": "700", "text": "今日份的小确幸",
                "size": "38", "color": INK_SOFT, "align": "center", "textalign": "center"},
             "childNodes": []},

            # 底部手绘波浪分隔
            {"nodeName": "Line", "attributes": {
                "x": "210", "y": "2056", "x1": "870", "y1": "2056",
                "weight": "3", "strokeColor": "#FFE7B7C8", "cap": "semicircle"},
             "childNodes": []},

            {"nodeName": "Text", "attributes": {
                "x": "540", "y": "2112", "w": "620", "text": "上滑解锁",
                "size": "30", "color": INK_SOFT, "align": "center", "textalign": "center"},
             "childNodes": []},

            {"nodeName": "Arc", "attributes": {
                "x": "540", "y": "2186", "w": "34", "h": "20",
                "startAngle": "200", "sweepAngle": "140",
                "weight": "3", "strokeColor": "#FFC98CA4"}, "childNodes": []},

            {"nodeName": "Unlocker", "attributes": {
                "name": "swipeUnlock", "bounceInitSpeed": "100", "bounceAcceleration": "100"},
             "childNodes": [
                 {"nodeName": "StartPoint", "attributes": {
                     "x": "0", "y": "2000", "w": "1080", "h": "340"}, "childNodes": []},
                 {"nodeName": "EndPoint", "attributes": {
                     "x": "0", "y": "0", "w": "1080", "h": "1900"}, "childNodes": []},
             ]},
        ],
    }


def home_script():
    return {
        "nodeName": "Wallpaper",
        "attributes": {"screenWidth": str(SCREEN_W)},
        "childNodes": [
            {
                "nodeName": "Image",
                "attributes": {
                    "name": "homeFallback",
                    "x": "0", "y": "0", "w": "#w", "h": "#h",
                    "src": "home_wallpaper_0.jpg",
                    "scaleType": "center_crop",
                    "isBackground": "true",
                },
                "childNodes": alpha_fade_in(),
            },
            background_video("home_dynamic.mp4", "homeMotion"),
        ],
    }


LOCK_MANIFEST = {
    "type": "script",
    "image": {"src": "unlock_wallpaper_0.jpg"},
    "clockVisible": False,
    "quickToolsVisible": True,
    "quickToolsIconColor": "#FF6B4E49",
    "formVisible": False,
    "wallpaperTouchable": True,
}

HOME_MANIFEST = {
    "type": "script",
    "image": {"src": "home_wallpaper_0.jpg"},
    "wallpaperTouchable": False,
    "permissions": [],
}

DESCRIPTION = {
    "id": "S010.diary.paper.20261128",
    "origin": "online",
    "title": "$t:common_description_title",
    "description": "$t:common_description_description",
    "specVersion": "7.0",
    "version": 1,
    "apiVersion": 5,
    "interactive": ["lock", "home"],
}

I18N = {
    "zh": {
        "common_description_title": "少女手账 · Paper Diary",
        "common_description_description": "奶油纸面与手绘贴纸的少女手账主题，含静动态锁屏、桌面壁纸与纸片风图标。",
    },
    "en": {
        "common_description_title": "Paper Diary · Sweet Journal",
        "common_description_description": "A sweet journal theme with cream paper, hand-drawn stickers, static & motion wallpapers and paper-style icons.",
    },
}


def dump(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


dump(SRC / "lock" / "base" / "script.json", lock_script())
dump(SRC / "lock" / "manifest.json", LOCK_MANIFEST)
dump(SRC / "home" / "base" / "script.json", home_script())
dump(SRC / "home" / "manifest.json", HOME_MANIFEST)
dump(SRC / "description.json", DESCRIPTION)
dump(SRC / "i18n" / "zh.json", I18N["zh"])
dump(SRC / "i18n" / "en.json", I18N["en"])
dump(SRC / "animation_intents.json", {"lockMotion": "loop", "homeMotion": "loop"})
print("dsl written")
