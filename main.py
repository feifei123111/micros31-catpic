"""One image: the cat is innocent. Pure-stdlib rasteriser, 1024x1024 PNG."""

import math
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            put(x, y, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                put(x, y, c)


def ring(cx, cy, rx, ry, thick, c):
    for y in range(int(cy - ry - thick), int(cy + ry + thick) + 1):
        for x in range(int(cx - rx - thick), int(cx + rx + thick) + 1):
            d = math.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)
            if abs(d - 1) * min(rx, ry) <= thick:
                put(x, y, c)


def tri(a, b, cc, c):
    (x0, y0), (x1, y1), (x2, y2) = a, b, cc
    for y in range(min(y0, y1, y2), max(y0, y1, y2) + 1):
        for x in range(min(x0, x1, x2), max(x0, x1, x2) + 1):
            d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
            if d == 0:
                continue
            l0 = ((y1 - y2) * (x - x2) + (x2 - x1) * (y - y2)) / d
            l1 = ((y2 - y0) * (x - x2) + (x0 - x2) * (y - y2)) / d
            if l0 >= 0 and l1 >= 0 and l0 + l1 <= 1:
                put(x, y, c)


def line(x0, y0, x1, y1, thick, c):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        ellipse(x0 + (x1 - x0) * s / steps, y0 + (y1 - y0) * s / steps,
                thick, thick, c)


WALL = (250, 232, 205)
FLOOR = (196, 138, 92)
FLOOR_D = (172, 116, 74)
RUG = (168, 62, 62)
CAT = (245, 166, 80)
CAT_D = (214, 128, 52)
CREAM = (255, 243, 222)
PINK = (244, 150, 160)
INK = (52, 40, 36)
GOLD = (255, 205, 60)
VASE = (64, 116, 178)
VASE_D = (44, 86, 140)
WATER = (150, 205, 240)
LEAF = (86, 160, 86)
FLOWER = (232, 84, 120)

# room
rect(0, 0, W, 700, WALL)
rect(0, 700, W, H, FLOOR)
for i in range(6):
    rect(0, 700 + i * 54, W, 704 + i * 54, FLOOR_D)
ellipse(512, 880, 430, 105, RUG)
ellipse(512, 880, 380, 84, (188, 82, 82))

# window with shredded curtain (left)
rect(70, 80, 330, 470, (255, 250, 238))
rect(86, 96, 314, 454, (178, 220, 245))
rect(192, 96, 208, 454, (255, 250, 238))
rect(70, 80, 150, 470, (214, 92, 110))
for i, ln in enumerate((470, 400, 452, 372, 438)):
    rect(150 + i * 16, 80, 162 + i * 16, ln, (214, 92, 110))  # clawed strips

# knocked-over vase + shards + puddle + flower (bottom left)
ellipse(300, 905, 215, 42, WATER)
ellipse(300, 898, 160, 30, (182, 224, 248))
tri((150, 860), (300, 820), (320, 900), VASE)       # vase body on its side
ellipse(320, 860, 34, 42, VASE_D)                  # vase mouth
ellipse(320, 860, 20, 28, INK)
for a, b, c in [((430, 880), (490, 905), (445, 925)),
                ((120, 930), (180, 950), (140, 965)),
                ((520, 860), (565, 885), (530, 900))]:
    tri(a, b, c, VASE)
line(330, 850, 470, 800, 6, LEAF)                  # fallen stem
for dx, dy in ((0, -26), (24, -10), (16, 20), (-16, 20), (-24, -10)):
    ellipse(486 + dx, 792 + dy, 24, 24, FLOWER)
ellipse(486, 792, 15, 15, GOLD)

# paw-print trail from the vase to the cat (wet prints on the rug)
for i, (x, y) in enumerate([(500, 952), (558, 928), (612, 954), (664, 930)]):
    ellipse(x, y, 18, 13, (150, 200, 235))
    for dx in (-16, -6, 5, 15):
        ellipse(x + dx, y - 18, 6, 8, (150, 200, 235))

# --- the innocent cat (right of centre, sitting primly) ---
CX = 740
# tail curled around the front (drawn as a thick arc of overlapping discs)
for t in range(181):
    a = math.pi * (0.08 + 0.84 * t / 180)
    ellipse(CX + 8 + 178 * math.cos(a), 884 + 40 * math.sin(a), 27, 24, CAT)
for t in range(0, 181, 36):
    a = math.pi * (0.08 + 0.84 * t / 180)
    ellipse(CX + 8 + 178 * math.cos(a), 884 + 40 * math.sin(a), 12, 22, CAT_D)
# body
ellipse(CX, 730, 150, 175, CAT)
ellipse(CX, 775, 92, 125, CREAM)                   # chest bib
for i in range(3):                                  # stripes
    line(CX - 138, 650 + i * 46, CX - 92, 668 + i * 46, 9, CAT_D)
    line(CX + 138, 650 + i * 46, CX + 92, 668 + i * 46, 9, CAT_D)
# front legs + paws together
rect(CX - 62, 790, CX - 12, 905, CAT)
rect(CX + 12, 790, CX + 62, 905, CAT)
ellipse(CX - 37, 908, 34, 17, CREAM)
ellipse(CX + 37, 908, 34, 17, CREAM)
# head
tri((CX - 118, 500), (CX - 96, 368), (CX - 28, 452), CAT)   # ears
tri((CX + 118, 500), (CX + 96, 368), (CX + 28, 452), CAT)
tri((CX - 100, 478), (CX - 90, 402), (CX - 48, 450), PINK)
tri((CX + 100, 478), (CX + 90, 402), (CX + 48, 450), PINK)
ellipse(CX, 520, 138, 118, CAT)
for i in range(3):
    line(CX - 40 + i * 40, 414, CX - 40 + i * 40, 446, 7, CAT_D)
ellipse(CX, 578, 66, 44, CREAM)                    # muzzle
# huge innocent eyes, looking up and away from the evidence
for s in (-1, 1):
    ellipse(CX + s * 58, 512, 34, 40, (255, 255, 255))
    ellipse(CX + s * 58 - 10, 498, 19, 24, (70, 140, 90))
    ellipse(CX + s * 58 - 10, 498, 10, 15, INK)
    ellipse(CX + s * 58 - 16, 488, 6, 6, (255, 255, 255))
# raised brows of pure innocence (high, gently arched)
for s in (-1, 1):
    for t in range(21):
        x = CX + s * (30 + t * 3)
        ellipse(x, 448 - 10 * math.sin(math.pi * t / 20), 5, 5, CAT_D)
# nose + tiny mouth
tri((CX - 13, 556), (CX + 13, 556), (CX, 574), PINK)
line(CX, 574, CX, 584, 4, INK)
line(CX, 584, CX - 16, 594, 4, INK)
line(CX, 584, CX + 16, 594, 4, INK)
# whiskers
for s in (-1, 1):
    for dy in (-12, 2, 16):
        line(CX + s * 60, 566 + dy, CX + s * 168, 556 + dy * 2, 3, (255, 255, 255))
# halo (thin, floating well above the ears)
ring(CX, 316, 86, 20, 7, GOLD)
ring(CX, 316, 86, 20, 3, (255, 236, 170))


def write_png(path):
    raw = b''.join(b'\x00' + bytes(px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(kind, data):
        c = struct.pack('>I', len(data)) + kind + data
        return c + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)

    png = (b'\x89PNG\r\n\x1a\n'
           + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
           + chunk(b'IDAT', zlib.compress(raw, 9))
           + chunk(b'IEND', b''))
    with open(path, 'wb') as f:
        f.write(png)


if __name__ == '__main__':
    write_png('/output/entry.png')
