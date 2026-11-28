import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
skill = Path(r"C:\Users\afan\AppData\Roaming\xiaoyiWorkDebug\users\0da15bd2dffe198c\xiaoyiwork\agent\workspace\skills\harmonyos-theme-lockscreen-win")
spec_dir = root / "work" / "procedural"
spec_dir.mkdir(parents=True, exist_ok=True)
items = json.loads((skill / "assets" / "procedural" / "index.json").read_text(encoding="utf-8"))["specs"]
for item in items:
    spec = json.loads((skill / "assets" / "procedural" / item["spec"]).read_text(encoding="utf-8"))
    for index, shape in enumerate(spec["shapes"]):
        color = str(shape.get("color", ""))
        if index % 4 == 1 and color == "$highlight":
            shape["color"] = "$accent"
        elif index % 5 == 2 and color == "$highlight":
            shape["color"] = "$success"
    target = spec_dir / item["spec"]
    target.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
    item["procedural"] = str(target.relative_to(root)).replace("\\", "/")
    item.pop("spec", None)
style = {
    "id": "childhood-courtyard-v1",
    "route": "layered",
    "palette": {
        "background": "#F6EDCF",
        "primary": "#385E50",
        "secondary": "#78936C",
        "accent": "#D96550",
        "highlight": "#E8B85F",
        "info": "#5F9292",
        "success": "#779A69",
        "surface": "#FFF6DC",
        "porcelain": "#FFF8E7",
        "porcelain_dark": "#C9D5B5"
    },
    "glyph": {"kind": "line", "color": "#385E50", "fill": 0.63, "line_ratio": 0.055, "line_max_cover": 0.58},
    "background": {"kind": "solid", "color": "#F6EDCF"},
    "negative": ["文字", "汉字", "字母", "数字", "标签", "水印", "阴影", "边框"],
    "prompt": "怀旧夏日手绘图标，圆润轮廓，奶油瓷片与西瓜红风扇绿，统一光照"
}
manifest = {"style": style, "icons": items}
(root / "icons.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Prepared {len(items) - 1} app entries plus other_icons")
