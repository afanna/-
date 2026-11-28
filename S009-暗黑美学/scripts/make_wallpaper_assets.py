from pathlib import Path
from PIL import Image, ImageOps, ImageEnhance
import imageio_ffmpeg
import numpy as np
import json

ROOT = Path(r"D:\down\主题生成物\S009-暗黑美学")
W,H = 1440,3120
SOURCES = {
    "lock": ROOT / "assets/lock/20261127_193029_036_ZQ_generated.png",
    "home": ROOT / "assets/home/20261127_193108_843_Es_generated.png",
}


def fit(img, size=(W,H)):
    img = ImageOps.exif_transpose(img).convert("RGB")
    img = ImageOps.grayscale(img).convert("RGB")
    tw,th = size
    scale = max(tw/img.width, th/img.height)
    nw,nh = round(img.width*scale),round(img.height*scale)
    img = img.resize((nw,nh),Image.Resampling.LANCZOS)
    left=(nw-tw)//2; top=(nh-th)//2
    return img.crop((left,top,left+tw,top+th))


def make_video(base, out, duration=8, fps=24, width=720, height=1560):
    small = base.resize((width,height),Image.Resampling.LANCZOS)
    arr = np.asarray(small.convert("L"),dtype=np.float32)/255.0
    yy,xx = np.mgrid[0:height,0:width].astype(np.float32)
    xx/=width; yy/=height
    active = np.clip((arr-0.055)/0.34,0,1)
    active = active*active*(3-2*active)
    writer = imageio_ffmpeg.write_frames(str(out), (width,height), fps=fps, codec="libx264", quality=8,
        pix_fmt_in="rgb24", macro_block_size=1, ffmpeg_log_level="error",
        output_params=["-pix_fmt","yuv420p","-preset","medium","-crf","19","-movflags","+faststart","-an"])
    writer.send(None)
    try:
        for i in range(duration*fps):
            phase=i/(duration*fps)
            center=-0.35+1.7*phase
            diagonal=(xx*0.78+yy*0.24)
            band=np.exp(-((diagonal-center)/0.105)**2)
            breathe=0.012*(0.5-0.5*np.cos(2*np.pi*phase))
            lum=np.clip(arr*(0.988+breathe+0.30*band*active)+0.026*band*active,0,1)
            gray=(lum*255).astype(np.uint8)
            frame=np.stack([gray,gray,gray],axis=-1)
            writer.send(frame.tobytes())
    finally:
        writer.close()


manifest={"canvas":{"width":W,"height":H},"assets":{}}
for kind,src in SOURCES.items():
    img=fit(Image.open(src))
    if kind=="home": img=ImageEnhance.Brightness(img).enhance(0.92)
    png=ROOT/"assets"/f"{kind}_static.png"
    mp4=ROOT/"assets"/f"{kind}_dynamic.mp4"
    img.save(png,optimize=True)
    theme_dir=ROOT/"theme_source"/kind/"base"/"resources"
    filename="lock_wallpaper_0.jpg" if kind=="lock" else "home_wallpaper_0.jpg"
    img.save(theme_dir/filename,quality=95,subsampling=0)
    if kind=="lock": img.save(theme_dir/"unlock_wallpaper_0.jpg",quality=95,subsampling=0)
    make_video(img,mp4)
    manifest["assets"][kind]={"static":str(png),"dynamic":str(mp4),"size":[W,H],"video_size":[720,1560],"duration_seconds":8,"fps":24}
    print(f"{kind}: {png.name}, {mp4.name}")
(ROOT/"reports"/"wallpaper_assets.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
