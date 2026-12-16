import random
from PIL import Image, ImageDraw
W, H = 1280, 640
BG, G, R, Y = "#F6F2E8", "#1F6F50", "#B5452B", "#D9A62E"
img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
rng = random.Random(13)
cols = [G, R, Y, "#E9E2D0", "#CFC6AE"]
# three reel strips, cells of different symbol colours, window highlighted
x0, cw, ch, gap = 150, 170, 66, 40
for r in range(3):
    x = x0 + r * (cw + gap)
    d.rounded_rectangle([x, 40, x + cw, H - 40], 26, fill="#EFE8D6", outline="#CFC6AE", width=3)
    for i in range(7):
        y = 60 + i * 76
        c = rng.choice(cols[:3]) if i == 3 or (i in (2, 4) and rng.random() < .6) else rng.choice(cols[3:])
        d.rounded_rectangle([x + 16, y, x + cw - 16, y + ch], 18, fill=c)
        if c in cols[:3]:
            d.ellipse([x + cw // 2 - 14, y + ch // 2 - 14, x + cw // 2 + 14, y + ch // 2 + 14], fill=BG)
# payline
d.rectangle([110, 313, 150 + 3 * cw + 2 * gap + 40, 329], fill=R)
# probability bars to the right
bx = 840
vals = [.92, .64, .41, .22, .11, .05]
for i, v in enumerate(vals):
    y = 70 + i * 90
    d.rounded_rectangle([bx, y, bx + 380, y + 48], 14, fill="#EFE8D6")
    d.rounded_rectangle([bx, y, bx + int(380 * v), y + 48], 14, fill=[G, G, Y, Y, R, R][i])
img.save("banner.webp", quality=90)
