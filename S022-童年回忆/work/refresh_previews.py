import json
import shutil
from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parents[1]
preview = root / "theme" / "preview" / "base"
preview.mkdir(parents=True, exist_ok=True)
Image.open(root / "preview" / "work" / "lock.png").convert("RGB").resize((540, 1170), Image.Resampling.LANCZOS).save(preview / "cover.jpg", quality=93)
icon = Image.open(root / "theme" / "icons" / "com.huawei.hmos.settings" / "background.png").convert("RGBA")
icon.alpha_composite(Image.open(root / "theme" / "icons" / "com.huawei.hmos.settings" / "foreground.png").convert("RGBA"))
icon.resize((158, 158), Image.Resampling.LANCZOS).convert("RGB").save(preview / "cover_icons.jpg", quality=93)
# The pipeline's reusable design cache is intentionally kept outside the installable package.
work = root / "theme" / "icons_work"
archive = root / "work" / "icons_work"
if work.exists():
    if archive.exists():
        shutil.rmtree(archive)
    shutil.move(str(work), str(archive))
intents = json.loads((root / "animation_intents.json").read_text(encoding="utf-8"))
(root / "theme" / "animation_intents.json").write_text(json.dumps(intents["animations"], ensure_ascii=False, indent=2), encoding="utf-8")
print("Refreshed preview cover and relocated icon design cache")
