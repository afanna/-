import json, os, shutil

OUT = r"D:\down\主题生成物\S001-极简主义"
SKILL = r"C:\Users\afan\AppData\Roaming\xiaoyiWorkDebug\users\0da15bd2dffe198c\xiaoyiwork\agent\workspace\skills\harmonyos-theme-lockscreen-win"

CHARCOAL = "#1C1E20"
BG = "#F2F3F5"

style = {
    "id": "minimal-cool-v1",
    "route": "layered",
    "palette": {
        "background": BG,
        "primary": CHARCOAL,
        "secondary": CHARCOAL,
        "accent": CHARCOAL,
        "highlight": CHARCOAL,
        "info": CHARCOAL,
        "success": CHARCOAL,
        "surface": BG,
        "porcelain": CHARCOAL,
        "porcelain_dark": "#5A5E63",
    },
    "glyph": {
        "kind": "line",
        "color": CHARCOAL,
        "fill": 0.56,
        "line_ratio": 0.045,
        "line_max_cover": 0.62,
        "palette_tolerance": 120,
        "fill_tolerance": 0.25,
    },
    "background": {"kind": "solid", "color": BG},
    "negative": ["文字", "汉字", "字母", "数字", "标签", "水印", "阴影", "渐变", "多色"],
    "prompt": "极简单色线性图标，炭黑细线，几何精确，留白充足，无渐变无装饰",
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
