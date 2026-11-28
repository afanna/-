from PIL import Image
import os
base = r"D:\down\主题生成物\S017-旅行回忆\project"
im = Image.open(os.path.join(base, r"lock\base\resources\lock_wallpaper_0.jpg")).convert("L")
w, h = im.size
scale = w / 1080.0  # gate uses width/screen_w for both x and y
print("size", im.size, "scale(width/1080)=", scale, "virtual height=", h/scale)
# scan by IMAGE y to find dark region (<70)
for iy in range(0, h, 120):
    row = list(im.crop((0, iy, w, iy+40)).resize((24,24)).getdata())
    print("img y=", iy, "virt y=", round(iy/scale,1), "mean=", round(sum(row)/len(row),1))
# gate boxes with scale=1.333: clock y 780..1032 -> img 1040..1376 ; date y 1020..1109.6 -> img 1360..1480
def mean_box_img(x0v, y0v, x1v, y1v):
    box = (int(x0v*scale), int(y0v*scale), int(x1v*scale), int(y1v*scale))
    box = (max(0,box[0]), max(0,box[1]), min(w,box[2]), min(h,box[3]))
    region = im.crop(box).resize((24,24), Image.BILINEAR)
    row = list(region.getdata())
    return sum(row)/len(row), box
print("CURRENT clock box mean", mean_box_img(144, 780, 936, 1032))
print("CURRENT date box mean", mean_box_img(399.2, 1020, 680.8, 1109.6))
# try moving clock/date down to virt y where img y dark (<70): find virt y with img y*scale in dark region
for yv in [1800, 1900, 2000, 2100, 2200, 2300]:
    print("try clock y=", yv, "img y=", int(yv*scale), "mean=", mean_box_img(144, yv, 936, yv+180*1.4)[0])
