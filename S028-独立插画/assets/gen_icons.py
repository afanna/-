# -*- coding: utf-8 -*-
"""S028 独立插画·森林：生成 icons.json（每图标一幅小森林插画，整图路线）。"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

STYLE = {
    "id": "forest-illustration-v1",
    "route": "full",
    "palette": {
        "background": "#16301F",
        "primary": "#F3EBD6",
        "secondary": "#8FB27A",
        "accent": "#E8B85C",
        "highlight": "#CFE3B8",
        "surface": "#254734",
        "info": "#7FA3C0",
        "success": "#8FB27A",
        "porcelain": "#F3EBD6",
        "porcelain_dark": "#2F5741",
    },
    "glyph": {
        "kind": "illustration",
        "color": "#F3EBD6",
        "fill": 0.72,
        "line_ratio": 0.04,
        "line_max_cover": 0.8,
        "palette_tolerance": 90,
        "fill_tolerance": 0.3,
    },
    "background": {"kind": "solid", "color": "#16301F"},
    "negative": ["文字", "汉字", "字母", "数字", "logo", "水印", "边框", "照片写实"],
    "prompt": "扁平矢量绘本插画，森林小景",
}

COMMON = (
    "扁平矢量绘本插画风格，方形构图，手机应用图标。"
    "场景是一片小小的深绿森林：苔藓、蕨叶、树影与暖金色晨光，主体居中、占画面约七成，"
    "四周保留一圈森林小景但不抢主体，配色为深林绿、苔绿与暖金，柔和体积光，边缘干净。"
    "画面内不得出现任何文字、汉字、字母、数字、logo、水印、边框，不要照片写实感。"
)

# name, bundle, entry, 中文名, 主体描述
ICONS = [
    ("settings", "com.huawei.hmos.settings", "", "设置",
     "一个由苔藓与木纹构成的大齿轮，半埋在树根与蕨叶之间，齿牙清晰"),
    ("camera", "com.huawei.hmos.camera", "", "相机",
     "一台木质与苔藓拼成的老式相机，正面圆形镜头里映出一小片林间水洼与倒影"),
    ("photos", "com.huawei.hmos.photos", "", "图库",
     "三张叠放的木框小相片斜插在苔藓里，最上面一张露出森林小景"),
    ("browser", "com.huawei.hmos.browser", "", "浏览器",
     "一个木质地球仪立在林间空地，藤蔓缠绕赤道，叶片环绕"),
    ("clock", "com.huawei.hmos.clock", "", "时钟",
     "一截树桩的横截面是表盘，年轮清晰，两根细树枝做指针，苔藓镶边"),
    ("calendar", "com.huawei.hmos.calendar", "", "日历",
     "一块立在蕨叶间的木质挂牌，顶部有藤蔓挂环，牌面是浅色木纹格子，无字"),
    ("notepad", "com.huawei.hmos.notepad", "", "备忘录",
     "一本用树叶压成的薄笔记本摊开在苔石上，旁边一枝羽毛似的蕨叶当笔"),
    ("files", "com.huawei.hmos.files", "", "文件管理",
     "树洞里放着一只木质文件夹，夹着几片浅色叶子，洞口有苔藓边缘"),
    ("email", "com.huawei.hmos.email", "", "邮件",
     "一只由两片大叶子折成的信封，落在苔藓石上，缝隙透出暖金光"),
    ("mms", "com.ohos.mms", "", "信息",
     "一片卷曲的绿叶形成对话气泡的形状，气泡下方两朵小蘑菇"),
    ("contacts", "com.ohos.contacts", "", "电话",
     "一只木质老式电话听筒挂在低垂的树枝上，电话线绕成藤蔓"),
    ("contact_entry", "com.ohos.contacts", "com.ohos.contacts.EntryAbility", "联系人",
     "一个由叶片、苔藓与藤蔓拼成的圆形头像剪影，侧脸轮廓，无五官细节"),
    ("calculator", "com.huawei.hmos.calculator", "", "计算器",
     "一块木质计算器立在苔藓上，表面是整齐的方形小按键，无数字"),
    ("soundrecorder", "com.huawei.hmos.soundrecorder", "", "录音机",
     "一支立在林间的麦克风，麦头是圆润的苔绿色网罩，杆身缠着细藤"),
    ("remotecontroller", "com.huawei.hmos.remotecontroller", "", "遥控",
     "一片长条木片做成的遥控器斜插在苔藓中，上面有圆形按键与一个圆形凹槽"),
    ("litegames", "com.huawei.hmsapp.litegames", "", "小游戏",
     "一只由树皮与苔藓拼成的游戏手柄，握把圆润，中间两个圆形摇杆"),
    ("wallet", "com.huawei.hmos.wallet", "", "钱包",
     "一只树皮质感的对折钱夹半开，露出一枚发光的金色叶片硬币"),
    ("vmall", "com.huawei.hmos.vmall", "", "商城",
     "一只由藤条编织的森林小提篮，篮里露出几颗发光的小果子与叶片"),
    ("appgallery", "com.huawei.hmsapp.appgallery", "", "应用市场",
     "一个木质小展架，架上嵌着四枚浅色圆形小石片，像图标格子"),
    ("thememanager", "com.huawei.hmsapp.thememanager", "", "主题",
     "一只苔藓与花瓣拼成的调色盘，盘上几团森林色颜料，一支树枝画笔"),
    ("himovie", "com.huawei.hmsapp.himovie", "", "视频",
     "一台木质老式放映机，前方投出一小束光，光里是缩小的森林画面"),
    ("music", "com.huawei.hmsapp.music", "", "音乐",
     "一截树桩做成的小唱机，藤蔓上停着一只小鸟在鸣唱，音符般的叶芽飘起"),
    ("books", "com.huawei.hmsapp.books", "", "阅读",
     "一本由两片大叶子摊成的书，中间书脊是苔藓，页面上有浅色纹理"),
    ("gamecenter", "com.huawei.hmsapp.gamecenter", "", "游戏中心",
     "一座木质小奖杯立在苔藓台座上，杯口冒出几片星形的小叶子"),
    ("health", "com.huawei.hmos.health", "", "运动健康",
     "由细藤蔓盘成的心形，心形中央一颗柔和的绿色光点，周围蕨叶环绕"),
    ("meetime", "com.huawei.hmos.meetime", "", "畅连",
     "两朵由叶子做成的对话气泡在树枝间相对，气泡间一串发光小点"),
    ("ailife", "com.huawei.hmos.ailife", "", "智慧生活",
     "森林深处一间小木屋，窗口透出暖黄灯光，屋顶爬满苔藓与藤蔓"),
    ("myhuawei", "com.huawei.hmos.myhuawei", "", "我的华为",
     "一棵发光的小树苗从苔藓中长起，枝叶是半透明的浅绿，四周光斑"),
    ("clouddrive", "com.huawei.hmos.clouddrive", "", "云空间",
     "一朵由层叠叶片组成的云停在树梢，云下苔藓上一小片水洼映出云影"),
    ("dataclone", "com.huawei.hmos.dataclone", "", "手机克隆",
     "两块并排的圆润苔石，之间有一道发光弧线连接，弧线上几颗光点"),
    ("tips", "com.huawei.hmos.tips", "", "玩机技巧",
     "一朵发光的小蘑菇充当灯，菌盖半透明暖黄，菌柄周围有几只萤火虫"),
    ("finddevice", "com.huawei.hmos.finddevice", "", "查找设备",
     "一根木质定位针立在林间空地，针顶有圆环，脚下泛起一圈同心光晕"),
    ("totemweather", "com.huawei.hmsapp.totemweather", "", "天气",
     "一片叶形的云与一轮暖金小太阳在树冠上方，云下几丝细雨"),
    ("compass", "com.huawei.hmsapp.compass", "", "指南针",
     "一只嵌在树桩上的木质指南针，圆形表盘与一根尖细指针，无刻度数字"),
    ("simtoolkits", "com.huawei.hmos.simtoolkits", "", "SIM 工具",
     "一片叶形的芯片卡斜插在苔藓里，卡面有整齐的方形金属触点"),
    ("hiskytone", "com.huawei.hmos.hiskytone", "", "天际通",
     "层叠的远山剪影之上三道弧形信号波纹，山脚是深绿林线与雾气"),
]


def main():
    icons = []
    for name, bundle, entry, label, desc in ICONS:
        item = {
            "name": name,
            "bundle": bundle,
            "label": label,
            "desc": desc,
            "class": "full",
            "prompt": COMMON + "主体：" + desc + "。",
        }
        if entry:
            item["entry"] = entry
        icons.append(item)
    manifest = {"style": STYLE, "icons": icons}
    path = os.path.join(ROOT, "icons.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print("icons:", len(icons), "->", path)


if __name__ == "__main__":
    main()
