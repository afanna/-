from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import shutil
import json

ROOT=Path(r"D:\down\主题生成物\S009-暗黑美学")
SRC=ROOT/"theme_source"
for kind in ("lock","home"):
    shutil.copy2(ROOT/"assets"/f"{kind}_dynamic.mp4",SRC/kind/"base"/"resources"/f"{kind}_dynamic.mp4")

# Neutral metallic background; crisp light rim preserves icon legibility.
S=1024
bg=Image.new("RGBA",(S,S),(0,0,0,0))
d=ImageDraw.Draw(bg)
d.rounded_rectangle((30,30,994,994),radius=236,fill=(16,18,22,255),outline=(130,137,146,255),width=10)
d.rounded_rectangle((48,48,976,976),radius=220,outline=(45,49,55,255),width=5)
shine=Image.new("RGBA",(S,S),(0,0,0,0)); sd=ImageDraw.Draw(shine)
sd.arc((48,48,976,976),195,330,fill=(225,230,235,165),width=9)
shine=shine.filter(ImageFilter.GaussianBlur(2))
bg=Image.alpha_composite(bg,shine)
bg256=bg.resize((256,256),Image.Resampling.LANCZOS)
for manifest in json.loads((ROOT/"icons.json").read_text(encoding="utf-8"))["icons"]:
    target=SRC/"icons"/manifest["bundle"]
    if manifest.get("entry"): target=target/manifest["entry"]
    bg256.save(target/"background.png")
shared=SRC/"icons"/"_shared_bg.png"
if shared.exists(): shared.unlink()

other=SRC/"icons"/"other_icons"; other.mkdir(parents=True,exist_ok=True)
bg.resize((512,512),Image.Resampling.LANCZOS).save(other/"background.png")
mask=Image.new("L",(512,512),0)
ImageDraw.Draw(mask).rounded_rectangle((56,56,456,456),radius=100,fill=255)
rgba=Image.new("RGBA",(512,512),(0,0,0,0)); rgba.putalpha(mask)
rgba.save(other/"icon_mask.png")
fg=Image.new("RGBA",(512,512),(0,0,0,0)); fd=ImageDraw.Draw(fg)
fd.rounded_rectangle((56,56,456,456),radius=100,outline=(189,195,202,180),width=4)
fg.save(other/"foreground.png")
pattern={"icon_mask":{"size":{"width":400,"height":400},"location":{"x":56,"y":56}},"background":{"count":1}}
(other/"pattern.json").write_text(json.dumps(pattern,indent=2),encoding="utf-8")

svg='''<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256"><path fill="#000" d="M59 8H197Q248 8 248 59V197Q248 248 197 248H59Q8 248 8 197V59Q8 8 59 8Z"/></svg>'''
(SRC/"icons"/"icon_mask.svg").write_text(svg,encoding="utf-8")
print("Installed videos, metallic icon backgrounds, other_icons and masks")
