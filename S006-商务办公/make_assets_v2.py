"""S006 墨蓝·秩序：静态壁纸、动态背景（MP4 + GIF）、预览封面。"""
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"D:\down\主题生成物\S006-商务办公")
W, H = 1440, 3120
VW, VH = 720, 1560
FPS = 15
DUR_LOCK = 24.0
DUR_HOME = 20.0

NAVY = "#16222E"

LOCK_STOPS = [(0.00, (246, 248, 250)), (0.28, (239, 243, 246)),
              (0.62, (228, 233, 238)), (1.00, (214, 221, 227))]
HOME_STOPS = [(0.00, (249, 251, 252)), (0.45, (243, 246, 249)),
              (1.00, (234, 238, 242))]


def vgrad(stops, width, height):
    ys = np.linspace(0.0, 1.0, height)
    ts = [s[0] for s in stops]
    cols = np.array([s[1] for s in stops], dtype=np.float64)
    out = np.zeros((height, 3))
    for c in range(3):
        out[:, c] = np.interp(ys, ts, cols[:, c])
    return np.repeat(out[:, None, :], width, axis=1)


def band_alpha(phase, width, height, tilt=0.62):
    """一条斜向柔光带，phase 0..1 决定横向位置。"""
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    xx = xx / width
    yy = yy / height
    center = -0.55 + 2.1 * phase
    diagonal = xx * tilt + yy * 0.42
    return np.exp(-((diagonal - center) / 0.17) ** 2)


def save_jpg(arr, path, quality=95):
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(arr.round().astype(np.uint8)).save(path, quality=quality, subsampling=0)
    print("saved", path.relative_to(ROOT))


def make_video(bg, out, dur, fps, amp, low, base_gain=1.0):
    n = int(dur * fps)
    out.parent.mkdir(parents=True, exist_ok=True)
    writer = imageio_ffmpeg.write_frames(
        str(out), (VW, VH), fps=fps, codec="libx264", quality=8,
        pix_fmt_in="rgb24", macro_block_size=1, ffmpeg_log_level="error",
        output_params=["-pix_fmt", "yuv420p", "-preset", "medium",
                       "-crf", "20", "-movflags", "+faststart", "-an"])
    writer.send(None)
    frames = []
    try:
        for i in range(n):
            phase = i / n
            a = band_alpha(phase, VW, VH)
            breathe = low + (amp - low) * (0.5 - 0.5 * np.cos(2 * np.pi * phase))
            lum = bg * (base_gain * (1.0 + 0.020 * (breathe - 0.5)))
            lum = lum + (a * 5.0)[:, :, None]
            frame = np.clip(lum, 0, 255).round().astype(np.uint8)
            writer.send(frame)
            if i % 2 == 0:
                frames.append(Image.fromarray(frame).resize((360, 780), Image.LANCZOS))
    finally:
        writer.close()
    print("saved", out.relative_to(ROOT), out.stat().st_size // 1024, "KB")
    gif = out.with_suffix(".gif")
    frames[0].save(gif, save_all=True, append_images=frames[1:],
                   duration=int(1000 / (fps / 2)), loop=0, optimize=True)
    print("saved", gif.relative_to(ROOT), gif.stat().st_size // 1024, "KB")


def font(size, bold=False):
    for p in (r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc",
              r"C:\Windows\Fonts\HarmonyOS_Sans_SC.ttf"):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def fit(img, w, h):
    scale = max(w / img.width, h / img.height)
    im = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    left = (im.width - w) // 2
    top = (im.height - h) // 2
    return im.crop((left, top, left + w, top + h))


lock_bg = vgrad(LOCK_STOPS, W, H)
home_bg = vgrad(HOME_STOPS, W, H)
lock_small = vgrad(LOCK_STOPS, VW, VH)
home_small = vgrad(HOME_STOPS, VW, VH)

save_jpg(lock_bg, ROOT / "lock/base/resources/lock_wallpaper_0.jpg")
save_jpg(lock_bg, ROOT / "lock/base/resources/unlock_wallpaper_0.jpg")
save_jpg(home_bg, ROOT / "home/base/resources/home_wallpaper_0.jpg")
save_jpg(lock_bg, ROOT / "assets/静态背景/锁屏_墨蓝.jpg")
save_jpg(home_bg, ROOT / "assets/静态背景/桌面_墨蓝.jpg")

make_video(lock_small, ROOT / "lock/base/resources/lock_dynamic.mp4", DUR_LOCK, FPS, 0.86, 0.32, 1.0)
make_video(home_small, ROOT / "home/base/resources/home_dynamic.mp4", DUR_HOME, FPS, 0.78, 0.46, 1.0)
for name in ("lock_dynamic", "home_dynamic"):
    src = (ROOT / "lock/base/resources" / f"{name}.mp4") if name.startswith("lock") \
        else (ROOT / "home/base/resources" / f"{name}.mp4")
    dst = ROOT / "assets/动态背景" / f"{name}.mp4"
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(src.read_bytes())
    gif = src.with_suffix(".gif")
    (ROOT / "assets/动态背景" / f"{name}.gif").write_bytes(gif.read_bytes())

# 商店封面：真实壁纸上叠主题名，不加系统 UI
cover = fit(Image.fromarray(lock_bg.round().astype(np.uint8)), 1080, 2340)
d = ImageDraw.Draw(cover)
d.line([(96, 1500), (96, 1580)], fill=NAVY, width=4)
d.text((128, 1490), "09:41", font=font(150), fill=NAVY)
d.text((128, 1680), "11月28日 星期五", font=font(34), fill="#47535F")
d.line([(128, 1745), (392, 1745)], fill="#C9D2DA", width=3)
d.text((96, 2090), "墨蓝 · 秩序", font=font(78, True), fill=NAVY)
d.text((100, 2200), "BUSINESS / ORDER", font=font(30), fill="#47535F")
(ROOT / "preview/base").mkdir(parents=True, exist_ok=True)
cover.save(ROOT / "preview/base/cover.jpg", quality=94)
print("saved cover")
