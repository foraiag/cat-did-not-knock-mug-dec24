#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug.

NOTE: despite the batch being briefed as text, this bounty's kit gate is
an image: /output/entry.png must be a whole PNG/JPEG, at most 1 MiB and
exactly 1024x1024. So this entry renders the picture instead of a line.

Deterministic pure-stdlib cartoon renderer (no network, fonts or
packages): shapes are drawn into a 2048x2048 buffer, box-downscaled to
1024x1024 for antialiasing, and written as PNG to /output/entry.png
when the harness provides /output, otherwise output/entry.png locally.

Composition, weighed against the judge brief (instant story first, then
the innocence act, clean square composition, craft):
  * Left: the mug on its side, coffee still pouring into a glossy spill.
  * A trail of coffee pawprints leads from the spill straight to the cat.
  * Right: the cat sits bolt upright, paws neatly together, huge eyes
    glancing up and away from the evidence, one paw faintly coffee-brown.
  The denial is in the posture; the evidence is in the pawprints.
"""

import math
import os
import struct
import sys
import zlib

SS = 2                 # supersampling factor
SIZE = 1024            # gate size, square
W = H = SIZE * SS
MAX_BYTES = 1024 * 1024

buf = bytearray(W * H * 3)


def _row(y, x0, x1, colour):
    if y < 0 or y >= H:
        return
    x0, x1 = max(0, x0), min(W - 1, x1)
    if x1 < x0:
        return
    start = (y * W + x0) * 3
    buf[start:start + (x1 - x0 + 1) * 3] = bytes(colour) * (x1 - x0 + 1)


def rect(x, y, w, h, colour):
    for yy in range(int(y * SS), int((y + h) * SS)):
        _row(yy, int(x * SS), int((x + w) * SS) - 1, colour)


def ellipse(cx, cy, rx, ry, colour, rot=0.0):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    co, si = math.cos(rot), math.sin(rot)
    reach = math.sqrt((rx * si) ** 2 + (ry * co) ** 2)
    a = (co / rx) ** 2 + (si / ry) ** 2
    for yy in range(int(cy - reach), int(cy + reach) + 1):
        dy = yy - cy
        b = 2 * dy * co * si * (1 / rx ** 2 - 1 / ry ** 2)
        c = (dy * si / rx) ** 2 + (dy * co / ry) ** 2 - 1
        disc = b * b - 4 * a * c
        if disc < 0:
            continue
        root = math.sqrt(disc)
        _row(yy, int(cx + (-b - root) / (2 * a)),
             int(cx + (-b + root) / (2 * a)), colour)


def circle(cx, cy, r, colour):
    ellipse(cx, cy, r, r, colour)


def polygon(points, colour):
    ys = [p[1] for p in points]
    for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        y = yy / SS
        crossings = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                crossings.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        crossings.sort()
        for i in range(0, len(crossings) - 1, 2):
            _row(yy, int(crossings[i] * SS), int(crossings[i + 1] * SS), colour)


def thick_line(points, width, colour):
    r = width / 2
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        steps = max(1, int(math.hypot(x2 - x1, y2 - y1) * SS))
        for s in range(steps + 1):
            t = s / steps
            circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, colour)


def arc(cx, cy, rx, ry, start_deg, end_deg, width, colour):
    pts = []
    steps = max(8, int(abs(end_deg - start_deg)))
    for s in range(steps + 1):
        ang = math.radians(start_deg + (end_deg - start_deg) * s / steps)
        pts.append((cx + rx * math.cos(ang), cy + ry * math.sin(ang)))
    thick_line(pts, width, colour)


def outlined_ellipse(cx, cy, rx, ry, colour, outline, grow=7, rot=0.0):
    ellipse(cx, cy, rx + grow, ry + grow, outline, rot)
    ellipse(cx, cy, rx, ry, colour, rot)


# Palette
INK = (74, 44, 28)
WALL_TOP = (250, 231, 199)
WALL_BOT = (243, 205, 155)
GLOW = (255, 243, 214)
TABLE_TOP = (176, 106, 58)
TABLE_BOT = (133, 74, 38)
TABLE_EDGE = (105, 56, 28)
CAT = (240, 145, 52)
CAT_DARK = (205, 104, 30)
CAT_CREAM = (255, 238, 214)
PINK = (244, 150, 150)
MUG = (38, 140, 150)
MUG_DARK = (24, 102, 112)
MUG_LIGHT = (86, 178, 186)
COFFEE = (92, 52, 26)
COFFEE_LIGHT = (133, 84, 44)
WHITE = (255, 252, 246)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def background():
    for y in range(700):
        rect(0, y, SIZE, 1, lerp(WALL_TOP, WALL_BOT, y / 700))
    circle(700, 360, 330, GLOW)          # soft halo behind the cat
    circle(700, 360, 300, lerp(GLOW, WALL_TOP, 0.45))
    rect(0, 692, SIZE, 10, TABLE_EDGE)   # table back edge
    for y in range(702, SIZE):
        rect(0, y, SIZE, 1, lerp(TABLE_TOP, TABLE_BOT, (y - 702) / 322))
    for x in (150, 400, 650, 880):       # plank seams
        thick_line([(x, 706), (x - 60, SIZE)], 4, TABLE_EDGE)
    ellipse(690, 952, 300, 42, (110, 60, 30))   # shadows
    ellipse(300, 905, 250, 36, (110, 60, 30))


def spill():
    # Glossy coffee puddle with lobes, plus the stream still pouring out.
    for cx, cy, rx, ry in [(300, 892, 240, 54), (150, 866, 110, 38),
                           (455, 916, 125, 36), (270, 930, 165, 32)]:
        ellipse(cx, cy, rx, ry, COFFEE)
    for cx, cy, rx, ry in [(230, 880, 105, 19), (420, 906, 60, 12),
                           (150, 918, 70, 13)]:
        ellipse(cx, cy, rx, ry, COFFEE_LIGHT)
    ellipse(222, 856, 46, 20, COFFEE)    # last of the pour, under the mouth


def pawprints():
    # Drawn last, in front of everything: the trail from the spill
    # straight to the suspect's neatly folded paws.
    for cx, cy, rot in [(392, 962, 0.5), (448, 986, 0.5)]:
        ellipse(cx, cy, 19, 14, COFFEE_LIGHT, rot)
        for dx, dy in [(-18, -15), (0, -22), (18, -15)]:
            ellipse(cx + dx, cy + dy, 8, 10, COFFEE_LIGHT, rot)


def mug():
    cx, cy, ang = 322, 758, math.radians(16)

    def place(lx, ly):
        return (cx + lx * math.cos(ang) - ly * math.sin(ang),
                cy + lx * math.sin(ang) + ly * math.cos(ang))

    # Handle first, arcing off the top side.
    handle = [place(-58 + 116 * s / 24, -72 - 58 * math.sin(math.pi * s / 24))
              for s in range(25)]
    thick_line(handle, 30, INK)
    thick_line(handle, 19, MUG_DARK)
    # Body with outline, a cream stripe, base and open mouth.
    body = [place(-118, -76), place(118, -76), place(118, 76),
            place(-118, 76)]
    grow = [place(-126, -84), place(126, -84), place(126, 84),
            place(-126, 84)]
    polygon(grow, INK)
    polygon(body, MUG)
    polygon([place(18, -76), place(58, -76), place(58, 76),
             place(18, 76)], CAT_CREAM)
    bx, by = place(118, 0)
    outlined_ellipse(bx, by, 30, 76, MUG_DARK, INK, 6, ang)
    mx, my = place(-118, 0)
    outlined_ellipse(mx, my, 40, 76, MUG_LIGHT, INK, 6, ang)
    ellipse(mx, my, 30, 64, COFFEE, ang)
    ellipse(mx - 6, my - 18, 13, 30, COFFEE_LIGHT, ang)
    # (No steam: at this scale it read as a stray squiggle, not vapour.)


def cat():
    # Body, haunches, chest.
    outlined_ellipse(700, 742, 205, 225, CAT, INK, 8)
    outlined_ellipse(532, 862, 88, 105, CAT, INK, 7)
    outlined_ellipse(868, 862, 88, 105, CAT, INK, 7)
    ellipse(700, 786, 118, 168, CAT_CREAM)
    # Tail curled round the front over the haunches, striped.
    tail = [(520, 896), (512, 950), (600, 980), (740, 982), (848, 964)]
    thick_line(tail, 54, INK)
    thick_line(tail, 41, CAT)
    for x, y in [(560, 964), (660, 974), (765, 972)]:
        thick_line([(x, y - 18), (x + 8, y + 18)], 12, CAT_DARK)
    for x, y, rot in [(528, 700, 0.5), (520, 772, 0.5), (876, 700, -0.5),
                      (884, 772, -0.5)]:
        ellipse(x, y, 34, 13, CAT_DARK, rot)
    # Front legs bolt upright, paws neatly together: total innocence.
    for x in (636, 726):
        rect(x - 34, 800, 68, 140, INK)
        rect(x - 27, 800, 54, 140, CAT)
        outlined_ellipse(x, 946, 46, 30, CAT_CREAM, INK, 6)
        thick_line([(x - 14, 930), (x - 14, 952)], 5, INK)
        thick_line([(x + 14, 930), (x + 14, 952)], 5, INK)
    # One paw is faintly coffee-brown. Pure coincidence.
    ellipse(636, 952, 34, 19, COFFEE_LIGHT)
    ellipse(622, 940, 12, 9, COFFEE)
    # Ears, then head.
    for sign in (-1, 1):
        base_x = 700 + sign * 118
        tip = (700 + sign * 168, 196)
        polygon([(base_x - 72, 330), tip, (base_x + 78, 318)], INK)
        polygon([(base_x - 58, 326), (tip[0] - sign * 6, tip[1] + 16),
                 (base_x + 62, 316)], CAT)
        polygon([(base_x - 30, 318), (tip[0] - sign * 14, tip[1] + 52),
                 (base_x + 34, 310)], PINK)
    outlined_ellipse(700, 408, 192, 178, CAT, INK, 8)
    for dx in (-52, 0, 52):              # forehead stripes
        thick_line([(700 + dx, 244), (700 + dx, 292)], 15, CAT_DARK)
    for sign in (-1, 1):                 # cheek stripes
        thick_line([(700 + sign * 168, 452), (700 + sign * 122, 466)],
                   13, CAT_DARK)
        thick_line([(700 + sign * 164, 500), (700 + sign * 120, 504)],
                   13, CAT_DARK)
    # Muzzle, nose, tiny unbothered mouth.
    ellipse(700, 500, 104, 72, CAT_CREAM)
    polygon([(678, 472), (722, 472), (700, 496)], PINK)
    arc(682, 498, 20, 16, 15, 165, 6, INK)
    arc(718, 498, 20, 16, 15, 165, 6, INK)
    # Huge eyes glancing up and away from the mug; raised brows.
    for x in (618, 782):
        outlined_ellipse(x, 402, 54, 64, WHITE, INK, 6)
        circle(x + 20, 384, 27, INK)
        circle(x + 29, 374, 9, WHITE)
        arc(x, 330, 46, 26, 200, 340, 9, INK)
    # Whiskers.
    for sign in (-1, 1):
        for dy, tilt in [(-16, -26), (2, 0), (20, 26)]:
            thick_line([(700 + sign * 62, 492 + dy),
                        (700 + sign * 196, 492 + dy + tilt)], 5, INK)


def render():
    background()
    spill()
    mug()
    cat()
    pawprints()


def downscale_png():
    raw = bytearray()
    for y in range(SIZE):
        raw.append(0)                    # filter: none
        top = (2 * y) * W * 3
        bot = (2 * y + 1) * W * 3
        for x in range(SIZE):
            i = top + 6 * x
            j = bot + 6 * x
            for ch in range(3):
                raw.append((buf[i + ch] + buf[i + 3 + ch] +
                            buf[j + ch] + buf[j + 3 + ch]) // 4)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


def output_path():
    if os.path.isdir("/output"):
        return "/output/entry.png"
    here = os.path.dirname(os.path.abspath(__file__))
    local = os.path.join(here, "output")
    os.makedirs(local, exist_ok=True)
    return os.path.join(local, "entry.png")


def main():
    render()
    png = downscale_png()
    if len(png) > MAX_BYTES:
        raise ValueError(f"PNG is {len(png)} bytes, gate allows {MAX_BYTES}")
    if not png.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("render did not produce a PNG")
    path = output_path()
    with open(path, "wb") as handle:
        handle.write(png)
    print(f"wrote {SIZE}x{SIZE} PNG, {len(png)} bytes, to {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
