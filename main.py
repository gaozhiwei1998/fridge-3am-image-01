"""Entry for make.fun competition u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d.

Writes one 1024x1024 PNG to /output/entry.png: inside a fridge at
3 a.m., where the food is living its secret night life.

The scene, readable at thumbnail size: the fridge door stands open
in a dark kitchen, its light spilling out. On the top shelf a milk
carton stands guard, saluting, while a cheese wedge in sunglasses
keeps watch beside it. On the middle shelf three leftover containers
hold a meeting around a bottle-cap table, one of them pointing at
the agenda. Below them a cake with a slice already missing tiptoes
away on little feet, crumbs trailing behind it, eyes sliding
sideways: it was never touched, obviously. An egg carton sleeps
through all of it. A wall clock shows three o'clock.

Everything is drawn with a small pure-standard-library rasteriser
(rectangles, ellipses, polygons, thick lines) on a 2048 canvas that
is box-downscaled to 1024 for smooth edges, then encoded as PNG
with zlib. No image library is needed in the grader's sandbox.
"""
import os
import struct
import zlib

S = 2  # supersample factor
W = H = 1024 * S
canvas = bytearray(W * H * 3)


def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        canvas[i:i + 3] = bytes(color)


def rect(x0, y0, x1, y1, color):
    x0, y0, x1, y1 = [int(v * S) for v in (x0, y0, x1, y1)]
    row = bytes(color) * max(0, x1 - x0)
    for y in range(max(0, y0), min(H, y1)):
        i = (y * W + max(0, x0)) * 3
        canvas[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, color):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for y in range(int(cy - ry), int(cy + ry) + 1):
        if not 0 <= y < H:
            continue
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        half = rx * (1 - t * t) ** 0.5
        x0, x1 = int(cx - half), int(cx + half)
        row = bytes(color) * max(0, x1 - x0)
        i = (y * W + max(0, x0)) * 3
        canvas[i:i + len(row)] = row


def circle(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def polygon(points, color):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        if not 0 <= y < H:
            continue
        nodes = []
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            x0, x1 = int(nodes[i]), int(nodes[i + 1])
            row = bytes(color) * max(0, x1 - x0)
            j = (y * W + max(0, x0)) * 3
            canvas[j:j + len(row)] = row


def line(x0, y0, x1, y1, width, color):
    steps = int(max(abs(x1 - x0), abs(y1 - y0)) * S) + 1
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, color)


def outline_rect(x0, y0, x1, y1, width, color):
    rect(x0, y0, x1, y0 + width, color)
    rect(x0, y1 - width, x1, y1, color)
    rect(x0, y0, x0 + width, y1, color)
    rect(x1 - width, y0, x1, y1, color)


INK = (38, 34, 52)
WHITE = (255, 252, 245)


def eyes(cx, cy, gap=26, r=13, look=0, sleepy=False):
    for side in (-1, 1):
        ex = cx + side * gap
        if sleepy:
            line(ex - r, cy, ex + r, cy, 6, INK)
        else:
            circle(ex, cy, r + 2, INK)
            circle(ex, cy, r, WHITE)
            circle(ex + look, cy + 2, r * 0.45, INK)
            circle(ex + look + 3, cy - 3, r * 0.16, WHITE)


def smile(cx, cy, w=34, h=16):
    for i in range(21):
        t = i / 20
        x = cx - w / 2 + w * t
        y = cy + h * (1 - (2 * t - 1) ** 2)
        circle(x, y, 4, INK)


def draw():
    # Dark kitchen: wall, floor, window with moon, clock at three.
    rect(0, 0, 1024, 1024, (24, 28, 58))
    rect(0, 830, 1024, 1024, (34, 30, 66))
    for x in range(0, 1024, 128):
        line(x, 830, x - 60, 1024, 5, (26, 24, 52))
    rect(56, 70, 250, 300, (16, 20, 44))
    outline_rect(56, 70, 250, 300, 10, (90, 96, 140))
    line(153, 70, 153, 300, 8, (90, 96, 140))
    line(56, 185, 250, 185, 8, (90, 96, 140))
    circle(205, 118, 30, (250, 240, 190))
    circle(192, 108, 26, (16, 20, 44))
    for sx, sy in [(90, 110), (120, 240), (210, 250), (95, 160)]:
        circle(sx, sy, 4, (220, 228, 255))
    ellipse(152, 452, 62, 62, WHITE)
    for a in range(12):
        import math
        x = 152 + 50 * math.cos(a * math.pi / 6)
        y = 452 + 50 * math.sin(a * math.pi / 6)
        circle(x, y, 5, INK)
    line(152, 452, 152, 410, 9, INK)   # minute hand up
    line(152, 452, 186, 452, 11, INK)  # hour hand at three
    circle(152, 452, 9, (220, 80, 80))

    # Fridge body, open, glowing interior.
    rect(300, 90, 760, 920, (210, 218, 228))
    rect(322, 112, 738, 898, (196, 232, 246))
    rect(322, 112, 738, 180, (224, 246, 252))
    # Light beam spilling from the top of the fridge.
    polygon([(380, 130), (680, 130), (900, 920), (180, 920)], (250, 240, 180))
    # Redraw interior over the beam, leaving the spill on the floor.
    rect(322, 112, 738, 898, (200, 234, 247))
    rect(322, 112, 738, 190, (228, 248, 253))
    circle(530, 140, 20, (255, 244, 170))
    circle(530, 140, 11, (255, 255, 230))
    # Open door on the right with jars.
    polygon([(760, 90), (940, 150), (940, 860), (760, 920)], (188, 198, 212))
    polygon([(782, 150), (916, 196), (916, 812), (782, 862)], (214, 240, 250))
    for i, (jx, jy, jc) in enumerate([(812, 300, (230, 90, 80)),
                                      (862, 300, (245, 180, 60)),
                                      (812, 520, (110, 190, 110)),
                                      (862, 520, (150, 110, 210))]):
        rect(jx, jy, jx + 38, jy + 78, jc)
        rect(jx - 3, jy - 14, jx + 41, jy, (120, 90, 60))
        eyes(jx + 19, jy + 34, gap=10, r=7, sleepy=(i % 2 == 0))
    rect(790, 392, 908, 404, (160, 200, 220))
    rect(790, 612, 908, 624, (160, 200, 220))

    # Shelves.
    for sy in (372, 592, 812):
        rect(330, sy, 730, sy + 14, (150, 196, 220))
        rect(330, sy, 730, sy + 5, (235, 250, 255))

    # Top shelf: milk carton guard saluting, cheese lookout.
    rect(392, 222, 492, 372, WHITE)
    polygon([(392, 222), (442, 168), (492, 222)], (90, 160, 230))
    rect(392, 262, 492, 306, (90, 160, 230))
    circle(442, 284, 17, WHITE)
    eyes(442, 238, gap=22, r=11, look=-4)
    line(430, 326, 454, 326, 6, INK)
    line(492, 280, 548, 214, 15, INK)          # saluting arm
    circle(552, 210, 13, WHITE)
    line(392, 300, 352, 348, 15, INK)
    circle(350, 352, 12, WHITE)
    # Cheese wedge with sunglasses.
    polygon([(560, 372), (700, 372), (700, 272)], (250, 196, 64))
    for hx, hy, hr in [(640, 340, 17), (678, 306, 12), (606, 356, 10)]:
        circle(hx, hy, hr, (232, 168, 44))
    rect(622, 306, 698, 328, INK)
    line(622, 314, 592, 330, 8, INK)
    smile(648, 344, 36, 14)

    # Middle shelf: leftover containers holding a meeting.
    # Bottle-cap table with a tiny agenda chart.
    ellipse(530, 540, 96, 26, (220, 90, 90))
    rect(522, 540, 538, 592, (160, 60, 60))
    rect(498, 462, 562, 532, WHITE)
    outline_rect(498, 462, 562, 532, 5, INK)
    line(510, 518, 528, 492, 7, (220, 80, 80))
    line(528, 492, 544, 502, 7, (220, 80, 80))
    line(544, 502, 554, 478, 7, (220, 80, 80))
    # Three containers around the table.
    for cx, body, lid, look in [(398, (170, 220, 240), (90, 160, 210), 5),
                                (662, (250, 214, 170), (230, 140, 70), -5),
                                (530, (200, 240, 200), (100, 190, 120), 0)]:
        cy = 592 if cx != 530 else 452
        if cx == 530:
            continue
        rect(cx - 58, cy - 108, cx + 58, cy, body)
        rect(cx - 64, cy - 128, cx + 64, cy - 104, lid)
        eyes(cx, cy - 66, gap=22, r=11, look=look)
        smile(cx, cy - 38, 32, 13)
    # Chair of the meeting behind the table, pointing at the chart.
    rect(472, 404, 588, 470, (200, 240, 200))
    rect(464, 384, 596, 408, (100, 190, 120))
    eyes(530, 436, gap=24, r=12, look=0)
    line(588, 440, 566, 486, 14, INK)
    circle(564, 490, 11, (200, 240, 200))
    line(472, 440, 428, 478, 14, INK)

    # Bottom shelf: cake tiptoeing away, slice missing, crumbs.
    # Plate.
    ellipse(452, 800, 150, 30, WHITE)
    ellipse(452, 794, 150, 30, (235, 240, 248))
    # Cake body with a wedge cut out on the right.
    rect(348, 668, 520, 792, (250, 214, 226))
    rect(348, 668, 520, 700, (255, 246, 250))
    rect(348, 724, 520, 748, (240, 150, 180))
    polygon([(520, 668), (452, 730), (520, 792)], (200, 234, 247))
    line(520, 668, 452, 730, 6, (240, 150, 180))
    line(452, 730, 520, 792, 6, (240, 150, 180))
    # Cherries on top.
    for cx in (386, 438, 490):
        circle(cx, 656, 17, (220, 50, 80))
        circle(cx - 5, 650, 5, (255, 180, 190))
    # Guilty sideways eyes and a flat mouth.
    eyes(398, 716, gap=24, r=13, look=7)
    line(382, 758, 418, 758, 7, INK)
    # Little tiptoe feet under the plate.
    line(400, 812, 392, 846, 13, INK)
    line(392, 846, 420, 846, 13, INK)
    line(500, 812, 512, 840, 13, INK)
    line(512, 840, 540, 840, 13, INK)
    # Crumb trail leading away to the right.
    for cx, cy, r in [(548, 828, 9), (584, 842, 7), (620, 828, 8),
                      (656, 844, 6)]:
        circle(cx, cy, r, (226, 178, 120))
    # Sleeping egg carton beside the cake.
    rect(596, 742, 716, 812, (232, 214, 190))
    for ex in (626, 656, 686):
        ellipse(ex, 742, 17, 22, (255, 248, 232))
    eyes(656, 778, gap=24, r=11, sleepy=True)
    # Zzz rising.
    for zx, zy, zs in [(716, 712, 16), (742, 678, 22), (774, 636, 30)]:
        line(zx, zy, zx + zs, zy, 7, (120, 140, 200))
        line(zx + zs, zy, zx, zy + zs, 7, (120, 140, 200))
        line(zx, zy + zs, zx + zs, zy + zs, 7, (120, 140, 200))

    # Fridge outline and handle.
    outline_rect(300, 90, 760, 920, 10, (140, 152, 172))
    rect(724, 430, 738, 560, (120, 132, 154))


def encode_png():
    """Box-downscale the supersampled canvas and encode as PNG."""
    out_w = out_h = 1024
    raw = bytearray()
    for y in range(out_h):
        raw.append(0)
        row0 = (2 * y) * W * 3
        row1 = (2 * y + 1) * W * 3
        for x in range(out_w):
            i0 = row0 + 6 * x
            i1 = row1 + 6 * x
            for c in range(3):
                total = (canvas[i0 + c] + canvas[i0 + 3 + c]
                         + canvas[i1 + c] + canvas[i1 + 3 + c])
                raw.append(total // 4)
    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))
    ihdr = struct.pack(">IIBBBBB", out_w, out_h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(encode_png())
    return path


if __name__ == "__main__":
    main()
