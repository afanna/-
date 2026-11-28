# -*- coding: utf-8 -*-
"""S005 复古胶片：生成静态版与动态版两套主题包根（lock/home/icons/preview/description/i18n）"""
import json
import os
import shutil

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = r"D:\down\主题生成物\S005-复古胶片"
PROJ = os.path.join(ROOT, "project")
RAW = os.path.join(ROOT, "raw")

SW, SH = 1080, 2340
RW, RH = 1440, 3120

LOCK_WP = os.path.join(ROOT, "wallpaper_lock.jpg")
HOME_WP = os.path.join(ROOT, "wallpaper_home.jpg")
GRAIN = os.path.join(PROJ, "lock", "base", "resources", "grain_layer.png")
LEAK = os.path.join(PROJ, "lock", "base", "resources", "leak_glow.png")
ICONS = os.path.join(PROJ, "icons")


def node(name, attrs, children=None):
    d = {"nodeName": name, "attributes": {k: str(v) for k, v in attrs.items()}}
    if children is not None:
        d["childNodes"] = children
    return d


# ---------------------------------------------------------------- 资源
def build_extra_resources(out_lock, out_home):
    os.makedirs(out_lock, exist_ok=True)
    os.makedirs(out_home, exist_ok=True)

    shutil.copy2(LOCK_WP, os.path.join(out_lock, "lock_wallpaper_0.jpg"))
    shutil.copy2(LOCK_WP, os.path.join(out_lock, "unlock_wallpaper_0.jpg"))
    shutil.copy2(HOME_WP, os.path.join(out_home, "home_wallpaper_0.jpg"))
    shutil.copy2(GRAIN, os.path.join(out_lock, "grain_layer.png"))
    shutil.copy2(GRAIN, os.path.join(out_home, "home_grain.png"))
    shutil.copy2(LEAK, os.path.join(out_lock, "leak_glow.png"))

    # 显影用模糊底片：720×1560（与屏幕同比），按中心裁剪正好铺满
    blur = Image.open(LOCK_WP).convert("RGB").resize((720, 1560), Image.LANCZOS)
    blur = blur.filter(ImageFilter.GaussianBlur(9))
    blur = Image.blend(blur, Image.new("RGB", blur.size, (36, 30, 22)), 0.12)
    blur.save(os.path.join(out_lock, "lock_blur.jpg"), quality=86, subsampling=2)

    # 显影遮罩：暖黑 + 轻微暗角，拉伸铺满
    veil = Image.new("RGB", (360, 780), (23, 19, 14))
    d = ImageDraw.Draw(veil)
    d.ellipse([-260, -180, 620, 960], fill=(30, 25, 19))
    veil = veil.filter(ImageFilter.GaussianBlur(40))
    veil.save(os.path.join(out_lock, "veil.png"), optimize=True)


# ---------------------------------------------------------------- 锁屏
def lock_script(animated):
    content = [
        node("Image", {"name": "bg", "src": "lock_wallpaper_0.jpg",
                       "isFullScreenNode": "true", "isBackground": "true",
                       "scaleType": "center_crop"}),
    ]

    if animated:
        content.append(node("Image", {
            "name": "grain", "x": -86, "y": -187, "w": 1253, "h": 2714,
            "src": "grain_layer.png", "alpha": 58}, [
            node("PositionAnimation", {"delay": 0, "repeat": 0}, [
                node("Position", {"x": -86, "y": -187, "time": 0}),
                node("Position", {"x": -44, "y": -150, "time": 9500}),
                node("Position", {"x": -86, "y": -187, "time": 19000}),
            ]),
        ]))
        content.append(node("Image", {
            "name": "leak", "src": "leak_glow.png",
            "isFullScreenNode": "true", "alpha": 0}, [
            node("AlphaAnimation", {"delay": 0, "repeat": 1}, [
                node("Alpha", {"a": 0, "time": 0}),
                node("Alpha", {"a": 165, "time": 400}),
                node("Alpha", {"a": 0, "time": 1250}),
            ]),
        ]))

    # 时间
    content.append(node("DateTime", {"name": "clock", "format": "HH:mm", "size": 186,
                                     "color": "#F8ECD8", "x": 540, "y": 505,
                                     "align": "center"}))
    # 细装饰线
    content.append(node("Rectangle", {"x": 440, "y": 748, "w": 200, "h": 2,
                                      "fillColor": "#8A6A44"}))
    # 日期
    content.append(node("DateTime", {"name": "date", "format": "M月d日 EEEE", "size": 46,
                                     "color": "#EFE0C8", "x": 540, "y": 782,
                                     "align": "center"}))
    # 九十年代胶片相机日期戳（装饰）
    content.append(node("Text", {"name": "stamp", "text": "'97  8  16", "size": 44,
                                 "color": "#E0763C", "x": 700, "y": 1950,
                                 "width": 320, "textalign": "right", "rotation": -3,
                                 "shadowDx": 1, "shadowDy": 1, "shadowRadius": 2,
                                 "shadowColor": "#3A1C0C"}))
    content.append(node("Text", {"name": "hint", "text": "上滑解锁", "size": 30,
                                 "color": "#A98E6C", "x": 540, "y": 2040,
                                 "width": 300, "textalign": "center"}))

    children = [node("Group", {"name": "content", "x": 0, "y": 0, "w": SW, "h": SH}, content)]

    if animated:
        # 显影：模糊底片与暖黑遮罩一起淡出，像照片在显影液里浮现
        children.append(node("Image", {
            "name": "blur", "src": "lock_blur.jpg",
            "isFullScreenNode": "true", "alpha": 0}, [
            node("AlphaAnimation", {"delay": 0, "repeat": 1}, [
                node("Alpha", {"a": 255, "time": 0}),
                node("Alpha", {"a": 0, "time": 900}),
            ]),
        ]))
        children.append(node("Image", {
            "name": "veil", "src": "veil.png",
            "isFullScreenNode": "true", "alpha": 0}, [
            node("AlphaAnimation", {"delay": 0, "repeat": 1}, [
                node("Alpha", {"a": 205, "time": 0}),
                node("Alpha", {"a": 0, "time": 820}),
            ]),
        ]))
        children.append(node("Button", {"x": 0, "y": 300, "w": SW, "h": 1150}, [
            node("Trigger", {"action": "click"}, [
                node("Command", {"target": "leak.animation", "value": "play"}),
            ]),
        ]))

    children.append(node("Unlocker", {"name": "unlocker", "bounceInitSpeed": 2000,
                                      "bounceAcceleration": 3000}, [
        node("StartPoint", {"x": 0, "y": 1880, "w": SW, "h": 460}),
        node("EndPoint", {"x": 0, "y": 300, "w": SW, "h": 460}),
    ]))

    if animated:
        children.append(node("ExternalCommands", {}, [
            node("Trigger", {"action": "resume"}, [
                node("Command", {"target": "blur.animation", "value": "play"}),
                node("Command", {"target": "veil.animation", "value": "play"}),
            ]),
        ]))

    return {"nodeName": "Lockscreen",
            "attributes": {"screenWidth": SW, "frameRate": 60, "vibrate": "false"},
            "childNodes": children}


# ---------------------------------------------------------------- 桌面
def home_script(animated):
    children = [node("Image", {"name": "bg", "src": "home_wallpaper_0.jpg",
                               "isFullScreenNode": "true", "isBackground": "true",
                               "scaleType": "center_crop"})]
    if animated:
        children.append(node("Image", {
            "name": "grain", "x": -86, "y": -187, "w": 1253, "h": 2714,
            "src": "home_grain.png", "alpha": 40}, [
            node("PositionAnimation", {"delay": 0, "repeat": 0}, [
                node("Position", {"x": -86, "y": -187, "time": 0}),
                node("Position", {"x": -52, "y": -160, "time": 11000}),
                node("Position", {"x": -86, "y": -187, "time": 22000}),
            ]),
        ]))
    return {"nodeName": "Wallpaper",
            "attributes": {"screenWidth": SW},
            "childNodes": children}


# ---------------------------------------------------------------- 预览图
def make_cover(out_preview):
    os.makedirs(os.path.join(out_preview, "detail"), exist_ok=True)
    shutil.copy2(LOCK_WP, os.path.join(out_preview, "cover.jpg"))

    # cover_icons：3×3 图标拼图，158×158
    order = ["camera", "photos", "music", "browser", "clock", "settings",
             "notepad", "totemweather", "calendar"]
    icons_json = json.load(open(os.path.join(PROJ, "icons_src", "icons.json"), encoding="utf-8"))
    by_name = {i["name"]: i for i in icons_json["icons"]}
    cell = 158 // 3
    sheet = Image.new("RGB", (158, 158), (237, 220, 192))
    for idx, name in enumerate(order):
        item = by_name.get(name)
        if not item:
            continue
        bundle = item["bundle"]
        d = os.path.join(ICONS, bundle)
        bg = Image.open(os.path.join(d, "background.png")).convert("RGBA").resize((cell, cell), Image.LANCZOS)
        fg = Image.open(os.path.join(d, "foreground.png")).convert("RGBA").resize((cell, cell), Image.LANCZOS)
        bg.alpha_composite(fg)
        x, y = (idx % 3) * cell, (idx // 3) * cell
        sheet.paste(bg.convert("RGB"), (x, y))
    sheet.save(os.path.join(out_preview, "cover_icons.jpg"), quality=92)


# ---------------------------------------------------------------- 打包根
def make_pkg(dest, animated, title, desc, theme_id):
    if os.path.isdir(dest):
        shutil.rmtree(dest)
    lock_res = os.path.join(dest, "lock", "base", "resources")
    home_res = os.path.join(dest, "home", "base", "resources")
    build_extra_resources(lock_res, home_res)
    shutil.copytree(ICONS, os.path.join(dest, "icons"))
    make_cover(os.path.join(dest, "preview", "base"))

    with open(os.path.join(dest, "lock", "base", "script.json"), "w", encoding="utf-8") as f:
        json.dump(lock_script(animated), f, ensure_ascii=False, indent=2)
    with open(os.path.join(dest, "home", "base", "script.json"), "w", encoding="utf-8") as f:
        json.dump(home_script(animated), f, ensure_ascii=False, indent=2)

    with open(os.path.join(dest, "lock", "manifest.json"), "w", encoding="utf-8") as f:
        json.dump({"type": "script", "image": {"src": "lock_wallpaper_0.jpg"},
                   "clockVisible": False, "quickToolsVisible": True,
                   "formVisible": False, "wallpaperTouchable": True},
                  f, ensure_ascii=False, indent=2)
    with open(os.path.join(dest, "home", "manifest.json"), "w", encoding="utf-8") as f:
        json.dump({"type": "script", "image": {"src": "home_wallpaper_0.jpg"},
                   "permissions": [], "wallpaperTouchable": False},
                  f, ensure_ascii=False, indent=2)

    with open(os.path.join(dest, "description.json"), "w", encoding="utf-8") as f:
        json.dump({"id": theme_id, "origin": "online",
                   "title": "$t:common_description_title",
                   "description": "$t:common_description_description",
                   "specVersion": "7.0", "version": 1, "apiVersion": 5},
                  f, ensure_ascii=False, indent=2)

    i18n = os.path.join(dest, "i18n")
    os.makedirs(i18n, exist_ok=True)
    for lang, t, d in [("zh", title, desc), ("en", title_en(title), desc_en(animated))]:
        with open(os.path.join(i18n, lang + ".json"), "w", encoding="utf-8") as f:
            json.dump({"common_description_title": t,
                       "common_description_description": d}, f, ensure_ascii=False, indent=2)

    if animated:
        with open(os.path.join(dest, "animation_intents.json"), "w", encoding="utf-8") as f:
            json.dump({"grain": "loop"}, f, ensure_ascii=False, indent=2)


def title_en(zh):
    return "Film Memory" if "动态" not in zh else "Film Memory · Animated"


def desc_en(animated):
    base = ("A nostalgic 1990s film-photography feel: warm amber tones, fine grain, soft "
            "light leaks and vignette. Includes lock screen, wallpaper and a full icon set.")
    return base + (" Lock screen develops from blur to sharp on wake; tap for a light-leak sweep."
                   if animated else "")


if __name__ == "__main__":
    make_pkg(os.path.join(ROOT, "static"), False, "拾光·胶片",
             "上世纪九十年代胶片摄影的怀旧质感：暖琥珀色调、细密颗粒、柔和漏光与暗角，含锁屏、桌面壁纸与整套胶片贴纸图标。",
             "20261127S005RETROFILM")
    make_pkg(os.path.join(ROOT, "animated"), True, "拾光·胶片·动态",
             "九十年代胶片怀旧主题的动态版：亮屏时画面由模糊显影至清晰，点击有漏光扫过，颗粒层缓慢浮动；含锁屏、动态桌面壁纸与整套图标。",
             "20261127S005RETROFILMA")
    print("packages ready")
