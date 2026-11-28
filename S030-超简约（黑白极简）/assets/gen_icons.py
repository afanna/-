# -*- coding: utf-8 -*-
"""从技能的 procedural 规格库生成本主题的 icons.json（黑白极简色板）。

所有 glyph 走本地程序化绘制，不调用生图模型；色板只保留墨黑/中灰/浅灰三阶。
"""
import json
import os
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = (r"C:\Users\afan\AppData\Roaming\QwenWorkCN\Cache\agent-runtime\native-skill-scopes"
         r"\v1\f3d988e9556763b5467a3f112b294930f5d935d64570abea69456ccdefe0bd7f"
         r"\skills\harmonyos-theme-lockscreen")
SPEC_SRC = os.path.join(SKILL, "assets", "procedural")
SPEC_DST = os.path.join(ROOT, "assets", "procedural")

STYLE = {
    "id": "mono-geometry-v1",
    "route": "layered",
    "palette": {
        "background": "#F4F4F1",
        "primary": "#141416",
        "secondary": "#8B8B87",
        "accent": "#B8B8B3",
        "highlight": "#5A5A56",
        "info": "#6A6A66",
        "success": "#141416",
        "surface": "#EDEDE9",
        "porcelain": "#F4F4F1",
        "porcelain_dark": "#DCDCD7",
    },
    "glyph": {
        "kind": "line",
        "color": "#141416",
        "fill": 0.62,
        "line_ratio": 0.06,
        "line_max_cover": 0.6,
        "palette_tolerance": 80,
        "fill_tolerance": 0.2,
    },
    "background": {"kind": "solid", "color": "#F4F4F1"},
    "negative": ["文字", "汉字", "字母", "数字", "彩色", "渐变", "阴影", "水印"],
    "prompt": "黑白极简几何线条，纸白底，墨黑单色，无彩色无渐变",
}

CN = {
    "settings": "设置", "camera": "相机", "photos": "图库", "browser": "浏览器",
    "clock": "时钟", "calendar": "日历", "notepad": "备忘录", "files": "文件管理",
    "email": "邮件", "mms": "信息", "contacts": "电话", "contact_entry": "联系人",
    "calculator": "计算器", "soundrecorder": "录音机", "remotecontroller": "遥控",
    "litegames": "小游戏", "wallet": "钱包", "vmall": "商城",
    "appgallery": "应用市场", "thememanager": "主题", "himovie": "视频",
    "music": "音乐", "books": "阅读", "gamecenter": "游戏中心", "health": "运动健康",
    "meetime": "畅连", "ailife": "智慧生活", "myhuawei": "我的华为",
    "clouddrive": "云空间", "dataclone": "手机克隆", "tips": "玩机技巧",
    "finddevice": "查找设备", "totemweather": "天气", "compass": "指南针",
    "simtoolkits": "SIM 工具", "hiskytone": "天际通",
}


def main():
    os.makedirs(SPEC_DST, exist_ok=True)
    index = json.load(open(os.path.join(SPEC_SRC, "index.json"), encoding="utf-8"))
    icons = []
    for item in index["specs"]:
        name = item["name"]
        if name not in CN:
            continue
        src = os.path.join(SPEC_SRC, item["spec"])
        dst_rel = os.path.join("assets", "procedural", item["spec"]).replace("\\", "/")
        shutil.copyfile(src, os.path.join(SPEC_DST, item["spec"]))
        entry = {
            "name": name,
            "bundle": item["bundle"],
            "class": item.get("class") or "A",
            "desc": CN[name],
            "procedural": dst_rel,
        }
        if item.get("entry"):
            entry["entry"] = item["entry"]
        icons.append(entry)

    out = {"style": STYLE, "icons": icons}
    path = os.path.join(ROOT, "icons.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("icons:", len(icons), "->", path)


if __name__ == "__main__":
    main()