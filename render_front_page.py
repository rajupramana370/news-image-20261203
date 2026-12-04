#!/usr/bin/env python3
"""Render the news-image-20261203 entry: a one-page newspaper front page that
sums up Thursday 3 December 2026 in a single 1024x1024 picture.

Drawn entirely with Pillow primitives (no photos, no network, no fonts beyond
the system Liberation/DejaVu set), so the output is deterministic: two runs
produce identical bytes.
"""
import math
import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 242, 231)
INK = (22, 21, 19)
RED = (168, 35, 26)
BLUE = (23, 69, 110)
GOLD = (214, 164, 32)
TEAL = (31, 110, 110)
GREY = (90, 86, 78)
SKY = (198, 222, 236)
SMOKE = (120, 118, 112)

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_REG = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_IT = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        cur = ""
        for w in words:
            trial = (cur + " " + w).strip()
            if draw.textlength(trial, font=fnt) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


def para(draw, xy, text, fnt, max_w, fill=INK, leading=None):
    x, y = xy
    lines = wrap(draw, text, fnt, max_w)
    lh = leading or int(fnt.size * 1.28)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def rule(draw, x0, x1, y, fill=INK, width=2):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)
M = 36  # margin
R = W - M

# ---------- masthead ----------
rule(d, M, R, 30, width=3)
d.text((W // 2, 44), "THE WORLD IN ONE DAY", font=font(SERIF, 58),
       fill=INK, anchor="ma")
d.text((W // 2, 112), "THURSDAY  •  3 DECEMBER 2026  •  THE DAY IN ONE PICTURE",
       font=font(SANS_B, 17), fill=RED, anchor="ma")
rule(d, M, R, 142, width=2)
rule(d, M, R, 147, width=1)

# ---------- lead story: Kyiv ----------
y = 164
d.text((M, y), "KYIV  •  UKRAINE", font=font(SANS_B, 20), fill=RED)
y += 30
y = para(d, (M, y), "KYIV MALL HIT", font(SERIF, 66), 500, leading=70)
y += 8
y = para(d, (M, y),
         "A Russian strike on a shopping centre in Kyiv's Obolon district "
         "kills at least four. At least 24 are killed across Ukraine that "
         "day, and the German embassy building in Kyiv is damaged.",
         font(SERIF_REG, 24), 500, leading=30)
y += 10
d.text((M, y), "KYIV  •  AT LEAST 24 KILLED ACROSS UKRAINE",
       font=font(SANS_B, 14), fill=GREY)

# lead illustration: Kyiv skyline with smoke (x 590..988, y 164..470)
ix0, iy0, ix1, iy1 = 590, 164, 988, 470
d.rectangle([ix0, iy0, ix1, iy1], fill=SKY, outline=INK, width=2)
# pale sun
d.ellipse([ix0 + 296, iy0 + 18, ix0 + 356, iy0 + 78], fill=(244, 226, 160),
          outline=INK, width=2)
# skyline silhouettes
skyline = [(0, 190), (46, 150), (92, 210), (150, 120), (196, 180),
           (244, 140), (292, 200), (340, 160)]
base = iy1 - 46
for off, top in skyline:
    d.rectangle([ix0 + off, iy0 + top, ix0 + off + 44, base],
                fill=(52, 68, 88), outline=INK, width=2)
# windows
for off, top in skyline:
    for wy in range(iy0 + top + 12, base - 10, 22):
        d.rectangle([ix0 + off + 8, wy, ix0 + off + 16, wy + 10],
                    fill=(247, 203, 40))
        d.rectangle([ix0 + off + 28, wy, ix0 + off + 36, wy + 10],
                    fill=(247, 203, 40))
# ground
d.rectangle([ix0, base, ix1, iy1], fill=(96, 92, 84), outline=INK, width=2)
# smoke puffs rising from two buildings, sitting on their rooftops
for sx, sy, sr in ((ix0 + 172, iy0 + 104, 28), (ix0 + 266, iy0 + 124, 22)):
    d.ellipse([sx - sr, sy - sr * 0.7, sx + sr, sy + sr * 0.7],
              fill=SMOKE, outline=INK, width=2)
    d.ellipse([sx - sr // 2, sy - sr - 8, sx + sr // 2, sy - sr // 4],
              fill=(150, 147, 140), outline=INK, width=2)
# red blast star over the struck building
cx, cy = ix0 + 170, iy0 + 150
for ang in range(0, 360, 45):
    a = math.radians(ang)
    d.line([(cx, cy),
            (cx + int(26 * math.cos(a)), cy + int(26 * math.sin(a)))],
           fill=RED, width=5)
d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED, outline=INK, width=2)
d.text(((ix0 + ix1) // 2, iy1 - 34), "KYIV'S OBOLON DISTRICT",
       font=font(SANS_B, 15), fill=INK, anchor="ma")

rule(d, M, R, 500, width=2)

# ---------- middle row: NATO / Hormuz ----------
my = 520
col_w = (R - M - 24) // 2

# --- left: NATO split ---
lx = M
d.text((lx, my), "BRUSSELS  •  NATO", font=font(SANS_B, 19), fill=RED)
d.text((lx, my + 26), "NATO SPLIT", font=font(SERIF, 38), fill=INK)
px0, py0, px1, py1 = lx, my + 70, lx + col_w, my + 158
d.rectangle([px0, py0, px1, py1], fill=(233, 224, 200), outline=INK, width=2)
# blue disc with a ring of stars, cracked down the middle
ccx, ccy, cr = px0 + col_w // 2, py0 + 40, 40
d.ellipse([ccx - cr, ccy - cr, ccx + cr, ccy + cr], fill=BLUE, outline=INK, width=2)
for k in range(12):
    a = math.radians(k * 30)
    sx = ccx + int((cr - 12) * math.cos(a))
    sy = ccy + int((cr - 12) * math.sin(a))
    d.ellipse([sx - 4, sy - 4, sx + 4, sy + 4], fill=(255, 255, 255))
# jagged red crack
crack = [(ccx - 4, py0 + 2), (ccx + 8, py0 + 22), (ccx - 8, py0 + 40),
         (ccx + 8, py0 + 58), (ccx - 4, py0 + 78)]
d.line(crack, fill=RED, width=5, joint="curve")
# diverging arrows below the disc
d.line([(ccx - 60, py1 - 8), (ccx - 130, py1 - 8)], fill=BLUE, width=4)
d.polygon([(ccx - 130, py1 - 16), (ccx - 130, py1), (ccx - 146, py1 - 8)],
          fill=BLUE)
d.line([(ccx + 60, py1 - 8), (ccx + 130, py1 - 8)], fill=RED, width=4)
d.polygon([(ccx + 130, py1 - 16), (ccx + 130, py1), (ccx + 146, py1 - 8)],
          fill=RED)
para(d, (lx, my + 168),
     "Foreign ministers in Brussels fail to agree on intercepting Russian "
     "missiles over Ukraine. Secretary of State Marco Rubio warns the war "
     "could spread to other countries.",
     font(SERIF_REG, 20), col_w, leading=25)

# --- right: Hormuz mine ---
rx = M + col_w + 24
d.text((rx, my), "STRAIT OF HORMUZ  •  ENERGY", font=font(SANS_B, 19), fill=RED)
d.text((rx, my + 26), "MINE IN THE STRAIT", font=font(SERIF, 38), fill=INK)
qx0, qy0, qx1, qy1 = rx, my + 70, rx + col_w, my + 158
d.rectangle([qx0, qy0, qx1, qy1], fill=SKY, outline=INK, width=2)
# waves
for yy in (qy1 - 26, qy1 - 12):
    d.arc([qx0 - 20, yy - 14, qx0 + 120, yy + 14], 180, 360, fill=BLUE, width=3)
    d.arc([qx0 + 130, yy - 14, qx0 + 300, yy + 14], 180, 360, fill=BLUE, width=3)
    d.arc([qx0 + 310, yy - 14, qx0 + 440, yy + 14], 180, 360, fill=BLUE, width=3)
# tanker hull, containers and bridge
d.rectangle([qx0 + 30, qy1 - 48, qx0 + 330, qy1 - 22], fill=(30, 30, 34),
            outline=INK, width=2)
d.rectangle([qx0 + 46, qy1 - 70, qx0 + 96, qy1 - 48], fill=(198, 60, 44),
            outline=INK, width=2)
d.rectangle([qx0 + 102, qy1 - 70, qx0 + 152, qy1 - 48], fill=GOLD,
            outline=INK, width=2)
d.rectangle([qx0 + 158, qy1 - 70, qx0 + 208, qy1 - 48], fill=TEAL,
            outline=INK, width=2)
d.rectangle([qx0 + 296, qy1 - 76, qx0 + 330, qy1 - 48], fill=(240, 240, 235),
            outline=INK, width=2)
# fire burst above the bridge, kept inside the panel
fx, fy = qx0 + 313, qy1 - 72
for ang in range(0, 360, 45):
    a = math.radians(ang)
    d.line([(fx, fy),
            (fx + int(14 * math.cos(a)), fy + int(14 * math.sin(a)))],
           fill=(226, 96, 26), width=6)
d.ellipse([fx - 7, fy - 7, fx + 7, fy + 7], fill=(226, 96, 26), outline=INK, width=2)
# spiked sea mine
mx, myy, mr = qx0 + 400, qy1 - 36, 13
for ang in range(0, 360, 30):
    a = math.radians(ang)
    d.line([(mx + int(mr * 0.7 * math.cos(a)), myy + int(mr * 0.7 * math.sin(a))),
            (mx + int((mr + 10) * math.cos(a)), myy + int((mr + 10) * math.sin(a)))],
           fill=INK, width=3)
d.ellipse([mx - mr, myy - mr, mx + mr, myy + mr], fill=INK)
para(d, (rx, my + 168),
     "An oil tanker explodes and catches fire after hitting a sea mine "
     "while leaving the Strait of Hormuz, as US–Iran tensions run at their "
     "highest since the summer.",
     font(SERIF_REG, 20), col_w, leading=25)

rule(d, M, R, 764, width=2)

# ---------- bottom row: Gaza / Markets / Science ----------
by = 778
d.text((M, by), "THE REST OF THE DAY", font=font(SANS_B, 19), fill=RED)
by += 32
bw = (R - M - 2 * 18) // 3
briefs = [
    ("GAZA", "GAZA FORCE READY",
     "A multinational force prepares to send up to 500 troops to Rafah "
     "within 60 days. Winter rain floods or damages more than 20,000 "
     "tents."),
    ("MARKETS", "BITCOIN SINKS",
     "Bitcoin falls to a two-year low. Big tech firms back an NSA call to "
     "upgrade encryption."),
    ("SCIENCE", "SPACE FIRSTS",
     "Bennu samples reveal the first natural phosphoesters; Voyager 1 "
     "loses contact as it reaches one light-day from Earth."),
]
for i, (kicker, head, text) in enumerate(briefs):
    bx = M + i * (bw + 18)
    d.rectangle([bx, by, bx + 12, by + 12], fill=RED)
    d.text((bx + 20, by - 3), kicker, font=font(SANS_B, 16), fill=INK)
    y2 = para(d, (bx, by + 22), head, font(SERIF, 27), bw, leading=30)
    para(d, (bx, y2 + 4), text, font(SERIF_REG, 17), bw, leading=21)
    if i < 2:
        d.line([(bx + bw + 9, by), (bx + bw + 9, by + 128)], fill=GREY, width=1)

rule(d, M, R, 950, width=1)
para(d, (M, 958),
     "Also: Bad Bunny tops Spotify Wrapped for a record fifth time  •  "
     "Norway's governing party removes Nobel Peace Prize chair Jørgen "
     "Watne Frydnes  •  Denmark and France sign a nuclear-deterrence pact",
     font(SERIF_IT, 14), R - M, leading=18)

img.save("entry.png", optimize=True)
print("saved entry.png", img.size)
