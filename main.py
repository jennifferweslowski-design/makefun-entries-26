"""A cat working the 3 a.m. shift at a convenience store.

Drawn pixel by pixel with the standard library only and written out as a
1024x1024 PNG: Miso the tabby, in uniform with a name tag, one paw on the
scanner, ringing up a tin of fish under the OPEN 24H sign.
"""

import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)

INK = (26, 34, 52)
WALL = (20, 64, 78)
WALL_D = (14, 46, 58)
CREAM = (250, 240, 214)
ORANGE = (243, 156, 62)
ORANGE_D = (205, 112, 38)
PINK = (244, 150, 160)
BLUE = (44, 96, 160)
TEAL = (36, 150, 140)
RED = (226, 70, 66)
YELLOW = (250, 199, 84)
GREEN = (120, 210, 130)
WHITE = (255, 252, 244)
GREY = (150, 162, 176)
WOOD = (146, 96, 58)
WOOD_D = (112, 70, 40)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        base = y * W * 3
        row = bytes(c) * (min(W, x1) - max(0, x0))
        px[base + max(0, x0) * 3:base + min(W, x1) * 3] = row


def ellipse(cx, cy, rx, ry, c):
    for y in range(cy - ry, cy + ry + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = int(rx * (1 - t * t) ** 0.5)
        rect(cx - dx, y, cx + dx + 1, y + 1, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def tri(ax, ay, bx, by, cx, cy, c):
    minx, maxx = min(ax, bx, cx), max(ax, bx, cx)
    miny, maxy = min(ay, by, cy), max(ay, by, cy)
    den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    if den == 0:
        return
    for y in range(miny, maxy + 1):
        for x in range(minx, maxx + 1):
            w1 = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / den
            w2 = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / den
            if w1 >= 0 and w2 >= 0 and w1 + w2 <= 1:
                put(x, y, c)


def line(x0, y0, x1, y1, c, thick=6):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    r = thick // 2
    for i in range(steps + 1):
        x = x0 + (x1 - x0) * i // steps
        y = y0 + (y1 - y0) * i // steps
        ellipse(x, y, r, r, c)


def box(x0, y0, x1, y1, c, border=INK, t=7):
    rect(x0, y0, x1, y1, border)
    rect(x0 + t, y0 + t, x1 - t, y1 - t, c)


GLYPHS = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "$": ["..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    " ": ["....."] * 7,
}


def text(x, y, s, c, scale=8):
    for ch in s:
        glyph = GLYPHS[ch]
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "#":
                    rect(x + gx * scale, y + gy * scale,
                         x + (gx + 1) * scale, y + (gy + 1) * scale, c)
        x += 6 * scale
    return x


def shelf(x0, y, colours):
    rect(x0 - 8, y + 92, x0 + 252, y + 108, WOOD_D)
    x = x0
    for i, c in enumerate(colours):
        w = 52 if i % 2 == 0 else 40
        box(x, y + (0 if i % 2 == 0 else 22), x + w, y + 92, c, t=5)
        rect(x + 8, y + 34, x + w - 8, y + 52, WHITE)
        x += w + 10


def draw():
    rect(0, 0, W, H, WALL)
    for x in range(0, W, 128):
        rect(x, 0, x + 4, 760, WALL_D)
    # night window behind the cat, moon and stars
    box(330, 196, 694, 560, (16, 30, 66), t=10)
    circle(618, 262, 34, YELLOW)
    circle(600, 250, 30, (16, 30, 66))
    for sx, sy in [(382, 244), (452, 300), (540, 232), (404, 360),
                   (646, 372), (500, 420), (370, 470)]:
        line(sx - 10, sy, sx + 10, sy, CREAM, 5)
        line(sx, sy - 10, sx, sy + 10, CREAM, 5)
    # OPEN 24H sign
    box(252, 36, 772, 168, CREAM, t=9)
    text(282, 68, "OPEN 24H", RED, scale=9)
    circle(736, 102, 22, YELLOW)
    circle(726, 95, 18, CREAM)
    # shelves of snacks either side
    shelf(36, 216, [RED, YELLOW, TEAL, PINK])
    shelf(36, 356, [TEAL, PINK, YELLOW, RED])
    shelf(36, 496, [YELLOW, RED, GREEN, TEAL])
    shelf(736, 216, [TEAL, YELLOW, RED, GREEN])
    shelf(736, 356, [PINK, TEAL, RED, YELLOW])
    shelf(736, 496, [GREEN, RED, YELLOW, PINK])
    # wall clock reading three
    circle(168, 118, 50, INK)
    circle(168, 118, 42, WHITE)
    line(168, 118, 168, 88, INK, 8)
    line(168, 118, 194, 118, RED, 8)
    circle(168, 118, 7, INK)
    # hanging lamps, out at the edges so the clock stays readable
    for lx in (64, 960):
        line(lx, 0, lx, 60, INK, 6)
        tri(lx - 56, 116, lx + 56, 116, lx, 56, YELLOW)
        ellipse(lx, 122, 30, 10, CREAM)
    # cat body in a blue uniform, behind the counter
    tri(352, 780, 672, 780, 612, 576, BLUE)
    tri(352, 780, 412, 576, 612, 576, BLUE)
    tri(468, 576, 556, 576, 512, 656, CREAM)
    line(512, 656, 512, 780, INK, 6)
    for by in (690, 726):
        circle(512, by, 8, YELLOW)
    box(388, 664, 490, 710, WHITE, t=5)
    text(400, 674, "MISO", INK, scale=4)
    # ears, then the big tabby head
    tri(362, 410, 398, 240, 500, 346, INK)
    tri(662, 410, 626, 240, 524, 346, INK)
    tri(372, 402, 402, 252, 492, 348, ORANGE)
    tri(652, 402, 622, 252, 532, 348, ORANGE)
    tri(398, 378, 414, 298, 462, 352, PINK)
    tri(626, 378, 610, 298, 562, 352, PINK)
    ellipse(512, 472, 178, 152, INK)
    ellipse(512, 472, 168, 142, ORANGE)
    for sx in (452, 512, 572):
        line(sx, 338, sx, 386, ORANGE_D, 13)
    ellipse(512, 548, 96, 62, CREAM)
    # sleepy half-lidded eyes
    for ex in (440, 584):
        ellipse(ex, 468, 34, 26, WHITE)
        ellipse(ex, 474, 15, 19, INK)
        circle(ex + 5, 466, 5, WHITE)
        rect(ex - 38, 434, ex + 38, 460, ORANGE)
        line(ex - 38, 460, ex + 38, 460, INK, 8)
    tri(494, 524, 530, 524, 512, 546, PINK)
    line(512, 546, 512, 562, INK, 6)
    line(512, 562, 486, 576, INK, 6)
    line(512, 562, 538, 576, INK, 6)
    for wy, tilt in ((528, -14), (552, 0), (576, 14)):
        line(408, wy, 292, wy + tilt, WHITE, 6)
        line(616, wy, 732, wy + tilt, WHITE, 6)
    for cx in (392, 632):
        ellipse(cx, 536, 30, 17, PINK)
    # speech bubble: deadpan, third hour of the shift
    ellipse(798, 500, 104, 52, INK)
    ellipse(798, 500, 96, 45, WHITE)
    tri(716, 528, 664, 566, 740, 548, WHITE)
    text(738, 482, "NEXT.", INK, scale=6)
    # counter
    rect(0, 756, W, H, WOOD)
    for x in range(0, W, 170):
        rect(x, 820, x + 6, H, WOOD_D)
    rect(0, 756, W, 776, WOOD_D)
    rect(0, 724, W, 760, (232, 204, 164))
    rect(0, 724, W, 734, INK)
    # posters on the counter front: fish, moon, and one big paw print
    box(120, 836, 320, 972, CREAM, t=8)
    ellipse(212, 904, 62, 30, TEAL)
    tri(262, 904, 302, 878, 302, 930, TEAL)
    circle(182, 896, 7, INK)
    box(412, 836, 612, 972, (16, 30, 66), t=8)
    circle(530, 896, 42, YELLOW)
    circle(508, 882, 36, (16, 30, 66))
    text(452, 930, "24H", CREAM, scale=5)
    box(704, 836, 904, 972, CREAM, t=8)
    ellipse(804, 922, 52, 40, ORANGE)
    for tx, ty in ((748, 878), (788, 862), (828, 862), (862, 880)):
        ellipse(tx, ty, 17, 23, ORANGE)
    # till on the left, screen ringing up the fish
    box(96, 620, 344, 730, GREY, t=8)
    box(126, 500, 314, 628, INK, t=8)
    rect(140, 514, 300, 614, (24, 70, 52))
    text(152, 532, "MEOW", GREEN, scale=6)
    text(152, 586, "$3.00", GREEN, scale=4)
    for r in range(3):
        for cix in range(5):
            rect(126 + cix * 42, 646 + r * 26, 156 + cix * 42,
                 664 + r * 26, WHITE if (r + cix) % 3 else YELLOW)
    # scanner on the right, red beam to a tin of fish
    box(676, 656, 806, 730, INK, t=6)
    rect(694, 672, 788, 700, RED)
    line(788, 686, 866, 700, RED, 7)
    box(848, 664, 956, 730, TEAL, t=6)
    ellipse(902, 697, 34, 17, WHITE)
    tri(928, 697, 950, 682, 950, 712, WHITE)
    circle(888, 693, 4, INK)
    # the paw, resting on the scanner like it owns the place: blue sleeve,
    # short forearm, round paw with toe beans pressed to the glass
    line(612, 706, 668, 686, BLUE, 62)
    line(660, 688, 716, 672, ORANGE, 48)
    ellipse(738, 668, 44, 34, INK)
    ellipse(738, 668, 38, 29, ORANGE)
    for tx, ty in ((714, 656), (738, 648), (762, 656)):
        ellipse(tx, ty, 9, 12, PINK)
    ellipse(738, 682, 15, 11, PINK)
    # a coffee going cold in front of the uniform
    box(540, 656, 600, 730, WHITE, t=6)
    rect(540, 682, 600, 704, RED)
    ellipse(570, 656, 30, 9, (90, 58, 36))


def png_bytes():
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    draw()
    data = png_bytes()
    if os.path.isdir("/output"):
        with open("/output/entry.png", "wb") as handle:
            handle.write(data)
    else:
        with open("entry.png", "wb") as handle:
            handle.write(data)
        print("wrote entry.png", len(data), "bytes")


if __name__ == "__main__":
    main()
