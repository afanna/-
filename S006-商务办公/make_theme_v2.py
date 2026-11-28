"""S006 墨蓝·秩序：锁屏/桌面 DSL、manifest、description、i18n、图标清单。"""
import json
import shutil
from pathlib import Path

ROOT = Path(r"D:\down\主题生成物\S006-商务办公")
SKILL = Path(r"C:\Users\afan\AppData\Roaming\xiaoyiWorkDebug\users\0da15bd2dffe198c\xiaoyiwork\agent\workspace\skills\harmonyos-theme-lockscreen-win")

SW = 540
NAVY = "#16222E"
GRAPHITE = "#47535F"
HAIRLINE = "#C9D2DA"
TILE = "#F2F4F7"


def dump(obj, rel):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
    print("saved", rel)


def alpha_anim(start, end, delay, dur=700):
    return {"nodeName": "AlphaAnimation", "attributes": {"delay": str(delay), "repeat": "1"},
            "childNodes": [
                {"nodeName": "Alpha", "attributes": {"a": str(start), "time": "0"}, "childNodes": []},
                {"nodeName": "Alpha", "attributes": {"a": str(end), "time": str(dur)}, "childNodes": []}]}


def pos_anim(dy, delay, dur=800):
    return {"nodeName": "PositionAnimation", "attributes": {"delay": str(delay), "repeat": "1"},
            "childNodes": [
                {"nodeName": "Position", "attributes": {"x": "0", "y": str(dy), "time": "0"}, "childNodes": []},
                {"nodeName": "Position", "attributes": {"x": "0", "y": "0", "time": str(dur)}, "childNodes": []}]}


AXIS = 40
BAR_Y = 296
TIME_Y = 344
DATE_Y = 434
RULE_Y = 470
RULE_W = 110

lock_script = {
    "nodeName": "Lockscreen",
    "attributes": {"screenWidth": str(SW), "frameRate": "60", "vibrate": "false"},
    "childNodes": [
        {"nodeName": "Image",
         "attributes": {"name": "lockFallback", "src": "lock_wallpaper_0.jpg",
                        "isFullScreenNode": "true", "isBackground": "true",
                        "scaleType": "center_crop"},
         "childNodes": []},
        {"nodeName": "Image",
         "attributes": {"name": "lockMotion", "src": "lock_dynamic.gif", "loop": "true",
                        "x": "0", "y": "0", "w": "540", "h": "1170", "scaleType": "center_crop"},
         "childNodes": []},
        {"nodeName": "Rectangle",
         "attributes": {"name": "lockBar", "x": str(AXIS), "y": str(BAR_Y),
                        "w": "3", "h": "34", "fillColor": NAVY, "alpha": "255"},
         "childNodes": [alpha_anim(0, 255, 0, 500)]},
        {"nodeName": "DateTime",
         "attributes": {"name": "lockTime", "format": "HH:mm", "size": "66", "color": NAVY,
                        "x": str(AXIS), "y": str(TIME_Y), "align": "left", "alignV": "top"},
         "childNodes": [alpha_anim(0, 255, 60), pos_anim(10, 60)]},
        {"nodeName": "DateTime",
         "attributes": {"name": "lockDate", "format": "M月d日 EEEE", "size": "16", "color": "#333F4A",
                        "x": str(AXIS), "y": str(DATE_Y), "align": "left", "alignV": "top"},
         "childNodes": [alpha_anim(0, 255, 180), pos_anim(10, 180)]},
        {"nodeName": "Rectangle",
         "attributes": {"name": "lockRule", "x": str(AXIS), "y": str(RULE_Y),
                        "w": str(RULE_W), "h": "2", "fillColor": HAIRLINE, "alpha": "255"},
         "childNodes": [{"nodeName": "SizeAnimation", "attributes": {"delay": "360", "repeat": "1"},
                         "childNodes": [
                             {"nodeName": "Size", "attributes": {"w": "0", "h": "2", "time": "0"}, "childNodes": []},
                             {"nodeName": "Size", "attributes": {"w": str(RULE_W), "h": "2", "time": "620"}, "childNodes": []}]}]},
        {"nodeName": "ExternalCommands", "attributes": {}, "childNodes": [
            {"nodeName": "Trigger", "attributes": {"action": "resume"}, "childNodes": [
                {"nodeName": "Command", "attributes": {"target": "lockBar.animation", "value": "play"}, "childNodes": []},
                {"nodeName": "Command", "attributes": {"target": "lockTime.animation", "value": "play"}, "childNodes": []},
                {"nodeName": "Command", "attributes": {"target": "lockDate.animation", "value": "play"}, "childNodes": []},
                {"nodeName": "Command", "attributes": {"target": "lockRule.animation", "value": "play"}, "childNodes": []}]},
            {"nodeName": "Trigger", "attributes": {"action": "pause"}, "childNodes": [
                {"nodeName": "Command", "attributes": {"target": "lockBar.animation", "value": "stop"}, "childNodes": []},
                {"nodeName": "Command", "attributes": {"target": "lockTime.animation", "value": "stop"}, "childNodes": []},
                {"nodeName": "Command", "attributes": {"target": "lockDate.animation", "value": "stop"}, "childNodes": []},
                {"nodeName": "Command", "attributes": {"target": "lockRule.animation", "value": "stop"}, "childNodes": []}]}]},
    ],
}

home_script = {
    "nodeName": "Wallpaper",
    "attributes": {"screenWidth": str(SW)},
    "childNodes": [
        {"nodeName": "Image",
         "attributes": {"name": "homeFallback", "src": "home_wallpaper_0.jpg",
                        "isFullScreenNode": "true", "isBackground": "true",
                        "scaleType": "center_crop"},
         "childNodes": []},
        {"nodeName": "Image",
         "attributes": {"name": "homeMotion", "src": "home_dynamic.gif", "loop": "true",
                        "x": "0", "y": "0", "w": "540", "h": "1170", "scaleType": "center_crop"},
         "childNodes": []},
    ],
}

lock_manifest = {"type": "script", "image": {"src": "lock_wallpaper_0.jpg"},
                 "clockVisible": False, "quickToolsVisible": True, "quickToolsIconColor": GRAPHITE,
                 "formVisible": False, "wallpaperTouchable": False}
home_manifest = {"type": "script", "image": {"src": "home_wallpaper_0.jpg"},
                 "permissions": [], "wallpaperTouchable": False}

dump(lock_script, "lock/base/script.json")
dump(home_script, "home/base/script.json")
dump(lock_manifest, "lock/manifest.json")
dump(home_manifest, "home/manifest.json")
dump({"lockMotion": "loop", "homeMotion": "loop"}, "animation_intents.json")

dump({"id": "S006.molan.order.20261128", "origin": "online",
      "title": "$t:common_description_title", "description": "$t:common_description_description",
      "specVersion": "7.0", "version": 1, "apiVersion": 5,
      "interactive": ["lock", "home"]}, "description.json")
dump({"common_description_title": "墨蓝 · 秩序",
      "common_description_description": "深墨蓝与雾灰的商务主题，左对齐时间块与极淡流动光带，适合上班使用"},
     "i18n/zh.json")
dump({"common_description_title": "Ink Navy Order",
      "common_description_description": "A composed business theme in ink navy and mist grey, with left-aligned time block and a barely-there drifting light band"},
     "i18n/en.json")

# ---------- 图标清单 ----------
style = {
    "id": "business-order-v1",
    "route": "layered",
    "palette": {"background": TILE, "primary": NAVY, "secondary": NAVY, "accent": NAVY,
                "highlight": NAVY, "info": NAVY, "success": NAVY, "surface": TILE,
                "porcelain": NAVY, "porcelain_dark": GRAPHITE},
    "glyph": {"kind": "line", "color": NAVY, "fill": 0.56, "line_ratio": 0.05,
              "line_max_cover": 0.62, "palette_tolerance": 120, "fill_tolerance": 0.25},
    "background": {"kind": "solid", "color": TILE},
    "negative": ["文字", "汉字", "字母", "数字", "标签", "水印", "阴影", "渐变", "多色"],
    "prompt": "商务单色线性图标，深墨蓝细线，几何精确，留白充足，无渐变无装饰",
}

idx = json.loads((SKILL / "assets/procedural/index.json").read_text(encoding="utf-8"))
icons = []
for s in idx["specs"]:
    if s["bundle"] == "other_icons":
        continue
    item = {"name": s["name"], "bundle": s["bundle"], "desc": s["desc"], "class": "A",
            "procedural": "assets/procedural/" + s["spec"]}
    if s.get("entry"):
        item["entry"] = s["entry"]
    icons.append(item)
dump({"style": style, "icons": icons}, "icons.json")
print("icons:", len(icons))

(ROOT / "assets/procedural").mkdir(parents=True, exist_ok=True)
for f in (SKILL / "assets/procedural").glob("*.json"):
    shutil.copy(f, ROOT / "assets/procedural" / f.name)

(ROOT / "icons").mkdir(parents=True, exist_ok=True)
shutil.copy(SKILL / "assets/native/icons/icon_mask.svg", ROOT / "icons/icon_mask.svg")
(ROOT / "icons/other_icons").mkdir(parents=True, exist_ok=True)
shutil.copy(SKILL / "assets/native/icons/other_icons/icon_mask.png",
            ROOT / "icons/other_icons/icon_mask.png")
print("done")
