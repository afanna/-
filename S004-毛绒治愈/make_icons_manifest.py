import json, os, shutil

OUT = r"D:\down\主题生成物\S004-毛绒治愈"
SKILL = r"C:\Users\afan\AppData\Roaming\xiaoyiWorkDebug\users\0da15bd2dffe198c\xiaoyiwork\agent\workspace\skills\harmonyos-theme-lockscreen-win"

CREAM = "#FBF3EA"
COCOA = "#8C6A52"
BLUSH = "#F3C9C4"

style = {
    "id": "plush-cozy-v1",
    "route": "layered",
    "palette": {
        "background": CREAM,
        "primary": COCOA,
        "secondary": "#C9A98F",
        "accent": BLUSH,
        "highlight": "#FFF7EE",
        "info": "#A9856C",
        "success": "#A8C4A2",
        "surface": CREAM,
        "porcelain": COCOA,
        "porcelain_dark": "#BFA48D",
    },
    "glyph": {
        "kind": "fill",
        "color": COCOA,
        "fill": 0.62,
        "fill_tolerance": 0.3,
        "palette_tolerance": 150,
    },
    "background": {"kind": "solid", "color": CREAM},
    "negative": ["文字", "汉字", "字母", "数字", "标签", "水印", "边框", "硬边锐角", "金属", "玻璃", "写实照片"],
    "prompt": (
        "毛绒玩具质感的手机应用图标符号：{desc}。"
        "软乎乎的蓬松绒布造型，轮廓圆钝、没有锐角，边缘带细密短绒毛，"
        "羊毛毡与刺绣质感，厚度饱满有回弹感；主色浅可可棕与奶油白，"
        "可带一点奶粉或浅薄荷点缀，柔和漫射光、无硬阴影无高光斑点，"
        "主体居中、占画布约 62%、端正无透视，纯白色背景，无底板、无边框。"
    ),
}

idx = json.load(open(os.path.join(SKILL, "assets", "procedural", "index.json"), encoding="utf-8"))

icons = []
for s in idx["specs"]:
    item = {
        "name": s["name"],
        "bundle": s["bundle"],
        "desc": s["desc"],
        "class": "B",
    }
    if s.get("entry"):
        item["entry"] = s["entry"]
    icons.append(item)

with open(os.path.join(OUT, "icons.json"), "w", encoding="utf-8") as f:
    json.dump({"style": style, "icons": icons}, f, ensure_ascii=False, indent=2)
print("icons:", len(icons))

dst = os.path.join(OUT, "icons")
os.makedirs(dst, exist_ok=True)
shutil.copy(os.path.join(SKILL, "assets", "native", "icons", "icon_mask.svg"),
            os.path.join(dst, "icon_mask.svg"))
os.makedirs(os.path.join(dst, "other_icons"), exist_ok=True)
shutil.copy(os.path.join(SKILL, "assets", "native", "icons", "other_icons", "icon_mask.png"),
            os.path.join(dst, "other_icons", "icon_mask.png"))
print("native mask copied")
