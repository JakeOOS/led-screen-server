"""Christmas calendar clips for the VOXEL screen: one per thing in Jack's diary.

    python3 tools/build_calendar_anims.py            # all of them
    python3 tools/build_calendar_anims.py cal_rent   # just one

Each clip is a flat bold colour with a small animated icon on the left and the
title on the right. Rows 24-31 are a darker strip left empty: the firmware
writes "IN 3 DAYS" / "TOMORROW" / "TODAY" there live. The preview GIFs bake in
a sample line so they look as they will on the wall.
Writes anims/<name>.bin and anims/previews/<name>.gif.
"""
import math, os, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_event_anims import Canvas, lerp, scale, rnd, text_w, W, H, TAU, FONT_3X5, FONT_BOLD_5X5  # noqa: E402
from mp4_to_anim import build_anim_bytes  # noqa: E402

# The screen's bold N reads as a K at this size, so titles use their own.
FONT_BOLD_5X5 = dict(FONT_BOLD_5X5)
FONT_BOLD_5X5["N"] = ["##  #", "### #", "#####", "# ###", "#  ##"]
FONT_BOLD_5X5["&"] = [" ##  ", "#  # ", " ## #", "#  # ", " ## #"]

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
STRIP_Y = 24
N = 20            # frames per clip (2 s loop) - keeps each file around 40 KB


def base(bg, strip=None):
    c = Canvas(bg)
    c.rect(0, STRIP_Y, W, H - STRIP_Y, strip or scale(bg, 0.45))
    return c


def title(c, lines, col, shadow=None, x0=27, x1=63):
    """Lines centred in the right-hand panel; bold if it fits, small if not."""
    fonts = []
    for s in lines:
        f = FONT_BOLD_5X5 if all(ch in FONT_BOLD_5X5 for ch in s) and text_w(s, FONT_BOLD_5X5) <= x1 - x0 else FONT_3X5
        fonts.append(f)
    total = len(lines) * 5 + (len(lines) - 1) * 3
    y = (STRIP_Y - total) // 2
    for s, f in zip(lines, fonts):
        x = x0 + (x1 - x0 + 1 - text_w(s, f)) // 2
        if shadow and f is FONT_BOLD_5X5:
            c.text(s, x + 1, y + 1, shadow, font=f)
        c.text(s, x, y, col, font=f)
        y += 8


def line(c, x0, y0, x1, y1, col):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) or 1
    for i in range(n + 1):
        c.px(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, col)


# --- 3 Dec: Telegraph Christmas drinks ---------------------------------
def cal_drinks(f):
    c = base((130, 30, 190))
    amber, foam, glass = (255, 176, 20), (255, 250, 235), (225, 215, 255)
    tilt = 1 if (f // 5) % 2 == 0 else 0            # two pints clinking
    for side in (0, 1):
        gx = 3 + tilt if side == 0 else 15 - tilt
        gy = 6
        c.rect(gx, gy + 2, 8, 13, amber)
        c.rect(gx, gy, 8, 3, foam)
        c.px(gx - 1 + side * 9, gy + 1, foam)
        c.rect(gx, gy + 15, 8, 1, glass)
        hx = gx - 2 if side == 0 else gx + 8          # handle
        c.rect(hx, gy + 5, 2, 1, glass); c.rect(hx, gy + 11, 2, 1, glass)
        c.rect(hx if side == 0 else hx + 1, gy + 5, 1, 7, glass)
        for b in range(3):                            # bubbles rising
            by = gy + 14 - ((f + b * 7 + side * 3) % 12)
            c.px(gx + 2 + b * 2, by, (255, 225, 140))
    if tilt:                                          # clink sparkle
        for dx, dy in ((0, -2), (-2, -3), (2, -3), (0, -4)):
            c.px(13 + dx, 6 + dy, (255, 240, 120))
    title(c, ["XMAS", "DRINKS"], WHITE, (70, 10, 110))
    return c.im


# --- 4 Dec: Christmas lights walk ---------------------------------------
LIGHTS = [(255, 60, 60), (255, 210, 60), (80, 230, 110), (90, 170, 255), (255, 110, 220)]


def cal_walk(f):
    c = base((14, 22, 84))
    for row, (y0, sag) in enumerate(((2, 4), (13, 3))):       # two swags of bulbs
        pts = []
        for x in range(0, 27):
            y = y0 + sag * math.sin(math.pi * x / 26)
            c.px(x, y, (60, 70, 120))
            if x % 4 == 1:
                pts.append((x, y + 1))
        for i, (x, y) in enumerate(pts):
            col = LIGHTS[(i + row * 2) % len(LIGHTS)]
            on = (i + row + f // 4) % 3 != 0
            c.rect(int(x), int(round(y)), 2, 2, col if on else scale(col, 0.3))
            if on:
                c.glow(x + 0.5, y + 0.5, 3, col, 0.35)
    for i in range(5):                                          # a little snow
        x = int(rnd(i, 3) * 26); y = int((rnd(i, 4) * 24 + f * 24 / N * (1 + i % 2)) % 24)
        c.px(x, y, WHITE)
    title(c, ["LIGHTS", "WALK"], (255, 214, 60), (5, 8, 40))
    return c.im


# --- 5 Dec: Tate ----------------------------------------------------------
def cal_tate(f):
    c = base((255, 88, 36))
    c.rect(3, 2, 20, 20, (255, 214, 60))                        # gold frame
    c.rect(5, 4, 16, 16, (250, 245, 230))                       # canvas
    k = (f // 5) % 4                                            # the painting rearranges itself
    blocks = [((6, 5, 6, 6), (214, 20, 34)), ((13, 5, 7, 9), (18, 70, 230)),
              ((6, 12, 6, 7), (255, 200, 0)), ((13, 15, 7, 4), BLACK)]
    cols = [b[1] for b in blocks]
    cols = cols[k:] + cols[:k]
    for (r, _), col in zip(blocks, cols):
        c.rect(r[0], r[1], r[2], r[3], col)
    title(c, ["TATE"], WHITE, (150, 40, 10))
    return c.im


# --- 6 Dec: ice hockey ----------------------------------------------------
def cal_hockey(f):
    c = base((24, 150, 235))
    c.rect(0, 19, 27, 5, (225, 242, 255))                       # ice
    wood, tape = (120, 70, 30), (20, 20, 30)
    line(c, 4, 2, 15, 18, wood); line(c, 5, 2, 16, 18, wood)    # crossed sticks
    line(c, 21, 2, 10, 18, wood); line(c, 22, 2, 11, 18, wood)
    c.rect(15, 18, 6, 2, tape); c.rect(5, 18, 6, 2, tape)       # blades
    t = f / N                                                   # puck slides across the ice
    px = -3 + t * 32
    c.rect(int(px), 21, 4, 2, BLACK)
    for i in range(1, 4):
        c.px(int(px) - i * 2, 22, (150, 200, 235))
    title(c, ["ICE", "HOCKEY"], WHITE, (8, 70, 140))
    return c.im


# --- 9 Dec: Oh, Mary! -----------------------------------------------------
def cal_mary(f):
    c = base((235, 30, 120))
    c.rect(2, 2, 22, 20, (40, 6, 34))                           # stage
    c.glow(13, 14, 9, (255, 190, 120), 0.8)                     # spotlight
    open_ = 2 + int(3 * (0.5 - 0.5 * math.cos(TAU * f / N)))    # curtains breathe open
    reds = [(205, 15, 40), (150, 8, 28)]
    for x in range(0, 11 - open_):
        for y in range(2, 22):
            c.px(2 + x, y, reds[(x // 2) % 2]); c.px(23 - x, y, reds[(x // 2) % 2])
    for x in range(2, 24):                                      # valance
        d = 2 if (x % 4) in (1, 2) else 1
        c.rect(x, 2, 1, 2 + d, (230, 30, 60))
        c.px(x, 4 + d, (255, 210, 70))
    title(c, ["OH,", "MARY!"], WHITE, (130, 5, 60))
    return c.im


# --- 10 Dec: penguins -------------------------------------------------------
PENGUIN = [
    "...kkkk...",
    "..kkkkkk..",
    "..kwkkwk..",
    "..kkookk..",
    ".kkwwwwkk.",
    "kkwwwwwwkk",
    "kkwwwwwwkk",
    "kkwwwwwwkk",
    ".kwwwwwwk.",
    ".kkwwwwkk.",
    "..kkkkkk..",
]


def cal_penguins(f):
    c = base((0, 168, 176))
    c.rect(0, 18, 27, 6, (232, 248, 255))                        # snow
    cmap = {"k": (16, 20, 34), "w": WHITE, "o": (255, 150, 0)}
    for i, x in enumerate((2, 14)):                              # two penguins waddling
        step = ((f // 5) + i) % 2
        y = 7 - step
        c.sprite(PENGUIN, x + (1 if step else 0) * (1 if i == 0 else -1), y, cmap)
        fx = x + (1 if step else 0) * (1 if i == 0 else -1)
        c.rect(fx + 1 + step, y + 11, 3, 1, (255, 150, 0)); c.rect(fx + 6 - step, y + 11, 3, 1, (255, 150, 0))
    for i in range(6):
        x = int(rnd(i, 11) * 26); y = int((rnd(i, 12) * 18 + f * 18 / N) % 18)
        c.px(x, y, WHITE)
    title(c, ["PENGUINS"], WHITE, (0, 80, 90))
    return c.im


# --- 15 Dec: V&A --------------------------------------------------------------
def cal_va(f):
    c = base((0, 132, 84))
    stone, shade = (245, 236, 214), (196, 180, 150)
    c.rect(2, 19, 23, 3, stone)                                  # steps
    c.rect(4, 17, 19, 2, shade)
    for x in (5, 11, 17):                                        # three columns
        c.rect(x, 8, 4, 9, stone)
        c.rect(x + 3, 8, 1, 9, shade)
    c.rect(3, 6, 21, 2, stone)                                   # lintel
    for i in range(10):                                          # pediment
        c.rect(4 + i, 5 - i // 2 if i < 10 else 5, 19 - 2 * i, 1, stone)
        if 19 - 2 * i <= 1:
            break
    sp = [(3, 2), (22, 3), (13, 0), (7, 12), (20, 12)]           # gold glints
    for i, (x, y) in enumerate(sp):
        if (f // 4 + i) % 5 == 0:
            c.px(x, y, (255, 230, 120)); c.px(x - 1, y, (255, 200, 60)); c.px(x + 1, y, (255, 200, 60))
            c.px(x, y - 1, (255, 200, 60)); c.px(x, y + 1, (255, 200, 60))
    title(c, ["V&A", "TOUR"], WHITE, (0, 60, 36))
    return c.im


# --- 18 Dec: Rent ----------------------------------------------------------------
def cal_rent(f):
    c = base((255, 204, 0), (20, 20, 20))
    c.rect(10, 9, 6, 12, (250, 245, 235))                         # candle
    c.rect(14, 9, 2, 12, (215, 205, 190))
    c.rect(8, 21, 10, 2, (40, 40, 40))
    fl = (f // 2) % 4                                             # flame flickers
    lean = (0, 1, 0, -1)[fl]
    c.rect(12, 5, 3, 3, (255, 90, 0)); c.rect(12 + lean, 3, 2, 2, (255, 90, 0)); c.px(13 + lean, 2 - (fl % 2), (255, 60, 0))
    c.px(13, 6, (255, 240, 180)); c.px(13, 5, (255, 240, 180))
    title(c, ["RENT"], BLACK)
    c.rect(29, 4, 33, 1, BLACK); c.rect(29, 18, 33, 1, BLACK)     # stencil bars
    return c.im


# --- 19 Dec: Jack's surprise --------------------------------------------------------
def cal_surprise(f):
    c = base((98, 44, 220))
    hop = int(round(2 * abs(math.sin(math.pi * f / (N / 2)))))     # present hops
    y = 9 - hop
    c.rect(4, y + 3, 18, 11, (255, 60, 90))                        # box
    c.rect(3, y, 20, 4, (255, 100, 125))                           # lid
    c.rect(12, y, 2, 14, (255, 214, 60))                           # ribbon
    c.rect(9, y - 2, 3, 2, (255, 214, 60)); c.rect(14, y - 2, 3, 2, (255, 214, 60))
    c.rect(4, 23, 18, 1, (60, 20, 150))
    for i, (x, yy) in enumerate(((2, 3), (23, 2), (24, 14), (1, 15))):  # sparkles
        if (f // 3 + i) % 4 < 2:
            c.px(x, yy, (255, 240, 150))
    title(c, ["JACK'S", "SURPRISE"], WHITE, (40, 10, 120))
    return c.im


# --- 30 Dec - 1 Jan: New Year's Eve stay ---------------------------------------------
def cal_nye(f):
    c = base((8, 10, 40))
    bursts = [((7, 7), (255, 80, 120), 0), ((19, 12), (255, 214, 60), 7), ((10, 17), (80, 200, 255), 13)]
    for (cx, cy), col, off in bursts:
        t = ((f + off) % N) / N
        r = 1 + t * 7
        a = 1 - t
        for k in range(10):
            ang = TAU * k / 10
            x = cx + r * math.cos(ang); y = cy + r * math.sin(ang) + t * t * 2
            if y < STRIP_Y and x < 27:
                c.px(x, y, scale(col, 0.45 + 0.55 * a))
                if t < 0.5:
                    c.px(cx + r * 0.55 * math.cos(ang), cy + r * 0.55 * math.sin(ang), col)
        if t < 0.15:
            c.px(cx, cy, WHITE)
    x = 28
    for ch in "NYE":                                               # double-size title
        for r, row in enumerate(FONT_BOLD_5X5[ch]):
            for q, pix in enumerate(row):
                if pix != " ":
                    c.rect(x + q * 2 + 1, 8 + r * 2, 2, 2, (120, 60, 0)); 
        for r, row in enumerate(FONT_BOLD_5X5[ch]):
            for q, pix in enumerate(row):
                if pix != " ":
                    c.rect(x + q * 2, 7 + r * 2, 2, 2, (255, 214, 60))
        x += 12
    return c.im


# name: (frame fn, sample countdown line, countdown text colour)
CLIPS = {
    "cal_drinks":   (cal_drinks,   "IN 3 DAYS"),
    "cal_walk":     (cal_walk,     "TOMORROW"),
    "cal_tate":     (cal_tate,     "IN 2 DAYS"),
    "cal_hockey":   (cal_hockey,   "TODAY"),
    "cal_mary":     (cal_mary,     "IN 3 DAYS"),
    "cal_penguins": (cal_penguins, "TOMORROW"),
    "cal_va":       (cal_va,       "IN 5 DAYS"),
    "cal_rent":     (cal_rent,     "IN 3 DAYS"),
    "cal_surprise": (cal_surprise, "TOMORROW"),
    "cal_nye":      (cal_nye,      "IN 11 DAYS"),
}


def build(name):
    fn, sample = CLIPS[name]
    frames = [fn(f).convert("RGB") for f in range(N)]
    out = os.path.join(HERE, "..", "anims")
    os.makedirs(os.path.join(out, "previews"), exist_ok=True)
    data = build_anim_bytes(frames, 16, dither=False)
    open(os.path.join(out, name + ".bin"), "wb").write(data)
    big = []
    for fr in frames:
        c = Canvas(); c.im = fr.copy(); c.p = c.im.load()
        c.text(sample, (W - text_w(sample, FONT_3X5)) // 2, 26, WHITE)
        big.append(c.im.resize((W * 10, H * 10), Image.Resampling.NEAREST))
    big[0].save(os.path.join(out, "previews", name + ".gif"), save_all=True, append_images=big[1:], duration=100, loop=0)
    print(f"{name}: {N} frames, {len(data) / 1024:.0f} KB")


if __name__ == "__main__":
    for name in (sys.argv[1:] or list(CLIPS)):
        build(name)
