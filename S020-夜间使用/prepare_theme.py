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


def node(name, attributes, children=None):
    return {"nodeName": name, "attributes": attributes, "childNodes": children or []}


def save_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def wallpaper(width, height, home=False):
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    u, v = xx / width, yy / height
    vertical = v[..., None]
    top = np.array([12, 21, 35], dtype=np.float32)
    bottom = np.array([24, 39, 51], dtype=np.float32)
    pixels = top * (1 - vertical) + bottom * vertical
    for cx, cy, radius, color, strength in [
        (0.74 if not home else 0.23, 0.32, 0.52, (25, 51, 65), 0.75),
        (0.22, 0.73, 0.58, (23, 42, 51), 0.6),
    ]:
        glow = np.exp(-(((u - cx) ** 2 + (v - cy) ** 2) / (radius ** 2)) * 4)[..., None]
        pixels += glow * np.array(color, dtype=np.float32) * strength
    pixels += (np.random.default_rng(20).random((height, width, 1)) - 0.5) * 0.8
    image = Image.fromarray(np.uint8(np.clip(pixels, 0, 255)), "RGB")
    stars = Image.new("RGBA", (width, height))
    d = ImageDraw.Draw(stars)
    rng = np.random.default_rng(115)
    for _ in range(105):
        x = float(rng.uniform(0.055, 0.945)) * width
        y = float(rng.uniform(0.075, 0.82)) * height
        r = float(rng.choice([0.9, 1.2, 1.6, 2.1])) * width / 1440
        c = int(rng.integers(90, 146))
        d.ellipse((x-r, y-r, x+r, y+r), fill=(c-20, c, c+12, int(rng.integers(100, 205))))
    image = Image.alpha_composite(image.convert("RGBA"), stars)
    glow = Image.new("RGBA", (width, height))
    gd = ImageDraw.Draw(glow)
    mx, my = int(width * (0.74 if not home else 0.23)), int(height * 0.32)
    for radius in range(int(width * 0.17), int(width * 0.07), -3):
        alpha = int(0.5 + 20 * (1 - radius / (width * 0.17)) ** 2)
        gd.ellipse((mx-radius, my-radius, mx+radius, my+radius), fill=(82, 124, 133, alpha))
    glow = glow.filter(ImageFilter.GaussianBlur(width * 0.035))
    image = Image.alpha_composite(image, glow)
    d = ImageDraw.Draw(image)
    mr = int(width * 0.059)
    d.ellipse((mx-mr, my-mr, mx+mr, my+mr), fill=(139, 160, 164, 255))
    d.ellipse((mx-int(mr*0.63), my-int(mr*0.80), mx+int(mr*1.07), my+int(mr*0.75)), fill=(31, 55, 68, 255))
    hills = Image.new("RGBA", (width, height))
    hd = ImageDraw.Draw(hills)
    for ybase, amp, color, phase in [
        (0.76, 0.04, (25, 44, 54, 230), 0),
        (0.83, 0.052, (17, 33, 43, 255), 2.2),
        (0.91, 0.037, (12, 25, 34, 255), 4.1),
    ]:
        points = [(0, height)]
        for x in range(0, width + 20, 20):
            y = height * (ybase + amp * math.sin(x / width * math.pi * 2 + phase) + 0.012 * math.sin(x / width * math.pi * 5 + phase))
            points.append((x, y))
        points += [(width, height)]
        hd.polygon(points, fill=color)
    return Image.alpha_composite(image, hills).convert("RGB")


def make_videos(base):
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    video_path = ROOT / "动态背景_暮蓝静夜.mp4"
    writer = imageio_ffmpeg.write_frames(str(video_path), (VW, VH), fps=8, codec="libx264", quality=7, macro_block_size=1, ffmpeg_log_level="error", output_params=["-pix_fmt", "yuv420p", "-g", "96", "-keyint_min", "96", "-movflags", "+faststart", "-an"])
    writer.send(None)
    small = base.resize((VW, VH), Image.Resampling.LANCZOS).convert("RGBA")
    rng = np.random.default_rng(222)
    star_data = [(float(rng.uniform(0.06, 0.94)), float(rng.uniform(0.1, 0.72)), float(rng.uniform(1, 2.3)) * VW / 720, float(rng.uniform(0, math.pi * 2))) for _ in range(26)]
    for i in range(96):
        phase = 2 * math.pi * i / 96
        frame = small.copy()
        d = ImageDraw.Draw(frame)
        for x, y, r, p in star_data:
            px = (x + 0.004 * math.sin(phase + p)) * VW
            py = (y + 0.002 * math.cos(phase + p)) * VH
            c = int(112 + 27 * math.sin(phase + p))
            d.ellipse((px-r, py-r, px+r, py+r), fill=(c-15, c+5, c+15, 230))
        writer.send(np.asarray(frame.convert("RGB")))
    writer.close()
    return video_path


def ambient_frames(base, form):
    folder = THEME / form / "base/resources/ambient"
    folder.mkdir(parents=True, exist_ok=True)
    small = base.resize((VW, VH), Image.Resampling.LANCZOS).convert("RGBA")
    rng = np.random.default_rng(222)
    star_data = [(float(rng.uniform(0.06, 0.94)), float(rng.uniform(0.1, 0.72)), float(rng.uniform(1, 2.3)) * VW / 720, float(rng.uniform(0, math.pi * 2))) for _ in range(26)]
    frames = []
    for i in range(24):
        phase = 2 * math.pi * i / 24
        frame = small.copy()
        d = ImageDraw.Draw(frame)
        for x, y, r, p in star_data:
            px = (x + 0.004 * math.sin(phase + p)) * VW
            py = (y + 0.002 * math.cos(phase + p)) * VH
            c = int(112 + 27 * math.sin(phase + p))
            d.ellipse((px-r, py-r, px+r, py+r), fill=(c-15, c+5, c+15, 230))
        frame = frame.convert("P", palette=Image.Palette.ADAPTIVE, colors=128)
        path = folder / f"night_{i:02d}.gif"
        frame.save(path, optimize=False)
        frames.append(path)
    return frames


def background_script(root_name, form):
    frames = ambient_frames(wallpaper(W, H, form == "home"), form)
    sources = [node("Source", {"src": f"ambient/{path.name}", "time": str(i * 500)}) for i, path in enumerate(frames)]
    children = [
        node("Image", {"src": "lock_wallpaper_0.jpg" if root_name == "Lockscreen" else "home_wallpaper_0.jpg", "scaleType": "center_crop", "isBackground": "true"}),
        node("Image", {"name": "night_ambient", "src": "ambient/night_00.gif", "w": "1080", "h": "2340", "scaleType": "fill"}, [
            node("SourcesAnimation", {"repeat": "0", "delay": "0"}, sources)
        ]),
    ]
    return node(root_name, {"screenWidth": "1080", "frameRate": "8"}, children)


def make_scripts():
    lock = background_script("Lockscreen", "lock")
    lock["childNodes"] += [
        node("DateTime", {"x": "540", "y": "350", "align": "center", "format": "HH:mm", "size": "176", "color": "#C0D0D7"}),
        node("DateTime", {"x": "540", "y": "590", "align": "center", "format": "M月d日 EEEE", "size": "44", "color": "#98ADB9"}),
        node("Text", {"x": "540", "y": "690", "align": "center", "text": "暮蓝静夜", "size": "30", "color": "#748E9B"}),
        node("Text", {"x": "540", "y": "2160", "align": "center", "text": "上滑解锁", "size": "30", "color": "#91A8B4"}),
        node("Unlocker", {"name": "night_unlock", "bounceInitSpeed": "100", "bounceAcceleration": "10"}, [
            node("StartPoint", {"x": "0", "y": "1830", "w": "1080", "h": "510"}),
            node("EndPoint", {"x": "0", "y": "120", "w": "1080", "h": "1710"}),
        ]),
    ]
    save_json(THEME / "lock/base/script.json", lock)
    save_json(THEME / "home/base/script.json", background_script("Wallpaper", "home"))
    save_json(THEME / "lock/manifest.json", {"type": "script", "image": {"src": "unlock_wallpaper_0.jpg"}, "clockVisible": False, "quickToolsVisible": True, "quickToolsIconColor": "#A8BBC4", "formVisible": False, "wallpaperTouchable": True})
    save_json(THEME / "home/manifest.json", {"type": "script", "image": {"src": "home_wallpaper_0.jpg"}, "wallpaperTouchable": False})


def make_metadata():
    cover_dir = THEME / "preview/base"
    cover_dir.mkdir(parents=True, exist_ok=True)
    with Image.open(ROOT / "静态背景/锁屏_暮蓝静夜.png") as im:
        im.resize((540, 1170), Image.Resampling.LANCZOS).convert("RGB").save(cover_dir / "cover.jpg", quality=92)
    icon = Image.new("RGB", (512, 512), (14, 24, 35))
    for bundle in ["com.huawei.hmos.settings", "com.huawei.hmos.camera", "com.huawei.hmos.browser", "com.ohos.mms"]:
        background = Image.open(THEME / f"icons/{bundle}/background.png").convert("RGBA")
        foreground = Image.open(THEME / f"icons/{bundle}/foreground.png").convert("RGBA")
        icon.paste(Image.alpha_composite(background, foreground).convert("RGB"), (256, 0))
        break
    icon.resize((158, 158), Image.Resampling.LANCZOS).save(cover_dir / "cover_icons.jpg", quality=92)
    save_json(THEME / "description.json", {
        "id": "local.mulan.jingye.s020", "origin": "online", "title": "$t:common_description_title", "description": "$t:common_description_description",
        "specVersion": "7.0", "apiVersion": 5, "version": 1, "interactive": ["lock", "home"]
    })
    for lang, title, description in [
        ("zh-CN", "暮蓝静夜", "为夜间使用设计的深蓝低亮主题，含微光动态锁屏与壁纸。"),
        ("en", "Midnight Blue", "A quiet, low-luminance night theme with gentle ambient motion."),
    ]:
        save_json(THEME / f"i18n/{lang}.json", {"common_description_title": title, "common_description_description": description})
    save_json(THEME / "animation_intents.json", {
        "night_ambient": "loop",
        "lock": {"node": "night_ambient", "type": "sources_gif", "loop": True, "sound": False, "duration_seconds": 12, "fps": 2},
        "home": {"node": "night_ambient", "type": "sources_gif", "loop": True, "sound": False, "duration_seconds": 12, "fps": 2}
    })


def make_icon_manifest():
    index = json.loads((SKILL / "assets/procedural/index.json").read_text(encoding="utf-8"))
    proc_dir = ROOT / "procedural"
    proc_dir.mkdir(exist_ok=True)
    for filename in (SKILL / "assets/procedural").glob("*.json"):
        if filename.name != "index.json":
            shutil.copy2(filename, proc_dir / filename.name)
    labels = {
        "settings":"设置", "camera":"相机", "photos":"图库", "browser":"浏览器", "clock":"时钟", "calendar":"日历", "notepad":"备忘录", "files":"文件管理", "email":"电子邮件", "mms":"信息", "contacts":"电话", "contact_entry":"联系人", "calculator":"计算器", "soundrecorder":"录音机", "remotecontroller":"智能遥控", "litegames":"小游戏", "wallet":"钱包", "vmall":"华为商城", "appgallery":"应用市场", "thememanager":"主题", "himovie":"华为视频", "music":"音乐", "books":"阅读", "gamecenter":"游戏中心", "health":"运动健康", "meetime":"畅连", "ailife":"智慧生活", "myhuawei":"我的华为", "clouddrive":"云空间", "dataclone":"数据克隆", "finddevice":"查找设备", "compass":"指南针", "hiskytone":"天际通", "simtoolkits":"SIM卡应用", "tips":"玩机技巧", "totemweather":"天气"
    }
    icons = []
    for spec in index["specs"]:
        item = {k: spec.get(k) for k in ["name", "bundle", "entry", "class", "desc"]}
        item["label"] = labels.get(spec["name"], spec["name"])
        item["procedural"] = f"procedural/{spec['spec']}"
        icons.append(item)
    manifest = {
        "style": {
            "id":"mulan-night-v1", "route":"layered",
            "palette":{"background":"#1B2B38", "primary":"#B0C3CC", "secondary":"#8CA9B5", "accent":"#719AA3", "highlight":"#A9C1C6", "info":"#8CA9B5", "success":"#83ACA2", "surface":"#253C49", "porcelain":"#C0D0D7", "porcelain_dark":"#9DB2BE"},
            "glyph":{"kind":"line", "color":"#B0C3CC", "fill":0.6, "line_ratio":0.06, "line_max_cover":0.55},
            "background":{"kind":"solid", "color":"#1B2B38"},
            "negative":["文字", "字母", "数字", "水印", "纯白", "高饱和色", "强阴影"],
            "prompt":"低亮灰蓝极简线条，安静、清晰、圆润"
        },
        "icons":icons
    }
    save_json(ROOT / "icons.json", manifest)
    groups = [[item["name"]] for item in icons if item["name"] != "other_icons"]
    save_json(ROOT / "icon_groups.json", groups)
    save_json(ROOT / "icon_asset_sources.json", {
        "glyphs": "harmonyos-theme-lockscreen-win/assets/procedural；按本主题 style.palette 着色，本地几何绘制",
        "system_entries": "harmonyos-theme-lockscreen-win/assets/procedural/index.json；电话与联系人 EntryAbility 分开制作",
        "icon_mask": "本次任务按规范生成，无外部图片、字体或应用商店图标"
    })
    save_json(ROOT / "work_notes.json", {
        "decisions":["HarmonyOS 7.0 / specVersion 7.0 / apiVersion 5", "直板机1440×3120，DSL虚拟宽1080", "深蓝低亮暮蓝静夜；主题内动态为无声12秒、24帧GIF循环，独立MP4为8fps", "图标使用本地程序化绘制，遮罩自行生成", "不自动部署"],
        "theme":str(THEME), "pending":"图标流水线、预览检查、最终预览确认后打包"
    })


def make_masks():
    size = 512
    mask = Image.new("RGBA", (size, size), (0,0,0,0))
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle((24,24,488,488), radius=102, fill=(0,0,0,255))
    target = THEME / "icons/other_icons"
    target.mkdir(parents=True, exist_ok=True)
    mask.save(target / "icon_mask.png")
    save_json(target / "pattern.json", {"icon_mask":{"size":{"width":464,"height":464},"location":{"x":24,"y":24}},"background":{"count":1}})
    svg = '<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256"><rect x="0" y="0" width="256" height="256" rx="56" fill="#000"/></svg>\n'
    (THEME / "icons").mkdir(parents=True, exist_ok=True)
    (THEME / "icons/icon_mask.svg").write_text(svg, encoding="utf-8")


def main():
    for folder in ["lock/base/resources", "home/base/resources", "preview/base/detail"]:
        (THEME / folder).mkdir(parents=True, exist_ok=True)
    (ROOT / "动态背景").mkdir(exist_ok=True)
    (ROOT / "静态背景").mkdir(exist_ok=True)
    lock_image = wallpaper(W,H,False)
    home_image = wallpaper(W,H,True)
    lock_image.save(ROOT / "静态背景/锁屏_暮蓝静夜.png", optimize=True)
    home_image.save(ROOT / "静态背景/桌面_暮蓝静夜.png", optimize=True)
    lock_image.save(THEME / "lock/base/resources/lock_wallpaper_0.jpg", quality=94, subsampling=0)
    lock_image.save(THEME / "lock/base/resources/unlock_wallpaper_0.jpg", quality=94, subsampling=0)
    home_image.save(THEME / "home/base/resources/home_wallpaper_0.jpg", quality=94, subsampling=0)
    video_path = make_videos(lock_image)
    shutil.copy2(video_path, ROOT / "动态背景/锁屏_暮蓝静夜.mp4")
    home_video_path = make_videos(home_image)
    shutil.move(str(home_video_path), str(ROOT / "动态背景/桌面_暮蓝静夜.mp4"))
    make_scripts()
    make_metadata()
    make_icon_manifest()
    make_masks()
    print(json.dumps({"wallpaper":[W,H],"video":[VW,VH],"video_frames":96,"icons":len(json.loads((ROOT/'icons.json').read_text(encoding='utf-8'))['icons'])-1,"root":str(ROOT)},ensure_ascii=False))


if __name__ == "__main__":
    main()
