import json, os, shutil

OUT = r"D:\down\主题生成物\S002-中式水墨"
SKILL = r"C:\Users\afan\AppData\Roaming\xiaoyiWorkDebug\users\0da15bd2dffe198c\xiaoyiwork\agent\workspace\skills\harmonyos-theme-lockscreen-win"

INK = "#1A1D22"
PAPER = "#F4F0E6"

style = {
    "id": "ink-landscape-v1",
    "route": "layered",
    "palette": {
        "background": PAPER,
        "primary": INK,
        "secondary": "#3D4349",
        "accent": "#A8382A",
        "highlight": INK,
        "info": "#3D4349",
        "success": INK,
        "surface": PAPER,
        "porcelain": INK,
        "porcelain_dark": "#6E767E",
    },
    "glyph": {
        "kind": "line",
        "color": INK,
        "fill": 0.54,
        "line_ratio": 0.042,
        "line_max_cover": 0.6,
        "palette_tolerance": 110,
        "fill_tolerance": 0.24,
    },
    "background": {"kind": "solid", "color": PAPER},
    "negative": ["文字", "汉字", "字母", "数字", "标签", "水印", "照片", "写实", "彩色插画"],
    "prompt": "中国水墨线描风格，浓墨细线，笔触带飞白与墨韵，宣纸暖白底，造型简洁写意",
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
