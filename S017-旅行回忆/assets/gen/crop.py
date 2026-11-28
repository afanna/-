from PIL import Image
import os
src = r"D:\down\主题生成物\S017-旅行回忆\assets\gen\20261127_195850_524_au_generated.jpg"
base = r"D:\down\主题生成物\S017-旅行回忆"
im=Image.open(src).convert("RGB")
print("orig",im.size)
TW,TH=1440,3120
ar_im=im.width/im.height; ar_t=TW/TH
if ar_im>ar_t:
    nw=int(im.height*ar_t); x0=(im.width-nw)//2; im=im.crop((x0,0,x0+nw,im.height))
else:
    nh=int(im.width/ar_t); y0=(im.height-nh)//2; im=im.crop((0,y0,im.width,y0+nh))
im=im.resize((TW,TH),Image.LANCZOS)
outs=[os.path.join(base, r"project\lock\base\resources\lock_wallpaper_0.jpg"), os.path.join(base, r"project\home\base\resources\home_wallpaper_0.jpg"), os.path.join(base, r"assets\gen\scene_1440x3120.jpg")]
for p in outs:
    im.save(p,"JPEG",quality=92)
    print("saved",p,Image.open(p).size,os.path.getsize(p))
