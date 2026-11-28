from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import math, json, subprocess, imageio_ffmpeg

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT / "DinoPark"
BASE_W, BASE_H = 1080, 2340
W, H = 1440, 3120
INK = "#28574E"
GREEN = "#7BCF76"
DARKGREEN = "#42A06B"
YELLOW = "#FFD66B"
CORAL = "#FF9277"
BLUE = "#78CBE8"
CREAM = "#FFF9E9"

def font(size, bold=False):
    p = Path("C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc")
    return ImageFont.truetype(str(p), size)

def cloud(d, x, y, s=1, fill="#FFFFFF"):
    for box in [(x,y+35*s,x+200*s,y+90*s), (x+38*s,y+12*s,x+112*s,y+78*s), (x+95*s,y,x+172*s,y+76*s)]:
        d.ellipse(box, fill=fill)

def leaf(d, x, y, s=1, angle=0, color="#48AF76"):
    im = Image.new("RGBA", (160,160))
    q = ImageDraw.Draw(im)
    q.ellipse((20,55,135,100), fill=color)
    q.line((30,92,128,67), fill="#35835F", width=max(2,int(3*s)))
    im = im.rotate(angle, resample=Image.Resampling.BICUBIC, expand=False)
    im = im.resize((int(160*s),int(160*s)), Image.Resampling.LANCZOS)
    return im, (int(x-80*s),int(y-80*s))

def egg(d, x, y, s=1, color=YELLOW, spot=CORAL):
    d.ellipse((x-65*s,y-85*s,x+65*s,y+90*s), fill=color, outline=INK, width=max(3,int(5*s)))
    for dx,dy,r in [(-25,-25,11),(23,9,14),(-18,42,9)]:
        d.ellipse((x+(dx-r)*s,y+(dy-r)*s,x+(dx+r)*s,y+(dy+r)*s), fill=spot)

def dino(im, x, y, s=1, nod=0, blink=False):
    layer = Image.new("RGBA", im.size)
    d = ImageDraw.Draw(layer)
    def E(box, fill, outline=INK, width=5):
        d.ellipse(tuple(int(v*s) for v in box), fill=fill, outline=outline, width=max(2,int(width*s)))
    def R(box, radius, fill, outline=None, width=5):
        d.rounded_rectangle(tuple(int(v*s) for v in box), radius=int(radius*s), fill=fill, outline=outline, width=max(2,int(width*s)))
    # Tail and body.
    d.polygon([(int(x-85*s),int(y+80*s)),(int(x-285*s),int(y+140*s)),(int(x-98*s),int(y+170*s))], fill=GREEN)
    d.line([(int(x-85*s),int(y+80*s)),(int(x-285*s),int(y+140*s)),(int(x-98*s),int(y+170*s))], fill=INK, width=max(2,int(5*s)), joint="curve")
    E((x/s-115,y/s-30,x/s+125,y/s+240), GREEN)
    E((x/s-62,y/s+35,x/s+77,y/s+210), "#C6E893", None)
    # Orange rounded back plates.
    for px,py in [(-87,-45),(-116,-5),(-125,43)]:
        E((x/s+px-25,y/s+py-25,x/s+px+25,y/s+py+25), CORAL)
    # Legs.
    R((x/s-95,y/s+175,x/s-10,y/s+275),32,GREEN,INK)
    R((x/s+30,y/s+175,x/s+115,y/s+275),32,GREEN,INK)
    for xx in [-72,53]:
        d.line((int(x+xx*s),int(y+251*s),int(x+(xx+22)*s),int(y+251*s)), fill=INK, width=max(2,int(4*s)))
    # Head is moved only slightly for a gentle nod.
    dy = nod * s
    R((x/s-92,y/s-165+nod,x/s+155,y/s+10+nod),75,GREEN,INK)
    E((x/s+74,y/s-95+nod,x/s+162,y/s-12+nod), "#9BE18B")
    E((x/s-48,y/s-112+nod,x/s+1,y/s-59+nod), CREAM, INK, 3)
    if blink:
        d.arc((int(x-44*s),int(y+(-103+nod)*s),int(x-4*s),int(y+(-65+nod)*s)), 0, 180, fill=INK, width=max(2,int(5*s)))
    else:
        E((x/s-32,y/s-100+nod,x/s-13,y/s-75+nod), INK, None)
        E((x/s-28,y/s-97+nod,x/s-23,y/s-92+nod), "#FFFFFF", None)
    E((x/s+101,y/s-70+nod,x/s+113,y/s-58+nod), INK, None)
    d.arc((int(x+46*s),int(y+(-59+nod)*s),int(x+111*s),int(y+(-5+nod)*s)), 20, 115, fill=INK, width=max(2,int(4*s)))
    E((x/s-3,y/s-56+nod,x/s+29,y/s-33+nod), "#F5A297", None)
    im.alpha_composite(layer)

def scene(kind="home", phase=0, size=(W,H), lock_text=False):
    im = Image.new("RGBA", size, "#A9E2EF")
    d = ImageDraw.Draw(im)
    # Draw once in the 1080×2340 virtual canvas, then scale to the delivery size.
    if size != (BASE_W,BASE_H):
        base = scene(kind, phase, (BASE_W,BASE_H), lock_text)
        return base.resize(size, Image.Resampling.LANCZOS)
    for yy in range(BASE_H):
        t=yy/(BASE_H-1)
        c=tuple(int(a*(1-t)+b*t) for a,b in zip((139,216,239),(236,248,219)))
        d.line((0,yy,BASE_W,yy),fill=c)
    d.ellipse((790,145,965,320), fill=YELLOW)
    for a in range(0,360,45):
        r=120; cx,cy=877,232
        d.line((cx+math.cos(math.radians(a))*r,cy+math.sin(math.radians(a))*r,cx+math.cos(math.radians(a))*(r+28),cy+math.sin(math.radians(a))*(r+28)),fill=YELLOW,width=13)
    cloud(d, 65+25*math.sin(phase*2*math.pi), 310, 1.25)
    cloud(d, 740+32*math.sin(phase*2*math.pi), 500, .9)
    # Distant friendly hills.
    d.ellipse((-350,1320,750,2240), fill="#A4D9A0")
    d.ellipse((400,1390,1460,2310), fill="#88C991")
    d.rectangle((0,1790,BASE_W,BASE_H),fill="#7BC783")
    d.ellipse((-200,1780,1300,2600),fill="#8CD58A")
    # Tiny flowers and egg clusters.
    for x,y in [(100,1960),(905,1920),(960,2150)]:
        d.line((x,y,x,y+55),fill=DARKGREEN,width=5)
        for dx,dy in [(-13,0),(13,0),(0,-13),(0,13)]:
            d.ellipse((x+dx-10,y+dy-10,x+dx+10,y+dy+10),fill=CREAM)
        d.ellipse((x-8,y-8,x+8,y+8),fill=CORAL)
    if kind == "lock":
        dino(im, 535, 1500, 1.5, nod=8*math.sin(phase*2*math.pi), blink=(.43<phase<.49))
        d=ImageDraw.Draw(im)
        egg(d, 140, 1850, 1.1, YELLOW, CORAL)
        egg(d, 905, 1800, .9, "#C9B9F2", "#FFF0A7")
    else:
        dino(im, 610, 1570, 1.12, nod=6*math.sin(phase*2*math.pi), blink=(.43<phase<.49))
        d=ImageDraw.Draw(im)
        egg(d, 180, 1900, .9, YELLOW, CORAL)
    for x,y,s,a in [(80,1450,1.1,35),(985,1370,.85,-40),(170,2200,1.5,35),(935,2190,1.4,-35)]:
        lay,pos=leaf(d,x,y,s,a+4*math.sin(phase*2*math.pi))
        im.alpha_composite(lay,pos)
    d=ImageDraw.Draw(im)
    if lock_text:
        # Used only as a fallback still. The live clock is supplied by DateTime nodes.
        d.rounded_rectangle((110,475,970,900), radius=90, fill="#FFF9E9D9")
        text="20:34"
        f=font(220,True); box=d.textbbox((0,0),text,font=f)
        d.text(((BASE_W-(box[2]-box[0]))/2,475),text,font=f,fill=INK)
        text="11月27日 星期五"; f=font(52,True); box=d.textbbox((0,0),text,font=f)
        d.text(((BASE_W-(box[2]-box[0]))/2,790),text,font=f,fill=INK)
    return im

# Shared rounded background and a transparent dinosaur-spike accent.
def icon_base():
    im=Image.new("RGBA",(1024,1024))
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((18,18,1006,1006),radius=225,fill=CREAM)
    for x,y,r in [(810,145,24),(864,192,16),(920,132,12)]:
        d.ellipse((x-r,y-r,x+r,y+r),fill=CORAL)
    # Three friendly footprints remain secondary to the app symbol.
    for x,y in [(160,850),(220,900),(120,910)]:
        d.ellipse((x-13,y-20,x+13,y+20),fill="#B7D9A1")
    return im

def glyph(name):
    im=Image.new("RGBA",(1024,1024)); d=ImageDraw.Draw(im)
    def rr(b,r,c,ol=INK,w=18): d.rounded_rectangle(b,radius=r,fill=c,outline=ol,width=w)
    def el(b,c,ol=INK,w=18): d.ellipse(b,fill=c,outline=ol,width=w)
    def ln(points,c=INK,w=20): d.line(points,fill=c,width=w,joint="curve")
    def poly(p,c,ol=INK,w=18): d.polygon(p,fill=c); d.line(p+[p[0]],fill=ol,width=w,joint="curve")
    if name=="settings":
        el((262,262,762,762),BLUE)
        for a in range(0,360,45):
            x=512+math.cos(math.radians(a))*282; y=512+math.sin(math.radians(a))*282
            el((x-55,y-55,x+55,y+55),BLUE)
        el((405,405,619,619),CREAM)
    elif name=="camera":
        rr((190,335,834,740),75,CORAL); rr((350,245,585,370),40,CORAL)
        el((357,380,667,690),CREAM); el((418,441,606,629),BLUE); el((695,385,755,445),YELLOW)
    elif name=="photos":
        rr((230,215,794,795),55,YELLOW); poly([(275,710),(440,490),(550,610),(645,515),(755,710)],"#70BE8B")
        el((595,295,700,400),CORAL)
    elif name=="browser":
        el((210,210,814,814),BLUE); el((274,274,750,750),CREAM)
        poly([(655,350),(565,565),(360,670),(450,450)],CORAL); el((482,482,542,542),YELLOW)
    elif name=="clock":
        el((224,224,800,800),BLUE); el((276,276,748,748),CREAM)
        for a in range(0,360,30):
            x1=512+math.cos(math.radians(a))*190; y1=512+math.sin(math.radians(a))*190
            x2=512+math.cos(math.radians(a))*216; y2=512+math.sin(math.radians(a))*216
            ln([(x1,y1),(x2,y2)],w=13)
        ln([(512,370),(512,525),(624,590)],w=25); el((486,486,538,538),CORAL)
    elif name=="calendar":
        rr((220,240,804,806),55,CREAM); rr((220,240,804,410),55,CORAL); d.rectangle((220,345,804,410),fill=CORAL)
        for x in [350,674]: ln([(x,185),(x,305)],w=30)
        for x in [340,512,684]:
            for y in [505,650]: el((x-24,y-24,x+24,y+24),YELLOW,None,0)
    elif name=="notepad":
        rr((265,180,760,830),50,YELLOW); d.rectangle((265,180,385,830),fill="#FFE7A0")
        for y in [380,500,620]: ln([(440,y),(680,y)],w=20)
        poly([(683,585),(764,498),(808,544),(727,631),(666,650)],"#72B7D7")
    elif name=="files":
        rr((180,330,844,780),60,YELLOW); rr((180,280,530,405),45,YELLOW)
        d.line((190,440,830,440),fill="#DBA945",width=16)
    elif name=="email":
        rr((170,275,854,755),60,BLUE); poly([(205,335),(512,565),(820,335),(820,425),(512,660),(205,425)],CREAM)
    elif name in ("mms","meetime"):
        rr((190,245,834,700),125,GREEN if name=="mms" else BLUE)
        poly([(275,650),(270,825),(460,690)],GREEN if name=="mms" else BLUE)
        if name=="mms":
            for x in [345,512,679]: el((x-27,450,x+27,504),CREAM,None,0)
        else:
            rr((365,390,655,565),70,CREAM,INK,14); el((411,414,478,481),CORAL,None,0); el((548,414,615,481),CORAL,None,0)
    elif name=="phone":
        # Familiar telephone handset, no text.
        d.arc((200,190,824,824),35,145,fill=GREEN,width=138)
        rr((177,270,358,497),65,GREEN); rr((665,536,846,763),65,GREEN)
    elif name=="contacts":
        el((350,215,674,539),BLUE); rr((232,527,792,836),180,GREEN)
        for x,y in [(724,240),(774,285),(815,228)]: el((x-18,y-18,x+18,y+18),CORAL,None,0)
    elif name=="calculator":
        rr((260,180,764,844),65,BLUE); rr((325,245,699,385),25,CREAM)
        for x in [370,512,654]:
            for y in [496,635,770]: el((x-45,y-45,x+45,y+45),YELLOW if x<654 else CORAL)
    elif name=="soundrecorder":
        rr((378,185,646,605),125,CORAL)
        for y in [290,370,450]: ln([(416,y),(608,y)],w=14)
        d.arc((290,350,734,765),0,180,fill=INK,width=26); ln([(512,752),(512,842)],w=26); ln([(384,842),(640,842)],w=26)
    elif name=="remotecontroller":
        rr((320,160,704,860),110,BLUE); el((435,240,589,394),CORAL)
        for x in [405,619]:
            for y in [495,650,795]: el((x-37,y-37,x+37,y+37),CREAM)
    elif name in ("litegames","gamecenter"):
        rr((190,320,834,750),150,BLUE); ln([(355,420),(355,605)],w=35); ln([(265,512),(445,512)],w=35)
        el((625,408,700,483),CORAL); el((700,520,775,595),YELLOW)
    elif name=="wallet":
        rr((195,270,829,756),70,CORAL); rr((565,410,863,645),55,YELLOW); el((625,493,681,549),INK,None,0)
        ln([(270,360),(670,360)],w=18)
    elif name=="vmall":
        poly([(255,350),(769,350),(725,815),(299,815)],CORAL)
        d.arc((365,200,659,485),180,360,fill=INK,width=26)
        for x in [385,638]: el((x-24,330,x+24,378),YELLOW)
    elif name=="appgallery":
        rr((220,220,804,804),100,BLUE); poly([(512,330),(512,650)],CREAM); ln([(400,535),(512,655),(624,535)],CREAM,35); ln([(355,730),(669,730)],CREAM,30)
    elif name=="thememanager":
        el((200,200,824,824),CORAL); el((480,480,680,680),CREAM,None,0)
        for x,y,c in [(365,350,YELLOW),(585,335,BLUE),(660,520,GREEN),(340,580,"#C9B9F2")]: el((x-45,y-45,x+45,y+45),c,None,0)
        poly([(650,690),(807,767),(750,824),(592,747)],YELLOW)
    elif name=="himovie":
        el((210,210,814,814),"#C9B9F2"); poly([(440,355),(440,675),(720,515)],CREAM)
    elif name=="music":
        ln([(430,310),(430,690),(730,610),(730,230),(430,310)],CORAL,40)
        el((265,620,465,790),CORAL); el((565,540,765,710),CORAL)
    elif name=="books":
        poly([(512,345),(225,260),(225,730),(512,820)],BLUE); poly([(512,345),(799,260),(799,730),(512,820)],GREEN)
        ln([(512,345),(512,820)],CREAM,22)
    elif name=="health":
        poly([(512,820),(205,535),(205,370),(320,255),(455,275),(512,355),(569,275),(704,255),(819,370),(819,535)],CORAL)
        ln([(305,515),(420,515),(475,405),(560,620),(615,515),(730,515)],CREAM,22)
    elif name=="ailife":
        poly([(195,495),(512,210),(829,495),(765,495),(765,805),(259,805),(259,495)],GREEN)
        rr((430,590,594,805),35,YELLOW)
        d.arc((615,285,830,500),290,75,fill=BLUE,width=22)
    elif name=="myhuawei":
        el((340,220,684,564),BLUE); d.arc((225,510,799,895),180,360,fill=GREEN,width=100)
        for a in range(0,360,60):
            x=512+math.cos(math.radians(a))*305; y=512+math.sin(math.radians(a))*305
            el((x-20,y-20,x+20,y+20),CORAL,None,0)
    elif name=="clouddrive":
        cloud(d,245,390,2.6,BLUE)
    elif name=="dataclone":
        rr((210,260,450,755),45,BLUE); rr((574,260,814,755),45,GREEN)
        ln([(380,510),(650,510)],CORAL,35); ln([(570,420),(650,510),(570,600)],CORAL,35)
    elif name=="tips":
        el((290,170,734,614),YELLOW); rr((400,555,624,750),55,BLUE)
        ln([(410,810),(614,810)],w=30)
        for a in range(0,360,60):
            x1=512+math.cos(math.radians(a))*275; y1=390+math.sin(math.radians(a))*275
            x2=512+math.cos(math.radians(a))*330; y2=390+math.sin(math.radians(a))*330
            ln([(x1,y1),(x2,y2)],CORAL,20)
    elif name=="finddevice":
        el((280,160,744,624),CORAL); poly([(345,565),(679,565),(512,850)],CORAL); el((415,295,609,489),CREAM)
    elif name=="weather":
        el((220,210,570,560),YELLOW); cloud(d,345,485,2.0,CREAM)
    elif name=="compass":
        el((210,210,814,814),BLUE); poly([(670,325),(575,575),(354,699),(449,449)],CORAL); el((475,475,549,549),YELLOW)
    elif name=="simtoolkits":
        poly([(275,185),(630,185),(785,340),(785,830),(275,830)],GREEN)
        rr((365,390,695,680),45,YELLOW); ln([(365,535),(695,535)],w=14); ln([(512,390),(512,680)],w=14)
    elif name=="hiskytone":
        el((210,210,814,814),BLUE)
        for r in [90,170,245]: d.arc((512-r,512-r,512+r,512+r),210,330,fill=CREAM,width=24)
        el((477,477,547,547),YELLOW)
    return im

APPS=[
("settings","com.huawei.hmos.settings","设置","A"),("camera","com.huawei.hmos.camera","相机","B"),("photos","com.huawei.hmos.photos","图库","B"),("browser","com.huawei.hmos.browser","浏览器","B"),("clock","com.huawei.hmos.clock","时钟","A"),("calendar","com.huawei.hmos.calendar","日历","A"),("notepad","com.huawei.hmos.notepad","备忘录","A"),("files","com.huawei.hmos.files","文件管理","B"),("email","com.huawei.hmos.email","电子邮件","A"),("mms","com.ohos.mms","信息","B"),("phone","com.ohos.contacts","电话","A"),("contacts","com.ohos.contacts/com.ohos.contacts.EntryAbility","联系人","A"),("calculator","com.huawei.hmos.calculator","计算器","A"),("soundrecorder","com.huawei.hmos.soundrecorder","录音机","C"),("remotecontroller","com.huawei.hmos.remotecontroller","智能遥控","C"),("litegames","com.huawei.hmsapp.litegames","小游戏","C"),("wallet","com.huawei.hmos.wallet","钱包","B"),("vmall","com.huawei.hmos.vmall","华为商城","B"),("appgallery","com.huawei.hmsapp.appgallery","应用市场","B"),("thememanager","com.huawei.hmsapp.thememanager","主题","B"),("himovie","com.huawei.hmsapp.himovie","华为视频","B"),("music","com.huawei.hmsapp.music","音乐","B"),("books","com.huawei.hmsapp.books","阅读","B"),("gamecenter","com.huawei.hmsapp.gamecenter","游戏中心","B"),("health","com.huawei.hmos.health","运动健康","B"),("meetime","com.huawei.hmos.meetime","畅连","B"),("ailife","com.huawei.hmos.ailife","智慧生活","B"),("myhuawei","com.huawei.hmos.myhuawei","我的华为","B"),("clouddrive","com.huawei.hmos.clouddrive","云空间","A"),("dataclone","com.huawei.hmos.dataclone","手机克隆","A"),("tips","com.huawei.hmos.tips","玩机技巧","A"),("finddevice","com.huawei.hmos.finddevice","查找设备","A"),("weather","com.huawei.hmsapp.totemweather","天气","B"),("compass","com.huawei.hmsapp.compass","指南针","B"),("simtoolkits","com.huawei.hmos.simtoolkits","SIM卡工具包","B"),("hiskytone","com.huawei.hmos.hiskytone","天际通","A")]

def prepare():
    for p in [PROJECT/"assets/glyphs",PROJECT/"lock/base/resources",PROJECT/"home/base/resources",PROJECT/"preview/base/detail",PROJECT/"i18n",ROOT/"exports",ROOT/"previews"]: p.mkdir(parents=True,exist_ok=True)
    home=scene("home",0).convert("RGB"); lock=scene("lock",0).convert("RGB")
    home.save(PROJECT/"home/base/resources/home_wallpaper_0.jpg",quality=95)
    lock.save(PROJECT/"lock/base/resources/lock_wallpaper_0.jpg",quality=95)
    lock.save(PROJECT/"lock/base/resources/unlock_wallpaper_0.jpg",quality=95)
    lock.save(PROJECT/"lock/base/resources/lock_first_frame.png")
    home.save(PROJECT/"home/base/resources/home_first_frame.png")
    home.save(ROOT/"exports/静态桌面壁纸.png")
    lock.save(ROOT/"exports/静态锁屏备用图.png")
    for name,bundle,label,cls in APPS:
        g=glyph(name); g.save(PROJECT/f"assets/glyphs/{name}.png")
        composed=Image.alpha_composite(icon_base(),g).resize((256,256),Image.Resampling.LANCZOS)
        composed.save(ROOT/f"exports/icon_{name}.png")
    manifest={"style":{"id":"dino-park-kids-v1","route":"layered","palette":{"background":CREAM,"primary":GREEN,"secondary":BLUE,"accent":CORAL},"glyph":{"kind":"fill","color":INK,"fill":0.67,"palette_tolerance":90,"fill_tolerance":0.2},"background":{"kind":"solid","color":CREAM},"negative":["文字","汉字","字母","数字","标签","水印","阴影","边框"],"prompt":"圆润儿童矢量图标，清晰功能符号，彩色填充，深色轮廓，恐龙元素仅边缘点缀"},"icons":[]}
    for name,bundle,label,cls in APPS:
        item={"name":name,"bundle":bundle,"desc":label,"class":cls,"source":f"assets/glyphs/{name}.png"}
        if "/" in bundle:
            item["bundle"], item["entry"] = bundle.split("/", 1)
        manifest["icons"].append(item)
    (PROJECT/"icons.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    (PROJECT/"icon_groups.json").write_text("[]",encoding="utf-8")
    # Other apps: a matching base and mask, no foreground overlay that obscures identity.
    other=PROJECT/"icons/other_icons"; other.mkdir(parents=True,exist_ok=True)
    icon_base().resize((512,512),Image.Resampling.LANCZOS).save(other/"background.png")
    Image.new("RGBA",(512,512)).save(other/"foreground.png")
    mask=Image.new("RGBA",(512,512)); md=ImageDraw.Draw(mask); md.rounded_rectangle((0,0,511,511),radius=113,fill="#FFFFFF")
    mask.save(other/"icon_mask.png")
    (other/"pattern.json").write_text(json.dumps({"icon_mask":{"size":{"width":512,"height":512},"location":{"x":0,"y":0}},"background":{"count":1}},indent=2),encoding="utf-8")
    (PROJECT/"description.json").write_text(json.dumps({"id":"s024_dino_park_kids","origin":"online","title":"$t:common_description_title","description":"$t:common_description_description","specVersion":"7.0","version":1,"apiVersion":5,"interactive":["lock","home"]},ensure_ascii=False,indent=2),encoding="utf-8")
    (PROJECT/"i18n/zh.json").write_text(json.dumps({"common_description_title":"恐龙乐园","common_description_description":"活泼可爱的恐龙乐园，静动态壁纸与清晰易认的儿童图标。"},ensure_ascii=False,indent=2),encoding="utf-8")
    for folder,rootname in [("lock","Lockscreen"),("home","Wallpaper")]:
        base=PROJECT/folder/"base"
        video="dino_lock.mp4" if folder=="lock" else "dino_home.mp4"
        first="lock_first_frame.png" if folder=="lock" else "home_first_frame.png"
        nodes=[{"nodeName":"Image","attributes":{"name":"first_frame","x":"0","y":"0","w":"#w","h":"#h","src":first,"scaleType":"center_crop","visibility":"ne(#"+video+".state,3)"},"childNodes":[]},{"nodeName":"Video","attributes":{"name":"dino_motion","x":"0","y":"0","w":"#w","h":"#h","src":video,"defaultBitmap":first,"play":"true","looping":"true","sound":"0","scaleType":"center_crop"},"childNodes":[]}]
        if folder=="lock":
            nodes += [{"nodeName":"DateTime","attributes":{"name":"current_time","x":"540","y":"560","format":"HH:mm","size":"220","color":INK,"align":"center"},"childNodes":[]},{"nodeName":"DateTime","attributes":{"name":"current_date","x":"540","y":"810","format":"M月d日 EEEE","size":"52","color":INK,"align":"center"},"childNodes":[]}]
        attrs={"screenWidth":"1080"}
        if folder=="lock": attrs.update({"frameRate":"30","vibrate":"false"})
        (base/"script.json").write_text(json.dumps({"nodeName":rootname,"attributes":attrs,"childNodes":nodes},ensure_ascii=False,indent=2),encoding="utf-8")
        man={"type":"script","image":{"src":"unlock_wallpaper_0.jpg" if folder=="lock" else "home_wallpaper_0.jpg"},"wallpaperTouchable":False}
        if folder=="lock": man.update({"clockVisible":False,"quickToolsVisible":True,"formVisible":False})
        else: man["permissions"]=[]
        (PROJECT/folder/"manifest.json").write_text(json.dumps(man,ensure_ascii=False,indent=2),encoding="utf-8")
    lock.save(PROJECT/"preview/base/cover.jpg",quality=95)
    home.save(PROJECT/"preview/base/detail/detail_0.jpg",quality=95)
    lock.save(PROJECT/"preview/base/detail/detail_1.jpg",quality=95)
    print("Prepared",len(APPS),"icons and",W,"x",H,"scene stills")

def animate(kind):
    out=ROOT/("动态锁屏.mp4" if kind=="lock" else "动态桌面壁纸.mp4")
    fps=15; count=60; size=(W,H)
    frames=ROOT/("animation_frames")
    frames.mkdir(parents=True,exist_ok=True)
    for i in range(count):
        scene(kind,i/count,size).convert("RGB").save(frames/f"{i:04d}.jpg",quality=92)
    ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run([ffmpeg,"-y","-framerate",str(fps),"-i",str(frames/"%04d.jpg"),"-c:v","libx264","-pix_fmt","yuv420p","-crf","23","-preset","medium","-movflags","+faststart","-an",str(out)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    target=PROJECT/("lock" if kind=="lock")/"base/resources"/("dino_lock.mp4" if kind=="lock" else "dino_home.mp4")
    target.write_bytes(out.read_bytes())
    (ROOT/"exports"/out.name).write_bytes(out.read_bytes())
    print(kind,out.stat().st_size)
    for frame in frames.iterdir():
        frame.unlink()
    frames.rmdir()

if __name__=="__main__":
    import sys
    if len(sys.argv)>1: animate(sys.argv[1])
    else: prepare()
