"""Christmas calendar clips for the VOXEL screen: one per thing in Jack's diary.

    python3 tools/build_calendar_anims.py            # all of them
    python3 tools/build_calendar_anims.py cal_rent   # just one

Round two (Jack: "more atmospheric, less clipart"): each clip is a full-frame
lit scene - gradients, glows, silhouettes - instead of an icon on flat colour.
The title is baked in along the bottom. Jack didn't like the countdown line
("IN 3 DAYS") so there isn't one: the screen just shows whatever is next.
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
FONT_3X5 = dict(FONT_3X5)
FONT_3X5["'"] = ["#", "#", " ", " ", " "]

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
N = 30            # frames per clip (3 s loop), about 60 KB each
COLORS = 64


def ph(f, k=1, off=0.0):
    """Loop phase 0..TAU, k whole cycles per loop."""
    return TAU * (k * f / N + off)


def mul(c, x, y, k):
    if 0 <= x < W and 0 <= y < H:
        c.p[x, y] = tuple(int(v * k) for v in c.p[x, y])


def finish(c, lines, col=WHITE, fade_from=20, floor=0.5):
    """Fade the picture down a little under the title, then bake the title."""
    for y in range(fade_from, H):
        k = 1 - (1 - floor) * min(1, (y - fade_from) / 5)
        for x in range(W):
            mul(c, x, y, k)
    s = lines
    f = FONT_BOLD_5X5 if all(ch in FONT_BOLD_5X5 or ch == " " for ch in s) and text_w(s, FONT_BOLD_5X5) <= 62 else FONT_3X5
    x = (W - text_w(s, f)) // 2
    c.text(s, x + 1, 26, BLACK, font=f)
    c.text(s, x, 25, col, font=f)
    return c.im


def soft(c, cx, cy, r, col, a=1.0):
    """Soft additive blob (bokeh / lamp)."""
    c.glow(cx, cy, r, col, a)


def cone(c, x0, spread, col, a, y0=0, y1=H):
    """Additive light cone falling from (x0, y0)."""
    for y in range(y0, y1):
        half = 1 + spread * (y - y0)
        for x in range(int(x0 - half - 1), int(x0 + half + 2)):
            d = abs(x - x0) / half
            if d < 1:
                c.add(x, y, col, a * (1 - d) ** 1.5 * (1 - 0.5 * (y - y0) / (y1 - y0)))


# --- 3 Dec: Telegraph Christmas drinks: a warm bar, lights out of focus --------
def cal_drinks(f):
    c = Canvas((74, 24, 10), (16, 5, 6))
    bok = [(255, 170, 60), (255, 90, 50), (255, 210, 120), (120, 220, 120), (255, 120, 160)]
    for i in range(14):                                          # out-of-focus fairy lights
        x = rnd(i, 1) * 70 - 3; y = rnd(i, 2) * 13
        r = 2.5 + rnd(i, 3) * 2.5
        a = 0.28 + 0.22 * math.sin(ph(f, 1 + i % 2, rnd(i, 4)))
        soft(c, x, y, r, bok[i % len(bok)], a)
    soft(c, 32, 12, 16, (255, 150, 40), 0.45)                    # glow behind the glasses
    lean = 0.5 - 0.5 * math.cos(ph(f))                           # 0..1..0, glasses meet
    for side in (-1, 1):
        gx = 32 + side * (8 - 1.5 * lean)
        for y in range(4, 17):
            t = (y - 4) / 12
            half = 3.2 - t * 0.8
            shift = side * -lean * (1 - t) * 1.2                 # tip towards each other
            for x in range(int(round(gx + shift - half)), int(round(gx + shift + half)) + 1):
                edge = abs(x - (gx + shift)) / half
                beer = lerp((255, 196, 50), (200, 110, 10), t)
                col = (255, 248, 230) if y < 7 else scale(beer, 1.0 - 0.35 * edge)
                c.px(x, y, col)
            c.px(int(round(gx + shift - half)) + 1, y, (255, 235, 170)) if y >= 7 else None
        for b in range(3):                                       # bubbles
            by = 15 - ((f * 0.6 + b * 4 + (side + 1) * 2) % 8)
            c.px(gx + b * 2 - 2 - side * lean, by, (255, 240, 180))
    if lean > 0.85:                                              # the clink
        soft(c, 32, 4, 5, (255, 240, 200), 0.9)
        for dx, dy in ((0, -3), (-3, -2), (3, -2), (-2, 1), (2, 1)):
            c.px(32 + dx, 4 + dy, WHITE)
    return finish(c, "XMAS DRINKS", (255, 226, 170))


# --- 4 Dec: Christmas lights walk: a street at night under strings of lights ----
LIGHTS = [(255, 70, 70), (255, 210, 70), (90, 240, 130), (100, 180, 255), (255, 120, 230)]


def cal_walk(f):
    c = Canvas((5, 8, 34), (26, 30, 86))
    for i in range(12):                                          # stars
        c.px(rnd(i, 21) * 64, rnd(i, 22) * 8, scale(WHITE, 0.35 + 0.3 * math.sin(ph(f, 1, rnd(i, 23)))))
    for side in (0, 1):                                          # terraces narrowing down the street
        for x in range(0, 24):
            top = 3 + x * 0.42
            xx = x if side == 0 else 63 - x
            for y in range(int(top), 24):
                c.px(xx, y, (6, 7, 22))
            if x % 5 == 2 and x < 21:                            # lit windows
                for wy in (int(top) + 3, int(top) + 8):
                    warm = (255, 190, 90) if rnd(x + side * 40, wy) > 0.3 else (255, 120, 60)
                    c.rect(xx, wy, 2, 2, scale(warm, 0.9)); soft(c, xx + 0.5, wy + 1, 3, warm, 0.25)
    for y in range(17, 26):                                      # wet road
        for x in range(20, 44):
            c.px(x, y, lerp((30, 34, 80), (10, 12, 40), (y - 17) / 8))
    for k, (ya, sag, x0, x1) in enumerate(((1, 5, 2, 61), (5, 4, 10, 53), (8, 3, 17, 46))):
        n = (x1 - x0) // 4                                       # three swags, nearest first
        for i in range(n + 1):
            t = i / n
            x = x0 + (x1 - x0) * t
            y = ya + sag * math.sin(math.pi * t)
            col = LIGHTS[(i + k) % len(LIGHTS)]
            tw = 0.55 + 0.45 * math.sin(ph(f, 2, (i * 0.37 + k * 0.2) % 1))
            c.px(x, y, scale(col, 0.5 + 0.5 * tw))
            soft(c, x, y, 3.2 - k * 0.5, col, 0.42 * tw)
            c.add(x, 19 + k, col, 0.22 * tw)                     # reflection on the road
    for dx, scarf in ((-2, (255, 80, 80)), (1, (90, 200, 255))):  # the two of them
        x = 32 + dx
        c.rect(x, 13, 2, 5, (3, 3, 12)); c.px(x, 12, (3, 3, 12)); c.px(x + 1, 12, (3, 3, 12))
        c.px(x, 14, scarf)
    for i in range(16):                                          # snow
        x = (rnd(i, 31) * 64 + 2 * math.sin(ph(f, 1, rnd(i, 32)))) % 64
        y = (rnd(i, 33) * 32 + f * 32 / N * (1 + i % 2)) % 32
        c.add(x, y, WHITE, 0.55)
    return finish(c, "XMAS LIGHTS", (255, 224, 130))


# --- 5 Dec: Tate: the chimney over the river at dusk ----------------------------
def cal_tate(f):
    c = Canvas((30, 22, 78))
    horizon = 14
    for y in range(H):
        t = min(1, y / horizon)
        col = lerp(lerp((34, 22, 84), (190, 60, 110), min(1, t * 1.6)), (255, 150, 70), max(0, t * 1.8 - 0.8))
        if y > horizon:
            col = scale(lerp((255, 150, 70), (40, 24, 80), min(1, (y - horizon) / 7)), 0.75)
        for x in range(W):
            c.px(x, y, col)
    soft(c, 46, horizon, 11, (255, 200, 110), 0.55)              # low sun
    for i in range(5):                                           # drifting cloud bands
        x = (rnd(i, 41) * 80 + f * 64 / N * 0.0 + 6 * math.sin(ph(f, 1, rnd(i, 42)))) % 80 - 8
        y = 2 + int(rnd(i, 43) * 7)
        for d in range(int(8 + rnd(i, 44) * 8)):
            c.add(x + d, y, (255, 150, 150), 0.18)
    dark = (14, 8, 30)
    c.rect(10, 9, 44, horizon - 9, dark)                         # the power station
    c.rect(29, 1, 5, 9, dark)                                    # chimney
    c.rect(4, 12, 6, 2, dark); c.rect(54, 11, 8, 3, dark)        # neighbours
    c.rect(29, 1, 5, 1, (190, 240, 255)); soft(c, 31, 1, 4, (150, 220, 255), 0.6)   # light box
    for x in range(12, 53, 3):                                   # tall windows, some lit
        lit = rnd(x, 45) > 0.45
        c.rect(x, 10, 1, 3, (255, 200, 110) if lit else (40, 26, 60))
    c.rect(0, horizon, W, 1, (20, 12, 40))                       # embankment
    for y in range(horizon + 1, 26):                             # river: shimmer + reflections
        for x in range(W):
            w = math.sin(x * 0.9 + y * 1.7 + ph(f, 1)) * math.sin(x * 0.23 - ph(f, 1) + y)
            if w > 0.55:
                c.add(x, y, (255, 190, 120), 0.35)
        c.add(31 + int(round(math.sin(y * 1.3 + ph(f, 2)))), y, (150, 220, 255), 0.5 - (y - horizon) * 0.04)
    return finish(c, "TATE", (255, 236, 200))


# --- 6 Dec: ice hockey: a skater under the arena lights -------------------------
def cal_hockey(f):
    c = Canvas((3, 8, 22), (8, 20, 46))
    for i in range(28):                                          # crowd in the dark
        c.px(rnd(i, 51) * 64, 3 + rnd(i, 52) * 6, scale((120, 150, 200), 0.25 + 0.3 * rnd(i + f // 5, 53)))
    c.rect(0, 10, W, 2, (225, 232, 240)); c.rect(0, 11, W, 1, (200, 30, 40))    # boards
    for y in range(12, 26):                                      # ice
        for x in range(W):
            c.px(x, y, lerp((150, 205, 240), (60, 110, 170), (y - 12) / 13))
    c.rect(0, 16, W, 1, (190, 90, 110))                          # red line across
    for i, x0 in enumerate((10, 32, 54)):                        # floodlights sweeping a little
        sway = 3 * math.sin(ph(f, 1, i / 3))
        cone(c, x0 + sway, 0.75, (140, 190, 255), 0.42, 0, 22)
        soft(c, x0, 0, 3, WHITE, 0.9)
    t = f / N                                                    # the skater crosses once a loop
    sx = -6 + t * 76
    stride = math.sin(ph(f, 3))
    body = (8, 10, 24)
    c.rect(int(sx), 9, 3, 3, body); c.rect(int(sx) + 1, 7, 2, 2, body)           # torso, helmet
    c.px(int(sx) + 1, 7, (220, 40, 50))
    c.px(int(sx) + (1 if stride > 0 else 0), 12, body); c.px(int(sx) + 2 + (1 if stride > 0 else 0), 13, body)
    c.px(int(sx) - (1 if stride < 0 else 0), 13, body)
    for i in range(4):                                           # stick
        c.px(int(sx) + 3 + i, 10 + i, (150, 110, 60))
    c.rect(int(sx) + 7, 14, 2, 1, BLACK)                         # puck
    for y in (15, 16, 17):                                       # reflection on the ice
        c.add(int(sx) + 1, y, (-60, -60, -40), 1) if False else mul(c, int(sx) + 1, y, 0.7)
    for i in range(6):                                           # spray behind the blades
        c.add(sx - 1 - i * 1.5, 13 - (i % 2), WHITE, 0.7 - i * 0.11)
    return finish(c, "ICE HOCKEY", WHITE)


# --- 9 Dec: Oh, Mary!: house lights down, curtain up -----------------------------
CURTAIN = [(205, 15, 40), (160, 8, 28), (105, 2, 16), (160, 8, 28)]


def cal_mary(f):
    c = Canvas((36, 0, 30), (10, 0, 12))
    sx = 32 + 9 * math.sin(ph(f))
    cone(c, sx, 0.55, (255, 120, 190), 0.55, 0, 20)              # follow spot
    soft(c, sx, 15, 9, (255, 200, 220), 0.5)
    part = 2.5 * (0.5 - 0.5 * math.cos(ph(f)))                   # curtains breathe
    for x in range(0, 20):
        edge = 13 - part + 2 * math.sin(x * 0.9)
        if x > edge:
            continue
        for y in range(H):
            sway = math.sin(y * 0.35 + x * 0.8 + ph(f)) * 0.5
            col = scale(CURTAIN[int(x + sway) % 4], 1.0 - 0.014 * y)
            c.px(x, y, col); c.px(63 - x, y, col)
    for x in range(W):                                           # valance and gold fringe
        drop = 3 + (1 if (x % 8) in (3, 4) else 0)
        for y in range(drop + 1):
            c.px(x, y, CURTAIN[(x // 2) % 4])
        c.px(x, drop + 1, (255, 205, 70))
    for x in range(14, 50, 3):                                   # footlights
        on = 0.6 + 0.4 * math.sin(ph(f, 2, x / 9))
        c.px(x, 16, scale((255, 225, 120), on)); soft(c, x, 16, 2.5, (255, 190, 80), 0.3 * on)
    return finish(c, "OH, MARY!", (255, 190, 225))


# --- 10 Dec: penguins: the colony under the aurora --------------------------------
def cal_penguins(f):
    c = Canvas((2, 5, 28), (8, 34, 60))
    for i in range(16):
        c.px(rnd(i, 61) * 64, rnd(i, 62) * 11, scale(WHITE, 0.3 + 0.35 * math.sin(ph(f, 1, rnd(i, 63)))))
    for x in range(W):                                           # two ribbons of aurora
        for band, (col, base, amp, k, off) in enumerate((((40, 255, 150), 5, 2.5, 1, 0.0), ((150, 80, 255), 3, 2.0, 2, 0.35))):
            cy = base + amp * math.sin(x * 0.16 + ph(f, 1, off)) + 1.2 * math.sin(x * 0.07 * (band + 1) - ph(f, 1))
            strength = 0.5 + 0.5 * math.sin(x * 0.31 + ph(f, k, off))
            for y in range(0, 14):
                d = y - cy
                a = math.exp(-(d * d) / 3.5) if d < 0 else math.exp(-d / 4.0)      # sharp top, long curtain
                c.add(x, y, col, 0.55 * a * (0.45 + 0.55 * strength))
    for x in range(W):                                           # ice shelf catching the light
        top = 14 + int(1.5 * math.sin(x * 0.21) + 1.2 * math.sin(x * 0.07 + 1))
        for y in range(top, 28):
            c.px(x, y, lerp((170, 235, 225), (40, 90, 130), min(1, (y - top) / 7)))
    for i, (px, tall) in enumerate(((10, 8), (17, 6), (32, 8), (39, 5), (52, 7))):   # the colony
        top = 14 + int(1.5 * math.sin(px * 0.21) + 1.2 * math.sin(px * 0.07 + 1))
        wob = int(round(math.sin(ph(f, 2, i / 5)))) if i in (1, 3) else 0
        x = px + wob
        ink = (4, 8, 20)
        c.rect(x, top - tall + 2, 4, tall - 1, ink); c.rect(x + 1, top - tall, 2, 2, ink)
        c.px(x - 1, top - tall + 4, ink); c.px(x + 4, top - tall + 4, ink)             # flippers
        c.rect(x + 1, top - tall + 3, 2, tall - 3, (215, 240, 235))
        c.px(x + (3 if i % 2 else 0), top - tall + 1, (255, 160, 40))                  # beak
        c.px(x, top + 1, (255, 160, 40)); c.px(x + 3, top + 1, (255, 160, 40))         # feet
    return finish(c, "PENGUINS", (200, 255, 235))


# --- 15 Dec: V&A: light falling through a gallery ----------------------------------
def cal_va(f):
    c = Canvas((92, 52, 24), (30, 14, 8))
    for x in range(W):                                           # back wall with arched window
        for y in range(0, 16):
            c.px(x, y, lerp((120, 74, 34), (64, 34, 16), y / 15))
    for y in range(1, 13):
        half = 6 if y > 5 else int(math.sqrt(max(0, 36 - (6 - y) ** 2 * 1.44)))
        for x in range(46 - half, 46 + half + 1):
            c.px(x, y, lerp((255, 236, 180), (255, 190, 110), y / 12))
    c.rect(46, 1, 1, 12, (120, 74, 34)); c.rect(40, 7, 13, 1, (120, 74, 34))    # glazing bars
    soft(c, 46, 6, 12, (255, 210, 130), 0.35)
    for i in range(3):                                           # shafts of light across the room
        for y in range(4, 26):
            xs = 44 - i * 7 - (y - 4) * 1.6
            breathe = 0.2 + 0.07 * math.sin(ph(f, 1, i / 3))
            for d in range(5):
                c.add(xs + d, y, (255, 215, 140), breathe * (1 - abs(d - 2) / 3))
    for y in range(16, 28):                                      # chequered floor in perspective
        for x in range(W):
            depth = (y - 15)
            u = int((x - 32) / (0.35 + depth * 0.16) + 100) // 4
            v = int(48 / depth)
            c.px(x, y, (150, 110, 70) if (u + v) % 2 else (70, 40, 22))
    stone, shade = (228, 214, 188), (120, 96, 72)
    for x0 in (2, 58):                                           # columns framing the view
        c.rect(x0, 0, 4, 20, shade); c.rect(x0 + (0 if x0 > 30 else 2), 0, 2, 20, (70, 50, 36))
        c.rect(x0 - 1, 19, 6, 2, shade)
    c.rect(17, 13, 7, 4, shade); c.rect(18, 12, 5, 1, stone)                        # plinth
    c.rect(19, 6, 3, 6, stone); c.rect(19, 3, 3, 3, stone); c.px(20, 2, stone)      # statue, lit side
    c.rect(18, 7, 1, 3, stone); c.rect(22, 7, 1, 4, shade); c.rect(21, 3, 1, 9, shade)
    for i in range(14):                                          # dust in the light
        x = 18 + rnd(i, 71) * 30 + 2 * math.sin(ph(f, 1, rnd(i, 72)))
        y = (rnd(i, 73) * 18 - f * 18 / N * (0.0) + 2 * math.sin(ph(f, 1, rnd(i, 74)))) % 18
        c.add(x, y, (255, 240, 200), 0.3 + 0.3 * math.sin(ph(f, 2, rnd(i, 75))))
    return finish(c, "V&A TOUR", (255, 232, 190))


# --- 18 Dec: Rent: one candle in a cold loft, the city behind ------------------------
def cal_rent(f):
    c = Canvas((8, 8, 26), (20, 10, 30))
    sky = [(0, 6), (5, 9), (9, 4), (14, 8), (19, 5), (24, 10), (37, 9), (42, 4), (47, 7), (52, 3), (57, 8), (61, 6)]
    for i, (x, top) in enumerate(sky):                           # skyline through the window
        wdt = (sky[i + 1][0] - x) if i + 1 < len(sky) else 4
        c.rect(x, top, wdt, 18 - top, (16, 14, 44))
        for wy in range(top + 1, 16, 2):
            for wx in range(x + 1, x + wdt - 1, 2):
                if rnd(wx * 7 + wy, 81) > 0.62:
                    blink = 0.6 + 0.4 * math.sin(ph(f, 1, rnd(wx + wy, 82)))
                    c.px(wx, wy, scale((255, 205, 110), 0.55 * blink))
    for x in (0, 21, 42, 63):                                    # loft window frame
        c.rect(x, 0, 1, 18, (4, 4, 12))
    c.rect(0, 9, W, 1, (4, 4, 12))
    fl = 0.72 + 0.16 * math.sin(ph(f, 3)) + 0.12 * math.sin(ph(f, 7, 0.3))        # flicker
    soft(c, 32, 9, 22 * fl, (255, 130, 40), 0.55 * fl)
    soft(c, 32, 9, 9, (255, 190, 90), 0.7 * fl)
    c.rect(0, 17, W, 10, (26, 14, 12))                           # table top
    for x in range(W):
        c.add(x, 17, (255, 150, 60), 0.5 * fl * max(0, 1 - abs(x - 32) / 22))
    c.rect(30, 11, 4, 6, (240, 228, 205)); c.rect(33, 11, 1, 6, (170, 140, 110)); c.px(30, 11, (255, 250, 235))
    c.px(32, 10, (30, 20, 20))                                   # wick
    lean = math.sin(ph(f, 3)) * 0.8
    for i in range(5):                                           # flame
        w = (1.6, 1.5, 1.1, 0.7, 0.3)[i]
        cx = 32 + lean * i / 4
        for x in range(int(round(cx - w)), int(round(cx + w)) + 1):
            c.px(x, 9 - i, (255, 245, 200) if i < 2 and abs(x - cx) < 0.8 else lerp((255, 190, 60), (255, 90, 20), i / 4))
    return finish(c, "RENT", (255, 220, 150))


# --- 19 Dec: Jack's surprise: something glowing under the lid ------------------------
def cal_surprise(f):
    c = Canvas((30, 10, 70), (10, 4, 30))
    lift = 0.5 - 0.5 * math.cos(ph(f))                           # lid lifts and settles
    gap = 1 + lift * 3
    cx, by = 32, 16
    for k in range(14):                                          # rays turning slowly
        ang = -math.pi * (k + (f / N)) / 13
        for r in range(4, 34):
            a = (0.34 + 0.4 * lift) * (1 - r / 34) * (1.0 if k % 2 else 0.55)
            c.add(cx + r * math.cos(ang), by - 7 + r * math.sin(ang) * 0.8, (255, 205, 110), a)
    soft(c, cx, by - 7, 9 + 5 * lift, (255, 235, 170), 0.6 + 0.4 * lift)
    for y in range(by - 6, by + 2):                              # box
        for x in range(cx - 8, cx + 9):
            c.px(x, y, lerp((230, 40, 90), (120, 14, 60), (y - (by - 6)) / 8 + abs(x - cx) / 40))
    c.rect(cx - 1, by - 6, 3, 8, (255, 214, 90))
    ly = int(round(by - 9 - gap))                                # lid, floating
    c.rect(cx - 9, ly, 19, 3, (255, 90, 130)); c.rect(cx - 9, ly + 2, 19, 1, (190, 40, 90))
    c.rect(cx - 1, ly, 3, 3, (255, 224, 110))
    c.rect(cx - 4, ly - 2, 3, 2, (255, 214, 90)); c.rect(cx + 2, ly - 2, 3, 2, (255, 214, 90))
    for i in range(12):                                          # sparks drifting up
        t = (rnd(i, 91) + f / N) % 1
        x = cx + (rnd(i, 92) - 0.5) * 50 * t + (rnd(i, 93) - 0.5) * 8
        c.add(x, by - 8 - t * 16, (255, 240, 190), (1 - t) * 0.9)
    return finish(c, "JACK'S SURPRISE", (255, 226, 160))


# --- 30 Dec - 1 Jan: New Year's Eve: fireworks over the rooftops -----------------------
def cal_nye(f):
    c = Canvas((4, 4, 26), (26, 12, 60))
    for i in range(14):
        c.px(rnd(i, 101) * 64, rnd(i, 102) * 10, scale(WHITE, 0.25 + 0.2 * rnd(i, 103)))
    bursts = [((14, 6), (255, 80, 130), 0.0), ((46, 5), (255, 214, 90), 0.36), ((31, 8), (90, 210, 255), 0.68)]
    for (cx, cy), col, off in bursts:
        t = (f / N + off) % 1
        if t < 0.18:                                             # rocket climbing
            y = 17 - (17 - cy) * (t / 0.18)
            c.px(cx, y, (255, 230, 180)); c.add(cx, y + 1, (255, 160, 80), 0.6); c.add(cx, y + 2, (255, 120, 60), 0.3)
            continue
        u = (t - 0.18) / 0.82
        r = 9 * (1 - (1 - u) ** 2.2)
        fade = (1 - u) ** 1.3
        soft(c, cx, cy, 6 + 8 * u, col, 0.5 * fade)              # the sky lights up
        if u < 0.12:
            soft(c, cx, cy, 5, WHITE, 0.9)
        for k in range(16):
            ang = TAU * k / 16 + rnd(k, 104) * 0.2
            rr = r * (0.75 + 0.25 * rnd(k + int(cx), 105))
            for tr in range(4):                                  # each spark leaves a tail
                q = rr * (1 - tr * 0.13)
                x = cx + q * math.cos(ang)
                y = cy + q * math.sin(ang) * 0.85 + u * u * 4
                c.add(x, y, col if tr else lerp(col, WHITE, 0.6), min(1, fade * 1.5) * (1 - tr * 0.24))
    roofs = [(0, 15), (6, 13), (11, 16), (17, 12), (22, 15), (29, 14), (34, 16), (40, 12), (45, 15), (51, 13), (57, 16)]
    for i, (x, top) in enumerate(roofs):                         # rooftops and chimneys
        wdt = (roofs[i + 1][0] - x) if i + 1 < len(roofs) else 7
        c.rect(x, top, wdt, 14, (5, 4, 16))
        if i % 3 == 0:
            c.rect(x + 1, top - 2, 2, 2, (5, 4, 16))
        if rnd(i, 106) > 0.4:
            c.rect(x + wdt // 2, top + 2, 1, 2, (255, 200, 110))
    return finish(c, "NYE", (255, 226, 160))


# name: (frame fn, sample countdown line)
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
    data = build_anim_bytes(frames, COLORS, dither=False)
    open(os.path.join(out, name + ".bin"), "wb").write(data)
    big = []
    for fr in frames:
        c = Canvas(); c.im = fr.copy(); c.p = c.im.load()
        big.append(c.im.resize((W * 10, H * 10), Image.Resampling.NEAREST))
    big[0].save(os.path.join(out, "previews", name + ".gif"), save_all=True, append_images=big[1:], duration=100, loop=0)
    print(f"{name}: {N} frames, {len(data) / 1024:.0f} KB")


if __name__ == "__main__":
    for name in (sys.argv[1:] or list(CLIPS)):
        build(name)
