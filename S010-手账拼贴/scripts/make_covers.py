# -*- coding: utf-8 -*-
"""生成主题商店封面、详情图与动态预览 GIF。"""
import json
import subprocess
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "theme_source"
ASSETS = ROOT / "assets"
PREVIEW = ROOT / "preview"
COVER_DIR = SRC / "preview" / "base"
DETAIL = COVER_DIR / "detail"
PREVIEW.mkdir(exist_ok=True)
DETAIL.mkdir(parents=True, exist_ok=True)

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
INK = (70, 48, 43)
PINK_DEEP = (214, 118, 152)
CREAM = (255, 250, 245)


def font(size, hand=False):
    cands = ["C:/Windows/Fonts/STXINGKA.TTF"] if hand else []
    cands += ["C:/Windows/Fonts/msyhbd.ttc", "C:/Windows/Fonts/msyh.ttc",
              "C:/Windows/Fonts/HarmonyOS_Sans_SC.ttf"]
    for p in cands:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def fit(img, w, h):
    img = img.convert("RGB")
    scale = max(w / img.width, h / img.height)
    im = img.resize((round(img.width * scale), round(img.height * scale)),
                    Image.Resampling.LANCZOS)
    left, top = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((left, top, left + w, top + h))


def make_cover():
    cover = fit(Image.open(ASSETS / "lock_static.png"), 1080, 2340)
    d = ImageDraw.Draw(cover, "RGBA")
    # 手账便签式标题牌
    d.rounded_rectangle((74, 1800, 1006, 2200), radius=42,
                        fill=(255, 250, 245, 238), outline=(232, 169, 192, 255), width=5)
    d.rectangle((74, 1800, 1006, 1842), fill=(247, 201, 217, 235))
    d.text((120, 1870), "少女手账", font=font(104, True), fill=INK)
    d.text((126, 2010), "PAPER DIARY", font=font(40), fill=(138, 106, 96))
    d.text((126, 2078), "纸胶带 · 便签 · 手绘贴纸", font=font(36), fill=(158, 122, 110))
    cover.save(COVER_DIR / "cover.jpg", quality=94)

    # 图标选择器封面
    picker = Image.new("RGB", (158, 158), (251, 243, 233))
    pd = ImageDraw.Draw(picker)
    pd.rounded_rectangle((0, 0, 157, 157), radius=22, fill=(251, 243, 233))
    for bundle, x, y in (("com.huawei.hmos.settings", 4, 4),
                         ("com.huawei.hmos.camera", 85, 4),
                         ("com.huawei.hmos.photos", 4, 85),
                         ("com.huawei.hmos.browser", 85, 85)):
        folder = SRC / "icons" / bundle
        icon = Image.alpha_composite(Image.open(folder / "background.png").convert("RGBA"),
                                     Image.open(folder / "foreground.png").convert("RGBA"))
        icon = icon.resize((69, 69), Image.Resampling.LANCZOS)
        picker.paste(icon, (x, y), icon)
    picker.save(COVER_DIR / "cover_icons.jpg", quality=95)

    fit(Image.open(PREVIEW / "lock.png"), 1080, 2340).save(DETAIL / "detail_0.jpg", quality=94)
    fit(Image.open(PREVIEW / "home.png"), 1080, 2340).save(DETAIL / "detail_1.jpg", quality=94)
    print("covers ok")


def mp4_to_gif(src, out, width=540, fps=12):
    vf = (f"fps={fps},scale={width}:-2:flags=lanczos,split[s0][s1];"
          "[s0]palettegen=max_colors=160[p];[s1][p]paletteuse=dither=bayer:bayer_scale=3")
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(src),
                    "-filter_complex", vf, "-loop", "0", str(out)], check=True)


def video_info(path):
    gen = imageio_ffmpeg.read_frames(str(path), pix_fmt="rgb24")
    meta = next(gen)
    total = 0
    prev = None
    max_delta = 0.0
    for frame in gen:
        total += 1
        if total in (1, 2, 49):
            cur = np.frombuffer(frame, dtype=np.uint8).reshape(
                meta["size"][1], meta["size"][0], 3)
            if prev is not None:
                max_delta = max(max_delta, float(np.mean(np.abs(
                    cur.astype(np.float32) - prev.astype(np.float32)))))
            prev = cur.copy()
    return {"size": list(meta["size"]), "fps": meta["fps"],
            "duration": meta["duration"], "decoded_frames": total,
            "codec": meta.get("codec"), "bytes": path.stat().st_size,
            "mean_pixel_delta_frame1_to2": round(max_delta, 4)}


def main():
    make_cover()
    info = {}
    for kind in ("lock", "home"):
        mp4 = ASSETS / f"{kind}_dynamic.mp4"
        gif = PREVIEW / f"{kind}_motion.gif"
        mp4_to_gif(mp4, gif)
        info[kind] = video_info(mp4)
        info[kind]["gif_frames"] = Image.open(gif).n_frames
        print(kind, info[kind])
    (ROOT / "reports" / "video_info.json").write_text(
        json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
