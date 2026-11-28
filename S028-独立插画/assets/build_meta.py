# -*- coding: utf-8 -*-
"""S028 独立插画·森林：description / i18n / 商店预览图。"""
import json
import os

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THEME_ID = "202611281022"
TITLE = "独立插画·森林"
DESC = "每个图标都是一幅小森林插画：深林绿、苔绿与暖金晨光，锁屏是晨雾森林，桌面是林间天光。"


def main():
    desc = {
        "id": THEME_ID,
        "origin": "preset",
        "title": "$t:common_description_title",
        "description": "$t:common_description_description",
        "specVersion": "7.0",
        "version": 1,
        "apiVersion": 5,
    }
    with open(os.path.join(ROOT, "description.json"), "w", encoding="utf-8") as f:
        json.dump(desc, f, ensure_ascii=False, indent=2)

    i18n = os.path.join(ROOT, "i18n")
    os.makedirs(i18n, exist_ok=True)
    with open(os.path.join(i18n, "zh.json"), "w", encoding="utf-8") as f:
        json.dump({"common_description_title": TITLE,
                   "common_description_description": DESC},
                  f, ensure_ascii=False, indent=2)
    with open(os.path.join(i18n, "en.json"), "w", encoding="utf-8") as f:
        json.dump({"common_description_title": "Illustrated Forest",
                   "common_description_description":
                   "Every app icon is a tiny forest illustration: deep forest green, moss "
                   "and warm golden morning light. A misty forest lock screen and a canopy-lit home screen."},
                  f, ensure_ascii=False, indent=2)

    base = os.path.join(ROOT, "preview", "base")
    detail = os.path.join(base, "detail")
    os.makedirs(detail, exist_ok=True)

    lock = Image.open(os.path.join(ROOT, "preview_work", "lock.png")).convert("RGB")
    home = Image.open(os.path.join(ROOT, "preview_work", "home.png")).convert("RGB")

    lock.resize((720, 1560), Image.LANCZOS).save(os.path.join(base, "cover.jpg"),
                                                 quality=92, subsampling=0)
    lock.resize((720, 1560), Image.LANCZOS).save(os.path.join(detail, "detail_0.jpg"),
                                                 quality=92, subsampling=0)
    home.resize((720, 1560), Image.LANCZOS).save(os.path.join(detail, "detail_1.jpg"),
                                                 quality=92, subsampling=0)

    picks = ["com.huawei.hmos.camera", "com.huawei.hmos.music",
             "com.huawei.hmos.clock", "com.huawei.hmos.ailife"]
    cover = Image.new("RGB", (158, 158), (22, 48, 31))
    cell = 79
    for i, bundle in enumerate(picks):
        p = os.path.join(ROOT, "icons", bundle, "foreground.png")
        if not os.path.isfile(p):
            continue
        icon = Image.open(p).convert("RGBA").resize((cell, cell), Image.LANCZOS)
        tile = Image.new("RGBA", (cell, cell), (22, 48, 31, 255))
        tile.alpha_composite(icon)
        cover.paste(tile.convert("RGB"), ((i % 2) * cell, (i // 2) * cell))
    cover.save(os.path.join(base, "cover_icons.jpg"), quality=94, subsampling=0)
    print("description/i18n/preview written")


if __name__ == "__main__":
    main()
