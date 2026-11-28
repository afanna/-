import json
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

root = Path(__file__).resolve().parents[1]
source = root / "assets" / "source"
original = Image.open(next(source.glob("*_generated.jpg"))).convert("RGB")
background = Image.open(next((source / "background").glob("*_generated.jpg"))).convert("RGB")
blades_src = Image.open(next((source / "blades").glob("*_generated.jpg"))).convert("RGBA")
W, H = 1080, 2340
original = original.resize((W, H), Image.Resampling.LANCZOS)
background = background.resize((W, H), Image.Resampling.LANCZOS)

# The background and blade images are generated at source resolution, then reduced
# once for the virtual screen used by both lockscreen and wallpaper.
small = blades_src.resize((512, 512), Image.Resampling.LANCZOS)
pix = small.load()
for y in range(512):
    for x in range(512):
        r, g, b, a = pix[x, y]
        distance = min(255 - r, 255 - g, 255 - b)
        alpha = max(0, min(255, int((distance - 8) * 2.5)))
        pix[x, y] = (r, g, b, alpha)
bbox = small.getbbox()
blades = small.crop(bbox).resize((278, 278), Image.Resampling.LANCZOS)
blades.putalpha(blades.getchannel("A").point(lambda a: int(a * 0.86)))

wall_dir = root / "wallpapers"
wall_dir.mkdir(exist_ok=True)
for folder in [root / "theme" / "lock" / "base" / "resources", root / "theme" / "home" / "base" / "resources"]:
    folder.mkdir(parents=True, exist_ok=True)

original.save(wall_dir / "童年院子_静态壁纸.png", optimize=True)
original.save(root / "theme" / "home" / "base" / "resources" / "home_wallpaper_0.jpg", quality=95)
original.save(root / "theme" / "lock" / "base" / "resources" / "lock_wallpaper_0.jpg", quality=95)
original.save(root / "theme" / "lock" / "base" / "resources" / "unlock_wallpaper_0.jpg", quality=95)
background.save(root / "theme" / "home" / "base" / "resources" / "courtyard_no_blades.jpg", quality=94)
background.save(root / "theme" / "lock" / "base" / "resources" / "courtyard_no_blades.jpg", quality=94)
for form in ["home", "lock"]:
    target = root / "theme" / form / "base" / "resources" / "fan_blades.png"
    blades.save(target)

# Soft sunlit dust, intentionally sparse so app icons stay readable.
motes = Image.new("RGBA", (W, H), (0, 0, 0, 0))
draw = ImageDraw.Draw(motes)
random.seed(22)
for _ in range(24):
    x = random.randint(70, 1010)
    y = random.randint(520, 1750)
    r = random.choice([2, 3, 4, 5])
    draw.ellipse((x-r, y-r, x+r, y+r), fill=(255, 244, 184, random.randint(70, 145)))
motes = motes.filter(ImageFilter.GaussianBlur(1.2))
for form in ["home", "lock"]:
    motes.save(root / "theme" / form / "base" / "resources" / "sun_motes.png")

# Portable animated preview; engine animation remains in the formal script.json.
frames = []
fw, fh = 432, 936
scale = fw / W
blade_small = blades.resize((round(blades.width*scale), round(blades.height*scale)), Image.Resampling.LANCZOS)
center_x, center_y = 532, 1205
for i in range(36):
    frame = background.resize((fw, fh), Image.Resampling.LANCZOS).convert("RGBA")
    rotated = blade_small.rotate(-i * 20, resample=Image.Resampling.BICUBIC, expand=True)
    px = round(center_x*scale - rotated.width/2)
    py = round(center_y*scale - rotated.height/2)
    frame.alpha_composite(rotated, (px, py))
    m = motes.resize((fw, fh), Image.Resampling.LANCZOS)
    alpha = 0.38 + 0.32 * (1 + math.sin(i * math.tau / 18)) / 2
    m.putalpha(m.getchannel("A").point(lambda a: int(a*alpha)))
    frame.alpha_composite(m)
    frames.append(frame.convert("P", palette=Image.Palette.ADAPTIVE, colors=48))
gif_path = wall_dir / "童年院子_动态壁纸.gif"
frames[0].save(gif_path, save_all=True, append_images=frames[1:], duration=180, loop=0, optimize=True, disposal=2)
for form in ["home", "lock"]:
    frames[0].save(root / "theme" / form / "base" / "resources" / "animated_preview.gif", save_all=True, append_images=frames[1:], duration=180, loop=0, optimize=True, disposal=2)

(root / "work" / "asset_layout.json").write_text(json.dumps({
    "source_size": [1584, 2816], "virtual_size": [W, H],
    "fan_center": [center_x, center_y], "blade_size": list(blades.size),
    "blade_xy": [center_x-blades.width/2, center_y-blades.height/2],
    "gif": {"frames": len(frames), "duration_ms": len(frames)*180, "size": [fw, fh], "bytes": gif_path.stat().st_size}
}, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"wallpaper": original.size, "gif_bytes": gif_path.stat().st_size, "frames": len(frames), "blade_bbox": bbox}))
