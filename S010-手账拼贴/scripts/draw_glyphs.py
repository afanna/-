# -*- coding: utf-8 -*-
"""手账风图标：手绘抖动墨线 glyph + 奶油纸片底板，输出 icons.json。"""
import json
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "icons_work" / "glyphs"
OUT.mkdir(parents=True, exist_ok=True)

S = 1024
INK = (94, 68, 60)
INK_HEX = "#5E443C"
PAPER = "#FBF3E9"
PAPER_EDGE = "#EFD9C8"
PINK_EDGE = "#E8A9C0"

rng = random.Random(20261128)


def jitter(pts, amp=3.0, seg=26):
    """沿路径重采样并加入轻微手绘抖动。"""
    if len(pts) < 2:
        return pts
    out = []
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        dist = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(dist / seg))
        for k in range(n):
            t = k / n
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t
            out.append((x + rng.uniform(-amp, amp), y + rng.uniform(-amp, amp)))
    out.append((pts[-1][0] + rng.uniform(-amp, amp), pts[-1][1] + rng.uniform(-amp, amp)))
    return out


def ellipse_pts(box, steps=90):
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
    return [(cx + rx * math.cos(math.tau * i / steps), cy + ry * math.sin(math.tau * i / steps))
            for i in range(steps + 1)]


def arc_pts(box, start, end, steps=48):
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
    return [(cx + rx * math.cos(math.radians(start + (end - start) * i / steps)),
             cy + ry * math.sin(math.radians(start + (end - start) * i / steps)))
            for i in range(steps + 1)]


class Glyph:
    def __init__(self):
        self.mask = Image.new("L", (S, S), 0)
        self.d = ImageDraw.Draw(self.mask)

    def stroke(self, pts, w=54, amp=3.2):
        pts = jitter(pts, amp)
        self.d.line(pts, fill=255, width=w, joint="curve")
        r = w // 2
        for x, y in (pts[0], pts[-1]):
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=255)

    def line(self, a, b, w=54, amp=3.2):
        self.stroke([a, b], w, amp)

    def rect(self, box, w=48, radius=70, fill=None, amp=3.0):
        x0, y0, x1, y1 = box
        if fill is not None:
            self.d.rounded_rectangle(box, radius=radius, fill=fill)
        pts = []
        r = min(radius, (x1 - x0) // 2, (y1 - y0) // 2)
        pts += [(x0 + r, y0), (x1 - r, y0)]
        pts += arc_pts((x1 - 2 * r, y0, x1, y0 + 2 * r), -90, 0, 12)
        pts += [(x1, y0 + r), (x1, y1 - r)]
        pts += arc_pts((x1 - 2 * r, y1 - 2 * r, x1, y1), 0, 90, 12)
        pts += [(x1 - r, y1), (x0 + r, y1)]
        pts += arc_pts((x0, y1 - 2 * r, x0 + 2 * r, y1), 90, 180, 12)
        pts += [(x0, y1 - r), (x0, y0 + r)]
        pts += arc_pts((x0, y0, x0 + 2 * r, y0 + 2 * r), 180, 270, 12)
        self.stroke(pts, w, amp)

    def ellipse(self, box, w=48, fill=None, amp=2.6):
        if fill is not None:
            self.d.ellipse(box, fill=fill)
        self.stroke(ellipse_pts(box), w, amp)

    def arc(self, box, start, end, w=48, amp=2.6):
        self.stroke(arc_pts(box, start, end), w, amp)

    def poly(self, pts, w=0, fill=255, amp=2.4):
        if w:
            self.stroke(list(pts) + [pts[0]], w, amp)
        else:
            self.d.polygon(jitter(list(pts) + [pts[0]], amp)[:-1], fill=fill)

    def dot(self, x, y, r=28, fill=255):
        self.d.ellipse((x - r, y - r, x + r, y + r), fill=fill)

    def save(self, name):
        # 手绘笔压：叠加轻微位移的多层笔触
        acc = self.mask.copy()
        for dx, dy, alpha in ((3, -2, 90), (-2, 3, 80), (0, 0, 255)):
            shifted = Image.new("L", (S, S), 0)
            shifted.paste(self.mask, (dx, dy))
            if alpha < 255:
                shifted = shifted.point(lambda p, a=alpha: int(p * a / 255))
            acc = Image.fromarray(np.maximum(np.asarray(acc), np.asarray(shifted)))
        # 边缘细噪声，模拟纸张吸墨
        noise = Image.effect_noise((S, S), 26).filter(ImageFilter.GaussianBlur(0.6))
        n = np.asarray(noise, dtype=np.int16) - 128
        a = np.asarray(acc, dtype=np.int16)
        a = np.clip(a + (n // 6) * (a > 0), 0, 255).astype(np.uint8)
        arr = np.zeros((S, S, 4), dtype=np.uint8)
        arr[:, :, 0] = INK[0]
        arr[:, :, 1] = INK[1]
        arr[:, :, 2] = INK[2]
        arr[:, :, 3] = a
        Image.fromarray(arr, "RGBA").save(OUT / f"{name}.png")


def draw(name, kind):
    g = Glyph()
    if kind == "settings":
        g.ellipse((250, 250, 774, 774), 56)
        g.ellipse((410, 410, 614, 614), 50)
        for a in range(0, 360, 45):
            r = math.radians(a)
            g.line((512 + 262 * math.cos(r), 512 + 262 * math.sin(r)),
                   (512 + 342 * math.cos(r), 512 + 342 * math.sin(r)), 64)
    elif kind == "camera":
        g.rect((150, 300, 874, 800), 50, 90)
        g.rect((300, 218, 512, 340), 38, 45)
        g.ellipse((340, 358, 700, 718), 54)
        g.ellipse((432, 450, 608, 626), 34)
        g.dot(756, 386, 28)
    elif kind == "photos":
        g.rect((170, 180, 854, 844), 48, 70)
        g.ellipse((578, 258, 722, 402), 36)
        g.poly([(222, 736), (404, 480), (560, 640), (660, 520), (816, 736)])
        g.line((222, 772), (816, 772), 44)
    elif kind in ("browser", "compass"):
        g.ellipse((155, 155, 869, 869), 48)
        g.ellipse((208, 208, 816, 816), 20)
        g.poly([(612, 298), (574, 574), (300, 712), (446, 446)])
        g.dot(512, 512, 32)
    elif kind == "clock":
        g.ellipse((170, 170, 854, 854), 52)
        for a in range(0, 360, 30):
            r = math.radians(a)
            g.line((512 + 276 * math.sin(r), 512 - 276 * math.cos(r)),
                   (512 + 312 * math.sin(r), 512 - 312 * math.cos(r)), 22)
        g.line((512, 512), (512, 302), 46)
        g.line((512, 512), (682, 612), 46)
        g.dot(512, 512, 30)
    elif kind == "calendar":
        g.rect((190, 220, 834, 840), 48, 65)
        g.line((190, 392), (834, 392), 46)
        g.line((350, 152), (350, 292), 52)
        g.line((674, 152), (674, 292), 52)
        for y in (500, 640, 752):
            for x in (350, 512, 674):
                g.dot(x, y, 25)
    elif kind == "notepad":
        g.rect((235, 150, 735, 870), 46, 55)
        for y in (330, 450, 570):
            g.line((340, y), (630, y), 34)
        g.poly([(652, 772), (836, 480), (900, 526), (718, 816), (634, 850)])
    elif kind == "files":
        g.poly([(150, 280), (404, 280), (486, 356), (874, 356), (874, 806), (150, 806)], 48)
    elif kind == "email":
        g.rect((140, 250, 884, 774), 46, 60)
        g.line((172, 306), (512, 566), 48)
        g.line((852, 306), (512, 566), 48)
    elif kind == "mms":
        g.rect((140, 180, 884, 700), 50, 130)
        g.poly([(300, 676), (262, 862), (466, 700)], 44)
        g.line((292, 420), (732, 420), 42)
    elif kind == "phone":
        g.poly([(250, 155), (386, 176), (456, 356), (376, 450), (466, 566), (576, 650),
                (670, 570), (850, 650), (866, 786), (756, 876), (580, 850), (356, 706),
                (190, 480), (166, 300)])
    elif kind == "contacts":
        g.ellipse((350, 150, 674, 474), 0, fill=255)
        g.arc((205, 450, 819, 1030), 190, 350, 112)
    elif kind == "calculator":
        g.rect((210, 140, 814, 884), 48, 65)
        g.rect((300, 232, 724, 372), 28, 25)
        for y in (500, 680, 812):
            for x in (350, 512, 674):
                g.dot(x, y, 40)
    elif kind == "soundrecorder":
        g.rect((365, 130, 659, 610), 0, 155, fill=255)
        g.arc((245, 300, 779, 760), 0, 180, 52)
        g.line((512, 750), (512, 866), 50)
        g.line((356, 876), (668, 876), 50)
    elif kind == "remotecontroller":
        g.rect((315, 105, 709, 919), 46, 105)
        g.ellipse((420, 170, 604, 354), 34)
        for y in (466, 626):
            for x in (420, 604):
                g.dot(x, y, 40)
        g.line((420, 806), (604, 806), 36)
    elif kind in ("litegames", "gamecenter"):
        g.stroke([(300, 366), (250, 720), (346, 790), (450, 650), (574, 650),
                  (680, 790), (774, 720), (724, 366), (620, 286), (404, 286), (300, 366)], 58)
        g.line((346, 420), (346, 570), 42)
        g.line((272, 495), (420, 495), 42)
        g.dot(650, 430, 34)
        g.dot(710, 530, 34)
    elif kind == "wallet":
        g.rect((145, 265, 879, 795), 48, 70)
        g.line((206, 266), (706, 150), 46)
        g.line((706, 150), (796, 266), 46)
        g.rect((575, 440, 879, 660), 36, 55)
        g.dot(686, 550, 28)
    elif kind in ("vmall", "taobao"):
        g.rect((220, 330, 804, 870), 50, 70)
        g.arc((350, 160, 674, 500), 180, 360, 52)
        if kind == "taobao":
            g.arc((365, 490, 659, 745), 10, 170, 36)
    elif kind == "appgallery":
        g.rect((190, 180, 834, 844), 46, 110)
        g.line((512, 280), (512, 616), 60)
        g.stroke([(366, 486), (512, 636), (658, 486)], 60)
        g.line((330, 730), (694, 730), 52)
    elif kind == "thememanager":
        g.ellipse((155, 155, 869, 869), 56)
        for x, y in ((360, 350), (540, 305), (680, 420), (385, 585)):
            g.dot(x, y, 44)
        g.poly([(560, 840), (700, 420), (806, 466), (666, 886)])
    elif kind in ("himovie", "video"):
        g.rect((145, 235, 879, 789), 48, 100)
        g.poly([(420, 360), (420, 666), (700, 512)])
    elif kind in ("music", "qqmusic", "netease"):
        g.line((430, 690), (430, 255), 54)
        g.line((430, 255), (790, 180), 54)
        g.line((790, 180), (790, 596), 54)
        g.line((430, 346), (790, 272), 48)
        g.ellipse((235, 620, 486, 822), 0, fill=255)
        g.ellipse((595, 526, 846, 726), 0, fill=255)
    elif kind == "douyin":
        g.stroke([(540, 650), (540, 190), (760, 160), (760, 310), (600, 340)], 60)
        g.ellipse((330, 570, 600, 800), 0, fill=255)
    elif kind == "books":
        g.stroke([(150, 250), (390, 220), (512, 310), (634, 220), (874, 250),
                  (874, 805), (640, 780), (512, 860), (384, 780), (150, 805), (150, 250)], 48)
        g.line((512, 310), (512, 860), 42)
    elif kind == "health":
        g.poly([(512, 850), (190, 570), (155, 390), (235, 220), (400, 195), (512, 320),
                (624, 195), (789, 220), (869, 390), (834, 570)], 52)
    elif kind in ("meetime", "wechat", "qq"):
        if kind == "qq":
            g.ellipse((295, 160, 729, 625), 0, fill=255)
            g.ellipse((225, 480, 799, 820), 0, fill=255)
            g.poly([(245, 760), (145, 875), (385, 820)], 0, 255)
            g.poly([(779, 760), (879, 875), (639, 820)], 0, 255)
        else:
            g.rect((120, 180, 740, 640), 44, 125)
            g.poly([(250, 616), (218, 796), (406, 640)], 40)
            g.rect((385, 390, 904, 790), 40, 110)
            g.poly([(740, 766), (796, 896), (626, 786)], 40)
    elif kind == "ailife":
        g.stroke([(150, 480), (512, 180), (874, 480)], 58)
        g.stroke([(230, 440), (230, 850), (794, 850), (794, 440)], 54)
        g.arc((365, 470, 659, 765), 200, 340, 36)
        g.dot(512, 690, 28)
    elif kind == "myhuawei":
        g.ellipse((365, 160, 659, 454), 0, fill=255)
        g.arc((230, 420, 794, 965), 190, 350, 100)
    elif kind in ("clouddrive", "alipay"):
        if kind == "alipay":
            g.rect((190, 190, 834, 834), 52, 120)
            g.stroke([(310, 590), (450, 712), (740, 356)], 60)
        else:
            g.stroke([(280, 770), (210, 680), (230, 540), (340, 460), (370, 300),
                      (520, 230), (660, 300), (715, 425), (830, 490), (850, 640),
                      (750, 770), (280, 770)], 58)
    elif kind == "dataclone":
        g.rect((155, 215, 475, 820), 44, 55)
        g.rect((549, 215, 869, 820), 44, 55)
        g.stroke([(350, 120), (705, 120), (655, 70)], 38)
        g.stroke([(674, 900), (319, 900), (369, 950)], 38)
    elif kind == "tips":
        g.ellipse((250, 130, 774, 654), 52)
        g.stroke([(390, 660), (390, 790), (634, 790), (634, 660)], 50)
        g.line((405, 866), (619, 866), 44)
    elif kind in ("finddevice", "baidumap", "amap"):
        g.ellipse((245, 145, 779, 679), 52)
        g.poly([(290, 570), (512, 910), (734, 570)])
        if kind == "finddevice":
            g.ellipse((405, 305, 619, 519), 42)
        else:
            g.stroke([(370, 410), (512, 540), (656, 360)], 46)
    elif kind == "totemweather":
        g.ellipse((175, 145, 535, 505), 46)
        for x1, y1, x2, y2 in ((355, 80, 355, 20), (120, 190, 65, 145),
                               (130, 440, 65, 485), (555, 120, 600, 65)):
            g.line((x1, y1), (x2, y2), 32)
        g.stroke([(350, 820), (260, 715), (290, 550), (420, 490), (500, 360),
                  (670, 350), (770, 480), (875, 570), (870, 720), (760, 820), (350, 820)], 54)
    elif kind == "simtoolkits":
        g.poly([(245, 115), (650, 115), (825, 290), (825, 905), (245, 905)], 46)
        g.rect((385, 390, 685, 720), 30, 40)
        g.line((492, 390), (492, 720), 22)
        g.line((590, 390), (590, 720), 22)
        g.line((385, 556), (685, 556), 22)
    elif kind == "hiskytone":
        g.ellipse((155, 155, 869, 869), 46)
        g.arc((305, 155, 719, 869), 90, 270, 32)
        g.arc((305, 155, 719, 869), 270, 450, 32)
        g.line((175, 512), (849, 512), 32)
    elif kind == "jd":
        g.poly([(190, 340), (512, 170), (834, 340), (834, 740), (512, 900), (190, 740)], 46)
        g.stroke([(190, 340), (512, 520), (834, 340)], 38)
        g.line((512, 520), (512, 900), 38)
    elif kind == "bilibili":
        g.rect((140, 250, 884, 820), 50, 95)
        g.line((330, 130), (440, 250), 46)
        g.line((694, 130), (584, 250), 46)
        g.line((335, 442), (335, 566), 46)
        g.line((689, 442), (689, 566), 46)
        g.arc((350, 510, 674, 710), 10, 170, 32)
    elif kind == "xhs":
        g.rect((225, 135, 799, 889), 50, 65)
        g.line((350, 135), (350, 889), 38)
        g.poly([(575, 655), (425, 535), (435, 435), (510, 400), (575, 470),
                (640, 400), (715, 435), (725, 535)])
    elif kind == "weibo":
        g.ellipse((155, 300, 800, 830), 52)
        g.ellipse((325, 445, 625, 715), 42)
        g.dot(490, 580, 44)
        g.arc((560, 120, 900, 460), 200, 300, 42)
        g.arc((625, 55, 965, 395), 200, 300, 38)
    elif kind == "meituan":
        g.rect((170, 280, 854, 840), 48, 95)
        g.stroke([(245, 280), (330, 155), (694, 155), (779, 280)], 48)
        g.arc((330, 430, 694, 690), 0, 180, 42)
    elif kind == "didi":
        g.rect((185, 260, 839, 745), 50, 150)
        g.line((275, 745), (245, 866), 56)
        g.line((749, 745), (779, 866), 56)
        g.line((315, 332), (709, 332), 42)
        g.dot(340, 570, 44)
        g.dot(684, 570, 44)
    elif kind == "zhihu":
        g.rect((145, 180, 879, 760), 50, 100)
        g.poly([(350, 736), (300, 900), (520, 760)], 44)
        g.line((310, 390), (714, 390), 46)
        g.line((310, 552), (590, 552), 46)
    elif kind == "dingtalk":
        g.poly([(190, 250), (766, 150), (600, 420), (850, 400), (390, 870),
                (510, 566), (180, 590)])
    elif kind == "wps":
        g.rect((225, 115, 799, 909), 50, 55)
        g.line((385, 310), (650, 310), 40)
        g.stroke([(340, 690), (430, 490), (512, 680), (600, 490), (690, 690)], 50)
    else:
        g.ellipse((190, 190, 834, 834), 52)
        g.dot(512, 512, 96)
    g.save(name)


ITEMS = [
    ("settings", "设置", "com.huawei.hmos.settings", None, "settings", "A"),
    ("camera", "相机", "com.huawei.hmos.camera", None, "camera", "B"),
    ("photos", "图库", "com.huawei.hmos.photos", None, "photos", "B"),
    ("browser", "浏览器", "com.huawei.hmos.browser", None, "browser", "B"),
    ("clock", "时钟", "com.huawei.hmos.clock", None, "clock", "A"),
    ("calendar", "日历", "com.huawei.hmos.calendar", None, "calendar", "A"),
    ("notepad", "备忘录", "com.huawei.hmos.notepad", None, "notepad", "A"),
    ("files", "文件管理", "com.huawei.hmos.files", None, "files", "B"),
    ("email", "电子邮件", "com.huawei.hmos.email", None, "email", "A"),
    ("mms", "信息", "com.ohos.mms", None, "mms", "B"),
    ("phone", "电话", "com.ohos.contacts", None, "phone", "A"),
    ("contact_entry", "联系人", "com.ohos.contacts", "com.ohos.contacts.EntryAbility", "contacts", "A"),
    ("calculator", "计算器", "com.huawei.hmos.calculator", None, "calculator", "A"),
    ("soundrecorder", "录音机", "com.huawei.hmos.soundrecorder", None, "soundrecorder", "C"),
    ("remotecontroller", "智能遥控", "com.huawei.hmos.remotecontroller", None, "remotecontroller", "C"),
    ("litegames", "小游戏", "com.huawei.hmsapp.litegames", None, "litegames", "C"),
    ("wallet", "钱包", "com.huawei.hmos.wallet", None, "wallet", "B"),
    ("vmall", "华为商城", "com.huawei.hmos.vmall", None, "vmall", "B"),
    ("appgallery", "应用市场", "com.huawei.hmsapp.appgallery", None, "appgallery", "B"),
    ("thememanager", "主题", "com.huawei.hmsapp.thememanager", None, "thememanager", "B"),
    ("himovie", "华为视频", "com.huawei.hmsapp.himovie", None, "himovie", "B"),
    ("music", "音乐", "com.huawei.hmsapp.music", None, "music", "B"),
    ("books", "阅读", "com.huawei.hmsapp.books", None, "books", "B"),
    ("gamecenter", "游戏中心", "com.huawei.hmsapp.gamecenter", None, "gamecenter", "B"),
    ("health", "运动健康", "com.huawei.hmos.health", None, "health", "B"),
    ("meetime", "畅连", "com.huawei.hmos.meetime", None, "meetime", "B"),
    ("ailife", "智慧生活", "com.huawei.hmos.ailife", None, "ailife", "B"),
    ("myhuawei", "我的华为", "com.huawei.hmos.myhuawei", None, "myhuawei", "B"),
    ("clouddrive", "云空间", "com.huawei.hmos.clouddrive", None, "clouddrive", "A"),
    ("dataclone", "手机克隆", "com.huawei.hmos.dataclone", None, "dataclone", "A"),
    ("tips", "玩机技巧", "com.huawei.hmos.tips", None, "tips", "A"),
    ("finddevice", "查找设备", "com.huawei.hmos.finddevice", None, "finddevice", "A"),
    ("totemweather", "天气", "com.huawei.hmsapp.totemweather", None, "totemweather", "B"),
    ("compass", "指南针", "com.huawei.hmsapp.compass", None, "compass", "B"),
    ("simtoolkits", "SIM卡工具包", "com.huawei.hmos.simtoolkits", None, "simtoolkits", "B"),
    ("hiskytone", "天际通", "com.huawei.hmos.hiskytone", None, "hiskytone", "A"),
    ("wechat", "微信", "com.tencent.mm", None, "wechat", "B"),
    ("qq", "QQ", "com.tencent.mobileqq", None, "qq", "B"),
    ("alipay", "支付宝", "com.eg.android.AlipayGphone", None, "alipay", "B"),
    ("taobao", "淘宝", "com.taobao.taobao", None, "taobao", "B"),
    ("jd", "京东", "com.jingdong.app.mall", None, "jd", "B"),
    ("douyin", "抖音", "com.ss.android.ugc.aweme", None, "douyin", "B"),
    ("bilibili", "哔哩哔哩", "tv.danmaku.bili", None, "bilibili", "B"),
    ("xhs", "小红书", "com.xingin.xhs", None, "xhs", "B"),
    ("weibo", "微博", "com.sina.weibo", None, "weibo", "B"),
    ("netease", "网易云音乐", "com.netease.cloudmusic", None, "netease", "B"),
    ("qqmusic", "QQ音乐", "com.tencent.qqmusic", None, "qqmusic", "B"),
    ("baidumap", "百度地图", "com.baidu.BaiduMap", None, "baidumap", "B"),
    ("amap", "高德地图", "com.autonavi.minimap", None, "amap", "B"),
    ("meituan", "美团", "com.sankuai.meituan", None, "meituan", "B"),
    ("didi", "滴滴出行", "com.sdu.didi.psnger", None, "didi", "B"),
    ("zhihu", "知乎", "com.zhihu.android", None, "zhihu", "B"),
    ("dingtalk", "钉钉", "com.alibaba.android.rimet", None, "dingtalk", "B"),
    ("wps", "WPS Office", "cn.wps.moffice_eng", None, "wps", "A"),
]


def main():
    manifest = {
        "style": {
            "id": "diary-paper-v1",
            "route": "layered",
            "palette": {
                "background": PAPER,
                "primary": INK_HEX,
                "secondary": "#8A6A60",
                "accent": PINK_EDGE,
            },
            "glyph": {
                "kind": "line",
                "color": INK_HEX,
                "fill": 0.62,
                "line_ratio": 0.052,
                "line_max_cover": 0.62,
            },
            "background": {"kind": "solid", "color": PAPER},
            "negative": ["文字", "汉字", "字母", "数字", "标签", "水印", "深色底板", "霓虹"],
            "prompt": "手绘墨线符号，深棕色粗笔触，奶油纸片圆角底板",
        },
        "icons": [],
    }
    for name, label, bundle, entry, kind, cls in ITEMS:
        draw(name, kind)
        item = {
            "name": name,
            "label": label,
            "bundle": bundle,
            "desc": label + "的手绘墨线符号",
            "class": cls,
            "source": str(OUT / f"{name}.png"),
        }
        if entry:
            item["entry"] = entry
        manifest["icons"].append(item)

    (ROOT / "icons.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2),
                                     encoding="utf-8")
    groups = [[i["bundle"] + ("/" + i["entry"] if i.get("entry") else "")]
              for i in manifest["icons"]]
    (ROOT / "icon_groups.json").write_text(json.dumps(groups, ensure_ascii=False, indent=2),
                                           encoding="utf-8")
    print(f"Generated {len(ITEMS)} hand-drawn glyphs at {OUT}")


if __name__ == "__main__":
    main()
