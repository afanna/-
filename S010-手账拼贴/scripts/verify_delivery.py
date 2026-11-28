# -*- coding: utf-8 -*-
"""交付校验：检查 HWT 结构、资源尺寸、预览产物，并生成交付清单。"""
import hashlib
import json
import zipfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
HWT = ROOT / "S010_手账拼贴_HarmonyOS7.hwt"

assert HWT.is_file() and HWT.stat().st_size > 0, "缺少 HWT"

with zipfile.ZipFile(HWT) as z:
    bad = z.testzip()
    assert bad is None, bad
    names = z.namelist()
    required = [
        "description.json",
        "i18n/zh.json", "i18n/en.json",
        "lock/manifest.json", "lock/base/script.json",
        "lock/base/resources/lock_wallpaper_0.jpg",
        "lock/base/resources/unlock_wallpaper_0.jpg",
        "lock/base/resources/lock_dynamic.mp4",
        "home/manifest.json", "home/base/script.json",
        "home/base/resources/home_wallpaper_0.jpg",
        "home/base/resources/home_dynamic.mp4",
        "preview/base/cover.jpg", "preview/base/cover_icons.jpg",
        "icons/other_icons/pattern.json", "icons/other_icons/icon_mask.png",
        "icons/icon_mask.svg",
    ]
    missing = [n for n in required if n not in names]
    assert not missing, f"缺文件: {missing}"
    foregrounds = [n for n in names if n.startswith("icons/")
                   and n.endswith("/foreground.png")
                   and not n.startswith("icons/other_icons/")]
    assert len(foregrounds) == 54, len(foregrounds)
    desc = json.loads(z.read("description.json"))
    assert desc["specVersion"] == "7.0", desc
    package_info = {
        "zip_crc_test": "PASS",
        "entries": len(names),
        "icon_entries": len(foregrounds),
        "required_files": "PASS",
        "specVersion": desc["specVersion"],
        "apiVersion": desc["apiVersion"],
        "hwt_bytes": HWT.stat().st_size,
    }

for rel in ("assets/lock_static.png", "assets/home_static.png",
            "preview/lock.png", "preview/home.png", "preview/home_with_icons.png"):
    with Image.open(ROOT / rel) as im:
        assert im.size == (1440, 3120), (rel, im.size)

for rel in ("preview/lock_motion.gif", "preview/home_motion.gif"):
    with Image.open(ROOT / rel) as im:
        assert getattr(im, "n_frames", 1) == 96, (rel, getattr(im, "n_frames", 1))

for rel in ("本次会话上下文.txt", "安装说明.txt", "icons.json", "icon_groups.json",
            "preview/theme_overview.png", "preview/icons_contact_sheet.jpg",
            "brief.md", "S010_手账拼贴_HarmonyOS7.hwt"):
    p = ROOT / rel
    assert p.is_file() and p.stat().st_size > 0, rel

files = {}
for p in sorted(ROOT.rglob("*")):
    if p.is_file() and "build" not in p.parts:
        files[str(p.relative_to(ROOT))] = {
            "bytes": p.stat().st_size,
            "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
        }

result = {"status": "PASS", "package": package_info,
          "delivered_file_count": len(files), "files": files}
(ROOT / "交付校验清单.json").write_text(
    json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"status": "PASS", **package_info,
                  "delivered_file_count": len(files)}, ensure_ascii=False, indent=2))
