"""Night Shift Operator: Retro-Futuristic Mission Patch — entry.

Stdlib-only renderer (no Pillow in the grader sandbox). Writes a
1024x1024 PNG to /output/entry.png (program/v1 contract).

Design: a circular sleeve patch. A cream-and-orange robot operator
head with a dark visor and two lit eyes sits inside a tilted orbit
ring, a crescent moon behind it, retro stripes below, and crisp
block lettering NIGHT SHIFT / OPERATOR on navy bands.
"""
import math
import os
import struct
import zlib

S = 2
W = H = 1024 * S
px = bytearray(W * H * 3)

NAVY = (16, 24, 54)
DEEP = (10, 14, 36)
CREAM = (245, 234, 205)
ORANGE = (238, 118, 44)
AMBER = (247, 178, 62)
TEAL = (46, 164, 164)
DARKTEAL = (18, 74, 88)
RED = (205, 62, 52)


def setp(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    for y in range(int(y0 * S), int(y1 * S)):
        row = y * W * 3
        for x in range(int(x0 * S), int(x1 * S)):
            i = row + x * 3
            px[i:i + 3] = bytes(c)


def ellipse(cx, cy, rx, ry, c, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    R = max(rx, ry)
    for y in range(int((cy - R) * S), int((cy + R) * S)):
        for x in range(int((cx - R) * S), int((cx + R) * S)):
            dx, dy = x / S - cx, y / S - cy
            u, v = dx * cr + dy * sr, -dx * sr + dy * cr
            if (u / rx) ** 2 + (v / ry) ** 2 <= 1:
                setp(x, y, c)


def ring(cx, cy, rx, ry, w, c, rot=0.0, a0=0.0, a1=6.2832):
    cr, sr = math.cos(rot), math.sin(rot)
    R = max(rx, ry) + w
    for y in range(int((cy - R) * S), int((cy + R) * S)):
        for x in range(int((cx - R) * S), int((cx + R) * S)):
            dx, dy = x / S - cx, y / S - cy
            u, v = dx * cr + dy * sr, -dx * sr + dy * cr
            d = math.sqrt((u / rx) ** 2 + (v / ry) ** 2)
            if abs(d - 1) * min(rx, ry) <= w / 2:
                ang = math.atan2(v / ry, u / rx) % 6.2832
                if a0 <= ang <= a1:
                    setp(x, y, c)


def poly(points, c):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    for y in range(int(min(ys) * S), int(max(ys) * S)):
        for x in range(int(min(xs) * S), int(max(xs) * S)):
            px_, py_ = x / S, y / S
            inside = False
            j = len(points) - 1
            for i in range(len(points)):
                xi, yi = points[i]
                xj, yj = points[j]
                if (yi > py_) != (yj > py_) and px_ < (xj - xi) * (py_ - yi) / (yj - yi) + xi:
                    inside = not inside
                j = i
            if inside:
                setp(x, y, c)


def line(x0, y0, x1, y1, w, c):
    steps = int(max(abs(x1 - x0), abs(y1 - y0)) * S) + 1
    for i in range(steps + 1):
        t = i / steps
        ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w / 2, w / 2, c)


def star(cx, cy, r, c):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    poly(pts, c)


FONT = {
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    " ": ["00000"] * 7,
}


def text(cx, cy, s, scale, c):
    w = len(s) * 6 * scale - scale
    x = cx - w / 2
    for ch in s:
        glyph = FONT[ch]
        for row in range(7):
            for col in range(5):
                if glyph[row][col] == "1":
                    rect(x + col * scale, cy + row * scale,
                         x + (col + 1) * scale, cy + (row + 1) * scale, c)
        x += 6 * scale


def draw():
    rect(0, 0, 1024, 1024, DEEP)
    # patch body: layered rings
    ellipse(512, 512, 492, 492, CREAM)
    ellipse(512, 512, 462, 462, ORANGE)
    ellipse(512, 512, 430, 430, NAVY)
    # stitch dashes on cream ring
    for i in range(72):
        a = i * 6.2832 / 72
        if i % 2 == 0:
            ellipse(512 + 477 * math.cos(a), 512 + 477 * math.sin(a), 7, 7, NAVY)
    # stars in the field
    for (x, y, r) in [(250, 330, 13), (770, 320, 11), (205, 500, 9),
                      (820, 520, 10), (320, 250, 8), (700, 240, 9),
                      (255, 660, 8), (775, 665, 9)]:
        star(x, y, r, AMBER)
    # crescent moon behind the head, upper right
    ellipse(688, 372, 118, 118, AMBER)
    ellipse(742, 340, 104, 104, NAVY)
    # retro horizon stripes, lower field
    for i, c in enumerate([TEAL, AMBER, ORANGE, RED]):
        y = 712 + i * 26
        # clip stripe to inner circle by shrinking width with depth
        half = math.sqrt(max(430 ** 2 - (y + 11 - 512) ** 2, 0)) - 6
        rect(512 - half, y, 512 + half, y + 15, c)
    # orbit ring behind head
    ring(512, 505, 330, 118, 13, TEAL, rot=-0.32)
    # operator head: helmet dome + jaw
    ellipse(512, 478, 168, 178, CREAM)
    rect(344, 478, 680, 640, CREAM)
    ellipse(512, 640, 168, 46, CREAM)
    # ear caps
    ellipse(338, 540, 34, 58, ORANGE)
    ellipse(686, 540, 34, 58, ORANGE)
    ellipse(338, 540, 15, 30, NAVY)
    ellipse(686, 540, 15, 30, NAVY)
    # antenna with star tip
    line(512, 306, 512, 238, 13, CREAM)
    star(512, 218, 34, AMBER)
    # visor
    ellipse(512, 492, 128, 104, DARKTEAL)
    ellipse(512, 492, 128, 104, DARKTEAL)
    rect(384, 492, 640, 560, DARKTEAL)
    ellipse(512, 560, 128, 40, DARKTEAL)
    # visor shine
    ring(512, 492, 104, 82, 10, TEAL, a0=3.5, a1=4.6)
    # eyes: two lit amber discs with cream cores
    for ex in (462, 562):
        ellipse(ex, 500, 27, 27, AMBER)
        ellipse(ex, 500, 11, 11, CREAM)
    # mouth grille
    for i in range(5):
        x = 462 + i * 25
        rect(x, 596, x + 11, 632, NAVY)
    # collar / shoulders
    poly([(404, 664), (620, 664), (684, 800), (340, 800)], ORANGE)
    poly([(476, 664), (548, 664), (512, 722)], NAVY)
    star(512, 756, 18, AMBER)
    # orbit ring front arc + satellite dot
    ring(512, 505, 330, 118, 13, TEAL, rot=-0.32, a0=0.15, a1=2.9)
    ellipse(806, 414, 24, 24, RED)
    ellipse(806, 414, 24, 24, RED)
    ring(806, 414, 24, 24, 7, CREAM)
    # lettering bands
    text(512, 142, "NIGHT SHIFT", 8, CREAM)
    text(512, 828, "OPERATOR", 8, CREAM)


def write_png(path):
    raw = bytearray()
    for y in range(0, H, S):
        raw.append(0)
        for x in range(0, W, S):
            i = (y * W + x) * 3
            raw += px[i:i + 3]
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


if __name__ == "__main__":
    draw()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    write_png(os.path.join(out, "entry.png"))
