import os
from PIL import Image, ImageDraw

OUT = r"D:\down\主题生成物\S001-极简主义"
W, H = 1440, 3120


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(top, bottom, height=H, width=W, stops=None):
    """垂直渐变；stops 为 [(t, rgb)] 时按分段插值。"""
    im = Image.new("RGB", (width, height))
    px = im.load()
    if stops is None:
        for y in range(height):
            c = lerp(top, bottom, y / (height - 1))
            for x in range(width):
                px[x, y] = c
    else:
        stops = sorted(stops)
        for y in range(height):
            t = y / (height - 1)
            for i in range(len(stops) - 1):
                t0, c0 = stops[i]
                t1, c1 = stops[i + 1]
                if t0 <= t <= t1:
                    local = 0 if t1 == t0 else (t - t0) / (t1 - t0)
                    c = lerp(c0, c1, local)
                    break
            else:
                c = stops[-1][1]
            for x in range(width):
                px[x, y] = c
    return im


def add_film_grain(im, amount=2):
    """极轻微抖动，防止大块渐变在 OLED 上出现色带（不产生可见纹理）。"""
    px = im.load()
    w, h = im.size
    seq = [(i * 1103515245 + 12345) & 0xFF for i in range(4096)]
    k = 0
    for y in range(h):
        for x in range(w):
            n = (seq[k & 4095] % (amount * 2 + 1)) - amount
            k += 1
            r, g, b = px[x, y]
            px[x, y] = (max(0, min(255, r + n)), max(0, min(255, g + n)), max(0, min(255, b + n)))
    return im


# 锁屏：冷灰，自上而下略微变暗
lock = vgrad(None, None, stops=[
    (0.00, (232, 234, 236)),
    (0.35, (226, 229, 232)),
    (0.72, (214, 217, 221)),
    (1.00, (205, 209, 214)),
])
lock = add_film_grain(lock, 2)

# 桌面：更浅更均匀
home = vgrad(None, None, stops=[
    (0.00, (238, 240, 242)),
    (0.50, (234, 236, 239)),
    (1.00, (226, 229, 233)),
])
home = add_film_grain(home, 2)


def save(im, rel, quality=95):
    p = os.path.join(OUT, rel.replace("/", os.sep))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    im.save(p, quality=quality)
    print(p, im.size, os.path.getsize(p))


save(lock, "lock/base/resources/lock_wallpaper_0.jpg")
save(lock, "lock/base/resources/unlock_wallpaper_0.jpg")
save(lock, "preview/base/cover.jpg")
save(home, "home/base/resources/home_wallpaper_0.jpg")
