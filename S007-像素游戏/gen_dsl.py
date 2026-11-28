# -*- coding: utf-8 -*-
"""S007 复古像素游戏主题：生成 lock/home DSL、manifest、description、i18n 与动画意图。

虚拟屏 720x1560（对应 1440x3120 资源，缩放 2 倍）。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
LOCK = SRC / "lock"
HOME = SRC / "home"

W, H = 720, 1560
GOLD = "#FFCC44"
NEON = "#4CE0B3"

# 勇者显示尺寸：精灵 200x230
HERO_W, HERO_H = 120, 138
HERO_X = (W - HERO_W) // 2
GROUND_Y = 1280
HERO_Y = GROUND_Y - HERO_H

COIN_S = 48
COIN_X = (W - COIN_S) // 2
COIN_Y = HERO_Y - 74

STAR_S = 24
STARS = [
    # (x, y, 半周期ms, 相位ms)
    (96, 300, 900, 0),
    (176, 214, 1300, 400),
    (268, 356, 700, 200),
    (470, 268, 1100, 650),
    (560, 386, 800, 150),
    (626, 196, 1500, 900),
    (392, 168, 1000, 500),
    (140, 452, 1200, 300),
]


def node(name, attrs, children=None):
    return {"nodeName": name, "attributes": attrs, "childNodes": children or []}


def fullscreen_image(src):
    return node("Image", {"name": "bg", "src": src, "isFullScreenNode": "true",
                          "scaleType": "center_crop"})


def blink_star(idx, x, y, half, phase):
    """像素星星：开/关两态闪烁（不淡入淡出）。"""
    return node("Image", {
        "name": f"star{idx}", "src": "star.png", "x": str(x), "y": str(y),
        "w": str(STAR_S), "h": str(STAR_S),
        "childNodes": [],
    }, [
        node("AlphaAnimation", {"delay": str(phase), "repeat": "0"}, [
            node("Alpha", {"a": "255", "time": "0"}),
            node("Alpha", {"a": "255", "time": str(half - 60)}),
            node("Alpha", {"a": "0", "time": str(half)}),
            node("Alpha", {"a": "0", "time": str(half * 2 - 60)}),
            node("Alpha", {"a": "255", "time": str(half * 2)}),
        ]),
    ])


def build_lock():
    children = [fullscreen_image("lock_wallpaper_0.jpg")]

    # 亮屏淡入遮罩：resume 触发播放一次
    children.append(node("Rectangle", {
        "name": "fade", "x": "0", "y": "0", "w": str(W), "h": str(H),
        "fillColor": "#0B1026", "alpha": "0",
    }, [
        node("AlphaAnimation", {"delay": "0", "repeat": "1"}, [
            node("Alpha", {"a": "255", "time": "0"}),
            node("Alpha", {"a": "255", "time": "140"}),
            node("Alpha", {"a": "0", "time": "1100"}),
        ]),
    ]))

    for idx, (x, y, half, phase) in enumerate(STARS):
        children.append(blink_star(idx, x, y, half, phase))

    # 时间变量源（size=1，实际显示由像素字图承担）
    children.append(node("DateTime", {
        "name": "clock", "format": "HH:mm", "size": "1", "color": GOLD,
        "x": "0", "y": "0",
    }))
    children.append(node("ImageSeries", {
        "name": "clockPixel", "src": "num.png", "string": "@clock.date",
        "space": "6", "x": "140", "y": "250", "h": "150",
        "mapList": "0:0,1:1,2:2,3:3,4:4,5:5,6:6,7:7,8:8,9:9,::colon,.:dot",
    }))
    children.append(node("DateTime", {
        "name": "today", "format": "M月d日 EEEE", "size": "44", "color": GOLD,
        "x": str(W // 2), "y": "452", "align": "center", "alignV": "top",
    }))

    # 勇者待机呼吸
    children.append(node("Image", {
        "name": "hero", "src": "hero.png", "x": str(HERO_X), "y": str(HERO_Y),
        "w": str(HERO_W), "h": str(HERO_H),
    }, [
        node("PositionAnimation", {"delay": "0", "repeat": "0"}, [
            node("Position", {"x": "0", "y": "0", "time": "0"}),
            node("Position", {"x": "0", "y": "-8", "time": "900"}),
            node("Position", {"x": "0", "y": "0", "time": "1800"}),
        ]),
    ]))

    # 跳跃帧：初始隐藏，点击时与 hero 互换
    children.append(node("Image", {
        "name": "hero_air", "src": "hero.png", "x": str(HERO_X), "y": str(HERO_Y - 56),
        "w": str(HERO_W), "h": str(HERO_H), "visibility": "0",
    }))
    children.append(node("Image", {
        "name": "coin", "src": "coin.png", "x": str(COIN_X), "y": str(COIN_Y),
        "w": str(COIN_S), "h": str(COIN_S), "visibility": "0",
    }))
    children.append(node("Image", {
        "name": "glow", "src": "star.png", "x": "0", "y": "0", "w": str(W), "h": str(H),
        "visibility": "0",
    }))

    # 点击：勇者两帧跳起 + 金币弹出 + 星芒闪一下，320ms 后复位
    children.append(node("Button", {"x": "0", "y": "0", "w": str(W), "h": str(H)}, [
        node("Trigger", {"action": "click"}, [
            node("Command", {"target": "hero.visibility", "value": "false"}),
            node("Command", {"target": "hero_air.visibility", "value": "true"}),
            node("Command", {"target": "coin.visibility", "value": "true"}),
            node("Command", {"target": "glow.visibility", "value": "true"}),
            node("Command", {"target": "hero.visibility", "value": "true", "delay": "320"}),
            node("Command", {"target": "hero_air.visibility", "value": "false", "delay": "320"}),
            node("Command", {"target": "coin.visibility", "value": "false", "delay": "320"}),
            node("Command", {"target": "glow.visibility", "value": "false", "delay": "320"}),
        ]),
    ]))

    # 上滑解锁
    children.append(node("Unlocker", {"name": "unlocker", "bounceInitSpeed": "2000",
                                      "bounceAcceleration": "3000"}, [
        node("StartPoint", {"x": "0", "y": "960", "w": str(W), "h": "300"}),
        node("EndPoint", {"x": "0", "y": "1180", "w": str(W), "h": "380"}),
    ]))

    # 亮屏：重播淡入
    children.append(node("ExternalCommands", {}, [
        node("Trigger", {"action": "resume"}, [
            node("Command", {"target": "fade.animation", "value": "play"}),
        ]),
    ]))

    return node("Lockscreen", {"screenWidth": str(W), "frameRate": "60",
                               "vibrate": "false"}, children)


def build_home():
    children = [fullscreen_image("home_wallpaper_0.jpg")]
    for idx, (x, y, half, phase) in enumerate(STARS[:5]):
        children.append(blink_star(idx, x, y + 60, half, phase))
    return node("Wallpaper", {"screenWidth": str(W), "frameRate": "30"}, children)


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    write_json(LOCK / "manifest.json", {
        "type": "script",
        "image": {"src": "unlock_wallpaper_0.jpg"},
        "clockVisible": False,
        "quickToolsVisible": True,
        "formVisible": False,
        "wallpaperTouchable": True,
    })
    write_json(LOCK / "base" / "script.json", build_lock())

    write_json(HOME / "manifest.json", {
        "type": "script",
        "image": {"src": "home_wallpaper_0.jpg"},
        "wallpaperTouchable": False,
        "permissions": [],
    })
    write_json(HOME / "base" / "script.json", build_home())

    write_json(SRC / "description.json", {
        "id": "S007pixelquest",
        "origin": "online",
        "title": "$t:common_description_title",
        "description": "$t:common_description_description",
        "specVersion": "7.0",
        "version": 1,
        "apiVersion": 5,
        "interactive": ["lock", "home"],
    })

    write_json(SRC / "i18n" / "zh.json", {
        "common_description_title": "像素冒险",
        "common_description_description": "把手机变成 8-bit 复古像素游戏世界：夜空远山、砖块地面上的小勇者，配像素图标全套。",
    })
    write_json(SRC / "i18n" / "en.json", {
        "common_description_title": "Pixel Quest",
        "common_description_description": "Turn your phone into an 8-bit retro pixel game world with a tiny hero and a full pixel icon set.",
    })

    intents = {}
    for idx in range(len(STARS)):
        intents[f"star{idx}"] = "loop"
    intents["hero"] = "loop"
    intents["fade"] = "once"
    write_json(SRC / "animation_intents.json", intents)

    print("dsl ok")


if __name__ == "__main__":
    main()
