from pathlib import Path
import zipfile,json,hashlib
from PIL import Image

ROOT=Path(r"D:\down\主题生成物\S009-暗黑美学")
HWT=ROOT/"曜银_Obsidian_Silver_HarmonyOS7.hwt"
assert HWT.is_file() and HWT.stat().st_size>0
with zipfile.ZipFile(HWT) as z:
    bad=z.testzip()
    assert bad is None,bad
    names=z.namelist()
    required=["description.json","lock/base/script.json","lock/base/resources/lock_wallpaper_0.jpg","lock/base/resources/lock_dynamic.mp4","home/base/script.json","home/base/resources/home_wallpaper_0.jpg","home/base/resources/home_dynamic.mp4","preview/base/cover.jpg","preview/base/cover_icons.jpg","icons/other_icons/pattern.json"]
    missing=[n for n in required if n not in names]
    assert not missing,missing
    foregrounds=[n for n in names if n.startswith("icons/") and n.endswith("/foreground.png") and not n.startswith("icons/other_icons/")]
    assert len(foregrounds)==54,len(foregrounds)
    desc=json.loads(z.read("description.json"))
    assert desc["specVersion"]=="7.0" and desc["apiVersion"]==5
    package_info={"zip_crc_test":"PASS","entries":len(names),"icon_entries":len(foregrounds),"required_files":"PASS","specVersion":desc["specVersion"],"apiVersion":desc["apiVersion"],"hwt_bytes":HWT.stat().st_size}

checks={}
for rel in ["assets/lock_static.png","assets/home_static.png"]:
    with Image.open(ROOT/rel) as im: assert im.size==(1440,3120),(rel,im.size)
for rel in ["preview/lock_motion.gif","preview/home_motion.gif"]:
    with Image.open(ROOT/rel) as im:
        assert im.size==(540,1170),(rel,im.size)
        assert getattr(im,"n_frames",1)==96,(rel,im.n_frames)
for rel in ["本次会话上下文.txt","安装说明.txt","icons.json","icon_groups.json","preview/theme_overview.png","preview/icons_contact_sheet.jpg"]:
    assert (ROOT/rel).is_file() and (ROOT/rel).stat().st_size>0,rel

files={}
for p in sorted(ROOT.rglob("*")):
    if p.is_file():
        files[str(p.relative_to(ROOT))]={"bytes":p.stat().st_size,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()}
result={"status":"PASS","package":package_info,"file_count":len(files),"files":files}
(ROOT/"交付校验清单.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"status":"PASS","hwt_bytes":HWT.stat().st_size,"zip_entries":len(names),"icon_entries":len(foregrounds),"delivered_file_count":len(files)},ensure_ascii=False,indent=2))
