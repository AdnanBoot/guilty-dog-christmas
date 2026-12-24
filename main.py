#!/usr/bin/env python3
"""Caught Red-Pawed: a guilty dog beside a ruined Christmas dinner.

Stdlib-only. Draws a 1024x1024 cartoon scene and writes /output/entry.png.
Deterministic: no randomness, no time, no network. The grader runs this
with `python3 -P -s main.py` and gates the PNG (<=1 MiB, 1024x1024).
"""
import math
import os
import struct
import zlib

W = 1024
H = 1024

# ---------- palette ----------
WALL_TOP = (124, 50, 39)
WALL_BOT = (88, 32, 29)
FLOOR = (122, 82, 48)
FLOOR_DARK = (98, 63, 35)
CREAM = (245, 239, 224)
CREAM_DARK = (226, 216, 196)
WOOD = (74, 44, 23)
TREE = (46, 110, 58)
TREE_DARK = (33, 82, 43)
GOLD = (212, 175, 55)
RED = (178, 34, 34)
DOG = (201, 143, 78)
DOG_DARK = (168, 108, 50)
DOG_LIGHT = (232, 192, 138)
NOSE = (43, 26, 18)
WHITE = (255, 255, 255)
GRAVY = (122, 72, 32)
CRANBERRY = (150, 20, 40)
TURKEY = (150, 90, 40)
NIGHT = (29, 43, 74)
GREEN_LEAF = (90, 140, 60)


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x0, y0, x1, y1, c):
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w, x1)
        y1 = min(self.h, y1)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.px[i:i + (x1 - x0) * 3] = row

    def ellipse(self, cx, cy, rx, ry, c):
        if rx <= 0 or ry <= 0:
            return
        for y in range(max(0, cy - ry), min(self.h, cy + ry + 1)):
            dy = (y - cy) / ry
            dx = rx * math.sqrt(max(0.0, 1.0 - dy * dy))
            self.rect(int(cx - dx), y, int(cx + dx) + 1, y + 1, c)

    def circle(self, cx, cy, r, c):
        self.ellipse(cx, cy, r, r, c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.rect(int(xs[k]), y, int(xs[k + 1]) + 1, y + 1, c)

    def line(self, x0, y0, x1, y1, c, w=1):
        steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        r = max(1, w // 2)
        for s in range(steps + 1):
            t = s / steps
            x = int(x0 + (x1 - x0) * t)
            y = int(y0 + (y1 - y0) * t)
            self.circle(x, y, r, c)

    def star(self, cx, cy, r, c):
        pts = []
        for i in range(10):
            ang = math.radians(-90 + i * 36)
            rr = r if i % 2 == 0 else r * 0.45
            pts.append((int(cx + rr * math.cos(ang)),
                        int(cy + rr * math.sin(ang))))
        self.poly(pts, c)


# ---------- tiny 5x7 bitmap font (only the glyphs the caption needs) ----------
FONT = {
    'I': ["..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    'T': ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    'W': ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    'A': [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    'S': [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    'N': ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "'": ["..#..", "..#..", "..#..", ".....", ".....", ".....", "....."],
    'M': ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    'E': ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    '.': [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ' ': [".....", ".....", ".....", ".....", ".....", ".....", "....."],
}


def draw_text(cv, s, cx, y, scale, color):
    total = len(s) * 6 * scale - scale
    x = cx - total // 2
    for ch in s:
        g = FONT.get(ch, FONT[' '])
        for row, line in enumerate(g):
            for col, bit in enumerate(line):
                if bit == '#':
                    cv.rect(x + col * scale, y + row * scale,
                            x + (col + 1) * scale, y + (row + 1) * scale,
                            color)
        x += 6 * scale


def paw_print(cv, cx, cy, s, c):
    """A paw print: one pad + four toes, scaled by s."""
    cv.ellipse(cx, cy, int(14 * s), int(10 * s), c)
    for dx, dy in [(-16, -12), (-5, -16), (6, -16), (16, -12)]:
        cv.circle(cx + int(dx * s), cy + int(dy * s), max(2, int(5 * s)), c)


def draw_scene(cv):
    # --- wall (vertical gradient) and floor ---
    for y in range(0, 660, 4):
        t = y / 660.0
        c = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                  for i in range(3))
        cv.rect(0, y, W, y + 4, c)
    cv.rect(0, 660, W, 674, WOOD)
    cv.rect(0, 674, W, H, FLOOR)
    for y in range(730, H, 64):
        cv.rect(0, y, W, y + 4, FLOOR_DARK)
    for x in (256, 512, 768):
        cv.rect(x, 674, x + 4, H, FLOOR_DARK)

    # --- window, snowy night, top right ---
    cv.rect(700, 60, 960, 360, CREAM)
    cv.rect(716, 76, 944, 344, NIGHT)
    cv.circle(895, 125, 28, (240, 230, 180))
    cv.circle(885, 118, 24, NIGHT)
    for sx, sy in [(750, 120), (800, 200), (850, 100), (920, 220),
                   (760, 280), (900, 300), (830, 160), (770, 330)]:
        cv.circle(sx, sy, 3, WHITE)
    for sx, sy in [(740, 180), (780, 260), (860, 300), (920, 160),
                   (810, 320), (750, 90), (930, 260)]:
        cv.circle(sx, sy, 2, (200, 210, 235))
    cv.rect(824, 76, 836, 344, CREAM)
    cv.rect(716, 204, 944, 216, CREAM)
    cv.rect(690, 344, 970, 362, CREAM)

    # --- Christmas tree, left ---
    cv.rect(155, 560, 185, 650, WOOD)
    cv.poly([(55, 580), (285, 580), (170, 400)], TREE)
    cv.poly([(80, 480), (260, 480), (170, 330)], TREE_DARK)
    cv.poly([(105, 380), (235, 380), (170, 250)], TREE)
    cv.star(170, 228, 26, GOLD)
    for ox, oy, oc in [(120, 520, RED), (210, 500, GOLD), (150, 430, (70, 110, 200)),
                       (200, 420, RED), (170, 350, GOLD), (130, 360, RED),
                       (215, 450, (70, 110, 200)), (165, 540, GOLD),
                       (105, 560, (70, 110, 200)), (240, 540, RED)]:
        cv.circle(ox, oy, 10, oc)
        cv.circle(ox - 3, oy - 3, 3, WHITE)

    # --- string lights across the top ---
    bulbs = [RED, GOLD, (80, 160, 90), (70, 110, 200)]
    prev = None
    for i in range(13):
        t = i / 12.0
        x = int(300 + 400 * t)
        y = int(70 + 55 * math.sin(t * math.pi) + 20 * t)
        if prev is not None:
            cv.line(prev[0], prev[1], x, y, (30, 20, 14), 3)
        prev = (x, y)
        cv.circle(x, y + 10, 9, bulbs[i % 4])
        cv.circle(x - 3, y + 7, 3, WHITE)

    # --- rug under the table ---
    cv.ellipse(512, 958, 440, 62, (47, 79, 47))
    cv.ellipse(512, 958, 390, 50, (58, 95, 58))
    cv.ellipse(512, 958, 200, 26, (122, 32, 32))

    # --- the dog (body + head sit behind the table) ---
    # tail wagging out to the right, curved up
    cv.line(795, 615, 840, 575, DOG_DARK, 20)
    cv.line(840, 575, 872, 545, DOG_DARK, 18)
    cv.circle(874, 542, 24, DOG)
    # ears first so they tuck behind the head
    cv.ellipse(528, 395, 42, 88, DOG_DARK)
    cv.ellipse(752, 395, 42, 88, DOG_DARK)
    # body and chest
    cv.ellipse(640, 570, 175, 150, DOG)
    cv.ellipse(640, 630, 120, 90, DOG_LIGHT)
    # red collar with gold tag
    cv.rect(548, 492, 732, 516, RED)
    cv.circle(640, 522, 14, GOLD)
    cv.circle(640, 522, 6, (120, 90, 20))
    # head
    cv.circle(640, 380, 128, DOG)
    cv.circle(585, 430, 40, DOG_LIGHT)
    cv.circle(695, 430, 40, DOG_LIGHT)
    # Santa hat, knocked askew
    cv.poly([(545, 285), (715, 280), (610, 150)], RED)
    cv.circle(610, 148, 22, WHITE)
    cv.ellipse(630, 288, 100, 20, WHITE)
    # forehead wrinkles
    cv.line(560, 320, 610, 312, DOG_DARK, 3)
    cv.line(670, 312, 720, 320, DOG_DARK, 3)
    # wide guilty eyes, pupils shifted sideways (shifty look)
    for ex in (588, 692):
        cv.ellipse(ex, 348, 34, 38, NOSE)
        cv.ellipse(ex, 348, 30, 34, WHITE)
    cv.circle(578, 352, 12, NOSE)
    cv.circle(682, 352, 12, NOSE)
    cv.circle(574, 348, 4, WHITE)
    cv.circle(678, 348, 4, WHITE)
    # raised eyebrows, one higher than the other: "who, me?"
    cv.line(556, 296, 604, 282, NOSE, 6)
    cv.line(676, 292, 724, 302, NOSE, 6)
    # muzzle, nose, mouth
    cv.ellipse(640, 445, 82, 52, DOG_LIGHT)
    cv.ellipse(640, 420, 30, 20, NOSE)
    cv.circle(632, 414, 6, WHITE)
    cv.line(640, 440, 640, 458, NOSE, 4)
    cv.line(640, 458, 615, 470, NOSE, 4)
    cv.line(640, 458, 665, 470, NOSE, 4)
    # drumstick stolen mid-bite, sticking out of the mouth
    cv.ellipse(735, 455, 34, 22, TURKEY)
    cv.line(765, 450, 795, 440, WHITE, 8)
    cv.circle(798, 438, 10, WHITE)
    # gravy smear on the muzzle + a drip down the chin
    cv.ellipse(600, 470, 30, 12, GRAVY)
    cv.ellipse(675, 475, 24, 10, GRAVY)
    cv.rect(655, 480, 663, 505, GRAVY)
    cv.circle(659, 508, 8, GRAVY)

    # --- table + white cloth (covers the dog below y=620) ---
    cv.ellipse(512, 905, 450, 30, (90, 58, 32))
    cv.rect(90, 615, 934, 905, CREAM)
    cv.rect(90, 615, 934, 630, (255, 246, 230))
    for fx in (200, 400, 600, 800):
        cv.rect(fx, 700, fx + 6, 905, CREAM_DARK)
    cv.rect(90, 850, 934, 862, RED)
    cv.rect(90, 872, 934, 884, RED)

    # --- the ruined dinner, spread across the tabletop ---
    # turkey platter, tipped, bird sliding off
    cv.ellipse(400, 650, 150, 26, (216, 210, 192))
    cv.ellipse(400, 648, 130, 20, (200, 192, 172))
    cv.ellipse(390, 640, 95, 34, TURKEY)
    cv.ellipse(360, 628, 55, 16, (170, 110, 55))
    cv.line(430, 615, 450, 590, WHITE, 6)
    cv.circle(452, 588, 9, WHITE)
    cv.line(300, 625, 270, 600, WHITE, 6)
    cv.circle(268, 598, 10, WHITE)
    cv.line(480, 630, 510, 605, WHITE, 6)
    cv.circle(512, 603, 10, WHITE)
    # gravy puddle + drip down the cloth
    cv.ellipse(520, 662, 70, 14, GRAVY)
    cv.rect(540, 662, 552, 700, GRAVY)
    cv.circle(546, 704, 8, GRAVY)
    # mashed potato splats
    cv.circle(620, 655, 22, (250, 244, 230))
    cv.circle(645, 660, 16, (250, 244, 230))
    cv.circle(600, 662, 14, (250, 244, 230))
    # cranberry sauce splat
    cv.ellipse(700, 660, 45, 12, CRANBERRY)
    cv.circle(725, 655, 8, CRANBERRY)
    cv.circle(678, 656, 6, CRANBERRY)
    # smashed plates
    cv.poly([(170, 655), (210, 640), (225, 665)], WHITE)
    cv.poly([(240, 660), (270, 645), (280, 668)], WHITE)
    cv.poly([(820, 655), (855, 640), (865, 668)], WHITE)
    # tipped wine glass + spilled wine
    cv.ellipse(850, 640, 26, 14, (200, 200, 200))
    cv.ellipse(848, 642, 18, 8, (120, 10, 30))
    cv.line(850, 640, 885, 665, (200, 200, 200), 5)
    cv.ellipse(890, 668, 30, 8, (120, 10, 30))
    # knocked-over candle, flame out, thin smoke
    cv.rect(120, 640, 170, 652, (200, 40, 40))
    cv.rect(168, 640, 174, 652, GOLD)
    cv.circle(150, 632, 4, (160, 160, 160))
    cv.circle(146, 620, 4, (160, 160, 160))
    cv.circle(150, 608, 3, (160, 160, 160))
    # torn Christmas crackers
    cv.rect(240, 672, 300, 686, RED)
    cv.rect(740, 672, 800, 686, GOLD)
    # scattered peas and carrots
    for px, py in [(350, 668), (560, 668), (660, 670), (780, 664)]:
        cv.circle(px, py, 5, GREEN_LEAF)
    cv.rect(580, 666, 596, 672, (230, 120, 40))
    cv.rect(330, 664, 346, 670, (230, 120, 40))

    # --- paws on the table edge, one dipped in cranberry: red-pawed ---
    cv.ellipse(560, 668, 42, 24, DOG)
    cv.ellipse(730, 668, 42, 24, DOG)
    for tx in (545, 560, 575):
        cv.line(tx, 662, tx, 674, DOG_DARK, 3)
    for tx in (715, 730, 745):
        cv.line(tx, 662, tx, 674, DOG_DARK, 3)
    cv.ellipse(555, 662, 12, 8, CRANBERRY)
    # red paw-print trail down the tablecloth
    paw_print(cv, 430, 730, 1.0, CRANBERRY)
    paw_print(cv, 500, 775, 0.9, CRANBERRY)
    paw_print(cv, 575, 825, 0.8, CRANBERRY)
    paw_print(cv, 645, 838, 0.7, CRANBERRY)

    # --- caption banner ---
    cv.rect(70, 928, 954, 1006, (122, 20, 20))
    cv.rect(70, 928, 954, 932, GOLD)
    cv.rect(70, 1002, 954, 1006, GOLD)
    cv.rect(70, 928, 74, 1006, GOLD)
    cv.rect(950, 928, 954, 1006, GOLD)
    draw_text(cv, "IT WASN'T ME.", 512, 952, 8, WHITE)


def save_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        out += struct.pack(">I", zlib.crc32(typ + data) & 0xffffffff)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", comp) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out_dir = "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
        probe = os.path.join(out_dir, ".probe")
        with open(probe, "w") as f:
            f.write("ok")
        os.remove(probe)
    except OSError:
        out_dir = os.path.join(os.getcwd(), "output")
        os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "entry.png")
    cv = Canvas(W, H, WALL_TOP)
    draw_scene(cv)
    n = save_png(cv, out)
    print("wrote %s %d bytes" % (out, n))


if __name__ == "__main__":
    main()
