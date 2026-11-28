import json, os, shutil, glob

SK = r"C:\Users\afan\AppData\Roaming\xiaoyiWorkDebug\users\0da15bd2dffe198c\xiaoyiwork\agent\workspace\skills\harmonyos-theme-lockscreen-win"
ROOT = r"D:\down\主题生成物\S005-复古胶片\project"
ICONSRC = os.path.join(ROOT, "icons_src")
PROC = os.path.join(ICONSRC, "procedural")

os.makedirs(PROC, exist_ok=True)

# 复制程序化图标 spec
for f in glob.glob(os.path.join(SK, "assets", "procedural", "*.json")):
    shutil.copy2(f, os.path.join(PROC, os.path.basename(f)))

index = json.load(open(os.path.join(SK, "assets", "procedural", "index.json"), encoding="utf-8"))

style = {
    "id": "retro-film-90s-v1",
    "route": "procedural",
    "palette": {
        "background": "#EDDCC0",
        "primary": "#2E2B20",
        "secondary": "#9C4A2E",
        "accent": "#C08A4A",
        "highlight": "#6B5B43",
        "surface": "#F3E7D3",
        "porcelain": "#F3E7D3",
        "porcelain_dark": "#C9B694",
        "info": "#4A5A55",
        "success": "#5C6B4A"
    },
    "glyph": {
        "kind": "solid",
        "color": "#2E2B20",
        "fill": 0.62,
        "line_ratio": 0.045,
        "line_max_cover": 0.55,
        "palette_tolerance": 80,
        "fill_tolerance": 0.18
    },
    "background": {"kind": "solid", "color": "#EDDCC0"},
    "negative": ["文字", "汉字", "字母", "数字", "标签", "水印", "阴影", "边框"],
    "prompt": "1990年代胶片质感，简洁实心剪影，暖色旧相纸色调，统一描边与圆角"
}

icons = []
for s in index["specs"]:
    item = {
        "name": s["name"],
        "bundle": s["bundle"],
        "desc": s["desc"],
        "class": s["class"],
        "procedural": "procedural/" + s["spec"],
    }
    if s.get("entry"):
        item["entry"] = s["entry"]
    icons.append(item)

manifest = {"style": style, "icons": icons}
with open(os.path.join(ICONSRC, "icons.json"), "w", encoding="utf-8") as f:
    json.dump(manifest, f, ensure_ascii=False, indent=2)

print("icons:", len(icons), "->", os.path.join(ICONSRC, "icons.json"))
