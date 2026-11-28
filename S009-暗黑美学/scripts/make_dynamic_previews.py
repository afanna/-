from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import shutil
import subprocess
import json
import imageio_ffmpeg
import numpy as np

ROOT=Path(r"D:\down\主题生成物\S009-暗黑美学")
FFMPEG=imageio_ffmpeg.get_ffmpeg_exe()


def video_info(path):
    gen=imageio_ffmpeg.read_frames(str(path),pix_fmt="rgb24")
    meta=next(gen)
    total=0
    prev=None
    max_delta=0.0
    for frame in gen:
        total+=1
        if total in (1,2,97):
            current=np.frombuffer(frame,dtype=np.uint8).reshape(meta["size"][1],meta["size"][0],3)
            if prev is not None:
                max_delta=max(max_delta,float(np.mean(np.abs(current.astype(np.float32)-prev.astype(np.float32)))))
            prev=current.copy()
    return {"size":meta["size"],"fps":meta["fps"],"duration":meta["duration"],"decoded_frames":total,"codec":meta.get("codec"),"bytes":path.stat().st_size,"mean_pixel_delta_frame1_to2":round(max_delta,4)}

def mp4_gif(src,out):
    vf="fps=12,scale=540:-2:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=128[p];[s1][p]paletteuse=dither=bayer:bayer_scale=3"
    subprocess.run([FFMPEG,"-y","-v","error","-i",str(src),"-filter_complex",vf,"-loop","0",str(out)],check=True)

def font(size,bold=False):
    candidates=["C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc","C:/Windows/Fonts/HarmonyOS_Sans_SC.ttf"]
    for p in candidates:
        if Path(p).exists(): return ImageFont.truetype(p,size)
    return ImageFont.load_default()

def fit(img,w,h):
    scale=max(w/img.width,h/img.height)
    im=img.resize((round(img.width*scale),round(img.height*scale)),Image.Resampling.LANCZOS)
    return im.crop(((im.width-w)//2,(im.height-h)//2,(im.width-w)//2+w,(im.height-h)//2+h))

for kind in ("lock","home"):
    mp4=ROOT/"assets"/f"{kind}_dynamic.mp4"
    mp4_gif(mp4,ROOT/"preview"/f"{kind}_motion.gif")
    info=video_info(mp4)
    (ROOT/"reports"/f"{kind}_video_info.json").write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding="utf-8")
    (ROOT/"preview"/f"{kind}_motion_video_info.json").write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding="utf-8")
    print(kind,info)

# Storefront cover, no added UI on actual wallpapers.
cover=fit(Image.open(ROOT/"assets/lock_static.png").convert("RGB"),1080,2340)
d=ImageDraw.Draw(cover)
d.rounded_rectangle((70,1900,1010,2260),radius=36,fill=(7,8,10),outline=(118,124,132),width=2)
d.text((115,1960),"曜 银",font=font(96,True),fill=(239,241,243))
d.text((120,2090),"OBSIDIAN / SILVER",font=font(34),fill=(174,181,188))
d.text((120,2160),"暗黑美学 · 金属光环",font=font(29),fill=(147,154,162))
cover.save(ROOT/"theme_source/preview/base/cover.jpg",quality=94)
shutil.copy2(ROOT/"icons_work/pipeline/contact_sheet.jpg",ROOT/"preview/icons_contact_sheet.jpg")
picker=Image.new("RGB",(158,158),(7,8,10))
for bundle,x,y in (("com.huawei.hmos.settings",4,4),("com.huawei.hmos.camera",85,4),("com.huawei.hmos.photos",4,85),("com.huawei.hmos.browser",85,85)):
    folder=ROOT/"theme_source/icons"/bundle
    icon=Image.alpha_composite(Image.open(folder/"background.png").convert("RGBA"),Image.open(folder/"foreground.png").convert("RGBA")).resize((69,69),Image.Resampling.LANCZOS)
    picker.paste(icon,(x,y),icon)
picker.save(ROOT/"theme_source/preview/base/cover_icons.jpg",quality=95)
for n,(src,name) in enumerate(((ROOT/"preview/lock_preview.png","detail_0.jpg"),(ROOT/"preview/home_with_icons.png","detail_1.jpg"))):
    fit(Image.open(src).convert("RGB"),1080,2340).save(ROOT/"theme_source/preview/base/detail"/name,quality=94)
print("Generated actual-video GIF previews and store covers")
