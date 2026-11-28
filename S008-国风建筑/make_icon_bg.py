import glob, os
from PIL import Image, ImageDraw

BASE = r"D:\down\主题生成物\S008-国风建筑"
SIZE = 256
TOP = (172, 50, 42)     # 上亮宫墙红 #AC322A
BOT = (110, 22, 19)     # 下深宫墙红 #6E1613
RADIUS = int(SIZE * 0.22)

grad = Image.new("RGB", (SIZE, SIZE))
d = ImageDraw.Draw(grad)
for y in range(SIZE):
    t = y / (SIZE - 1)
    d.line([(0, y), (SIZE, y)], fill=tuple(int(TOP[i] + (BOT[i] - TOP[i]) * t) for i in range(3)))

mask = Image.new("L", (SIZE, SIZE), 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, SIZE - 1, SIZE - 1], radius=RADIUS, fill=255)

bg = grad.convert("RGBA")
bg.putalpha(mask)
bg.save(os.path.join(BASE, "icons", "_shared_bg.png"))

targets = glob.glob(os.path.join(BASE, "icons", "*", "background.png"))
for p in targets:
    bg.save(p)
print("replaced", len(targets), "backgrounds + _shared_bg.png")
