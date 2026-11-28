# -*- coding: utf-8 -*-
"""生成 preview/base 下的封面与详情预览图（规格：cover 1080×1920，cover_icons 158×158）。"""
import os

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "preview", "base")
DETAIL = os.path.join(OUT, "detail")

LOCK = os.path.join(ROOT, "preview_work", "lock.png")
HOME = os.path.join(ROOT, "preview_work", "home.png")
DESK = os.path.join(ROOT, "preview", "桌面-带图标.png")

COVER_W, COVER_H = 1080, 1920


def fit(src, size):
    im = Image.open(src).convert("RGB")
    w, h = size
    scale = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * scale + 0.5), int(im.height * scale + 0.5)),
                   Image.LANCZOS)
    left = (im.width - w) // 2
    top = (im.height - h) // 2
    return im.crop((left, top, left + w, top + h))


def main():
    os.makedirs(DETAIL, exist_ok=True)
    fit(LOCK, (COVER_W, COVER_H)).save(os.path.join(OUT, "cover.jpg"),
                                       quality=92, subsampling=0)
    for name, src in (("detail_0.jpg", LOCK), ("detail_1.jpg", HOME),
                      ("detail_2.jpg", DESK)):
        fit(src, (COVER_W, COVER_H)).save(os.path.join(DETAIL, name),
                                          quality=92, subsampling=0)

    # 图标选择器预览：取设置图标的底板 + 前景合成缩略
    icon_dir = os.path.join(ROOT, "icons", "com.huawei.hmos.settings")
    bg = Image.open(os.path.join(icon_dir, "background.png")).convert("RGBA")
    fg = Image.open(os.path.join(icon_dir, "foreground.png")).convert("RGBA")
    canvas = Image.new("RGBA", bg.size, (0, 0, 0, 0))
    canvas.alpha_composite(bg)
    canvas.alpha_composite(fg)
    canvas.convert("RGB").resize((158, 158), Image.LANCZOS).save(
        os.path.join(OUT, "cover_icons.jpg"), quality=95, subsampling=0)

    for name in ("cover.jpg", "cover_icons.jpg", "detail/detail_0.jpg",
                 "detail/detail_1.jpg", "detail/detail_2.jpg"):
        p = os.path.join(OUT, name)
        print(name, Image.open(p).size, os.path.getsize(p))


if __name__ == "__main__":
    main()
