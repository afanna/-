from pathlib import Path
from PIL import Image, ImageDraw
import json
import math
import shutil
import subprocess
import sys

ROOT = Path(r"D:\down\主题生成物\S024-儿童主题")
W, H = 1440, 3120
FPS, DURATION = 15, 6
FRAMES = FPS * DURATION

PALETTE = {
    "background": "#FFF4C7", "primary": "#285451", "secondary": "#48BFA0",
    "accent": "#FF8A4C", "highlight": "#FFD84D", "info": "#70CDEB",
    "success": "#77C96B", "surface": "#FFFDF0", "porcelain": "#FFFDF0",
    "porcelain_dark": "#D9EEE1", "green": "#48BFA0", "yellow": "#FFD84D",
    "orange": "#FF8A4C", "blue": "#70CDEB", "pink": "#FF9EAC", "ink": "#285451"
}

def ellipse(draw, box, fill, outline=None, width=1):
    draw.ellipse(tuple(int(v) for v in box), fill=fill, outline=outline, width=width)

def polygon(draw, pts, fill):
    draw.polygon([(int(x), int(y)) for x, y in pts], fill=fill)

def star(draw, cx, cy, r, color):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * .45
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    polygon(draw, pts, color)

def cloud(draw, x, y, scale=1, color="#FFFDF0"):
    ellipse(draw, (x, y + 38*scale, x + 290*scale, y + 132*scale), color)
    ellipse(draw, (x + 38*scale, y + 24*scale, x + 162*scale, y + 146*scale), color)
    ellipse(draw, (x + 118*scale, y, x + 252*scale, y + 138*scale), color)

def leaf(draw, x, y, scale=1, flip=1, color="#29977C"):
    pts = [(x, y), (x + flip*90*scale, y - 70*scale), (x + flip*115*scale, y + 15*scale)]
    polygon(draw, pts, color)
    draw.line((x, y, x + flip*85*scale, y - 50*scale), fill="#236B61", width=max(2, int(7*scale)))

def dino(draw, cx, cy, scale=1, body="#48BFA0", belly="#FFF0A8", phase=0, kind="rex"):
    breath = math.sin(phase * 2 * math.pi)
    s = scale * (1 + breath * .012)
    ink = "#285451"
    lw = max(3, int(11*s))
    # Tail and back plates remain recognizable at thumbnail size.
    polygon(draw, [(cx-190*s,cy+60*s),(cx-520*s,cy+15*s),(cx-535*s,cy-40*s),(cx-190*s,cy-100*s)], ink)
    polygon(draw, [(cx-195*s,cy+40*s),(cx-505*s,cy+2*s),(cx-510*s,cy-20*s),(cx-190*s,cy-83*s)], body)
    for i in range(5):
        x = cx - (210 - i*75)*s
        y = cy - (150 + i*37)*s
        polygon(draw, [(x-48*s,y+28*s),(x-28*s,y-45*s),(x+20*s,y+28*s)], "#FF8A4C")
    ellipse(draw, (cx-255*s,cy-210*s,cx+245*s,cy+355*s), ink)
    ellipse(draw, (cx-240*s,cy-200*s,cx+230*s,cy+340*s), body)
    ellipse(draw, (cx-125*s,cy-70*s,cx+145*s,cy+265*s), belly)
    ellipse(draw, (cx-200*s,cy+265*s,cx-20*s,cy+390*s), ink)
    ellipse(draw, (cx+25*s,cy+265*s,cx+210*s,cy+390*s), ink)
    ellipse(draw, (cx-188*s,cy+279*s,cx-25*s,cy+375*s), body)
    ellipse(draw, (cx+40*s,cy+279*s,cx+198*s,cy+375*s), body)
    # Rounded neck and oversized friendly head.
    ellipse(draw, (cx-90*s,cy-420*s,cx+205*s,cy-30*s), ink)
    ellipse(draw, (cx-75*s,cy-408*s,cx+190*s,cy-45*s), body)
    ellipse(draw, (cx-235*s,cy-650*s,cx+330*s,cy-175*s), ink)
    ellipse(draw, (cx-220*s,cy-635*s,cx+315*s,cy-190*s), body)
    ellipse(draw, (cx-240*s,cy-410*s,cx+310*s,cy-160*s), ink)
    ellipse(draw, (cx-226*s,cy-398*s,cx+296*s,cy-177*s), body)
    # Snout, smile and tiny nostril.
    ellipse(draw, (cx+218*s,cy-410*s,cx+252*s,cy-374*s), ink)
    draw.arc((int(cx+70*s),int(cy-370*s),int(cx+275*s),int(cy-250*s)), 12, 155, fill=ink, width=lw)
    blink = (0.27 < phase < 0.33) or (0.78 < phase < 0.82)
    if blink:
        draw.arc((int(cx+65*s),int(cy-515*s),int(cx+180*s),int(cy-405*s)), 15, 160, fill=ink, width=lw)
    else:
        ellipse(draw, (cx+76*s,cy-510*s,cx+169*s,cy-398*s), ink)
        ellipse(draw, (cx+96*s,cy-495*s,cx+126*s,cy-455*s), "#FFFFFF")
    ellipse(draw, (cx+145*s,cy-365*s,cx+231*s,cy-307*s), "#FF9EAC")
    # Little waving arm.
    draw.line((cx+150*s,cy-25*s,cx+330*s,cy-95*s,cx+355*s,cy-180*s), fill=ink, width=int(60*s), joint="curve")
    draw.line((cx+150*s,cy-25*s,cx+320*s,cy-95*s,cx+345*s,cy-175*s), fill=body, width=int(38*s), joint="curve")
    for dx, dy in [(-135,50),(-40,160),(80,55)]:
        ellipse(draw,(cx+(dx-23)*s,cy+(dy-23)*s,cx+(dx+23)*s,cy+(dy+23)*s),"#2F9D85")

def ptero(draw, cx, cy, s=1):
    ink = "#285451"
    polygon(draw,[(cx,cy),(cx-160*s,cy-95*s),(cx-75*s,cy+20*s),(cx,cy+70*s)],ink)
    polygon(draw,[(cx,cy),(cx+160*s,cy-95*s),(cx+75*s,cy+20*s),(cx,cy+70*s)],ink)
    polygon(draw,[(cx,cy-10*s),(cx-140*s,cy-72*s),(cx-62*s,cy+16*s),(cx,cy+58*s)],"#FF9EAC")
    polygon(draw,[(cx,cy-10*s),(cx+140*s,cy-72*s),(cx+62*s,cy+16*s),(cx,cy+58*s)],"#FF9EAC")
    ellipse(draw,(cx-28*s,cy-30*s,cx+28*s,cy+100*s),"#FFD84D",ink,max(2,int(6*s)))
    polygon(draw,[(cx+20*s,cy-8*s),(cx+110*s,cy+10*s),(cx+20*s,cy+30*s)],"#FF8A4C")

def wallpaper(phase=0, home=False):
    im = Image.new("RGB", (W,H), "#BDEFF1")
    d = ImageDraw.Draw(im)
    # Broad flat color fields keep icons and clock readable.
    d.rectangle((0,0,W,1130), fill="#BDEFF1")
    d.rectangle((0,1130,W,H), fill="#EAF6C8")
    ellipse(d, (1030,245,1260,475), "#FFD84D")
    ellipse(d, (1070,285,1220,435), "#FFE98A")
    drift = math.sin(phase*2*math.pi)*35
    cloud(d, 120+drift, 550 if not home else 430, 1.25)
    cloud(d, 1000-drift*.7, 760 if not home else 620, .82, "#F7FFF2")
    # Distant mountains and a calm middle zone for app icons.
    polygon(d,[(0,1420),(260,1110),(470,1420),(760,1020),(1110,1420),(1440,1150),(1440,2050),(0,2050)],"#8AD5BD")
    polygon(d,[(0,1640),(330,1300),(560,1570),(900,1260),(1220,1550),(1440,1420),(1440,2130),(0,2130)],"#62BFA3")
    # Quiet cream meadow in home center.
    ellipse(d,(-250,1410,1690,3260),"#EAF6C8")
    ellipse(d,(-300,2360,1750,3470),"#B9DF85")
    # Confetti-like shapes around rather than behind app symbols.
    for x,y,c in [(130,310,"#FF9EAC"),(480,370,"#FFD84D"),(1290,610,"#FF8A4C"),(180,1030,"#FFFDF0"),(1260,1110,"#FFD84D")]:
        star(d,x,y,24,c)
    for x,y,a in [(390,820,.3),(920,520,-.6),(1180,1210,.5),(100,1550,-.2)]:
        ellipse(d,(x-16,y-16,x+16,y+16),"#FF9EAC")
    ptero(d, 1060+drift*.6, 1180 if not home else 960, .65)
    if home:
        dino(d, 850, 2480+math.sin(phase*2*math.pi)*8, .88, phase=phase)
        leaf(d,170,2710,1.65)
        leaf(d,1240,2700,1.4,-1,"#64B95F")
    else:
        dino(d, 640, 2130+math.sin(phase*2*math.pi)*9, 1.12, phase=phase)
        # Small orange companion creates a playful scene without covering time.
        dino(d, 1160, 2560, .40, body="#FF9A62", belly="#FFF0B8", phase=(phase+.15)%1)
        leaf(d,100,2800,1.7)
        leaf(d,1320,2780,1.8,-1,"#64B95F")
    # Footprints provide a clear dinosaur theme even at reduced size.
    for x,y in [(230,2950),(400,3000),(1030,2970),(1170,2900)]:
        ellipse(d,(x-24,y-13,x+24,y+13),"#83BF70")
        for dx in (-20,0,20):
            ellipse(d,(x+dx-7,y-33,x+dx+7,y-16),"#83BF70")
    return im

def prepare_icons():
    skill = Path(r"C:\Users\afan\AppData\Roaming\xiaoyiWorkDebug\users\0da15bd2dffe198c\xiaoyiwork\agent\workspace\skills\harmonyos-theme-lockscreen-win")
    index = json.loads((skill/"assets/procedural/index.json").read_text(encoding="utf-8"))
    proc_dir = ROOT/"assets/procedural"
    proc_dir.mkdir(parents=True, exist_ok=True)
    entries=[]
    for i,item in enumerate(index["specs"]):
        spec = json.loads((skill/"assets/procedural"/item["spec"]).read_text(encoding="utf-8"))
        # Restyle library geometry, preserving all semantic shapes and exact bundle IDs.
        def recolor(value):
            if not isinstance(value,str): return value
            if value.startswith("#"):
                return ["#48BFA0","#FF8A4C","#70CDEB","#FFD84D"][i%4] if value.lower() in ("#ffffff","#fff") else value
            return value
        for shape in spec.get("shapes",[]):
            if "color" in shape: shape["color"]=recolor(shape["color"])
        # Small recognizable dorsal plates, deliberately outside the main glyph.
        spec.setdefault("shapes",[]).extend([
            {"type":"polygon","points":[[.16,.22],[.20,.09],[.27,.22]],"color":"$accent","fill":True},
            {"type":"polygon","points":[[.28,.17],[.34,.055],[.40,.19]],"color":"$highlight","fill":True},
            {"type":"circle","cx":.80,"cy":.79,"r":.035,"color":"$accent","fill":True}
        ])
        spec_path=proc_dir/item["spec"]
        spec_path.write_text(json.dumps(spec,ensure_ascii=False,indent=2),encoding="utf-8")
        entries.append({"name":item["name"],"bundle":item["bundle"],"entry":item.get("entry"),
                        "desc":item["desc"]+"，保留功能符号并增加恐龙背棘点缀","class":item["class"],
                        "procedural":str(spec_path.relative_to(ROOT)).replace("\\","/")})
    manifest={"style":{"id":"dino-color-explorers-v1","route":"layered","palette":PALETTE,
        "glyph":{"kind":"solid-color","color":"#285451","fill":.64,"line_ratio":.055,"line_max_cover":.55,"palette_tolerance":100,"fill_tolerance":.25},
        "background":{"kind":"solid","color":"#FFF4C7"},"negative":["文字","字母","数字","水印","复杂写实纹理","功能符号遮挡"],
        "prompt":"本地程序化矢量绘制，儿童恐龙主题，圆润粗轮廓，高辨识功能符号"},
        "icons":entries}
    (ROOT/"assets").mkdir(exist_ok=True)
    (ROOT/"icons.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    mapping=[{"name":e["name"],"bundle":e["bundle"],"entry":e["entry"],"description":e["desc"],"route":"procedural"} for e in entries]
    (ROOT/"图标映射.json").write_text(json.dumps(mapping,ensure_ascii=False,indent=2),encoding="utf-8")

def write_configs():
    lock=ROOT/"DinoColorExplorers/lock/base"
    home=ROOT/"DinoColorExplorers/home/base"
    for p in (lock/"resources",home/"resources",ROOT/"DinoColorExplorers/i18n",ROOT/"DinoColorExplorers/preview/base/detail",ROOT/"previews"):
        p.mkdir(parents=True,exist_ok=True)
    desc={"id":"dino_color_explorers_s024","origin":"online","title":"$t:common_description_title",
          "description":"$t:common_description_description","specVersion":"7.0","version":1,"apiVersion":5}
    (ROOT/"DinoColorExplorers/description.json").write_text(json.dumps(desc,ensure_ascii=False,indent=2),encoding="utf-8")
    i18n={"common_description_title":"恐龙彩色探险队","common_description_description":"活泼圆润的恐龙儿童主题，含无声循环动态锁屏、桌面壁纸与彩色应用图标。"}
    (ROOT/"DinoColorExplorers/i18n/zh.json").write_text(json.dumps(i18n,ensure_ascii=False,indent=2),encoding="utf-8")
    (ROOT/"DinoColorExplorers/i18n/en.json").write_text(json.dumps({"common_description_title":"Dino Color Explorers","common_description_description":"A cheerful dinosaur theme for children with gentle looping motion and colorful app icons."},ensure_ascii=False,indent=2),encoding="utf-8")
    (ROOT/"DinoColorExplorers/lock/manifest.json").write_text(json.dumps({"type":"script","image":{"src":"unlock_wallpaper_0.jpg"},"clockVisible":False,"quickToolsVisible":True,"formVisible":False,"wallpaperTouchable":False},indent=2),encoding="utf-8")
    (ROOT/"DinoColorExplorers/home/manifest.json").write_text(json.dumps({"type":"script","image":{"src":"home_wallpaper_0.jpg"},"wallpaperTouchable":False,"permissions":[]},indent=2),encoding="utf-8")
    lock_script={"nodeName":"Lockscreen","attributes":{"screenWidth":"1080","frameRate":"30","vibrate":"false"},"childNodes":[
        {"nodeName":"Image","attributes":{"name":"lock_poster","x":"0","y":"0","width":"#screen_width","height":"#screen_height","src":"lock_wallpaper_0.jpg","scaleType":"center_crop","visibility":"ne(#dino_loop.mp4.state,3)"},"childNodes":[]},
        {"nodeName":"Video","attributes":{"name":"dino_loop","x":"0","y":"0","width":"#screen_width","height":"#screen_height","src":"dino_loop.mp4","play":"true","looping":"true","sound":"0","scaleType":"center_crop","defaultBitmap":"lock_wallpaper_0.jpg","isFullScreenNode":True},"childNodes":[]},
        {"nodeName":"DateTime","attributes":{"name":"date","x":"540","y":"180","size":"42","color":"#285451","format":"M月d日 EEEE","align":"center"},"childNodes":[]},
        {"nodeName":"DateTime","attributes":{"name":"time","x":"540","y":"260","size":"168","color":"#285451","format":"HH:mm","align":"center"},"childNodes":[]}
    ]}
    home_script={"nodeName":"Wallpaper","attributes":{"screenWidth":"1080"},"childNodes":[
        {"nodeName":"Image","attributes":{"name":"home_poster","x":"0","y":"0","width":"#screen_width","height":"#screen_height","src":"home_wallpaper_0.jpg","scaleType":"center_crop","visibility":"ne(#home_dino_loop.mp4.state,3)"},"childNodes":[]},
        {"nodeName":"Video","attributes":{"name":"home_dino_loop","x":"0","y":"0","width":"#screen_width","height":"#screen_height","src":"home_dino_loop.mp4","play":"true","looping":"true","sound":"0","scaleType":"center_crop","defaultBitmap":"home_wallpaper_0.jpg","isFullScreenNode":True},"childNodes":[]}
    ]}
    (lock/"script.json").write_text(json.dumps(lock_script,ensure_ascii=False,indent=2),encoding="utf-8")
    (home/"script.json").write_text(json.dumps(home_script,ensure_ascii=False,indent=2),encoding="utf-8")
    (ROOT/"animation_intents.json").write_text(json.dumps({"duration_seconds":6,"fps":15,"frames":90,"loop":True,"audio":False,"motion":"恐龙呼吸与眨眼，云朵和翼龙缓慢往返；首尾连续"},ensure_ascii=False,indent=2),encoding="utf-8")

def render_animation():
    import imageio_ffmpeg
    ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
    for home in (False,True):
        tag="home" if home else "lock"
        output=ROOT/f"{'动态桌面背景' if home else '动态锁屏背景'}.mp4"
        cmd=[ffmpeg,"-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
             "-an","-c:v","libx264","-preset","medium","-crf","20","-pix_fmt","yuv420p","-movflags","+faststart",str(output)]
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
        first=None
        try:
            for i in range(FRAMES):
                im=wallpaper(i/FRAMES,home=home)
                if first is None: first=im.copy()
                proc.stdin.write(im.tobytes())
            proc.stdin.close()
            err=proc.stderr.read().decode("utf-8",errors="replace")
            code=proc.wait()
            if code: raise RuntimeError(err[-3000:])
        finally:
            if proc.poll() is None: proc.kill()
        first.save(ROOT/f"{'桌面静态背景' if home else '锁屏静态背景'}.png")
        first.save(ROOT/f"DinoColorExplorers/{'home' if home else 'lock'}/base/resources/{'home_wallpaper_0.jpg' if home else 'lock_wallpaper_0.jpg'}",quality=95,subsampling=0)
        dest=ROOT/f"DinoColorExplorers/{'home' if home else 'lock'}/base/resources/{'home_dino_loop.mp4' if home else 'dino_loop.mp4'}"
        shutil.copy2(output,dest)
        print(f"rendered {tag}: {output.stat().st_size} bytes")
    shutil.copy2(ROOT/"锁屏静态背景.png",ROOT/"DinoColorExplorers/lock/base/resources/unlock_wallpaper_0.jpg")

def make_gif_preview():
    # Lightweight preview; formal GIFs are rendered later from the same script JSON.
    for home in (False,True):
        tag="home" if home else "lock"
        frames=[]
        for i in range(30):
            im=wallpaper(i/30,home=home).resize((360,780),Image.Resampling.LANCZOS)
            frames.append(im.quantize(colors=128,method=Image.Quantize.MEDIANCUT))
        frames[0].save(ROOT/f"previews/{tag}_motion.gif",save_all=True,append_images=frames[1:],duration=100,loop=0,optimize=True)

if __name__=="__main__":
    (ROOT/"scripts").mkdir(exist_ok=True)
    prepare_icons()
    write_configs()
    render_animation()
    make_gif_preview()
    print("ASSETS_OK")
