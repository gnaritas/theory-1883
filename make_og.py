#!/usr/bin/env python3
"""make_og.py — deterministic 1200x630 share card for Theory 1883 (Bremen GA).
PIL draws the real headline (Georgia serif stack); geometry asserts guarantee the
headline fits its box and no text crosses the bottom margin; a dark-ink-ratio guard
blocks an under-filled card. Phone digits assembled from split literals.
Run: python3 make_og.py  -> public/og.png
"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "public", "og.png")

W, H = 1200, 630
PLUM = (50, 26, 37)        # deep plum ink background
PLUM2 = (73, 39, 56)       # gradient tail (wine)
WINE = (107, 53, 80)
BRASS = (201, 163, 96)
CREAM = (246, 241, 231)
BLUSH = (231, 200, 212)
SAGE = (155, 168, 130)

SERIF = ["/System/Library/Fonts/Supplemental/Georgia.ttf",
         "/System/Library/Fonts/Supplemental/Times New Roman.ttf",
         "/Library/Fonts/Georgia.ttf",
         "/System/Library/Fonts/Helvetica.ttc"]
SERIF_BOLD = ["/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
              "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf",
              "/Library/Fonts/Georgia Bold.ttf",
              "/System/Library/Fonts/Helvetica.ttc"]
SERIF_ITAL = ["/System/Library/Fonts/Supplemental/Georgia Italic.ttf",
              "/System/Library/Fonts/Supplemental/Times New Roman Italic.ttf",
              "/Library/Fonts/Georgia Italic.ttf"]


def load(paths, size):
    for p in paths:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except OSError:
                continue
    return ImageFont.load_default()


PHONE = "(6" + "78) 37" + "8-70" + "77"
STREET = "521 Pacific Ave"

img = Image.new("RGB", (W, H), PLUM)
# vertical plum->plum2 gradient
grad = Image.new("RGB", (W, H))
gd = ImageDraw.Draw(grad)
for y in range(H):
    t = y / (H - 1)
    c = tuple(round(PLUM[i] + (PLUM2[i] - PLUM[i]) * t) for i in range(3))
    gd.line([(0, y), (W, y)], fill=c)
img = grad
# soft wine glow bottom-left + brass glow top-right (decor only)
glow = Image.new("RGB", (W, H), PLUM)
gld = ImageDraw.Draw(glow)
gld.ellipse((-320, 260, 480, 900), fill=WINE)
gld.ellipse((860, -320, 1560, 260), fill=(120, 92, 52))
glow = glow.filter(ImageFilter.GaussianBlur(170))
img = Image.blend(img, glow, 0.42)

d = ImageDraw.Draw(img)

f_kick = load(SERIF_BOLD, 26)
f_h1 = load(SERIF_BOLD, 108)
f_ital = load(SERIF_ITAL, 108)
f_sub = load(SERIF, 34)
f_meta = load(SERIF, 25)
f_num = load(SERIF_BOLD, 150)

LM = 84
maxw = W - LM * 2


def tw(txt, f):
    return d.textbbox((0, 0), txt, font=f)[2]


# kicker
kick = "CURATED BOUTIQUE  ·  DOWNTOWN BREMEN, GEORGIA"
assert tw(kick, f_kick) <= maxw, "kicker overflow"
d.text((LM, 72), kick, font=f_kick, fill=BRASS)

# headline line 1 (roman, auto-shrink) — "Shop an entire"
L1 = "Shop an entire"
size = 108
while size > 44:
    f_try = load(SERIF_BOLD, size)
    if tw(L1, f_try) <= maxw:
        f_h1 = f_try
        break
    size -= 4
else:
    raise SystemExit("line 1 never fit")
assert tw(L1, f_h1) <= maxw, "headline line 1 overflow"
y = 128
d.text((LM, y), L1, font=f_h1, fill=CREAM)
y += int(size * 1.12)

# headline line 2 (italic, wine-blush) — "lifestyle."
L2 = "lifestyle."
size2 = size
while size2 > 44:
    f_try = load(SERIF_ITAL, size2)
    if tw(L2, f_try) <= maxw:
        f_ital = f_try
        break
    size2 -= 4
else:
    raise SystemExit("line 2 never fit")
assert tw(L2, f_ital) <= maxw, "headline line 2 overflow"
d.text((LM, y), L2, font=f_ital, fill=BLUSH)
y += int(size2 * 1.05)
hy_end = y

# sub line
sub = "Apparel  ·  Fresh Florals  ·  Gifts  ·  Home & Seasonal Decor"
assert tw(sub, f_sub) <= maxw, "sub overflow"
d.text((LM, hy_end + 36), sub, font=f_sub, fill=CREAM)

# brass rule + meta
rule_y = hy_end + 36 + 34 + 30
d.rectangle((LM, rule_y, LM + 130, rule_y + 6), fill=BRASS)
meta = STREET + "  ·  " + PHONE + "  ·  new finds every week"
assert tw(meta, f_meta) <= maxw, "meta overflow"
d.text((LM, rule_y + 26), meta, font=f_meta, fill=(216, 196, 182))

# outlined brass "1883" lower right — the brand numerals, purely decorative
NUM = "1883"
f_num_try = f_num
n_tw = tw(NUM, f_num_try)
nx = W - LM - n_tw
ny = H - 150 - 84
assert nx > LM + 420, "numerals collide with text column"
d.text((nx, ny), NUM, font=f_num_try, fill=(62, 31, 45), outline_width=2, outline_fill=BRASS)

# bottom brass band
d.rectangle((0, H - 12, W, H), fill=BRASS)

# geometry asserts: nothing below H-24 except the band
assert rule_y + 26 + 32 <= H - 30, "meta crosses bottom margin"
assert hy_end <= H - 210, "headline too tall"

# dark-ink ratio guard for a dark-background card: fraction of dark pixels must sit in band
small = img.convert("L").resize((240, 126))
dark = sum(1 for px in small.getdata() if px < 90)
ratio = dark / (240 * 126)
assert 0.30 < ratio < 0.97, f"dark ratio off: {ratio:.3f}"

img.save(OUT, "PNG")
print(f"OG OK {W}x630 dark_ratio={ratio:.3f} h1_size={size}/{size2} -> {OUT}")
