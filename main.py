#!/usr/bin/env python3
"""On Duty After Dark: retro-futuristic mission patch for a night-shift
autonomous operator. Stdlib-only renderer (zlib/struct PNG writer) so it
runs in any sandbox. Writes a 1024x1024 PNG to /output/entry.png when
that directory exists, else ./output/entry.png.

One glance should read it: a stitched circular patch, a gold crescent,
a robot operator with a glowing visor keeping watch, an orbit ring, and
a red banner lettered NIGHT SHIFT / OPERATOR.
"""
import math
import os
import struct
import zlib

W = H = 1024
NAVY = (16, 27, 58)
NAVY2 = (24, 42, 84)
CREAM = (246, 236, 205)
RED = (205, 62, 48)
ORANGE = (238, 135, 52)
GOLD = (244, 190, 74)
TEAL = (38, 150, 150)
TEAL_D = (22, 98, 108)
INK = (10, 16, 34)
WHITE = (255, 252, 240)

PX = bytearray(CREAM * (W * H))


def span(x0, x1, y, color):
    x0, x1 = max(0, int(x0)), min(W, int(x1))
    if x1 > x0 and 0 <= y < H:
        i = (y * W + x0) * 3
        PX[i:i + (x1 - x0) * 3] = bytes(color) * (x1 - x0)


def rect(x0, y0, x1, y1, color):
    for y in range(max(0, int(y0)), min(H, int(y1))):
        span(x0, x1, y, color)


def ellipse(box, fill, outline=None, width=6):
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = max(1.0, (x1 - x0) / 2), max(1.0, (y1 - y0) / 2)
    for y in range(int(y0), int(y1) + 1):
        t = (y - cy) / ry
        if abs(t) <= 1:
            dx = rx * math.sqrt(1 - t * t)
            span(cx - dx, cx + dx + 1, y, fill)
    if outline:
        for a in range(900):
            th = a / 900 * 2 * math.pi
            disc(cx + rx * math.cos(th), cy + ry * math.sin(th),
                 width / 2, outline)


def disc(cx, cy, r, color):
    ellipse([cx - r, cy - r, cx + r, cy + r], color)


def ring(cx, cy, r, width, color, a0=0, a1=360):
    steps = max(60, int(abs(a1 - a0) * 4))
    for i in range(steps + 1):
        th = math.radians(a0 + (a1 - a0) * i / steps)
        disc(cx + r * math.cos(th), cy + r * math.sin(th), width / 2, color)


def line(x0, y0, x1, y1, color, width=6):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0)))
    for i in range(steps + 1):
        t = i / steps
        disc(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, color)


def polygon(points, fill, outline=None, width=6):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
            if (ay <= y < by) or (by <= y < ay):
                nodes.append(ax + (y - ay) / (by - ay) * (bx - ax))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(nodes[i], nodes[i + 1] + 1, y, fill)
    if outline:
        for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
            line(ax, ay, bx, by, outline, width)


def rounded(box, radius, fill, outline=None, width=6):
    x0, y0, x1, y1 = box
    rect(x0 + radius, y0, x1 - radius, y1, fill)
    rect(x0, y0 + radius, x1, y1 - radius, fill)
    for cx, cy in [(x0 + radius, y0 + radius), (x1 - radius, y0 + radius),
                   (x0 + radius, y1 - radius), (x1 - radius, y1 - radius)]:
        disc(cx, cy, radius, fill)
    if outline:
        line(x0 + radius, y0, x1 - radius, y0, outline, width)
        line(x0 + radius, y1, x1 - radius, y1, outline, width)
        line(x0, y0 + radius, x0, y1 - radius, outline, width)
        line(x1, y0 + radius, x1, y1 - radius, outline, width)
        for cx, cy, a0 in [(x0 + radius, y0 + radius, 180),
                           (x1 - radius, y0 + radius, 270),
                           (x1 - radius, y1 - radius, 0),
                           (x0 + radius, y1 - radius, 90)]:
            ring(cx, cy, radius, width, outline, a0, a0 + 90)


def star(cx, cy, r, color):
    pts = []
    for i in range(8):
        th = math.radians(i * 45 - 90)
        rad = r if i % 2 == 0 else r * 0.34
        pts.append((cx + rad * math.cos(th), cy + rad * math.sin(th)))
    polygon(pts, color)


# 5x7 bitmap letters, only the glyphs the patch needs.
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    ":": [".....", "..#..", "..#..", ".....", "..#..", "..#..", "....."],
    " ": ["....."] * 7,
    "*": ["..#..", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "..#.."],
}


def text(cx, y, s, scale, color):
    width = len(s) * 6 * scale - scale
    x = cx - width / 2
    for ch in s:
        glyph = FONT[ch]
        for row, line_s in enumerate(glyph):
            for col, bit in enumerate(line_s):
                if bit == "#":
                    rect(x + col * scale, y + row * scale,
                         x + (col + 1) * scale, y + (row + 1) * scale, color)
        x += 6 * scale
    return width


def draw():
    cx = cy = 512
    # Patch body: red rim, cream stitch ring, navy field.
    disc(cx, cy, 486, RED)
    disc(cx, cy, 452, CREAM)
    disc(cx, cy, 428, NAVY)
    for i in range(72):  # dashed stitching on the cream ring
        th = math.radians(i * 5)
        if i % 2 == 0:
            disc(cx + 440 * math.cos(th), cy + 440 * math.sin(th), 5, RED)
    # Screen-print sunburst bands behind the operator.
    for r, col in [(400, NAVY2), (330, NAVY), (262, NAVY2)]:
        ring(cx, 470, r, 34, col, 180, 360)
    # Stars.
    for x, y, r in [(250, 300, 17), (790, 270, 20), (715, 205, 13),
                    (315, 205, 12), (845, 430, 13), (180, 470, 12)]:
        star(x, y, r, GOLD)
    # Gold crescent, upper left.
    disc(305, 330, 105, GOLD)
    disc(352, 300, 92, NAVY)
    star(392, 392, 22, ORANGE)
    # Orbit ring sweeping behind the head.
    for i in range(361):
        th = math.radians(i)
        x = cx + 330 * math.cos(th)
        y = 500 + 118 * math.sin(th) - 58 * math.cos(th)
        if math.sin(th) < 0.25:
            disc(x, y, 7, TEAL)
    disc(842, 408, 20, ORANGE)  # satellite on the orbit
    disc(842, 408, 9, CREAM)
    # Operator: shoulders, neck, head.
    polygon([(330, 800), (385, 650), (639, 650), (694, 800)], TEAL_D, INK, 8)
    polygon([(430, 800), (470, 668), (554, 668), (594, 800)], NAVY2)
    rect(482, 600, 542, 665, TEAL_D)
    line(482, 600, 482, 665, INK, 7)
    line(542, 600, 542, 665, INK, 7)
    # Ear dials.
    disc(392, 478, 34, ORANGE)
    disc(392, 478, 17, CREAM)
    disc(632, 478, 34, ORANGE)
    disc(632, 478, 17, CREAM)
    # Head: cream dome, teal face plate.
    rounded([398, 300, 626, 620], 92, CREAM, INK, 9)
    rounded([430, 392, 594, 588], 64, TEAL, INK, 7)
    # Antenna with a star tip.
    line(512, 302, 512, 218, CREAM, 12)
    star(512, 196, 34, GOLD)
    disc(512, 196, 9, RED)
    # Visor: one calm glowing eye-band, awake all night.
    rounded([458, 438, 566, 492], 26, INK)
    disc(488, 465, 13, GOLD)
    disc(536, 465, 13, GOLD)
    # Mouth grille.
    for i in range(4):
        line(482 + i * 20, 528, 482 + i * 20, 556, INK, 8)
    # Chest console: gauge + buttons, the shift in miniature.
    rounded([452, 700, 572, 782], 18, CREAM, INK, 6)
    ring(492, 742, 24, 7, TEAL_D, 180, 360)
    line(492, 742, 508, 724, RED, 7)
    disc(492, 742, 6, INK)
    for i, col in enumerate([RED, GOLD, TEAL]):
        disc(540, 716 + i * 26, 9, col)
    # Top lettering inside the field.
    text(cx, 128, "ON DUTY AFTER DARK", 5, CREAM)
    # Red banner across the base with the title.
    polygon([(212, 782), (812, 782), (852, 850), (812, 918),
             (212, 918), (172, 850)], RED, INK, 8)
    polygon([(212, 782), (172, 850), (212, 918), (258, 850)], ORANGE)
    polygon([(812, 782), (852, 850), (812, 918), (766, 850)], ORANGE)
    text(cx, 800, "NIGHT SHIFT", 9, WHITE)
    text(cx, 876, "OPERATOR * 03:00", 4, CREAM)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += PX[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    draw()
    out = "/output" if os.path.isdir("/output") else "output"
    os.makedirs(out, exist_ok=True)
    size = write_png(os.path.join(out, "entry.png"))
    print(f"wrote {out}/entry.png {W}x{H} {size} bytes")


if __name__ == "__main__":
    main()
