from PIL import Image
import os
base = r"D:\down\主题生成物\S017-旅行回忆\project"
im = Image.open(os.path.join(base, r"lock\base\resources\lock_wallpaper_0.jpg")).convert("L")
w, h = im.size
scale = h / 1080.0
print("size", im.size, "scale", scale)
# clock: y=780, size=180, align center, x=540 -> half=180*2.2=396, cx=540
# box x: 540-396=144 .. 540+396=936 (virtual) -> img x 144*scale..936*scale ; y 780..(780+180*1.4=1032)
# date: y=1020, size=64 -> half=140.8, cx=540, box x 399.2..680.8 ; y 1020..(1020+64*1.4=1109.6)
def mean_box(x0v, y0v, x1v, y1v):
    box = (int(x0v*scale), int(y0v*scale), int(x1v*scale), int(y1v*scale))
    box = (max(0,box[0]), max(0,box[1]), min(w,box[2]), min(h,box[3]))
    region = im.crop(box).resize((24,24), Image.BILINEAR)
    row = list(region.getdata())
    return sum(row)/len(row), box
print("clock box mean", mean_box(144, 780, 936, 1032))
print("date box mean", mean_box(399.2, 1020, 680.8, 1109.6))
# scan brightness down the center column to find dark region for info group
for yv in range(600, 2600, 200):
    iy = int(yv*scale)
    row = list(im.crop((0, iy, w, iy+40)).resize((24,24)).getdata())
    print("center yv=", yv, "img y=", iy, "mean=", round(sum(row)/len(row),1))
