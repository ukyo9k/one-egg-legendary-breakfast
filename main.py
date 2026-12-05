#!/usr/bin/env python3
"""One Egg, One Legendary Breakfast.

Draws (with pure-Python stdlib only) a 1024x1024 illustration of a finished
breakfast plate built from a single egg: a glossy sunny-side-up egg on
toasted sourdough with tomato and herbs, on a ceramic plate in warm morning
light, with a coffee cup at the edge and a wisp of steam.

Writes the image to $MAKEFUN_OUTPUT_DIR/entry.png, or /output/entry.png.
Deterministic: no randomness, no timestamps, fixed constants throughout.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- canvas
buf = bytearray(W * H * 3)


def put(x, y, r, g, b, a=1.0):
    """Blend one pixel (clamped)."""
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 1.0:
            buf[i] = r
            buf[i + 1] = g
            buf[i + 2] = b
        elif a > 0.0:
            buf[i] = int(buf[i] * (1.0 - a) + r * a + 0.5)
            buf[i + 1] = int(buf[i + 1] * (1.0 - a) + g * a + 0.5)
            buf[i + 2] = int(buf[i + 2] * (1.0 - a) + b * a + 0.5)


def lerp(c1, c2, t):
    return tuple(int(c1[k] + (c2[k] - c1[k]) * t + 0.5) for k in range(3))


def hash2(x, y):
    """Deterministic pseudo-random in [0, 1) from integer coords."""
    v = math.sin(x * 127.1 + y * 311.7) * 43758.5453
    return v - math.floor(v)


# ---------------------------------------------------------------- shapes
def ellipse(cx, cy, rx, ry, color, a=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        dy = (y - cy) / ry
        if abs(dy) > 1.0:
            continue
        dx = rx * math.sqrt(1.0 - dy * dy)
        for x in range(int(cx - dx), int(cx + dx) + 1):
            put(x, y, *color, a)


def soft_ellipse(cx, cy, rx, ry, color, a=1.0, edge=2.0):
    """Ellipse with a soft 2px halo edge."""
    ellipse(cx, cy, rx + edge, ry + edge, color, a * 0.30)
    ellipse(cx, cy, rx, ry, color, a)


def disc(cx, cy, r, color, a=1.0):
    ellipse(cx, cy, r, r, color, a)


def radial_disc(cx, cy, r, inner, mid, outer):
    """Disc shaded from a bright centre to a deeper rim."""
    for y in range(int(cy - r), int(cy + r) + 1):
        dy = y - cy
        if abs(dy) > r:
            continue
        dx = int(math.sqrt(r * r - dy * dy))
        for x in range(cx - dx, cx + dx + 1):
            d = math.sqrt((x - cx) ** 2 + dy * dy) / r
            if d < 0.45:
                c = lerp(inner, mid, d / 0.45)
            else:
                c = lerp(mid, outer, (d - 0.45) / 0.55)
            put(x, y, *c)


def rounded_rect(x0, y0, x1, y1, r, color, a=1.0):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = max(x0 + r - x, 0, x - (x1 - r))
            dy = max(y0 + r - y, 0, y - (y1 - r))
            if dx * dx + dy * dy <= r * r:
                put(x, y, *color, a)


def polygon(points, color, a=1.0):
    """Scanline fill of a convex-ish polygon."""
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                t = (y - y0) / (y1 - y0)
                xs.append(x0 + t * (x1 - x0))
        if len(xs) >= 2:
            xs.sort()
            for x in range(int(xs[0]), int(xs[-1]) + 1):
                put(x, y, *color, a)


def thick_line(x0, y0, x1, y1, w, color, a=1.0):
    steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
    for i in range(steps + 1):
        t = i / steps
        x = x0 + (x1 - x0) * t
        y = y0 + (y1 - y0) * t
        disc(int(x), int(y), w, color, a)


# ---------------------------------------------------------------- text
# 5x7 pixel font, glyphs as 7 rows of 5 chars ('#' on, '.' off).
FONT = {
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
}


def draw_text(text, cx, y, scale, color, a=1.0):
    """Draw centred uppercase text at (cx, y) with the 5x7 font."""
    gw = 5 * scale + scale  # glyph width + gap
    total = len(text) * gw - scale
    x0 = int(cx - total / 2)
    for ci, ch in enumerate(text):
        glyph = FONT.get(ch, FONT[" "])
        gx = x0 + ci * gw
        for row in range(7):
            for col in range(5):
                if glyph[row][col] == "#":
                    for dy in range(scale):
                        for dx in range(scale):
                            put(gx + col * scale + dx, y + row * scale + dy,
                                *color, a)


# ---------------------------------------------------------------- scene
def background():
    top = (247, 232, 203)
    bottom = (232, 198, 150)
    for y in range(H):
        t = y / (H - 1)
        c = lerp(top, bottom, t)
        for x in range(W):
            put(x, y, *c)
    # warm light from the top-left
    for y in range(H):
        for x in range(W):
            d = math.sqrt((x - 180) ** 2 + (y - 120) ** 2) / 900.0
            glow = max(0.0, 1.0 - d) * 0.10
            if glow > 0:
                put(x, y, 255, 240, 200, glow * 0.5)
    # gentle vignette
    for y in range(H):
        for x in range(W):
            d = math.sqrt((x - 512) ** 2 + (y - 512) ** 2) / 760.0
            if d > 0.75:
                put(x, y, 120, 70, 30, (d - 0.75) * 0.55)


def napkin():
    # folded blue-grey linen napkin peeking from under the plate, lower left
    polygon([(60, 700), (300, 640), (420, 760), (180, 860)], (122, 148, 168))
    polygon([(70, 712), (295, 655), (400, 752), (185, 845)], (140, 166, 186))
    thick_line(90, 720, 280, 668, 2, (100, 126, 146), 0.7)


def plate():
    # drop shadow
    soft_ellipse(512, 500, 445, 330, (120, 80, 40), 0.28)
    # rim: cream ellipse with a slightly deeper well
    ellipse(512, 480, 430, 322, (252, 247, 235))
    ellipse(512, 480, 372, 276, (240, 232, 212))
    # thin gold rim line
    for ang in range(0, 360):
        t = math.radians(ang)
        x = int(512 + 400 * math.cos(t))
        y = int(480 + 300 * math.sin(t))
        put(x, y, 190, 150, 80, 0.55)
        put(x, y + 1, 190, 150, 80, 0.35)


def tomato(cx, cy, r):
    radial_disc(cx, cy, r, (235, 90, 60), (205, 55, 40), (170, 35, 25))
    disc(cx, cy, int(r * 0.62), (240, 120, 85), 0.9)
    disc(cx, cy, int(r * 0.30), (250, 165, 110), 0.9)
    # seeds
    for k in range(5):
        ang = k * 1.2566 + 0.4
        disc(int(cx + r * 0.42 * math.cos(ang)),
             int(cy + r * 0.42 * math.sin(ang)), 4, (245, 200, 140), 0.9)
    # glossy highlight so the slice reads fresh and juicy
    soft_ellipse(int(cx - r * 0.35), int(cy - r * 0.4), int(r * 0.3),
                 int(r * 0.16), (255, 200, 170), 0.6)


def toast():
    # crust
    rounded_rect(252, 330, 772, 648, 46, (176, 118, 48))
    # crumb
    rounded_rect(268, 346, 756, 632, 38, (232, 178, 96))
    # toasted patches
    soft_ellipse(360, 420, 90, 55, (205, 140, 55), 0.35)
    soft_ellipse(660, 560, 110, 60, (205, 140, 55), 0.30)
    soft_ellipse(600, 380, 60, 40, (190, 120, 45), 0.30)
    # crumb texture specks
    for i in range(160):
        x = 280 + int(hash2(i, 7) * 460)
        y = 358 + int(hash2(i, 13) * 260)
        put(x, y, 200, 140, 60, 0.25)


def egg_white():
    # one egg white: a soft irregular blob of overlapping ellipses
    blobs = [
        (512, 470, 205, 130),
        (420, 500, 120, 95),
        (610, 495, 125, 90),
        (470, 400, 130, 80),
        (560, 410, 120, 75),
        (380, 440, 80, 70),
        (650, 440, 85, 70),
    ]
    for (cx, cy, rx, ry) in blobs:
        soft_ellipse(cx, cy, rx, ry, (255, 253, 246), 0.92, edge=3.0)
    # lightly set edges: golden frill where the white meets the pan
    for k in range(40):
        ang = k * 0.157
        x = int(512 + 205 * math.cos(ang))
        y = int(470 + 128 * math.sin(ang))
        put(x, y, 230, 190, 120, 0.35)
        put(x + 1, y, 230, 190, 120, 0.25)
    # salt and pepper specks
    for i in range(90):
        x = 340 + int(hash2(i, 21) * 340)
        y = 370 + int(hash2(i, 29) * 220)
        c = (90, 80, 70) if i % 3 else (255, 255, 255)
        put(x, y, *c, 0.5)


def yolk():
    # the hero: one golden, glossy, runny-looking yolk
    radial_disc(500, 458, 102, (255, 196, 60), (247, 158, 24), (214, 110, 10))
    # deep orange crescent at the bottom for roundness
    for y in range(458, 560):
        dy = (y - 458) / 102
        if abs(dy) > 1.0:
            continue
        dx = 102 * math.sqrt(1.0 - dy * dy)
        for x in range(int(500 - dx), int(500 + dx) + 1):
            put(x, y, 225, 125, 12, 0.18 * dy)
    # glossy highlight, upper left
    soft_ellipse(462, 418, 42, 24, (255, 244, 200), 0.85)
    soft_ellipse(452, 408, 16, 9, (255, 255, 240), 0.9)
    # small bright catch-light
    disc(486, 436, 7, (255, 252, 230), 0.9)
    # a drip of runny yolk spilling onto the white, bottom-right
    soft_ellipse(566, 540, 34, 20, (247, 158, 24), 0.95)
    soft_ellipse(574, 548, 16, 9, (255, 200, 70), 0.9)
    disc(578, 546, 4, (255, 244, 200), 0.9)


def herbs():
    # chopped chives / parsley scattered on the white and toast
    for i in range(46):
        x = 330 + int(hash2(i, 41) * 360)
        y = 360 + int(hash2(i, 43) * 240)
        g = 60 + int(hash2(i, 47) * 50)
        thick_line(x, y, x + 8 - int(hash2(i, 53) * 16),
                  y + 3 - int(hash2(i, 59) * 6), 2, (40, g + 40, 30), 0.9)
    # a sprig of parsley on the toast corner
    thick_line(700, 600, 716, 566, 3, (46, 110, 52), 0.95)
    for k, (dx, dy) in enumerate([(-16, 6), (14, 2), (-10, -14), (12, -12)]):
        ellipse(716 + dx, 566 + dy, 12, 7, (52, 128, 58), 0.95)


def chilli_flakes():
    for i in range(26):
        x = 300 + int(hash2(i, 61) * 420)
        y = 360 + int(hash2(i, 67) * 250)
        disc(x, y, 3, (178, 40, 28), 0.85)


def coffee_cup():
    # white cup, top-right, with dark coffee and steam.
    # saucer first, then handle (behind the cup body), then the cup.
    soft_ellipse(862, 158, 108, 96, (90, 55, 30), 0.22)
    ellipse(862, 240, 112, 24, (226, 219, 205))
    ellipse(862, 236, 112, 24, (250, 246, 238))
    ellipse(862, 236, 92, 18, (238, 232, 220))
    # handle, right side
    for k in range(30):
        ang = math.radians(-62 + k * 4.1)
        x = int(862 + 102 * math.cos(ang))
        y = int(150 + 88 * math.sin(ang))
        disc(x, y, 9, (250, 246, 238))
    disc(862, 150, 92, (250, 246, 238))
    disc(862, 150, 74, (74, 44, 26))
    disc(862, 150, 66, (96, 58, 34))
    # coffee swirl
    for k in range(24):
        ang = k * 0.26
        x = int(862 + (20 + k * 1.6) * math.cos(ang))
        y = int(150 + (14 + k * 1.1) * math.sin(ang))
        put(x, y, 150, 100, 55, 0.5)


def steam(cx, base_y, height, phase, alpha):
    """A wavy wisp of steam rising from (cx, base_y)."""
    steps = 60
    for i in range(steps + 1):
        t = i / steps
        y = int(base_y - t * height)
        x = int(cx + 16 * math.sin(t * 5.2 + phase) * (0.4 + t))
        w = max(2, int(7 * (1.0 - t * 0.5)))
        disc(x, y, w, (255, 255, 255), alpha * (1.0 - t * 0.75))


def caption():
    # small menu-style label naming the dish
    draw_text("THE ONE-EGG LEGEND", 512, 912, 4, (96, 58, 28))
    draw_text("SUNNY-SIDE-UP ON SOURDOUGH", 512, 956, 2, (120, 78, 44))


# ---------------------------------------------------------------- PNG
def png_bytes(rgb, w, h):
    raw = bytearray()
    for y in range(h):
        raw.append(0)  # filter: none
        raw += rgb[y * w * 3:(y + 1) * w * 3]
    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    background()
    napkin()
    plate()
    toast()
    # tomato slices on the toast corners, peeking out beside the egg
    tomato(318, 592, 58)
    tomato(712, 596, 52)
    egg_white()
    yolk()
    herbs()
    chilli_flakes()
    coffee_cup()
    steam(500, 380, 130, 0.0, 0.35)
    steam(560, 390, 110, 2.1, 0.28)
    steam(862, 90, 80, 1.2, 0.30)
    caption()

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png_bytes(buf, W, H))
    print("wrote", path)


if __name__ == "__main__":
    main()
