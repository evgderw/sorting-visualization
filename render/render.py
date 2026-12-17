#!/usr/bin/env python3
"""Роль 1: отрисовка. По логу операций из sorts строит стопку кадров PNG.

python3 render.py LOG "Title" OUT_DIR START_FRAME [--frames 480] [--size 1280x720]
Печатает число созданных кадров. Рядом с кадрами пишет OUT_DIR/tones.txt:
для каждого кадра "номер_кадра частота" (частота по значению подсвеченного элемента).
"""
import argparse, colorsys, math, os
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("log"); ap.add_argument("title"); ap.add_argument("out")
ap.add_argument("start", type=int)
ap.add_argument("--frames", type=int, default=480, help="бюджет кадров на саму сортировку")
ap.add_argument("--size", default="1280x720")
args = ap.parse_args()
W, H = map(int, args.size.split("x"))
os.makedirs(args.out, exist_ok=True)

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
big, small = ImageFont.truetype(FONT, 56), ImageFont.truetype(FONT, 26)
BG = (16, 16, 24)

# ---- читаем лог
ops, a = [], []
for line in open(args.log):
    p = line.split()
    if p[0] == "init":
        a = list(map(int, p[1:]))
    elif p[0] in "csw":
        ops.append((p[0], int(p[1]), int(p[2])))
n = len(a)
colors = [tuple(int(255 * c) for c in colorsys.hsv_to_rgb(v / (n + 1) * 0.8, 0.75, 0.95)) for v in range(n + 1)]

frame = args.start
tones = open(os.path.join(args.out, "tones.txt"), "a")


def freq(v):
    return 220 * 2 ** (2.5 * v / n)          # 220 Гц .. ~1240 Гц


def draw(arr, hl=(), hl_color=(255, 255, 255), done=0, cmp_=0, sw=0, tone=0):
    global frame
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    top, bottom = 110, H - 30
    bw = (W - 40) / n
    for i, v in enumerate(arr):
        x0 = 20 + i * bw
        h = (bottom - top) * v / n
        c = colors[v]
        if i < done: c = (60, 220, 90)
        if i in hl: c = hl_color
        d.rectangle([x0 + 1, bottom - h, x0 + bw - 1, bottom], fill=c)
    d.text((20, 20), args.title, font=small, fill=(240, 240, 240))
    d.text((20, 58), f"comparisons: {cmp_}   swaps/writes: {sw}   n = {n}", font=small, fill=(150, 150, 170))
    img.save(os.path.join(args.out, f"frame_{frame:06d}.png"), compress_level=1)
    tones.write(f"{frame} {tone:.1f}\n")
    frame += 1


# ---- титульные кадры
for k in range(45):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    tw = d.textlength(args.title, font=big)
    d.text(((W - tw) / 2, H / 2 - 40), args.title, font=big, fill=(240, 240, 240))
    img.save(os.path.join(args.out, f"frame_{frame:06d}.png"), compress_level=1)
    tones.write(f"{frame} 0\n"); frame += 1

# ---- сама сортировка
per = max(1, math.ceil(len(ops) / args.frames))
cmp_ = sw = 0
for k in range(0, len(ops), per):
    hl, col, tone = set(), (255, 255, 255), 0
    for op, i, j in ops[k:k + per]:
        if op == "c":
            cmp_ += 1; hl = {i, j}; col = (255, 255, 255); tone = freq(a[i])
        elif op == "s":
            sw += 1; a[i], a[j] = a[j], a[i]; hl = {i, j}; col = (255, 60, 60); tone = freq(a[i])
        else:
            sw += 1; a[i] = j; hl = {i}; col = (255, 60, 60); tone = freq(j)
    draw(a, hl, col, 0, cmp_, sw, tone)

# ---- финальный проход "проверки"
step = max(1, n // 40)
for k in range(0, n + step, step):
    draw(a, {min(k, n - 1)}, (255, 255, 255), k, cmp_, sw, freq(a[min(k, n - 1)]))
for k in range(20):
    draw(a, (), done=n, cmp_=cmp_, sw=sw)
print(frame - args.start)
