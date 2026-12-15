#!/usr/bin/env python3
"""Editorial cartoon: a golden retriever denying the exploded cushion.

Pure standard library. Draws flat, bold shapes into an RGB buffer and
encodes a 1024x1024 PNG by hand (zlib + struct), no imaging libraries.
"""
import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)

INK = (58, 36, 21)          # warm near-black outline
CREAM_WALL = (243, 226, 194)
WALL_SHADE = (232, 208, 168)
FLOOR = (176, 122, 74)
FLOOR_DARK = (148, 98, 56)
TEAL = (18, 110, 116)
TEAL_DARK = (12, 84, 92)
TEAL_LIGHT = (34, 138, 142)
TEAL_DEEP = (9, 64, 72)
GOLD = (238, 172, 66)
GOLD_DARK = (205, 132, 38)
GOLD_DEEP = (176, 104, 28)
COAT_CREAM = (252, 226, 168)
MUZZLE = (253, 236, 196)
FLUFF = (255, 253, 248)
FLUFF_SHADE = (226, 222, 214)
FLUFF_LINE = (196, 190, 178)
NOSE = (34, 26, 24)
PINK = (244, 150, 150)
TONGUE = (238, 118, 128)


def px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(color)


def rect(x0, y0, x1, y1, color):
    x0, x1 = max(0, int(x0)), min(W, int(x1))
    y0, y1 = max(0, int(y0)), min(H, int(y1))
    row = bytes(color) * max(0, x1 - x0)
    for y in range(y0, y1):
        i = (y * W + x0) * 3
        buf[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, color):
    cx, cy, rx, ry = int(cx), int(cy), int(rx), int(ry)
    for y in range(cy - ry, cy + ry + 1):
        if ry == 0:
            continue
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        half = int(rx * math.sqrt(1 - t * t))
        rect(cx - half, y, cx + half + 1, y + 1, color)


def oellipse(cx, cy, rx, ry, color, outline=INK, ow=7):
    ellipse(cx, cy, rx + ow, ry + ow, outline)
    ellipse(cx, cy, rx, ry, color)


def disc(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def line(x0, y0, x1, y1, color, width=6):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0)) * 2)
    r = max(1, width // 2)
    for s in range(steps + 1):
        t = s / steps
        disc(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t), r, color)


def poly(points, color):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            rect(int(xs[i]), y, int(xs[i + 1]) + 1, y + 1, color)


def opoly(points, color, outline=INK, ow=7):
    poly(points, color)
    n = len(points)
    for i in range(n):
        x0, y0 = points[i]
        x1, y1 = points[(i + 1) % n]
        line(x0, y0, x1, y1, outline, ow)


def curve(p0, p1, p2, color, width=6):
    steps = 90
    prev = p0
    for s in range(1, steps + 1):
        t = s / steps
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        line(prev[0], prev[1], x, y, color, width)
        prev = (x, y)


def rounded_rect(x0, y0, x1, y1, r, color, outline=None, ow=7):
    if outline:
        rounded_rect(x0 - ow, y0 - ow, x1 + ow, y1 + ow, r + ow, outline)
    rect(x0 + r, y0, x1 - r, y1, color)
    rect(x0, y0 + r, x1, y1 - r, color)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        disc(cx, cy, r, color)


def puff(cx, cy, r, outline=True):
    """One cloud of cushion stuffing: overlapping white lobes."""
    lobes = [(-0.62, 0.18, 0.55), (-0.25, -0.28, 0.62), (0.22, -0.34, 0.66),
             (0.62, 0.10, 0.54), (0.0, 0.22, 0.72)]
    if outline:
        for dx, dy, s in lobes:
            ellipse(cx + dx * r, cy + dy * r + 4, r * s + 4, r * s * 0.82 + 4,
                    FLUFF_LINE)
    for dx, dy, s in lobes:
        ellipse(cx + dx * r, cy + dy * r, r * s, r * s * 0.82, FLUFF)
    # soft underside shading so the cloud has volume
    ellipse(cx, cy + r * 0.42, r * 0.72, r * 0.26, FLUFF_SHADE)
    ellipse(cx - r * 0.18, cy + r * 0.30, r * 0.55, r * 0.24, FLUFF)


def scene():
    # ---- room -------------------------------------------------------
    rect(0, 0, W, 838, CREAM_WALL)
    rect(0, 838, W, H, FLOOR)
    for x in range(-80, W, 170):                      # floor boards
        line(x, H, x + 90, 838, FLOOR_DARK, 5)
    line(0, 838, W, 838, INK, 7)
    # crooked picture frame, knocked askew by the blast
    opoly([(96, 96), (300, 70), (322, 252), (118, 282)], (250, 244, 226), ow=9)
    opoly([(126, 122), (278, 102), (294, 232), (142, 254)], (168, 205, 198), ow=4)
    disc(238, 148, 26, (244, 196, 84))                # little sun in picture
    poly([(142, 254), (200, 186), (246, 254)], TEAL)
    poly([(210, 254), (262, 200), (294, 232), (294, 254)], TEAL_DARK)
    # wall clock, also crooked, on the right
    oellipse(856, 168, 74, 74, (250, 244, 226), ow=8)
    line(856, 168, 856, 122, INK, 8)
    line(856, 168, 892, 190, INK, 8)
    disc(856, 168, 9, INK)

    # ---- sofa -------------------------------------------------------
    # backrest
    rounded_rect(128, 372, 896, 700, 70, TEAL, outline=INK, ow=8)
    rounded_rect(168, 408, 856, 668, 54, TEAL_LIGHT)
    # back cushion seams
    line(384, 420, 384, 660, TEAL_DARK, 7)
    line(640, 420, 640, 660, TEAL_DARK, 7)
    for bx, by in ((276, 500), (512, 486), (748, 500)):   # buttons
        disc(bx, by, 11, TEAL_DEEP)
    # seat base
    rounded_rect(104, 668, 920, 856, 46, TEAL_DARK, outline=INK, ow=8)
    # intact side cushions (the middle one is the casualty)
    rounded_rect(150, 640, 356, 756, 34, TEAL, outline=INK, ow=7)
    rounded_rect(668, 640, 874, 756, 34, TEAL, outline=INK, ow=7)
    line(168, 664, 338, 664, TEAL_LIGHT, 8)
    line(686, 664, 856, 664, TEAL_LIGHT, 8)
    # armrests
    rounded_rect(64, 520, 196, 830, 58, TEAL, outline=INK, ow=8)
    rounded_rect(828, 520, 960, 830, 58, TEAL, outline=INK, ow=8)
    ellipse(130, 548, 58, 34, TEAL_LIGHT)
    ellipse(894, 548, 58, 34, TEAL_LIGHT)
    # little wooden feet
    rect(150, 852, 196, 900, FLOOR_DARK)
    rect(828, 852, 874, 900, FLOOR_DARK)

    # ---- the exploded middle cushion --------------------------------
    # dark cavity where the cushion used to be
    oellipse(512, 712, 196, 74, TEAL_DEEP, ow=7)
    # torn fabric flaps curling back on both sides
    opoly([(356, 668), (452, 700), (404, 782), (322, 760), (330, 700)],
          TEAL_LIGHT, ow=7)
    opoly([(668, 668), (572, 700), (620, 782), (702, 760), (694, 700)],
          TEAL_LIGHT, ow=7)
    opoly([(368, 690), (438, 712), (404, 764), (348, 744)], COAT_CREAM, ow=4)
    opoly([(656, 690), (586, 712), (620, 764), (676, 744)], COAT_CREAM, ow=4)
    # stuffing erupting in a big drift around the seat, bursting up
    # behind the dog's shoulders so the explosion reads at a glance
    for cx, cy, r in ((300, 742, 74), (404, 768, 88), (620, 768, 88),
                      (724, 742, 74), (512, 792, 96), (210, 786, 56),
                      (814, 786, 56), (286, 622, 82), (738, 622, 82),
                      (330, 512, 58), (694, 512, 58), (238, 690, 66),
                      (786, 690, 66)):
        puff(cx, cy, r)
    # fluff spilling over the front edge onto the floor
    for cx, cy, r in ((238, 872, 52), (392, 902, 64), (560, 884, 58),
                      (716, 906, 66), (848, 866, 48), (470, 946, 54),
                      (660, 956, 46)):
        puff(cx, cy, r)
    # paw prints pressed into the floor fluff
    for cx, cy in ((420, 918), (618, 930)):
        ellipse(cx, cy, 20, 15, FLUFF_SHADE)
        for dx in (-22, -8, 8, 22):
            ellipse(cx + dx, cy - 24, 7, 10, FLUFF_SHADE)

    # ---- the dog ----------------------------------------------------
    # feathered tail curling out to the right, thumping with pride
    opoly([(648, 716), (790, 668), (852, 716), (812, 792), (700, 800),
           (636, 772)], GOLD_DARK, ow=7)
    curve((672, 736), (770, 706), (822, 742), GOLD_DEEP, 7)
    curve((680, 768), (756, 748), (800, 768), COAT_CREAM, 7)
    # haunches planted wide
    oellipse(356, 706, 104, 122, GOLD, ow=8)
    oellipse(668, 706, 104, 122, GOLD, ow=8)
    ellipse(338, 736, 66, 84, GOLD_DARK)
    ellipse(686, 736, 66, 84, GOLD_DARK)
    # torso, chest out
    opoly([(398, 452), (626, 452), (676, 700), (640, 812), (384, 812),
           (348, 700)], GOLD, ow=8)
    # feathered cream chest (zigzag bib)
    chest = [(452, 470), (572, 470), (596, 600), (560, 566), (566, 660),
             (524, 618), (512, 706), (496, 618), (458, 660), (464, 566),
             (428, 600)]
    poly(chest, COAT_CREAM)
    # front legs straight down, paws planted in the fluff
    rounded_rect(420, 640, 492, 828, 32, GOLD, outline=INK, ow=7)
    rounded_rect(532, 640, 604, 828, 32, GOLD, outline=INK, ow=7)
    oellipse(456, 842, 58, 34, COAT_CREAM, ow=7)
    oellipse(568, 842, 58, 34, COAT_CREAM, ow=7)
    for cx in (456, 568):                             # toe lines
        line(cx - 20, 822, cx - 20, 852, INK, 5)
        line(cx + 20, 822, cx + 20, 852, INK, 5)
    # a guilty strip of torn cushion fabric by the left paw
    opoly([(330, 852), (404, 836), (420, 872), (348, 890)], TEAL_LIGHT, ow=5)
    # small torn cushion corners poking out of the fluff at the seat
    # edges, cream lining showing — the remains of the burst cushion
    opoly([(196, 724), (286, 700), (268, 782), (188, 792)], TEAL_LIGHT, ow=6)
    opoly([(216, 736), (266, 722), (254, 770), (206, 776)], COAT_CREAM, ow=4)
    opoly([(828, 724), (738, 700), (756, 782), (836, 792)], TEAL_LIGHT, ow=6)
    opoly([(808, 736), (758, 722), (770, 770), (818, 776)], COAT_CREAM, ow=4)
    puff(246, 800, 40)
    puff(778, 800, 40)

    # ears: left flopped down, right flipped up from the blast
    opoly([(392, 210), (316, 268), (306, 452), (366, 520), (424, 452),
           (428, 300)], GOLD_DARK, ow=8)
    curve((368, 300), (344, 400), (372, 486), GOLD_DEEP, 7)
    # right ear flipped outward by the blast, pink underside showing
    opoly([(632, 210), (716, 238), (756, 330), (716, 452), (648, 470),
           (606, 380), (600, 282)], GOLD_DARK, ow=8)
    opoly([(648, 262), (706, 284), (726, 352), (700, 430), (656, 432),
           (632, 356)], PINK, ow=4)
    # head, chin up
    oellipse(512, 330, 178, 162, GOLD, ow=8)
    # cheek feathering
    poly([(348, 380), (398, 420), (356, 452), (404, 478), (380, 528),
          (452, 500), (452, 400)], GOLD)
    poly([(676, 380), (626, 420), (668, 452), (620, 478), (644, 528),
          (572, 500), (572, 400)], GOLD)
    ellipse(512, 252, 150, 96, (244, 188, 88))        # forehead light
    # muzzle
    oellipse(512, 428, 104, 76, MUZZLE, ow=6)
    oellipse(512, 392, 46, 34, NOSE, ow=4)
    ellipse(496, 380, 15, 9, (110, 96, 92))           # nose shine
    line(512, 424, 512, 452, INK, 6)
    # smug, closed, sideways smile — total denial
    curve((512, 452), (548, 478), (596, 452), INK, 8)
    curve((512, 452), (488, 468), (462, 458), INK, 7)
    disc(600, 448, 7, INK)                            # smirk dimple
    # tiny tongue blep peeking out, unbothered
    opoly([(486, 466), (522, 466), (518, 502), (492, 502)], TONGUE, ow=4)
    line(504, 472, 504, 496, (196, 84, 96), 4)
    # eyes: half-lidded, glancing sideways at the viewer
    for cx in (440, 584):
        oellipse(cx, 322, 34, 26, (255, 252, 244), ow=6)
        disc(cx - 14, 326, 15, NOSE)                  # pupils slid left
        disc(cx - 19, 320, 5, (255, 255, 255))
        # heavy lid line across the top third
        curve((cx - 38, 312), (cx, 292), (cx + 38, 312), INK, 10)
        poly([(cx - 38, 310), (cx + 38, 310), (cx + 30, 296), (cx - 30, 296)],
             GOLD)
        curve((cx - 38, 312), (cx, 296), (cx + 38, 312), INK, 8)
    # raised innocent brows
    curve((402, 268), (440, 248), (478, 266), GOLD_DEEP, 9)
    curve((546, 266), (584, 248), (622, 268), GOLD_DEEP, 9)

    # ---- the tell: fluff stuck to the culprit -----------------------
    puff(512, 168, 52)                                # tuft on top of head
    puff(618, 418, 30)                                # blob on the cheek
    puff(438, 806, 34)                                # caught on a paw
    puff(606, 700, 28)                                # on the haunch
    # fluff still floating in the air from the explosion
    for cx, cy, r in ((196, 430, 34), (262, 330, 26), (806, 404, 36),
                      (862, 300, 24), (150, 600, 28), (884, 592, 30),
                      (330, 196, 22), (716, 120, 20)):
        puff(cx, cy, r)
    # a few loose feathers of stuffing drifting down
    for cx, cy in ((286, 512), (756, 516), (222, 700), (820, 706)):
        ellipse(cx, cy, 20, 11, FLUFF)
        ellipse(cx, cy, 20, 11, FLUFF_SHADE)


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]

    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    scene()
    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
        size = write_png(out)
    except OSError:
        os.makedirs("output", exist_ok=True)
        out = os.path.join("output", "entry.png")
        size = write_png(out)
    print(f"wrote {out} ({size} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
