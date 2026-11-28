from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import json

ROOT = Path(r"D:\down\主题生成物\S009-暗黑美学")
OUT = ROOT / "icons_work" / "glyphs"
OUT.mkdir(parents=True, exist_ok=True)
S = 1024
SILVER = "#DDE1E5"


class Glyph:
    def __init__(self):
        self.mask = Image.new("L", (S, S), 0)
        self.d = ImageDraw.Draw(self.mask)

    def line(self, pts, w=52, fill=255):
        self.d.line(pts, fill=fill, width=w, joint="curve")
        r = w // 2
        for x, y in (pts[0], pts[-1]):
            self.d.ellipse((x-r, y-r, x+r, y+r), fill=fill)

    def rect(self, box, w=48, radius=70, fill=None):
        self.d.rounded_rectangle(box, radius=radius, outline=255, width=w, fill=fill)

    def ellipse(self, box, w=48, fill=None):
        self.d.ellipse(box, outline=255, width=w, fill=fill)

    def arc(self, box, start, end, w=48):
        self.d.arc(box, start=start, end=end, fill=255, width=w)

    def poly(self, pts, fill=255):
        self.d.polygon(pts, fill=fill)

    def dot(self, x, y, r=28, fill=255):
        self.d.ellipse((x-r, y-r, x+r, y+r), fill=fill)

    def save(self, name):
        shadow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        sh = Image.new("L", (S, S), 0)
        sh.paste(self.mask, (0, 14))
        sh = sh.filter(ImageFilter.GaussianBlur(10))
        shadow.putalpha(sh.point(lambda p: int(p * 0.65)))
        import numpy as np
        y = np.linspace(0, 1, S)[:, None]
        x = np.linspace(0, 1, S)[None, :]
        sheen = np.exp(-((x + y - 0.72) / 0.22) ** 2)
        value = np.clip(166 + 64 * sheen + 18 * (1-y), 0, 255).astype("uint8")
        arr = np.zeros((S, S, 4), dtype="uint8")
        arr[:, :, 0] = value
        arr[:, :, 1] = np.clip(value + 2, 0, 255)
        arr[:, :, 2] = np.clip(value + 5, 0, 255)
        arr[:, :, 3] = np.array(self.mask)
        metal = Image.fromarray(arr, "RGBA")
        out = Image.alpha_composite(shadow, metal)
        out.save(OUT / f"{name}.png")


def draw(name, kind):
    g = Glyph()
    if kind == "settings":
        g.ellipse((245,245,779,779), 58)
        g.ellipse((405,405,619,619), 54)
        for a in range(0,360,45):
            import math
            r=math.radians(a); x=512+345*math.cos(r); y=512+345*math.sin(r)
            g.line([(512+260*math.cos(r),512+260*math.sin(r)),(x,y)],70)
    elif kind == "camera":
        g.rect((150,300,874,800),50,90); g.rect((300,220,510,340),38,45)
        g.ellipse((340,360,700,720),58); g.ellipse((435,455,605,625),36); g.dot(755,385,30)
    elif kind == "photos":
        g.rect((170,180,854,844),50,70); g.ellipse((580,260,720,400),38)
        g.poly([(220,735),(405,480),(560,640),(660,520),(815,735)])
        g.line([(220,770),(815,770)],44)
    elif kind in ("browser", "compass"):
        g.ellipse((155,155,869,869),50); g.ellipse((205,205,819,819),22)
        g.poly([(610,300),(575,575),(300,710),(445,445)],255)
        g.poly([(610,300),(575,575),(512,512)],100); g.dot(512,512,34)
    elif kind == "clock":
        g.ellipse((170,170,854,854),54)
        import math
        for a in range(0,360,30):
            r=math.radians(a)
            g.line([(512+275*math.sin(r),512-275*math.cos(r)),(512+310*math.sin(r),512-310*math.cos(r))],24)
        g.line([(512,512),(512,305)],48); g.line([(512,512),(680,610)],48); g.dot(512,512,32)
    elif kind == "calendar":
        g.rect((190,220,834,840),50,65); g.line([(190,390),(834,390)],48)
        g.line([(350,155),(350,290)],55); g.line([(674,155),(674,290)],55)
        for y in (500,640,750):
            for x in (350,512,674): g.dot(x,y,27)
    elif kind == "notepad":
        g.rect((235,150,735,870),48,55)
        for y in (330,450,570): g.line([(340,y),(630,y)],36)
        g.poly([(655,770),(835,480),(900,525),(720,815),(635,850)])
    elif kind == "files":
        g.poly([(150,280),(405,280),(485,355),(874,355),(874,805),(150,805)], None or 255)
        g.line([(170,455),(855,455)],40,100)
    elif kind == "email":
        g.rect((140,250,884,774),48,60)
        g.line([(170,305),(512,565),(854,305)],50)
        g.line([(170,720),(405,500)],38); g.line([(854,720),(619,500)],38)
    elif kind == "mms":
        g.rect((140,180,884,700),52,130)
        g.poly([(300,680),(265,860),(465,700)])
        g.line([(290,420),(734,420)],44)
    elif kind == "phone":
        pts=[(250,155),(385,175),(455,355),(375,450),(465,565),(575,650),(670,570),(850,650),(865,785),(755,875),(580,850),(355,705),(190,480),(165,300)]
        g.poly(pts)
    elif kind == "contacts":
        g.ellipse((350,150,674,474),0,255)
        g.arc((205,450,819,1030),190,350,115)
        g.line([(280,820),(744,820)],90)
    elif kind == "calculator":
        g.rect((210,140,814,884),50,65); g.rect((300,230,724,370),30,25)
        for y in (500,680,810):
            for x in (350,512,674): g.dot(x,y,43)
        g.line([(465,680),(559,680)],26)
    elif kind == "soundrecorder":
        g.rect((365,130,659,610),0,155,255)
        for y in (270,380,490): g.line([(410,y),(614,y)],24,80)
        g.arc((245,300,779,760),0,180,55); g.line([(512,750),(512,865)],52); g.line([(355,875),(669,875)],52)
    elif kind == "remotecontroller":
        g.rect((315,105,709,919),48,105); g.ellipse((420,170,604,354),36)
        for y in (465,625):
            for x in (420,604): g.dot(x,y,42)
        g.line([(420,805),(604,805)],38)
    elif kind in ("litegames", "gamecenter"):
        g.line([(300,365),(250,720),(345,790),(450,650),(574,650),(680,790),(775,720),(724,365),(620,285),(404,285),(300,365)],62)
        g.line([(345,420),(345,570)],45); g.line([(270,495),(420,495)],45)
        g.dot(650,430,37); g.dot(710,530,37)
    elif kind == "wallet":
        g.rect((145,265,879,795),50,70); g.line([(205,265),(705,150),(795,265)],48)
        g.rect((575,440,879,660),38,55); g.dot(685,550,30)
    elif kind in ("vmall", "taobao"):
        g.rect((220,330,804,870),52,70)
        g.arc((350,160,674,500),180,360,55)
        if kind == "taobao": g.arc((365,490,659,745),10,170,38)
    elif kind == "appgallery":
        g.rect((190,180,834,844),48,110)
        g.line([(512,280),(512,615)],64); g.line([(365,485),(512,635),(659,485)],64)
        g.line([(330,730),(694,730)],56)
    elif kind == "thememanager":
        g.ellipse((155,155,869,869),60)
        for x,y in ((360,350),(540,305),(680,420),(385,585)): g.dot(x,y,47)
        g.poly([(560,840),(700,420),(805,465),(665,885)])
    elif kind in ("himovie", "video"):
        g.rect((145,235,879,789),50,100); g.poly([(420,360),(420,665),(700,512)])
    elif kind in ("music", "qqmusic", "netease"):
        g.line([(430,690),(430,255),(790,180),(790,595)],58)
        g.line([(430,345),(790,270)],52)
        g.ellipse((235,620,485,820),0,255); g.ellipse((595,525,845,725),0,255)
        if kind == "netease": g.arc((205,145,819,859),25,330,34)
    elif kind == "douyin":
        g.line([(540,650),(540,190),(760,160),(760,310),(600,340)],65)
        g.ellipse((330,570,600,800),0,255); g.line([(595,690),(595,245)],32,110)
    elif kind == "books":
        g.line([(150,250),(390,220),(512,310),(634,220),(874,250),(874,805),(640,780),(512,860),(384,780),(150,805),(150,250)],52)
        g.line([(512,310),(512,860)],45)
    elif kind == "health":
        g.poly([(512,850),(190,570),(155,390),(235,220),(400,195),(512,320),(624,195),(789,220),(869,390),(834,570)])
        g.line([(235,535),(390,535),(455,405),(555,680),(620,535),(785,535)],40,80)
    elif kind in ("meetime", "wechat", "qq"):
        if kind == "qq":
            g.ellipse((295,160,729,625),0,255); g.ellipse((225,480,799,820),0,255)
            g.poly([(245,760),(145,875),(385,820)]); g.poly([(779,760),(879,875),(639,820)])
            g.dot(425,385,24,0); g.dot(599,385,24,0)
        else:
            g.rect((120,180,740,640),45,125); g.poly([(250,620),(220,795),(405,640)])
            g.rect((385,390,904,790),42,110); g.poly([(740,770),(795,895),(625,785)])
            for x,y in ((300,360),(510,360),(565,560),(735,560)): g.dot(x,y,24,0)
    elif kind == "ailife":
        g.line([(150,480),(512,180),(874,480)],62); g.line([(230,440),(230,850),(794,850),(794,440)],58)
        g.arc((365,470,659,765),200,340,38); g.arc((405,540,619,725),200,340,38); g.dot(512,690,30)
    elif kind == "myhuawei":
        g.ellipse((365,160,659,454),0,255); g.arc((230,420,794,965),190,350,105)
        g.ellipse((145,145,879,879),28)
    elif kind in ("clouddrive", "alipay"):
        if kind == "alipay":
            g.rect((190,190,834,834),55,120); g.line([(310,590),(450,710),(740,355)],64)
        else:
            g.line([(280,770),(210,680),(230,540),(340,460),(370,300),(520,230),(660,300),(715,425),(830,490),(850,640),(750,770),(280,770)],62)
    elif kind == "dataclone":
        g.rect((155,215,475,820),46,55); g.rect((549,215,869,820),46,55)
        g.line([(350,120),(705,120),(655,70)],40); g.line([(674,900),(319,900),(369,950)],40)
    elif kind == "tips":
        g.ellipse((250,130,774,654),55); g.line([(390,660),(390,790),(634,790),(634,660)],52)
        g.line([(405,865),(619,865)],45); g.line([(512,250),(512,465)],38)
    elif kind in ("finddevice", "baidumap", "amap"):
        g.ellipse((245,145,779,679),55); g.poly([(290,570),(512,910),(734,570)])
        if kind == "finddevice": g.ellipse((405,305,619,519),45)
        else: g.line([(370,410),(512,540),(655,360)],48)
    elif kind == "totemweather":
        g.ellipse((175,145,535,505),48)
        for x1,y1,x2,y2 in ((355,80,355,20),(120,190,65,145),(130,440,65,485),(555,120,600,65)): g.line([(x1,y1),(x2,y2)],35)
        g.line([(350,820),(260,715),(290,550),(420,490),(500,360),(670,350),(770,480),(875,570),(870,720),(760,820),(350,820)],58)
    elif kind == "simtoolkits":
        g.poly([(245,115),(650,115),(825,290),(825,905),(245,905)])
        g.rect((385,390,685,720),35,45); g.line(([(490,390),(490,720)]),25); g.line(([(590,390),(590,720)]),25); g.line(([(385,555),(685,555)]),25)
    elif kind == "hiskytone":
        g.ellipse((155,155,869,869),48); g.arc((305,155,719,869),90,270,35); g.arc((305,155,719,869),270,450,35)
        g.line([(175,512),(849,512)],35); g.arc((290,290,734,734),205,335,42)
    elif kind == "jd":
        g.poly([(190,340),(512,170),(834,340),(834,740),(512,900),(190,740)])
        g.line([(190,340),(512,520),(834,340)],42,90); g.line([(512,520),(512,900)],42,90)
    elif kind == "bilibili":
        g.rect((140,250,884,820),52,95); g.line([(330,130),(440,250)],48); g.line([(694,130),(584,250)],48)
        g.line([(335,440),(335,565)],50); g.line([(689,440),(689,565)],50); g.arc((350,510,674,710),10,170,35)
    elif kind == "xhs":
        g.rect((225,135,799,889),52,65); g.line([(350,135),(350,889)],40)
        g.poly([(575,655),(425,535),(435,435),(510,400),(575,470),(640,400),(715,435),(725,535)])
    elif kind == "weibo":
        g.ellipse((155,300,800,830),55); g.ellipse((325,445,625,715),45); g.dot(490,580,48)
        g.arc((560,120,900,460),200,300,45); g.arc((625,55,965,395),200,300,40)
    elif kind == "meituan":
        g.rect((170,280,854,840),50,95); g.line([(245,280),(330,155),(694,155),(779,280)],50)
        g.arc((330,430,694,690),0,180,45); g.dot(405,475,26); g.dot(619,475,26)
    elif kind == "didi":
        g.rect((185,260,839,745),52,150); g.line([(275,745),(245,865)],60); g.line([(749,745),(779,865)],60)
        g.line([(315,330),(709,330)],44); g.dot(340,570,48); g.dot(684,570,48)
    elif kind == "zhihu":
        g.rect((145,180,879,760),52,100); g.poly([(350,740),(300,900),(520,760)])
        g.line([(310,390),(714,390)],50); g.line([(310,550),(590,550)],50)
    elif kind == "dingtalk":
        g.poly([(190,250),(765,150),(600,420),(850,400),(390,870),(510,565),(180,590)])
    elif kind == "wps":
        g.rect((225,115,799,909),52,55); g.line([(385,310),(650,310)],42)
        g.line([(340,690),(430,490),(512,680),(600,490),(690,690)],52)
    else:
        g.ellipse((190,190,834,834),55); g.dot(512,512,100)
    g.save(name)


ITEMS = [
("settings","设置","com.huawei.hmos.settings",None,"settings","A"),
("camera","相机","com.huawei.hmos.camera",None,"camera","B"),
("photos","图库","com.huawei.hmos.photos",None,"photos","B"),
("browser","浏览器","com.huawei.hmos.browser",None,"browser","B"),
("clock","时钟","com.huawei.hmos.clock",None,"clock","A"),
("calendar","日历","com.huawei.hmos.calendar",None,"calendar","A"),
("notepad","备忘录","com.huawei.hmos.notepad",None,"notepad","A"),
("files","文件管理","com.huawei.hmos.files",None,"files","B"),
("email","电子邮件","com.huawei.hmos.email",None,"email","A"),
("mms","信息","com.ohos.mms",None,"mms","B"),
("phone","电话","com.ohos.contacts",None,"phone","A"),
("contact_entry","联系人","com.ohos.contacts","com.ohos.contacts.EntryAbility","contacts","A"),
("calculator","计算器","com.huawei.hmos.calculator",None,"calculator","A"),
("soundrecorder","录音机","com.huawei.hmos.soundrecorder",None,"soundrecorder","C"),
("remotecontroller","智能遥控","com.huawei.hmos.remotecontroller",None,"remotecontroller","C"),
("litegames","小游戏","com.huawei.hmsapp.litegames",None,"litegames","C"),
("wallet","钱包","com.huawei.hmos.wallet",None,"wallet","B"),
("vmall","华为商城","com.huawei.hmos.vmall",None,"vmall","B"),
("appgallery","应用市场","com.huawei.hmsapp.appgallery",None,"appgallery","B"),
("thememanager","主题","com.huawei.hmsapp.thememanager",None,"thememanager","B"),
("himovie","华为视频","com.huawei.hmsapp.himovie",None,"himovie","B"),
("music","音乐","com.huawei.hmsapp.music",None,"music","B"),
("books","阅读","com.huawei.hmsapp.books",None,"books","B"),
("gamecenter","游戏中心","com.huawei.hmsapp.gamecenter",None,"gamecenter","B"),
("health","运动健康","com.huawei.hmos.health",None,"health","B"),
("meetime","畅连","com.huawei.hmos.meetime",None,"meetime","B"),
("ailife","智慧生活","com.huawei.hmos.ailife",None,"ailife","B"),
("myhuawei","我的华为","com.huawei.hmos.myhuawei",None,"myhuawei","B"),
("clouddrive","云空间","com.huawei.hmos.clouddrive",None,"clouddrive","A"),
("dataclone","手机克隆","com.huawei.hmos.dataclone",None,"dataclone","A"),
("tips","玩机技巧","com.huawei.hmos.tips",None,"tips","A"),
("finddevice","查找设备","com.huawei.hmos.finddevice",None,"finddevice","A"),
("totemweather","天气","com.huawei.hmsapp.totemweather",None,"totemweather","B"),
("compass","指南针","com.huawei.hmsapp.compass",None,"compass","B"),
("simtoolkits","SIM卡工具包","com.huawei.hmos.simtoolkits",None,"simtoolkits","B"),
("hiskytone","天际通","com.huawei.hmos.hiskytone",None,"hiskytone","A"),
("wechat","微信","com.tencent.mm",None,"wechat","B"),
("qq","QQ","com.tencent.mobileqq",None,"qq","B"),
("alipay","支付宝","com.eg.android.AlipayGphone",None,"alipay","B"),
("taobao","淘宝","com.taobao.taobao",None,"taobao","B"),
("jd","京东","com.jingdong.app.mall",None,"jd","B"),
("douyin","抖音","com.ss.android.ugc.aweme",None,"douyin","B"),
("bilibili","哔哩哔哩","tv.danmaku.bili",None,"bilibili","B"),
("xhs","小红书","com.xingin.xhs",None,"xhs","B"),
("weibo","微博","com.sina.weibo",None,"weibo","B"),
("netease","网易云音乐","com.netease.cloudmusic",None,"netease","B"),
("qqmusic","QQ音乐","com.tencent.qqmusic",None,"qqmusic","B"),
("baidumap","百度地图","com.baidu.BaiduMap",None,"baidumap","B"),
("amap","高德地图","com.autonavi.minimap",None,"amap","B"),
("meituan","美团","com.sankuai.meituan",None,"meituan","B"),
("didi","滴滴出行","com.sdu.didi.psnger",None,"didi","B"),
("zhihu","知乎","com.zhihu.android",None,"zhihu","B"),
("dingtalk","钉钉","com.alibaba.android.rimet",None,"dingtalk","B"),
("wps","WPS Office","cn.wps.moffice_eng",None,"wps","A"),
]

manifest = {
    "style": {
        "id": "obsidian-silver-v1", "route": "layered",
        "palette": {"background":"#101216","primary":"#E8ECEF","secondary":"#9AA1A9","accent":"#FFFFFF"},
        "glyph": {"kind":"line","color":"#DDE1E5","fill":0.66,"line_ratio":0.055,"line_max_cover":0.64},
        "background": {"kind":"solid","color":"#101216"},
        "negative": ["文字","汉字","字母","数字","标签","水印","彩色","低对比细线"],
        "prompt": "程序化矢量绘制，高对比银灰符号，深黑底板，清晰粗轮廓"
    },
    "icons": []
}
for name,label,bundle,entry,kind,cls in ITEMS:
    draw(name, kind)
    item = {"name":name,"label":label,"bundle":bundle,"desc":label+"的无文字高辨识银灰符号","class":cls,"source":str(OUT / f"{name}.png")}
    if entry: item["entry"] = entry
    manifest["icons"].append(item)
(ROOT / "icons.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
groups = [[i["bundle"] + ("/"+i["entry"] if i.get("entry") else "")] for i in manifest["icons"]]
(ROOT / "icon_groups.json").write_text(json.dumps(groups,ensure_ascii=False,indent=2),encoding="utf-8")
print(f"Generated {len(ITEMS)} original glyphs at {OUT}")
