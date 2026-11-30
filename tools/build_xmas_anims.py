"""Christmas countdown clips for the screen (December 2026).

    python3 tools/build_xmas_anims.py            # all four
    python3 tools/build_xmas_anims.py xmas_fire  # just one

Each clip leaves the bottom 7 rows (y 25-31) for the caption the firmware
draws live ("24 SLEEPS TO GO" ... "MERRY CHRISTMAS"). The .bin has that band
black; the preview GIFs have a sample caption baked in so they look as they
will on the wall. Writes anims/<name>.bin and anims/previews/<name>.gif.
"""
import math, os, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_event_anims as B  # noqa: E402
from build_event_anims import Canvas, lerp, scale, rnd, falling, text_w, W, H, TAU, FONT_3X5  # noqa: E402
from mp4_to_anim import build_anim_bytes  # noqa: E402

SCENE_H = 25                      # rows 0-24 are the picture
GOLD, RED, GREEN, WHITE = (255, 200, 60), (235, 40, 45), (40, 200, 90), (255, 255, 255)
LIGHTS = [(255, 50, 50), (255, 200, 40), (60, 220, 100), (70, 140, 255), (255, 90, 200)]


def band(c):
    c.rect(0, SCENE_H, W, H - SCENE_H, (0, 0, 0))


def caption(im, days):
    """What the firmware draws over the band, for the previews."""
    c = Canvas(); c.im = im; c.p = im.load()
    s = "MERRY CHRISTMAS" if days <= 0 else ("1 SLEEP TO GO" if days == 1 else f"{days} SLEEPS TO GO")
    x = (W - text_w(s, FONT_3X5)) // 2
    n = len(str(days)) if days > 0 else 0
    cx = x
    for i, ch in enumerate(s):
        col = RED if i < n else GOLD if days > 0 else (RED if i < 5 else GREEN)
        c.text(ch, cx, 26, col)
        cx += (len(FONT_3X5[ch][0]) if ch in FONT_3X5 else 3) + 1
    return im


def snow(c, f, N, n=12, salt=5, col=WHITE, loops=(1, 2)):
    for i, x, y in falling(n, f, N, salt=salt, loops=loops, sway=1.5):
        if y < SCENE_H:
            c.px(x, y * SCENE_H / H, col)


# --------------------------------------------------------------- fireplace
def xmas_fire(f, N):
    c = Canvas((46, 20, 16), (30, 12, 10))
    # window with snow, right
    c.rect(43, 4, 17, 15, (150, 110, 70))
    c.rect(44, 5, 15, 13, (6, 14, 50))
    for i in range(7):
        t = (rnd(i, 3) + (1 + i % 2) * f / N) % 1
        c.px(45 + rnd(i, 4) * 13, 5 + t * 12, (220, 230, 255))
    c.rect(44, 16, 15, 2, (225, 235, 255))                       # snow on the sill
    c.rect(51, 5, 1, 13, (150, 110, 70)); c.rect(44, 11, 15, 1, (150, 110, 70))
    # fireplace
    for y in range(6, 25):
        for x in range(6, 37):
            mortar = (y % 4 == 1) or ((x + (4 if (y // 4) % 2 else 0)) % 8 == 0)
            c.px(x, y, (95, 38, 30) if mortar else (150, 55, 40))
    c.rect(11, 10, 21, 15, (12, 4, 2))
    c.rect(4, 4, 35, 2, (215, 185, 135)); c.rect(4, 6, 35, 1, (150, 120, 80))   # mantel
    c.rect(13, 23, 17, 2, (90, 50, 25)); c.rect(15, 22, 13, 1, (120, 70, 35))    # logs
    for x in range(12, 31):                                                      # flames
        u = (x - 21) / 9.0
        h = 9 * (1 - u * u) * (0.72 + 0.2 * math.sin(TAU * (2 * f / N + x * 0.37))
                                + 0.12 * math.sin(TAU * (3 * f / N - x * 0.21)))
        for k in range(int(max(h, 0))):
            t = k / max(h, 1)
            col = lerp((255, 240, 150), (255, 150, 20), t * 1.6) if t < 0.6 else lerp((255, 150, 20), (200, 30, 10), (t - 0.6) * 2.5)
            c.px(x, 22 - k, col)
    for i in range(4):                                                           # sparks
        t = (rnd(i, 9) + f / N) % 1
        c.px(16 + rnd(i, 8) * 10 + 2 * math.sin(TAU * t), 14 - t * 5, scale((255, 200, 80), 1 - t))
    fl = 0.8 + 0.2 * math.sin(TAU * 4 * f / N)
    c.glow(21, 20, 16, (90, 40, 8), 0.55 * fl)
    for i, sx in enumerate((8, 20, 32)):                                          # stockings
        col = (RED, GREEN, RED)[i]
        c.rect(sx, 7, 3, 1, WHITE); c.rect(sx, 8, 3, 3, col); c.rect(sx + 1, 10, 3, 2, col)
    for i in range(9):                                                            # garland lights
        tw = 0.5 + 0.5 * math.sin(TAU * (2 * f / N + i / 5))
        c.px(5 + i * 4, 3, scale(LIGHTS[i % 5], 0.3 + 0.7 * tw))
    band(c)
    return c.im


# --------------------------------------------------------------- sleigh
DEER = ["..#.#..", "..###.#", "######.", ".####..", ".#..#.."]
SLEIGH = ["...R.....", "..RWR...#", "#.RRR..##", "########.", ".#....#.."]


def xmas_sleigh(f, N):
    c = Canvas((4, 8, 44), (16, 26, 80))
    for i in range(16):                                                           # stars
        tw = 0.5 + 0.5 * math.sin(TAU * ((1 + i % 3) * f / N + rnd(i, 2)))
        c.px(rnd(i, 0) * W, rnd(i, 1) * 15, scale((200, 215, 255), 0.25 + 0.75 * tw))
    c.glow(51, 6, 9, (70, 70, 40), 0.7)
    c.disc(51, 6, 4, (250, 240, 190)); c.px(50, 5, (215, 205, 160)); c.px(53, 7, (215, 205, 160))
    # sleigh and three reindeer, one pass per loop
    t = f / N
    x0 = -34 + t * (W + 40)
    y0 = 8 + 3 * math.sin(TAU * (t * 1.5 + 0.1))
    gallop = (f // 3) % 2
    sil, bright = (10, 10, 24), (70, 50, 40)
    for k in range(3):
        dx = x0 + 11 + k * 8; dy = y0 - k * 0.8 + (1 if (gallop + k) % 2 else 0)
        c.sprite(DEER, dx, dy, {"#": bright})
        c.px(dx - 1, dy + 3, (120, 100, 60)); c.px(dx - 2, dy + 3, (120, 100, 60))   # reins
    c.add(x0 + 34, y0 - 1.6 + 1, (255, 40, 30), 1.0); c.glow(x0 + 34, y0 - 0.6, 3, (120, 10, 10), 0.8)   # the red nose
    c.sprite(SLEIGH, x0, y0 + 1, {"#": (140, 30, 30), "R": (230, 40, 45), "W": (255, 225, 200)})
    for i in range(5):                                                            # sparkle trail
        c.px(x0 - 2 - i * 2, y0 + 4 + math.sin(i + f) * 1.2, scale(GOLD, 1 - i / 5))
    # rooftops
    roofs = [(0, 13, 20), (12, 9, 17), (20, 15, 21), (34, 11, 18), (44, 14, 20), (57, 8, 19)]
    for i, (rx, rw, top) in enumerate(roofs):
        for y in range(top, SCENE_H):
            for x in range(rx, min(rx + rw, W)):
                c.px(x, y, (14, 16, 34))
        for x in range(rx, min(rx + rw, W)):
            c.px(x, top, (225, 235, 255))
        wx, wy = rx + 2 + int(rnd(i, 6) * max(rw - 5, 1)), top + 2
        lit = math.sin(TAU * (f / N + rnd(i, 7))) > -0.6
        c.rect(wx, wy, 2, 2, (255, 200, 80) if lit else (60, 50, 30))
    c.rect(16, 14, 2, 3, (14, 16, 34)); c.px(16, 13, (225, 235, 255)); c.px(17, 13, (225, 235, 255))   # chimney
    for i in range(3):
        u = (rnd(i, 12) + f / N) % 1
        c.add(17 + 3 * u + math.sin(TAU * u), 12 - u * 6, (70, 75, 100), 1 - u)
    snow(c, f, N, n=9, salt=21, col=(170, 190, 235))
    band(c)
    return c.im


# --------------------------------------------------------------- snowman
PINE = [".....#.....", "....###....", "...#####...", "....###....", "...#####...", "..#######..", "...#####...",
        "..#######..", ".#########.", "..#######..", ".#########.", "###########", ".....#.....", ".....#....."]


def xmas_snowman(f, N):
    c = Canvas((40, 70, 130), (120, 150, 200))
    for x in range(W):                                                            # hills
        far = 17 + 2 * math.sin(x / 9.0 + 1)
        near = 21 + 1.5 * math.sin(x / 6.0)
        for y in range(int(far), SCENE_H):
            c.px(x, y, (190, 205, 235))
        for y in range(int(near), SCENE_H):
            c.px(x, y, (240, 245, 255))
    for px, py in ((44, 6), (54, 9)):                                             # pines
        for r, row in enumerate(PINE):
            for q, ch in enumerate(row):
                if ch == "#":
                    snowy = r in (0, 2, 5, 8, 11) and q % 2 == 0
                    c.px(px + q, py + r, (235, 245, 255) if snowy else ((60, 40, 20) if r > 11 else (20, 110, 60)))
    bob = math.sin(TAU * f / N)
    cx = 20
    c.disc(cx, 19, 5.2, (250, 252, 255)); c.disc(cx, 11.5, 3.6, (250, 252, 255))
    for y in range(15, 25):                                                       # shading
        c.px(cx + 5, y, (200, 215, 240))
    c.px(cx - 1, 11, (20, 20, 25)); c.px(cx + 2, 11, (20, 20, 25))               # eyes
    if (f % N) in range(N // 2, N // 2 + 3):
        c.px(cx + 2, 11, (250, 252, 255)); c.px(cx + 2, 12, (20, 20, 25))        # a wink
    c.px(cx + 1, 12, (255, 130, 20)); c.px(cx + 2, 12, (255, 130, 20)); c.px(cx + 3, 13, (255, 130, 20))  # carrot
    for i in range(3):
        c.px(cx - 1 + i, 14, (20, 20, 25) if i != 1 else (250, 252, 255))
    c.px(cx, 15, (20, 20, 25))
    c.rect(cx - 3, 7, 7, 1, (25, 25, 30)); c.rect(cx - 2, 4, 5, 3, (25, 25, 30)); c.rect(cx - 2, 6, 5, 1, RED)   # hat
    c.rect(cx - 3, 15, 7, 1, RED)                                                 # scarf
    flap = int(round(bob))
    c.px(cx + 3, 16, RED); c.px(cx + 4 + (1 if flap > 0 else 0), 17, RED); c.px(cx + 4 + flap, 18, RED)
    for b in (18, 21):
        c.px(cx, b, (20, 20, 25))
    wave = int(round(1.5 * math.sin(TAU * 2 * f / N)))                            # arms
    for i in range(5):
        c.px(cx - 5 - i, 17 - i // 2, (90, 55, 25))
        c.px(cx + 5 + i, 17 - i + (wave if i > 2 else 0) // 1 * (i - 2) // 2, (90, 55, 25))
    c.px(cx + 9, 12 + wave, (90, 55, 25)); c.px(cx + 10, 13 + wave, (90, 55, 25))
    snow(c, f, N, n=16, salt=44, loops=(1, 2, 1))
    band(c)
    return c.im


# --------------------------------------------------------------- baubles
def xmas_baubles(f, N):
    c = Canvas((4, 30, 22), (2, 14, 12))
    for x in range(W):                                                            # pine garland
        d = 3 + int(1.5 * math.sin(x / 3.1) + 1.2 * math.sin(x / 1.7 + 2))
        for y in range(0, d):
            c.px(x, y, (16, 110 - y * 12, 50) if (x + y) % 3 else (10, 70, 36))
    for i in range(13):
        tw = 0.5 + 0.5 * math.sin(TAU * (2 * f / N + i * 0.31))
        col = LIGHTS[(i + (f * 5 // N)) % 5]
        lx, ly = 2 + i * 5, 3 + (i % 2)
        c.px(lx, ly, scale(col, 0.35 + 0.65 * tw)); c.glow(lx, ly, 3, scale(col, 0.25), tw)
    specs = [(12, 12, 5.2, RED, 0.0), (32, 15, 6.2, GOLD, 0.33), (52, 11, 4.6, (60, 130, 255), 0.66)]
    for px, ln, r, col, ph in specs:
        a = 0.28 * math.sin(TAU * (f / N + ph))
        bx, by = px + math.sin(a) * ln, 3 + math.cos(a) * ln
        ex, ey = bx, by - r - 1                                                    # string, garland to cap
        steps = int(max(abs(ex - px), abs(ey - 3))) + 1
        for k in range(steps + 1):
            c.px(px + (ex - px) * k / steps, 3 + (ey - 3) * k / steps, (200, 200, 180))
        for y in range(int(by - r - 1), int(by + r + 2)):
            for x in range(int(bx - r - 1), int(bx + r + 2)):
                d2 = (x - bx) ** 2 + (y - by) ** 2
                if d2 <= r * r + 0.5 and y < SCENE_H:
                    sh = 1.0 - 0.45 * max(0.0, ((x - bx) + (y - by)) / (2 * r))
                    c.px(x, y, scale(col, sh))
        c.rect(int(round(bx)) - 1, int(round(by - r)) - 1, 2, 1, (220, 220, 200))  # cap
        c.px(bx - r * 0.4, by - r * 0.4, WHITE); c.px(bx - r * 0.4 + 1, by - r * 0.4, lerp(col, WHITE, 0.6))
        for x in range(int(bx - r), int(bx + r + 1)):                             # a stripe
            if (x - bx) ** 2 <= r * r - 1 and int(round(by + 1)) < SCENE_H:
                c.px(x, by + 1, lerp(col, WHITE, 0.75) if (x + f // 4) % 2 else lerp(col, (0, 0, 0), 0.2))
    for i in range(6):                                                            # glints
        tw = math.sin(TAU * (f / N + rnd(i, 70)))
        if tw > 0.85:
            c.px(4 + rnd(i, 71) * 56, 9 + rnd(i, 72) * 14, (255, 255, 220))
    band(c)
    return c.im



# =============================================================== bold set
# Round two (Jack, 30 Nov): big bold colour, big number in the middle. The clip
# is only the moving background; the firmware draws the number (FONT_BOLD_5X5
# at 4x) and the label live. big_caption() is the same drawing for previews.
from build_event_anims import FONT_BOLD_5X5  # noqa: E402

BIG = 4


def big_text(c, s, x, y, col, k=BIG, font=FONT_BOLD_5X5):
    for ch in s:
        g = font.get(ch)
        if not g:
            x += 3 * k; continue
        for r, row in enumerate(g):
            for q, pix in enumerate(row):
                if pix != " ":
                    c.rect(x + q * k, y + r * k, k, k, col)
        x += (len(g[0]) + 1) * k


def big_w(s, k=BIG, font=FONT_BOLD_5X5):
    return sum((len(font[ch][0]) + 1) * k for ch in s) - k


# Chunky digits drawn for this job, 6x9 cells shown at 2x (12x18 on the panel).
DIGITS = {
    "0": [".####.", "######", "##..##", "##..##", "##..##", "##..##", "##..##", "######", ".####."],
    "1": ["..##..", ".###..", "####..", "..##..", "..##..", "..##..", "..##..", "######", "######"],
    "2": [".####.", "######", "##..##", "....##", "...##.", "..##..", ".##...", "######", "######"],
    "3": [".####.", "######", "....##", "..###.", "..###.", "....##", "##..##", "######", ".####."],
    "4": ["...###", "..####", ".##.##", "##..##", "##..##", "######", "######", "....##", "....##"],
    "5": ["######", "######", "##....", "#####.", "######", "....##", "##..##", "######", ".####."],
    "6": [".####.", "######", "##....", "#####.", "######", "##..##", "##..##", "######", ".####."],
    "7": ["######", "######", "....##", "...##.", "...##.", "..##..", "..##..", ".##...", ".##..."],
    "8": [".####.", "######", "##..##", ".####.", ".####.", "##..##", "##..##", "######", ".####."],
    "9": [".####.", "######", "##..##", "##..##", "######", ".#####", "....##", "######", ".####."],
}


def digits(c, s, x, y, col, k=2):
    for ch in s:
        for r, row in enumerate(DIGITS[ch]):
            for q, pix in enumerate(row):
                if pix == "#":
                    c.rect(x + q * k, y + r * k, k, k, col)
        x += 6 * k + 3


def big_caption(im, days, fg, shadow, label):
    c = Canvas(); c.im = im; c.p = im.load()
    if days <= 0:
        for i, word in enumerate(("MERRY", "XMAS")):
            x = (W - big_w(word, 2)) // 2
            big_text(c, word, x + 1, 5 + i * 12 + 1, shadow, 2); big_text(c, word, x, 5 + i * 12, fg, 2)
        return im
    n = str(days)
    x = (W - (len(n) * 15 - 3)) // 2
    digits(c, n, x + 2, 3 + 2, shadow); digits(c, n, x, 3, fg)
    s = "SLEEP TO GO" if days == 1 else "SLEEPS TO GO"
    c.text(s, (W - text_w(s, FONT_3X5)) // 2, 24, label)
    return im


def bold_red(f, N):                      # flat red, slow snow
    c = Canvas((214, 20, 34))
    for i, x, y in falling(22, f, N, salt=81, loops=(1, 2, 1), sway=2.0):
        c.px(x, y, (255, 255, 255) if i % 3 else (255, 170, 175))
        if i % 5 == 0:
            c.px(x + 1, y, (255, 255, 255)); c.px(x, y + 1, (255, 255, 255)); c.px(x + 1, y + 1, (255, 255, 255))
    return c.im


def bold_green(f, N):                    # flat green inside a crawling candy-cane frame
    c = Canvas((0, 140, 62))
    off = f * 8 // N
    for x in range(W):
        for y in range(H):
            if x < 2 or x >= W - 2 or y < 2 or y >= H - 2:
                c.px(x, y, (235, 30, 40) if ((x + y + off) // 2) % 4 < 2 else (255, 255, 255))
    for i in range(10):
        tw = math.sin(TAU * (2 * f / N + rnd(i, 90)))
        if tw > 0.6:
            c.px(4 + rnd(i, 91) * 56, 4 + rnd(i, 92) * 24, (150, 255, 180))
    return c.im


def bold_gold(f, N):                     # flat gold, twinkling stars
    c = Canvas((255, 184, 0))
    for i in range(14):
        tw = 0.5 + 0.5 * math.sin(TAU * ((1 + i % 2) * f / N + rnd(i, 60)))
        x, y = int(2 + rnd(i, 61) * 60), int(2 + rnd(i, 62) * 28)
        col = lerp((255, 184, 0), (255, 255, 255), tw)
        c.px(x, y, col)
        if tw > 0.7:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                c.px(x + dx, y + dy, lerp((255, 184, 0), (255, 255, 255), (tw - 0.7) * 2.2))
    return c.im


def bold_blue(f, N):                     # flat blue, drifting diagonal sparkle bands and snow
    c = Canvas((18, 70, 230))
    for x in range(W):
        for y in range(H):
            if ((x - y + f * 16 // N) // 4) % 4 == 0:
                c.px(x, y, (30, 92, 245))
    for i, x, y in falling(16, f, N, salt=71, loops=(1, 2), sway=1.5):
        c.px(x, y, (255, 255, 255))
    return c.im


BOLD = {  # name: (fn, frames, palette size, number colour, shadow, label colour)
    "xmas_red":   (bold_red,   60, 16, (255, 255, 255), (120, 0, 12),  (255, 220, 120)),
    "xmas_green": (bold_green, 40, 16, (255, 214, 60),  (0, 70, 30),   (255, 255, 255)),
    "xmas_gold":  (bold_gold,  40, 16, (214, 20, 34),   (190, 120, 0), (120, 20, 20)),
    "xmas_blue":  (bold_blue,  40, 16, (255, 255, 255), (6, 26, 110),  (255, 214, 60)),
}


def build_bold(name, days=24):
    fn, n, colors, fg, sh, lab = BOLD[name]
    frames = [fn(f, n).convert("RGB") for f in range(n)]
    out = os.path.join(HERE, "..", "anims")
    os.makedirs(os.path.join(out, "previews"), exist_ok=True)
    data = build_anim_bytes(frames, colors, dither=False)
    open(os.path.join(out, name + ".bin"), "wb").write(data)
    big = [big_caption(fr.copy(), days, fg, sh, lab).resize((W * 10, H * 10), Image.Resampling.NEAREST) for fr in frames]
    big[0].save(os.path.join(out, "previews", name + ".gif"), save_all=True, append_images=big[1:], duration=100, loop=0)
    print(f"{name}: {n} frames ({n / 10:.1f}s), {len(data) / 1024:.0f} KB")


ANIMS = {"xmas_fire": (xmas_fire, 40, 48), "xmas_sleigh": (xmas_sleigh, 80, 32),
         "xmas_snowman": (xmas_snowman, 60, 32), "xmas_baubles": (xmas_baubles, 60, 48)}


def build(name, days=24):
    fn, n, colors = ANIMS[name]
    frames = [fn(f, n).convert("RGB") for f in range(n)]
    out = os.path.join(HERE, "..", "anims")
    os.makedirs(os.path.join(out, "previews"), exist_ok=True)
    data = build_anim_bytes(frames, colors, dither=False)
    open(os.path.join(out, name + ".bin"), "wb").write(data)
    big = [caption(fr.copy(), days).resize((W * 10, H * 10), Image.Resampling.NEAREST) for fr in frames]
    big[0].save(os.path.join(out, "previews", name + ".gif"), save_all=True, append_images=big[1:], duration=100, loop=0)
    print(f"{name}: {n} frames ({n / 10:.1f}s), {len(data) / 1024:.0f} KB")


if __name__ == "__main__":
    for name in (sys.argv[1:] or list(BOLD)):
        (build_bold if name in BOLD else build)(name)
