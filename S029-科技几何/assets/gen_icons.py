# -*- coding: utf-8 -*-
"""S029 科技几何：生成 icons.json（科技青色板 + 程序化几何 glyph）。

全部 glyph 走本地程序化绘制，不调用生图模型；色板为深空底 + 科技青 + 电紫蓝。
"""
import json
import os
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = (r"C:\Users\afan\AppData\Roaming\xiaoyiWorkDebug\users\0da15bd2dffe198c"
         r"\xiaoyiwork\agent\workspace\skills\harmonyos-theme-lockscreen-win")
SPEC_SRC = os.path.join(SKILL, "assets", "procedural")
SPEC_DST = os.path.join(ROOT, "assets", "procedural")

STYLE = {
    "id": "tech-geometry-v1",
    "route": "layered",
    "palette": {
        "background": "#0B1224",
        "primary": "#3CF0D4",
        "secondary": "#6E7CFF",
        "accent": "#E8FFFB",
        "highlight": "#8FF3E4",
        "info": "#6E7CFF",
        "success": "#3CF0D4",
        "surface": "#0E1830",
        "porcelain": "#0B1224",
        "porcelain_dark": "#1A2540",
    },
    "glyph": {
        "kind": "line",
        "color": "#3CF0D4",
        "fill": 0.62,
        "line_ratio": 0.055,
        "line_max_cover": 0.6,
        "palette_tolerance": 90,
        "fill_tolerance": 0.2,
    },
    "background": {"kind": "solid", "color": "#0B1224"},
    "negative": ["文字", "汉字", "字母", "数字", "渐变", "阴影", "水印", "写实插画"],
    "prompt": "未来科技几何线描，深墨蓝底，科技青单色线条，几何图形构成，无文字无渐变",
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
        shutil.copyfile(os.path.join(SPEC_SRC, item["spec"]),
                        os.path.join(SPEC_DST, item["spec"]))
        entry = {
            "name": name,
            "bundle": item["bundle"],
            "class": item.get("class") or "A",
            "desc": CN[name],
            "procedural": os.path.join("assets", "procedural", item["spec"]).replace("\\", "/"),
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
