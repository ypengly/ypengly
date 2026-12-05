#!/usr/bin/env python3
"""Pixel-art fox walking across a navy strip: jumps twice, says hello, leaves a star trail. Seamless loop."""
import random
from PIL import Image, ImageDraw, ImageFont

import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fox-walk.gif")
W, H = 960, 130
S = 4                      # sprite scale
GROUND = H - 16            # y of the feet
NAVY, SLATE, TEAL, CYAN, WHITE = (10, 14, 20), (47, 79, 111), (0, 136, 169), (126, 200, 227), (232, 244, 248)
ORANGE, DARK = (242, 154, 74), (10, 14, 20)

BODY = [
    "............O...O.",
    "...........OOO.OOO",
    "WW.........OOOOOOO",
    "OOO........OOOOKOO",
    "OOO........OOWWWWN",
    ".OOOOOOOOOOOWWWW..",
    "..OOOOOOOOOOWW....",
    "..OOOOOOOOOOOO....",
    "..OWWWWWWWWWWO....",
]
COL = {"O": ORANGE, "W": WHITE, "K": DARK, "N": DARK}
SW = len(BODY[0])
assert all(len(r) == SW for r in BODY), [len(r) for r in BODY]


def sprite(frame):
    """frame 0/1 = walk poses. Returns RGBA image (SW x 11 px, unscaled)."""
    im = Image.new("RGBA", (SW, 11), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(BODY):
        for x, ch in enumerate(row):
            if ch in COL:
                px[x, y] = COL[ch] + (255,)
    legs = [(3, 4), (6, 7), (9, 10), (12, 13)]       # back-left, back-right, front-left, front-right
    down = {0: (0, 3), 1: (1, 2)}[frame % 2]
    for i, (a, b) in enumerate(legs):
        for x in (a, b):
            px[x, 9] = ORANGE + (255,)
            if i in down:
                px[x, 10] = DARK + (255,)
    return im


SPRITES = [sprite(0).resize((SW * S, 11 * S), Image.NEAREST), sprite(1).resize((SW * S, 11 * S), Image.NEAREST)]
SPR_W, SPR_H = SPRITES[0].size

N = 64
STEP = (W + SPR_W) / N
JUMPS = [(24, 14), (46, 14)]       # (start frame, length)
BUBBLE = (6, 22)                    # frame range
rng_bg = random.Random(3)
BG_STARS = [(rng_bg.randrange(6, W - 6), rng_bg.randrange(6, GROUND - 50), rng_bg.randrange(0, 4)) for _ in range(34)]

try:
    FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 14)
except Exception:
    FONT = ImageFont.load_default(14)


def fox_pos(f):
    x = -SPR_W + f * STEP
    h = 0
    for s, ln in JUMPS:
        if s <= f < s + ln:
            t = (f - s + 0.5) / ln
            h = 4 * t * (1 - t) * 44
    return x, h


def draw_star(d, cx, cy, size, color):
    d.rectangle([cx - size, cy - 1, cx + size, cy], fill=color)
    d.rectangle([cx - 1, cy - size, cx, cy + size], fill=color)


def mix(c1, c2, t):
    return tuple(int(c1[i] * (1 - t) + c2[i] * t) for i in range(3))


def frame(f):
    im = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(im)
    # twinkling background stars
    for i, (x, y, ph) in enumerate(BG_STARS):
        on = ((f // 4) + ph + i) % 4
        c = [SLATE, CYAN, SLATE, WHITE][on]
        d.rectangle([x, y, x + 1, y + 1], fill=c)
    # ground: dashed line that scrolls against the walking direction
    off = (f * 8) % 24
    for x in range(-24, W, 24):
        d.rectangle([x - off + 24, GROUND + 2, x - off + 40, GROUND + 3], fill=SLATE)
    # star trail (looks back across the loop seam so it never pops)
    LIFE = 9
    for k in range(1, LIFE + 1):
        pf = (f - k) % N
        if pf % 2:
            continue
        px_, ph_ = fox_pos(pf)
        r = random.Random(pf * 17 + 5)
        sx = int(px_ + 6 + r.randrange(0, 14))
        sy = int(GROUND - ph_ - r.randrange(4, 34))
        if sx < -8 or sx > W + 8:
            continue
        t = k / LIFE
        col = mix(r.choice([CYAN, WHITE, TEAL]), NAVY, t * 0.9)
        draw_star(d, sx - int(k * 3), sy + (k // 3), max(1, int(3 * (1 - t)) + 1), col)
    # fox
    x, h = fox_pos(f)
    spr = SPRITES[(f // 2) % 2] if h == 0 else SPRITES[0]
    im.paste(spr, (int(x), int(GROUND - SPR_H - h) + 0), spr)
    # shadow
    sh_w = int(SPR_W * (0.8 - h / 160))
    d.rectangle([int(x) + 6, GROUND + 1, int(x) + 6 + sh_w, GROUND + 1], fill=SLATE)
    # speech bubble
    if BUBBLE[0] <= f <= BUBBLE[1]:
        text = "Hello, Developer!"
        tw = int(d.textlength(text, font=FONT))
        bw, bh = tw + 20, 26
        bx = max(6, int(x) + 22)
        by = max(4, int(GROUND - SPR_H - h) - bh - 12)
        bob = 2 if (f // 3) % 2 else 0
        by += bob
        d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=5, fill=WHITE, outline=CYAN, width=2)
        tx = bx + 28
        d.polygon([(tx, by + bh), (tx + 12, by + bh), (tx + 4, by + bh + 8)], fill=WHITE)
        d.line([(tx, by + bh - 1), (tx + 4, by + bh + 8), (tx + 12, by + bh - 1)], fill=CYAN, width=2)
        d.rectangle([tx + 1, by + bh - 1, tx + 11, by + bh + 1], fill=WHITE)
        d.text((bx + 10, by + 5), text, font=FONT, fill=NAVY)
    return im


frames = [frame(f) for f in range(N)]
# one shared palette => no flicker between frames
sheet = Image.new("RGB", (W, H * 8))
for i in range(8):
    sheet.paste(frames[i * 8], (0, i * H))
pal = sheet.quantize(colors=48, method=Image.MEDIANCUT, dither=Image.NONE)
q = [fr.quantize(palette=pal, dither=Image.NONE) for fr in frames]
q[0].save(OUT, save_all=True, append_images=q[1:], duration=75, loop=0, optimize=False, disposal=1)
import os
print("saved", OUT, os.path.getsize(OUT) // 1024, "KB,", N, "frames")
