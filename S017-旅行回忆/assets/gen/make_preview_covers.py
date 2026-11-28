from PIL import Image, ImageDraw
import os
base = r"D:\down\主题生成物\S017-旅行回忆\project"
preview = os.path.join(base, "preview", "base")
# cover.jpg: use lock wallpaper as store cover (1440x3120)
cover_src = os.path.join(base, r"lock\base\resources\lock_wallpaper_0.jpg")
Image.open(cover_src).convert("RGB").save(os.path.join(preview, "cover.jpg"), "JPEG", quality=92)
# cover_icons.jpg 158x158: compose a small icon grid from generated icons
icons_dir = os.path.join(base, "icons")
icon_files = []
for bundle in os.listdir(icons_dir):
    bdir = os.path.join(icons_dir, bundle)
    if os.path.isdir(bdir):
        for fn in os.listdir(bdir):
            if fn.lower().endswith(".png"):
                p = os.path.join(bdir, fn)
                if "background" not in fn.lower() and "foreground" not in fn.lower() and "mask" not in fn.lower():
                    icon_files.append(p)
thumb = 79
cols = 2
rows = 2
canvas = Image.new("RGB", (158, 158), (232, 241, 248))
dr = ImageDraw.Draw(canvas)
dr.rectangle([0, 0, 157, 157], fill=(232, 241, 248))
for i, p in enumerate(icon_files[:4]):
    try:
        im = Image.open(p).convert("RGBA")
        im = im.resize((thumb, thumb), Image.LANCZOS)
        r = i // cols
        c = i % cols
        x = c * thumb
        y = r * thumb
        canvas.paste(im, (x, y), im)
    except Exception as e:
        print("skip", p, e)
canvas.save(os.path.join(preview, "cover_icons.jpg"), "JPEG", quality=92)
print("cover.jpg", Image.open(os.path.join(preview, "cover.jpg")).size)
print("cover_icons.jpg", Image.open(os.path.join(preview, "cover_icons.jpg")).size, os.path.getsize(os.path.join(preview, "cover_icons.jpg")))
