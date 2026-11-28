import numpy as np
from pathlib import Path
from PIL import Image

import imageio_ffmpeg

ROOT = Path(r"D:\小艺Work工作空间\20261128102755\S031-milky\S031-超简约")
W, H = 1440, 3120
FPS = 15
DUR_LOCK = 8.0
DUR_HOME = 10.0


def base(stops):
    ys = np.linspace(0.0, 1.0, H)
    ts = [s[0] for s in stops]
    cols = np.array([s[1] for s in stops], dtype=np.float64)
    out = np.zeros((H, 3))
    for c in range(3):
        out[:, c] = np.interp(ys, ts, cols[:, c])
    return np.repeat(out[:, None, :], W, axis=1)


def glow(cx, cy, radius, peak_color):
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / radius
    a = np.clip(1.0 - d, 0.0, 1.0) ** 2.2
    return np.array(peak_color, dtype=np.float64), a


def render(bg, color, alpha, gain):
    a = (alpha * gain)[:, :, None]
    return np.clip(bg * (1 - a) + color * a, 0, 255)


lock_bg = base([(0.00, (251, 248, 244)), (0.30, (250, 246, 241)),
                (0.62, (245, 239, 232)), (1.00, (241, 233, 224))])
home_bg = base([(0.00, (253, 251, 248)), (0.45, (251, 248, 243)),
                (1.00, (247, 242, 236))])

lock_col, lock_a = glow(W * 0.52, H * 0.34, W * 0.95, (255, 253, 249))
home_col, home_a = glow(W * 0.30, H * 0.72, W * 1.05, (255, 254, 251))

outdir = ROOT / "动态背景"
outdir.mkdir(parents=True, exist_ok=True)


def make(name, bg, color, alpha, dur, amp, low, fps, size=None):
    n = int(dur * fps)
    path = outdir / f"{name}.mp4"
    writer = imageio_ffmpeg.write_frames(str(path), (W, H), fps=fps, codec="libx264",
                                        quality=8, macro_block_size=1,
                                        ffmpeg_log_level="error",
                                        output_params=["-pix_fmt", "yuv420p", "-crf", "20"])
    writer.send(None)
    frames = []
    for i in range(n):
        t = i / fps
        k = 0.5 - 0.5 * np.cos(2 * np.pi * t / dur)
        gain = low + (amp - low) * k
        img = render(bg, color, alpha, gain).round().astype(np.uint8)
        writer.send(img)
        if i % 3 == 0:
            frames.append(Image.fromarray(img).resize((270, 585), Image.LANCZOS))
    writer.close()
    print(path, path.stat().st_size)
    gif = outdir / f"{name}_预览.gif"
    frames[0].save(gif, save_all=True, append_images=frames[1:], duration=int(1000 / (fps / 3)),
                   loop=0, optimize=True)
    print(gif, gif.stat().st_size)


make("锁屏_超简约奶白", lock_bg, lock_col, lock_a, DUR_LOCK, 0.92, 0.47, FPS)
make("桌面_超简约奶白", home_bg, home_col, home_a, DUR_HOME, 0.88, 0.55, FPS)
