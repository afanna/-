# -*- coding: utf-8 -*-
"""为图标底板加上纸张纹理与粉色细边，并生成 other_icons 适配层。"""
import json
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "theme_source"
ICONS = SRC / "icons"
S = 256
SS = 1024
PAPER = (251, 243, 233)
EDGE = (232, 169, 192)
rng = random.Random(20261128)


def paper_plate(size=SS):
    """奶油纸片：纤维颗粒 + 极淡暖色渐变 + 粉色细边。"""
    arr = np.zeros((size, size, 4), dtype=np.uint8)
    base = np.full((size, size, 3), PAPER, dtype=np.int16)
    # 纸纤维
    noise = np.random.default_rng(20261128).normal(0, 3.2, (size, size, 1))
    base = np.clip(base + noise, 0, 255)
    # 对角暖光
    y = np.linspace(0, 1, size)[:, None]
    x = np.linspace(0, 1, size)[None, :]
    sheen = np.exp(-((x + y - 0.65) / 0.55) ** 2) * 9
    base = np.clip(base + sheen[..., None], 0, 255).astype(np.uint8)
    arr[:, :, :3] = base

    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle((8, 8, size - 8, size - 8),
                                          radius=int(size * 0.24), fill=255)
    arr[:, :, 3] = np.asarray(mask)

    im = Image.fromarray(arr, "RGBA")
    d = ImageDraw.Draw(im)
    # 粉色细边
    d.rounded_rectangle((8, 8, size - 8, size - 8), radius=int(size * 0.24),
                        outline=EDGE + (215,), width=7)
    # 内侧浅色高光边
    d.rounded_rectangle((22, 22, size - 22, size - 22), radius=int(size * 0.22),
                        outline=(255, 252, 246, 150), width=4)
    # 纸纤维细丝
    for _ in range(int(size * 1.4)):
        px, py = rng.randrange(24, size - 24), rng.randrange(24, size - 24)
        ln = rng.randint(6, 22)
        d.line([(px, py), (px + ln, py + rng.randint(-3, 3))],
               fill=(255, 255, 252, rng.randint(18, 42)), width=1)
    return im


def main():
    plate = paper_plate()
    plate256 = plate.resize((S, S), Image.Resampling.LANCZOS)
    plate256.save(ROOT / "icons_work" / "plate_256.png")

    manifest = json.loads((ROOT / "icons.json").read_text(encoding="utf-8"))
    for item in manifest["icons"]:
        target = ICONS / item["bundle"]
        if item.get("entry"):
            target = target / item["entry"]
        fg = Image.open(target / "foreground.png").convert("RGBA")
        out = Image.alpha_composite(plate256, fg)
        out.save(target / "background.png")

    # other_icons：未单独覆盖应用的统一底板 + 蒙版
    other = ICONS / "other_icons"
    other.mkdir(parents=True, exist_ok=True)
    plate512 = plate.resize((512, 512), Image.Resampling.LANCZOS)
    plate512.save(other / "background.png")

    mask = Image.new("L", (512, 512), 0)
    ImageDraw.Draw(mask).rounded_rectangle((16, 16, 496, 496), radius=122, fill=255)
    rgba = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    rgba.putalpha(mask)
    rgba.save(other / "icon_mask.png")

    fg = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    ImageDraw.Draw(fg).rounded_rectangle((16, 16, 496, 496), radius=122,
                                        outline=EDGE + (200,), width=7)
    fg.save(other / "foreground.png")

    pattern = {
        "icon_mask": {"size": {"width": 480, "height": 480}, "location": {"x": 16, "y": 16}},
        "background": {"count": 1},
    }
    (other / "pattern.json").write_text(json.dumps(pattern, indent=2), encoding="utf-8")

    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" '
           'viewBox="0 0 256 256"><path fill="#000" d="M67 6H189Q250 6 250 67V189'
           'Q250 250 189 250H67Q6 250 6 189V67Q6 6 67 6Z"/></svg>')
    (ICONS / "icon_mask.svg").write_text(svg, encoding="utf-8")
    print("paper plates + other_icons ok")


if __name__ == "__main__":
    main()
