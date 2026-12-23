"""Caught Red-Pawed: a guilty dog beside a ruined Christmas dinner.

Santa hat askew, cranberry sauce on its muzzle and paws, an empty
turkey platter and one last drumstick behind its back. Pure standard
library; writes a 1024x1024 /output/entry.png.
"""
import math
import os
import struct
import zlib

S = 2
W = H = 1024 * S
buf = bytearray(W * H * 3)


def _row(x0, x1, y, c):
    x0, x1 = max(0, x0), min(W, x1)
    if x1 > x0 and 0 <= y < H:
        i = (y * W + x0) * 3
        buf[i:i + (x1 - x0) * 3] = bytes(c) * (x1 - x0)


def rect(x0, y0, x1, y1, c):
    for y in range(int(y0 * S), int(y1 * S)):
        _row(int(x0 * S), int(x1 * S), y, c)


def ellipse(cx, cy, rx, ry, c):
    for yy in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
        t = (yy / S - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        _row(int((cx - dx) * S), int((cx + dx) * S), yy, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def rrect(x0, y0, x1, y1, r, c):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, c)


def poly(pts, c):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
        y = yy / S
        xs = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _row(int(xs[i] * S), int(xs[i + 1] * S), yy, c)


def line(x1, y1, x2, y2, w, c):
    n = max(2, int(math.hypot(x2 - x1, y2 - y1) * 2))
    for i in range(n + 1):
        t = i / n
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, c)


def curve(p0, p1, p2, w, c):
    for i in range(81):
        t = i / 80
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        circle(x, y, w / 2, c)


def arc(cx, cy, rx, ry, a0, a1, w, c):
    n = 90
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        circle(cx + rx * math.cos(a), cy + ry * math.sin(a), w / 2, c)


def vgrad(y0, y1, top, bot):
    for y in range(int(y0), int(y1)):
        t = (y - y0) / max(1, y1 - y0)
        c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        rect(0, y, 1024, y + 1, c)


def save(path="/output/entry.png"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    out = bytearray()
    for y in range(1024):
        out.append(0)
        for x in range(1024):
            r = g = b = 0
            for dy in range(S):
                i = ((y * S + dy) * W + x * S) * 3
                for dx in range(S):
                    j = i + dx * 3
                    r += buf[j]; g += buf[j + 1]; b += buf[j + 2]
            n = S * S
            out += bytes((r // n, g // n, b // n))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(out), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


INK = (52, 36, 30)
DOG, DOG_D, CREAM = (196, 132, 82), (150, 94, 54), (250, 236, 214)
RED, RED_D = (196, 44, 52), (150, 30, 40)
GREEN, GREEN_D = (46, 122, 76), (32, 94, 58)
GOLD = (246, 196, 84)
CRAN = (168, 28, 52)

vgrad(0, 1024, (58, 74, 110), (96, 70, 84))
# garland + lights across the top
curve((-20, 30), (512, 150), (1044, 30), 16, GREEN_D)
for i, x in enumerate(range(40, 1024, 82)):
    y = 30 + 96 * (1 - ((x - 512) / 512) ** 2)
    col = [(250, 210, 90), (240, 110, 110), (120, 210, 170), (140, 190, 250)][i % 4]
    circle(x, y + 16, 20, col)
    circle(x - 6, y + 9, 6, (255, 255, 255))
# christmas tree, left, one bauble already on the floor
for (cy, wdt) in ((300, 130), (430, 180), (570, 230)):
    poly([(150, cy - 170), (150 - wdt, cy + 90), (150 + wdt, cy + 90)], GREEN)
    poly([(150, cy - 170), (150, cy + 90), (150 + wdt, cy + 90)], GREEN_D)
rect(128, 650, 172, 720, (110, 72, 44))
for (x, y, c) in ((110, 330, RED), (196, 400, GOLD), (86, 500, (140, 190, 250)),
                  (220, 540, RED), (140, 610, GOLD), (60, 620, RED)):
    circle(x, y, 17, c)
    circle(x - 5, y - 6, 5, (255, 255, 255))
poly([(150, 96), (162, 128), (196, 128), (168, 148), (178, 182), (150, 160),
      (122, 182), (132, 148), (104, 128), (138, 128)], GOLD)
circle(300, 880, 24, RED)          # fallen bauble
circle(292, 872, 7, (255, 255, 255))
# a chewed present under the tree, ribbon trailing toward the dog
rrect(52, 872, 196, 968, 10, (84, 150, 170))
rect(112, 872, 136, 968, GOLD)
rect(52, 908, 196, 932, GOLD)
curve((196, 920), (268, 896), (330, 934), 10, GOLD)

# dining table with a cloth, right of the dog
rect(0, 800, 1024, 1024, (122, 78, 50))
ellipse(404, 962, 240, 40, (102, 64, 42))   # dog's shadow on the floor
rrect(430, 742, 1004, 940, 26, (248, 240, 226))
rect(430, 742, 1004, 786, RED)
for x in range(470, 1000, 66):
    rect(x, 786, x + 30, 940, (240, 222, 202))
# the empty turkey platter: bones and garnish only
ellipse(760, 842, 196, 58, (214, 220, 228))
ellipse(760, 834, 172, 48, (240, 244, 248))
ellipse(752, 830, 96, 30, (232, 206, 168))       # picked-clean carcass
for dx in (-70, -30, 16, 58):
    line(752 + dx, 826, 752 + dx - 14, 800, 10, (250, 246, 238))
    circle(752 + dx - 16, 798, 9, (250, 246, 238))
for (x, y) in ((648, 848), (688, 862), (842, 856), (878, 840)):
    circle(x, y, 11, CRAN)
    ellipse(x + 16, y + 4, 14, 7, GREEN)
# toppled gravy boat + splat
ellipse(560, 896, 74, 30, (150, 104, 62))
poly([(520, 852), (606, 838), (622, 884), (540, 900)], (238, 242, 246))
ellipse(560, 864, 40, 17, (150, 104, 62))
# licked pie tin
ellipse(920, 922, 76, 26, (196, 202, 212))
ellipse(920, 916, 62, 19, (226, 232, 240))
circle(906, 914, 8, CRAN)
# cranberry paw-print trail across the cloth and floor
for (x, y) in ((640, 950), (548, 976), (452, 946)):
    ellipse(x, y, 19, 14, CRAN)
    for dx, dy in ((-22, -15), (-8, -22), (8, -22), (22, -15)):
        circle(x + dx, y + dy, 7, CRAN)

# ---- the dog, sitting very still, being innocent ----
curve((238, 918), (150, 962), (196, 850), 44, DOG_D)      # tail, tucked
ellipse(404, 748, 178, 196, DOG)                          # body
ellipse(404, 800, 104, 132, CREAM)
ellipse(268, 884, 84, 66, DOG)
ellipse(540, 884, 84, 66, DOG)
# front legs; both paws stained cranberry-red
rrect(346, 760, 394, 928, 22, DOG)
rrect(416, 760, 464, 928, 22, DOG)
ellipse(370, 934, 46, 22, CRAN)
ellipse(440, 934, 46, 22, CRAN)
# the last drumstick, hidden behind its back (visible to us)
line(572, 690, 648, 618, 20, (250, 246, 238))
circle(656, 610, 17, (250, 246, 238))
circle(640, 598, 15, (250, 246, 238))
ellipse(560, 720, 52, 66, (176, 104, 56))
ellipse(544, 696, 30, 40, (204, 134, 76))
# floppy ears, drooping with guilt
ellipse(268, 470, 58, 150, DOG_D)
ellipse(540, 470, 58, 150, DOG_D)
ellipse(404, 452, 172, 156, DOG)
ellipse(404, 522, 96, 72, CREAM)
ellipse(404, 392, 60, 34, CREAM)                          # forehead blaze
# guilty side-eye: pupils slid hard toward the platter
for cx in (338, 470):
    ellipse(cx, 442, 42, 48, (255, 255, 255))
    ellipse(cx + 20, 450, 24, 32, (96, 62, 36))
    ellipse(cx + 24, 452, 12, 19, INK)
    circle(cx + 16, 438, 8, (255, 255, 255))
    arc(cx, 442, 44, 50, 185, 355, 8, INK)
# worried brows, angled up in the middle
line(296, 372, 372, 352, 11, DOG_D)
line(512, 372, 436, 352, 11, DOG_D)
# nose, with cranberry sauce on the muzzle and one cheek
ellipse(404, 508, 34, 24, INK)
circle(392, 500, 9, (255, 255, 255))
arc(404, 530, 30, 20, 20, 160, 8, INK)
ellipse(462, 540, 34, 20, CRAN)
circle(496, 518, 12, CRAN)
ellipse(352, 552, 22, 13, CRAN)
ellipse(298, 516, 26, 15, (238, 168, 140))
# santa hat, knocked askew, pom-pom over one ear
poly([(300, 330), (470, 268), (588, 402), (520, 428), (430, 336)], RED)
poly([(470, 268), (588, 402), (520, 428), (500, 340)], RED_D)
rrect(282, 306, 540, 362, 28, (252, 250, 246))
circle(592, 414, 40, (252, 250, 246))
circle(578, 400, 13, (255, 255, 255))
# a strand of tinsel caught on the other ear
for i in range(6):
    circle(232 + i * 4, 380 + i * 34, 11, GOLD if i % 2 else (200, 220, 235))
# one guilty sweat drop, mid-gulp, sells the fake innocence
poly([(606, 356), (630, 408), (582, 408)], (150, 200, 240))
circle(606, 410, 24, (150, 200, 240))
circle(598, 402, 7, (255, 255, 255))

save()
