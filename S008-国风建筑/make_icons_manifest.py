import json, os, shutil

OUT = r"D:\down\主题生成物\S008-国风建筑"
SKILL = r"C:\Users\afan\AppData\Roaming\xiaoyiWorkDebug\users\0da15bd2dffe198c\xiaoyiwork\agent\workspace\skills\harmonyos-theme-lockscreen-win"

WALL = "#8E1F1B"     # 宫墙红
GOLD = "#E8C766"     # 琉璃金
DEEP = "#5A1210"     # 暗朱
PALE = "#F3E4C2"     # 暖米金

style = {
    "id": "palace-wall-gold-v1",
    "route": "layered",
    "palette": {
        "background": WALL,
        "primary": GOLD,
        "secondary": PALE,
        "accent": "#C9A227",
        "highlight": GOLD,
        "info": PALE,
        "success": GOLD,
        "surface": WALL,
        "porcelain": GOLD,
        "porcelain_dark": "#C9A227",
    },
    "glyph": {
        "kind": "line",
        "color": GOLD,
        "fill": 0.52,
        "line_ratio": 0.040,
        "line_max_cover": 0.6,
        "palette_tolerance": 120,
        "fill_tolerance": 0.26,
    },
    "background": {"kind": "solid", "color": WALL},
    "negative": ["文字", "汉字", "字母", "数字", "标签", "水印", "照片", "写实", "彩色插画", "阴影"],
    "prompt": "中国古典描金线描风格，细金线勾勒，造型对称简洁，器物质感，宫墙红底，金色单色线稿",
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
shutil.copytree(os.path.join(SKILL, "assets", "native", "icons", "other_icons"),
                os.path.join(dst, "other_icons"), dirs_exist_ok=True)
print("native assets copied")
