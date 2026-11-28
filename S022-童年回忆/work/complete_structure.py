import json
import shutil
from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parents[1]
skill = Path(r"C:\Users\afan\AppData\Roaming\xiaoyiWorkDebug\users\0da15bd2dffe198c\xiaoyiwork\agent\workspace\skills\harmonyos-theme-lockscreen-win")
icons = root / "theme" / "icons"
shutil.copy2(skill / "assets" / "native" / "icons" / "icon_mask.svg", icons / "icon_mask.svg")
mask_target = icons / "other_icons" / "icon_mask.png"
shutil.copy2(skill / "assets" / "native" / "icons" / "other_icons" / "icon_mask.png", mask_target)
mask = Image.open(mask_target).convert("RGB")
black = [p for p in mask.getdata() if max(p) < 20]
# The supplied native FHD mask is full-bleed with rounded corners.
pattern = {"icon_mask": {"size": {"width": 512, "height": 512}, "location": {"x": 0, "y": 0}}, "background": {"count": 1}}
(icons / "other_icons" / "pattern.json").write_text(json.dumps(pattern, indent=2), encoding="utf-8")
for form in ["lock", "home"]:
    target = root / "theme" / form / "base" / "resources" / "animated_preview.gif"
    if target.exists():
        target.unlink()
for source, target in [("lock", "cover.jpg")]:
    directory = root / "theme" / "preview" / "base"
    directory.mkdir(parents=True, exist_ok=True)
    Image.open(root / "preview" / "work" / f"{source}.png").convert("RGB").resize((540, 1170), Image.Resampling.LANCZOS).save(directory / target, quality=92)
detail = root / "theme" / "preview" / "base" / "detail"
detail.mkdir(parents=True, exist_ok=True)
Image.open(root / "preview" / "work" / "home.png").convert("RGB").resize((540, 1170), Image.Resampling.LANCZOS).save(detail / "detail_0.jpg", quality=92)
(root / "theme" / "animation_intents.json").write_text((root / "animation_intents.json").read_text(encoding="utf-8"), encoding="utf-8")
print("Completed native masks, package metadata, previews, and animation intent declarations")
