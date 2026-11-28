import json, os, shutil

OUT = r"D:\down\主题生成物\S003-赛博朋克"
SKILL = r"C:\Users\afan\AppData\Roaming\xiaoyiWorkDebug\users\0da15bd2dffe198c\xiaoyiwork\agent\workspace\skills\harmonyos-theme-lockscreen-win"

CYAN = "#00E0FF"
MAGENTA = "#FF2E97"
DARK = "#0A0C16"

style = {
    "id": "cyberpunk-neon-v1",
    "route": "layered",
    "palette": {
        "background": DARK,
        "primary": CYAN,
        "secondary": MAGENTA,
        "accent": MAGENTA,
        "highlight": CYAN,
        "info": CYAN,
        "success": CYAN,
        "surface": DARK,
        "porcelain": CYAN,
        "porcelain_dark": "#1B2333",
    },
    "glyph": {
        "kind": "line",
        "color": CYAN,
        "fill": 0.56,
        "line_ratio": 0.045,
        "line_max_cover": 0.6,
        "palette_tolerance": 100,
        "fill_tolerance": 0.22,
    },
    "background": {"kind": "solid", "color": DARK},
    "negative": ["文字", "汉字", "字母", "数字", "标签", "水印", "写实照片"],
    "prompt": "赛博朋克霓虹线条图标，深蓝黑底板，青蓝细线勾勒，几何简洁，带轻微发光感",
}

idx = json.load(open(os.path.join(SKILL, "assets", "procedural", "index.json"), encoding="utf-8"))

icons = []
for s in idx["specs"]:
    item = {
        "name": s["name"],
        "bundle": s["bundle"],
        "desc": s["desc"],
        "class": "A",
        "procedural": "assets/procedural/" + s["spec"],
    }
    if s.get("entry"):
        item["entry"] = s["entry"]
    icons.append(item)

with open(os.path.join(OUT, "icons.json"), "w", encoding="utf-8") as f:
    json.dump({"style": style, "icons": icons}, f, ensure_ascii=False, indent=2)
print("icons:", len(icons))

os.makedirs(os.path.join(OUT, "assets", "procedural"), exist_ok=True)
for name in os.listdir(os.path.join(SKILL, "assets", "procedural")):
    if name.endswith(".json"):
        shutil.copy(os.path.join(SKILL, "assets", "procedural", name),
                    os.path.join(OUT, "assets", "procedural", name))

dst = os.path.join(OUT, "icons")
os.makedirs(dst, exist_ok=True)
shutil.copy(os.path.join(SKILL, "assets", "native", "icons", "icon_mask.svg"),
            os.path.join(dst, "icon_mask.svg"))
os.makedirs(os.path.join(dst, "other_icons"), exist_ok=True)
shutil.copy(os.path.join(SKILL, "assets", "native", "icons", "other_icons", "icon_mask.png"),
            os.path.join(dst, "other_icons", "icon_mask.png"))
print("native mask copied")
