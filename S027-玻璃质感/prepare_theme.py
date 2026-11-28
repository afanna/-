import json
import math
import shutil
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
THEME = ROOT / "theme"
SKILL = Path(r"C:\Users\afan\AppData\Roaming\xiaoyiWorkDebug\users\0da15bd2dffe198c\xiaoyiwork\agent\workspace\skills\harmonyos-theme-lockscreen-win")
W, H = 1440, 3120
VW, VH = 1080, 2340
PAD = 64

TITLE = "玻璃质感"
SLUG = "glass"

# 玻璃卡片在虚拟 1080 坐标系中的位置
CARD = (96, 250, 984, 772)
PILL = (392, 2096, 688, 2192)


def node(name, attributes, children=None):
    return {"nodeName": name, "attributes": attributes, "childNodes": children or []}


def save_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def soft_blobs(width, height, home=False):
    """重度模糊的柔和光斑层，作为磨砂玻璃背后的透光底色。"""
    layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    blobs = [
        (0.18, 0.16, 0.42, (176, 190, 232), 118),
        (0.86, 0.10, 0.34, (206, 198, 238), 104),
        (0.12, 0.52, 0.40, (186, 224, 216), 96),
        (0.88, 0.62, 0.46, (196, 214, 236), 108),
        (0.42, 0.86, 0.50, (240, 228, 212), 96),
        (0.62, 0.34, 0.30, (222, 232, 246), 92),
    ]
    if home:
        blobs = [(x, y, r, c, a - 22) for x, y, r, c, a in blobs]
    for cx, cy, radius, color, alpha in blobs:
        rx, ry = radius * width, radius * height
        d.ellipse((cx * width - rx, cy * height - ry, cx * width + rx, cy * height + ry), fill=color + (alpha,))
    return layer.filter(ImageFilter.GaussianBlur(width * 0.11))


def base_canvas(width, height, home=False):
    yy = np.mgrid[0:height, 0:width][0].astype(np.float32) / height
    top = np.array([240, 244, 249], dtype=np.float32)
    mid = np.array([226, 234, 243], dtype=np.float32)
    bottom = np.array([209, 221, 234], dtype=np.float32)
    t = yy[..., None]
    pixels = np.where(t < 0.55, top + (mid - top) * (t / 0.55), mid + (bottom - mid) * ((t - 0.55) / 0.45))
    rng = np.random.default_rng(7 if not home else 11)
    pixels += (rng.random((height, width, 1)) - 0.5) * 2.2
    base = Image.fromarray(np.uint8(np.clip(pixels, 0, 255)), "RGB").convert("RGBA")
    blobs = soft_blobs(width, height, home)
    return Image.alpha_composite(base, blobs).convert("RGB")


def rounded_mask(box, radius, size):
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(box, radius=radius, fill=255)
    return mask


def draw_glass_card(img, box, radius, strength=1.0):
    """在图上烘焙一块磨砂玻璃：半透明白、内高光、细亮边、柔和投影。"""
    w, h = img.size
    x0, y0, x1, y1 = box
    # 投影
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((x0 + 6, y0 + 18, x1 + 6, y1 + 26), radius=radius, fill=(70, 92, 116, 62))
    shadow = shadow.filter(ImageFilter.GaussianBlur(26))
    img = Image.alpha_composite(img.convert("RGBA"), shadow)

    # 玻璃填充：上亮下略暗，带极淡冷调
    grad = np.linspace(1.0, 0.0, y1 - y0)[:, None]
    fill = np.zeros((y1 - y0, x1 - x0, 4), dtype=np.float32)
    fill[..., 0] = 255 * (0.97 - 0.05 * (1 - grad))
    fill[..., 1] = 255 * (0.98 - 0.04 * (1 - grad))
    fill[..., 2] = 255 * (1.0 - 0.02 * (1 - grad))
    fill[..., 3] = (150 - 42 * (1 - grad)) * strength
    fill_img = Image.fromarray(np.uint8(np.clip(fill, 0, 255)), "RGBA")
    mask = rounded_mask((0, 0, x1 - x0, y1 - y0), radius, (x1 - x0, y1 - y0))
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    layer.paste(fill_img, (x0, y0), mask)
    img = Image.alpha_composite(img, layer)

    # 顶部内高光带
    hl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hl)
    hd.rounded_rectangle((x0 + 3, y0 + 3, x1 - 3, y0 + int((y1 - y0) * 0.34)), radius=radius, fill=(255, 255, 255, 70))
    hl = hl.filter(ImageFilter.GaussianBlur(int((y1 - y0) * 0.08)))
    hl_masked = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    hl_masked.paste(hl, (0, 0), mask=Image.new("L", (w, h), 0))
    crop = hl.crop((x0, y0, x1, y1))
    full = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    full.paste(crop, (x0, y0), mask)
    img = Image.alpha_composite(img, full)

    # 亮边
    edge = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ed = ImageDraw.Draw(edge)
    ed.rounded_rectangle(box, radius=radius, outline=(255, 255, 255, 205), width=2)
    ed.rounded_rectangle((x0 + 2, y0 + 2, x1 - 2, y1 - 2), radius=radius - 2, outline=(255, 255, 255, 70), width=1)
    img = Image.alpha_composite(img, edge)

    # 细微磨砂颗粒
    rng = np.random.default_rng(31)
    noise = rng.normal(0, 7, (y1 - y0, x1 - x0, 1))
    grain = np.zeros((y1 - y0, x1 - x0, 4), dtype=np.float32)
    grain[..., :3] = 255
    grain[..., 3] = np.clip(14 + noise[..., 0], 0, 255)
    grain_img = Image.fromarray(np.uint8(grain), "RGBA")
    gl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gl.paste(grain_img, (x0, y0), mask)
    img = Image.alpha_composite(img, gl)
    return img


def sweep(img, box, radius, phase, strength=58):
    """玻璃表面缓慢掠过的光带。"""
    w, h = img.size
    x0, y0, x1, y1 = box
    yy, xx = np.mgrid[0:y1 - y0, 0:x1 - x0].astype(np.float32)
    diag = (xx / (x1 - x0)) * 0.72 + (yy / (y1 - y0)) * 0.28
    center = -0.25 + 1.5 * ((phase / (2 * math.pi)) % 1.0)
    band = np.clip(1 - np.abs(diag - center) / 0.26, 0, 1) ** 1.6
    alpha = np.uint8(np.clip(band * strength, 0, 255))
    light = np.zeros((y1 - y0, x1 - x0, 4), dtype=np.uint8)
    light[..., :3] = 255
    light[..., 3] = alpha
    mask = rounded_mask((0, 0, x1 - x0, y1 - y0), radius, (x1 - x0, y1 - y0))
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    layer.paste(Image.fromarray(light, "RGBA"), (x0, y0), mask)
    return Image.alpha_composite(img, layer)


def compose(width, height, home=False, phase=None, card_scale=1.0):
    scale = width / 1080.0
    big = base_canvas(width + PAD * 2, height + PAD * 2, home)
    dx = 0 if phase is None else int(round(PAD + 7 * math.sin(phase)))
    dy = 0 if phase is None else int(round(PAD + 5 * math.cos(phase * 0.7)))
    if phase is None:
        dx, dy = PAD, PAD
    frame = big.crop((dx, dy, dx + width, dy + height)).convert("RGBA")

    if not home:
        card = tuple(int(v * scale) for v in CARD)
        radius = int(58 * scale)
        frame = draw_glass_card(frame, card, radius, strength=card_scale)
        if phase is not None:
            frame = sweep(frame, card, radius, phase)
        pill = tuple(int(v * scale) for v in PILL)
        frame = draw_glass_card(frame, pill, int(45 * scale), strength=0.82)
    return frame.convert("RGB")


def make_static():
    lock = compose(W, H, home=False)
    home = compose(W, H, home=True)
    (ROOT / "静态背景").mkdir(exist_ok=True)
    lock.save(ROOT / f"静态背景/锁屏_{TITLE}.png", optimize=True)
    home.save(ROOT / f"静态背景/桌面_{TITLE}.png", optimize=True)
    return lock, home


def ambient_frames(kind, form):
    folder = THEME / form / "base/resources/ambient"
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("*.gif"):
        old.unlink()
    paths = []
    for i in range(24):
        phase = 2 * math.pi * i / 24
        frame = compose(VW, VH, home=(kind == "home"), phase=phase)
        frame = frame.convert("P", palette=Image.Palette.ADAPTIVE, colors=160)
        path = folder / f"glass_{i:02d}.gif"
        frame.save(path, optimize=False)
        paths.append(path)
    return paths


def make_videos():
    (ROOT / "动态背景").mkdir(exist_ok=True)
    outputs = []
    for kind, home in [("lock", False), ("home", True)]:
        name = "锁屏" if kind == "lock" else "桌面"
        path = ROOT / f"动态背景/{name}_{TITLE}.mp4"
        writer = imageio_ffmpeg.write_frames(str(path), (VW, VH), fps=8, codec="libx264", quality=8,
                                             macro_block_size=1, ffmpeg_log_level="error",
                                             output_params=["-pix_fmt", "yuv420p", "-g", "96", "-keyint_min", "96",
                                                            "-movflags", "+faststart", "-an"])
        writer.send(None)
        for i in range(96):
            phase = 2 * math.pi * i / 96
            writer.send(np.asarray(compose(VW, VH, home=home, phase=phase)))
        writer.close()
        outputs.append(path)
    return outputs


def background_script(root_name, form):
    frames = ambient_frames("lock" if form == "lock" else "home", form)
    sources = [node("Source", {"src": f"ambient/{p.name}", "time": str(i * 500)}) for i, p in enumerate(frames)]
    children = [
        node("Image", {"src": "lock_wallpaper_0.jpg" if form == "lock" else "home_wallpaper_0.jpg",
                       "scaleType": "center_crop", "isBackground": "true"}),
        node("Image", {"name": "glass_ambient", "src": f"ambient/{frames[0].name}", "w": "1080", "h": "2340",
                       "scaleType": "fill"}, [
            node("SourcesAnimation", {"repeat": "0", "delay": "0"}, sources)
        ]),
    ]
    return node(root_name, {"screenWidth": "1080", "frameRate": "8"}, children)


def make_scripts():
    lock = background_script("Lockscreen", "lock")
    lock["childNodes"] += [
        node("Text", {"x": "540", "y": "330", "align": "center", "text": "GLASS", "size": "26", "color": "#8B9AA8"}),
        node("DateTime", {"x": "540", "y": "376", "align": "center", "format": "HH:mm", "size": "184", "color": "#3A4A5C"}),
        node("DateTime", {"x": "540", "y": "614", "align": "center", "format": "M月d日 EEEE", "size": "42", "color": "#5A6B7C"}),
        node("Text", {"x": "540", "y": "690", "align": "center", "text": "半透明 · 磨砂", "size": "26", "color": "#7B8B9A"}),
        node("Text", {"x": "540", "y": "2124", "align": "center", "text": "上滑解锁", "size": "30", "color": "#4C5E70"}),
        node("Unlocker", {"name": "glass_unlock", "bounceInitSpeed": "100", "bounceAcceleration": "10"}, [
            node("StartPoint", {"x": "0", "y": "1830", "w": "1080", "h": "510"}),
            node("EndPoint", {"x": "0", "y": "120", "w": "1080", "h": "1710"}),
        ]),
    ]
    save_json(THEME / "lock/base/script.json", lock)
    save_json(THEME / "home/base/script.json", background_script("Wallpaper", "home"))
    save_json(THEME / "lock/manifest.json", {"type": "script", "image": {"src": "unlock_wallpaper_0.jpg"},
                                            "clockVisible": False, "quickToolsVisible": True,
                                            "quickToolsIconColor": "#4C5E70", "formVisible": False,
                                            "wallpaperTouchable": True})
    save_json(THEME / "home/manifest.json", {"type": "script", "image": {"src": "home_wallpaper_0.jpg"},
                                            "wallpaperTouchable": False})


def make_metadata():
    cover_dir = THEME / "preview/base"
    cover_dir.mkdir(parents=True, exist_ok=True)
    with Image.open(ROOT / f"静态背景/锁屏_{TITLE}.png") as im:
        im.resize((540, 1170), Image.Resampling.LANCZOS).convert("RGB").save(cover_dir / "cover.jpg", quality=93)
    save_json(THEME / "description.json", {
        "id": "local.mulan.glass.s027", "origin": "online",
        "title": "$t:common_description_title", "description": "$t:common_description_description",
        "specVersion": "7.0", "apiVersion": 5, "version": 1, "interactive": ["lock", "home"]
    })
    for lang, title, desc in [
        ("zh-CN", TITLE, "半透明磨砂玻璃质感的通透主题，含玻璃高光扫过的动态锁屏与壁纸。"),
        ("en", "Frosted Glass", "A translucent frosted-glass theme with a slow light sweep."),
    ]:
        save_json(THEME / f"i18n/{lang}.json", {"common_description_title": title, "common_description_description": desc})
    save_json(THEME / "animation_intents.json", {
        "glass_ambient": "loop",
        "lock": {"node": "glass_ambient", "type": "sources_gif", "loop": True, "sound": False,
                 "duration_seconds": 12, "fps": 2},
        "home": {"node": "glass_ambient", "type": "sources_gif", "loop": True, "sound": False,
                 "duration_seconds": 12, "fps": 2},
    })


def glass_plate(size=256):
    """半透明磨砂玻璃图标底板。"""
    ss = 4
    canvas = Image.new("RGBA", (size * ss, size * ss), (0, 0, 0, 0))
    inset = int(4 * ss)
    radius = int(size * 0.225 * ss)
    box = (inset, inset, size * ss - inset, size * ss - inset)
    mask = Image.new("L", canvas.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(box, radius=radius, fill=255)

    top = np.array([252, 253, 255, 176], dtype=np.float32)
    bottom = np.array([214, 226, 238, 132], dtype=np.float32)
    h = box[3] - box[1]
    t = np.linspace(0, 1, h)[:, None, None]
    rows = top[None, None, :] * (1 - t) + bottom[None, None, :] * t
    rows = np.repeat(rows, box[2] - box[0], axis=1)
    fill = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    fill.paste(Image.fromarray(np.uint8(np.clip(rows, 0, 255)), "RGBA"), (box[0], box[1]))
    canvas = Image.alpha_composite(canvas, fill)

    # 顶部内高光
    hl = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(hl).rounded_rectangle((box[0] + 2 * ss, box[1] + 2 * ss, box[2] - 2 * ss, box[1] + int(h * 0.36)),
                                         radius=radius, fill=(255, 255, 255, 96))
    hl = hl.filter(ImageFilter.GaussianBlur(6 * ss))
    canvas = Image.alpha_composite(canvas, hl)

    # 斜向反光
    gl = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(gl)
    gd.polygon([(box[0], box[1] + int(h * 0.62)), (box[2], box[1] - int(h * 0.05)),
                (box[2], box[1] + int(h * 0.24)), (box[0], box[1] + int(h * 0.92))], fill=(255, 255, 255, 40))
    gl = gl.filter(ImageFilter.GaussianBlur(9 * ss))
    canvas = Image.alpha_composite(canvas, gl)

    # 磨砂颗粒
    rng = np.random.default_rng(97)
    noise = np.uint8(np.clip(255 + rng.normal(0, 12, (size * ss, size * ss, 1)), 0, 255))
    grain = np.zeros((size * ss, size * ss, 4), dtype=np.uint8)
    grain[..., :3] = noise
    grain[..., 3] = 16
    canvas = Image.alpha_composite(canvas, Image.fromarray(grain, "RGBA"))

    # 亮边
    edge = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ed = ImageDraw.Draw(edge)
    ed.rounded_rectangle(box, radius=radius, outline=(255, 255, 255, 216), width=int(2.2 * ss))
    ed.rounded_rectangle((box[0] + int(2.5 * ss), box[1] + int(2.5 * ss), box[2] - int(2.5 * ss), box[3] - int(2.5 * ss)),
                         radius=radius - int(2.5 * ss), outline=(255, 255, 255, 74), width=ss)
    canvas = Image.alpha_composite(canvas, edge)

    out = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    out.paste(canvas, (0, 0), mask)
    return out.resize((size, size), Image.Resampling.LANCZOS)


def make_masks():
    mask = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    ImageDraw.Draw(mask).rounded_rectangle((24, 24, 488, 488), radius=102, fill=(0, 0, 0, 255))
    target = THEME / "icons/other_icons"
    target.mkdir(parents=True, exist_ok=True)
    mask.save(target / "icon_mask.png")
    save_json(target / "pattern.json", {"icon_mask": {"size": {"width": 464, "height": 464},
                                                     "location": {"x": 24, "y": 24}}, "background": {"count": 1}})
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">'
           '<rect x="0" y="0" width="256" height="256" rx="56" fill="#000"/></svg>\n')
    (THEME / "icons").mkdir(parents=True, exist_ok=True)
    (THEME / "icons/icon_mask.svg").write_text(svg, encoding="utf-8")
    (THEME / "icons/_glass_plate.png").parent.mkdir(parents=True, exist_ok=True)
    glass_plate(256).save(THEME / "icons/_glass_plate.png")


def make_icon_manifest():
    index = json.loads((SKILL / "assets/procedural/index.json").read_text(encoding="utf-8"))
    proc_dir = ROOT / "procedural"
    proc_dir.mkdir(exist_ok=True)
    for filename in (SKILL / "assets/procedural").glob("*.json"):
        if filename.name != "index.json":
            shutil.copy2(filename, proc_dir / filename.name)
    labels = {
        "settings": "设置", "camera": "相机", "photos": "图库", "browser": "浏览器", "clock": "时钟",
        "calendar": "日历", "notepad": "备忘录", "files": "文件管理", "email": "电子邮件", "mms": "信息",
        "contacts": "电话", "contact_entry": "联系人", "calculator": "计算器", "soundrecorder": "录音机",
        "remotecontroller": "智能遥控", "litegames": "小游戏", "wallet": "钱包", "vmall": "华为商城",
        "appgallery": "应用市场", "thememanager": "主题", "himovie": "华为视频", "music": "音乐",
        "books": "阅读", "gamecenter": "游戏中心", "health": "运动健康", "meetime": "畅连",
        "ailife": "智慧生活", "myhuawei": "我的华为", "clouddrive": "云空间", "dataclone": "数据克隆",
        "finddevice": "查找设备", "compass": "指南针", "hiskytone": "天际通", "simtoolkits": "SIM卡应用",
        "tips": "玩机技巧", "totemweather": "天气"
    }
    icons = []
    for spec in index["specs"]:
        item = {k: spec.get(k) for k in ["name", "bundle", "entry", "class", "desc"]}
        item["label"] = labels.get(spec["name"], spec["name"])
        item["procedural"] = f"procedural/{spec['spec']}"
        icons.append(item)
    manifest = {
        "style": {
            "id": "mulan-glass-v1", "route": "layered",
            "palette": {"background": "#F4F8FC", "primary": "#3A4A5C", "secondary": "#5A6B7C",
                        "accent": "#2F6E8F", "highlight": "#7C93A8", "info": "#5A6B7C",
                        "success": "#3E7D6B", "surface": "#E3EBF3", "porcelain": "#2F3F50",
                        "porcelain_dark": "#42566A"},
            "glyph": {"kind": "line", "color": "#3A4A5C", "fill": 0.58, "line_ratio": 0.062, "line_max_cover": 0.55},
            "background": {"kind": "solid", "color": "#F4F8FC"},
            "negative": ["文字", "字母", "数字", "水印", "纯黑", "高饱和色", "强阴影"],
            "prompt": "深灰蓝纤细线条，干净通透，磨砂玻璃质感"
        },
        "icons": icons
    }
    save_json(ROOT / "icons.json", manifest)
    save_json(ROOT / "icon_groups.json", [[item["name"]] for item in icons if item["name"] != "other_icons"])
    save_json(ROOT / "icon_asset_sources.json", {
        "glyphs": "harmonyos-theme-lockscreen-win/assets/procedural；按本主题 style.palette 着色，本地几何绘制",
        "system_entries": "assets/procedural/index.json；电话与联系人 EntryAbility 分开制作",
        "background": "本次任务自制的半透明磨砂玻璃底板（_glass_plate.png），非外部素材",
        "icon_mask": "本次任务按规范生成"
    })


def main():
    for folder in ["lock/base/resources", "home/base/resources", "preview/base/detail", "icons"]:
        (THEME / folder).mkdir(parents=True, exist_ok=True)
    lock, home = make_static()
    lock.save(THEME / "lock/base/resources/lock_wallpaper_0.jpg", quality=95, subsampling=0)
    lock.save(THEME / "lock/base/resources/unlock_wallpaper_0.jpg", quality=95, subsampling=0)
    home.save(THEME / "home/base/resources/home_wallpaper_0.jpg", quality=95, subsampling=0)
    make_videos()
    make_scripts()
    make_metadata()
    make_icon_manifest()
    make_masks()
    print(json.dumps({"wallpaper": [W, H], "video": [VW, VH], "video_frames": 96,
                      "icons": len(json.loads((ROOT / 'icons.json').read_text(encoding='utf-8'))['icons']),
                      "root": str(ROOT)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
