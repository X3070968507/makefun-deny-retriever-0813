#!/usr/bin/env python3
"""Deny Everything: The Golden Retriever Sofa Cushion Contest.

Editorial cartoon rendered with the Python standard library only:
a hand-rolled scanline rasteriser (2x supersampling) plus a zlib/struct
PNG encoder. No PIL, no network. Deterministic output:
1024x1024 PNG at /output/entry.png.
"""
import math
import os
import random
import struct
import zlib

SS = 2                      # supersample factor
W = H = 1024
SW, SH = W * SS, H * SS
buf = bytearray(SW * SH * 3)


def _set(x, y, c):
    if 0 <= x < SW and 0 <= y < SH:
        i = (y * SW + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def _span(y, x0, x1, c):
    if y < 0 or y >= SH:
        return
    x0 = max(0, x0)
    x1 = min(SW - 1, x1)
    if x1 < x0:
        return
    row = bytes(c) * (x1 - x0 + 1)
    i = (y * SW + x0) * 3
    buf[i:i + len(row)] = row


def rect(x, y, w, h, c):
    x0, y0 = int(x * SS), int(y * SS)
    x1, y1 = int((x + w) * SS) - 1, int((y + h) * SS) - 1
    for yy in range(y0, y1 + 1):
        _span(yy, x0, x1, c)


def ellipse(cx, cy, rx, ry, c):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        _span(yy, int(cx - dx), int(cx + dx), c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def rrect(x, y, w, h, r, c):
    rect(x + r, y, w - 2 * r, h, c)
    rect(x, y + r, w, h - 2 * r, c)
    for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                   (x + r, y + h - r), (x + w - r, y + h - r)):
        circle(cx, cy, r, c)


def polygon(pts, c):
    pts = [(x * SS, y * SS) for x, y in pts]
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= yy < y1) or (y1 <= yy < y0):
                xs.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _span(yy, int(xs[i]), int(xs[i + 1]), c)


def thick_line(x0, y0, x1, y1, w, c):
    dist = math.hypot(x1 - x0, y1 - y0)
    steps = max(2, int(dist / 3))
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w / 2, c)


def arc(cx, cy, rx, ry, a0, a1, w, c):
    steps = 60
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        circle(cx + rx * math.cos(a), cy + ry * math.sin(a), w / 2, c)


# ---- palette -------------------------------------------------------------
WALL   = (242, 227, 198)
WALL_D = (232, 211, 176)
FLOOR  = (196, 138, 90)
FLOOR_D = (172, 116, 72)
RUG    = (178, 74, 62)
RUG_D  = (150, 58, 50)
SOFA   = (42, 107, 107)
SOFA_D = (30, 82, 84)
SOFA_L = (62, 133, 130)
CUSH   = (54, 124, 122)
HOLE   = (24, 48, 50)
FLUFF  = (255, 252, 244)
FLUFF_S = (224, 216, 200)
GOLD   = (232, 163, 61)
GOLD_L = (247, 196, 106)
GOLD_D = (196, 122, 36)
CREAM  = (252, 231, 188)
INK    = (43, 32, 24)
NOSE   = (38, 30, 30)
PINK   = (232, 140, 140)


def fluff_cluster(cx, cy, scale, rng, n=9):
    """A puff of cushion stuffing: shadowed white blobs."""
    blobs = []
    for _ in range(n):
        ang = rng.uniform(0, math.tau)
        rad = rng.uniform(0, scale * 0.75)
        blobs.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang) * 0.72,
                      rng.uniform(scale * 0.34, scale * 0.58)))
    for x, y, r in blobs:
        circle(x, y + r * 0.28, r, FLUFF_S)
    for x, y, r in blobs:
        circle(x, y, r, FLUFF)


def draw():
    rng = random.Random(20261215)

    # room
    rect(0, 0, W, 760, WALL)
    rect(0, 760, W, H - 760, FLOOR)
    for i, y in enumerate(range(800, 1024, 56)):       # floor boards
        rect(0, y, W, 5, FLOOR_D)
    rect(0, 748, W, 14, WALL_D)                        # skirting
    # picture frame, knocked crooked by the incident
    polygon([(120, 92), (330, 118), (318, 268), (108, 242)], (120, 82, 52))
    polygon([(140, 116), (310, 137), (300, 246), (130, 225)], (198, 220, 222))
    polygon([(140, 216), (215, 150), (262, 200), (300, 172), (300, 246),
             (130, 225)], (110, 160, 110))
    circle(272, 158, 20, (247, 196, 80))
    # rug
    ellipse(512, 928, 470, 92, RUG_D)
    ellipse(512, 918, 452, 84, RUG)
    ellipse(512, 918, 380, 62, RUG_D)
    ellipse(512, 918, 360, 54, RUG)

    # ---- sofa ------------------------------------------------------------
    ellipse(512, 852, 452, 46, (150, 96, 58))          # ground shadow
    rrect(96, 308, 832, 330, 54, SOFA_D)               # back
    rrect(120, 330, 784, 300, 46, SOFA)
    # back cushions (side ones intact, centre one slumped)
    rrect(150, 352, 238, 248, 36, CUSH)
    rrect(636, 352, 238, 248, 36, CUSH)
    rrect(396, 366, 232, 234, 36, SOFA_L)
    for x in (269, 755):                               # buttons
        circle(x, 476, 10, SOFA_D)
    # arms
    rrect(72, 520, 138, 300, 52, SOFA_D)
    rrect(814, 520, 138, 300, 52, SOFA_D)
    rrect(88, 536, 106, 268, 44, SOFA)
    rrect(830, 536, 106, 268, 44, SOFA)
    # seat base + side seat cushions
    rrect(150, 640, 724, 176, 30, SOFA_D)
    rrect(168, 632, 236, 118, 26, CUSH)
    rrect(620, 632, 236, 118, 26, CUSH)
    for x in (196, 796):                               # feet
        rect(x, 812, 34, 44, (90, 60, 38))

    # ---- the exploded centre cushion ------------------------------------
    # torn-open dark cavity with a jagged burst seam around the sitting spot
    jag = []
    cx, cy = 512, 692
    for i in range(32):
        a = math.tau * i / 32
        r = 248 if i % 2 == 0 else 172
        jag.append((cx + r * 1.22 * math.cos(a), cy + r * 0.56 * math.sin(a)))
    polygon(jag, FLUFF_S)                              # pale torn lining edge
    jag_in = [(512 + (x - 512) * 0.93, 692 + (y - 692) * 0.9) for x, y in jag]
    polygon(jag_in, HOLE)
    jag2 = [(512 + (x - 512) * 0.8, 692 + (y - 692) * 0.76) for x, y in jag]
    polygon(jag2, (16, 36, 38))
    # the two halves of the centre cushion, ripped apart and slumped
    # sideways with jagged torn inner edges framing the sitting spot
    polygon([(196, 612), (330, 600), (300, 648), (348, 668), (306, 706),
             (356, 736), (300, 772), (210, 764)], SOFA_L)
    polygon([(828, 612), (694, 600), (724, 648), (676, 668), (718, 706),
             (668, 736), (724, 772), (814, 764)], SOFA_L)
    polygon([(196, 612), (330, 600), (318, 630), (210, 640)], CUSH)
    polygon([(828, 612), (694, 600), (706, 630), (814, 640)], CUSH)
    # burst seams radiating from the hole across both cushion halves
    for x0, y0, x1, y1 in [(322, 660, 232, 640), (330, 712, 238, 726),
                           (702, 660, 792, 640), (694, 712, 786, 726)]:
        steps = 7
        for i in range(steps):
            t0, t1 = i / steps, (i + 0.55) / steps
            thick_line(x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0 + (8 if i % 2 else -8),
                       x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1 - (8 if i % 2 else -8),
                       7, FLUFF)
    # ripped fabric flaps curling back
    polygon([(330, 640), (420, 596), (396, 668), (318, 692)], SOFA_L)
    polygon([(694, 640), (604, 596), (628, 668), (706, 692)], SOFA_L)
    polygon([(452, 760), (512, 700), (572, 760), (540, 788), (484, 788)], CUSH)
    # stuffing erupting around the hole
    for x, y, s in [(330, 668, 52), (694, 668, 52), (392, 612, 44),
                    (632, 612, 44), (512, 770, 56), (404, 742, 46),
                    (620, 742, 46), (300, 716, 40), (724, 716, 40)]:
        fluff_cluster(x, y, s, rng)

    # ---- the golden retriever, planted dead centre, denying everything --
    # tail sweeping out to the side, utterly relaxed
    thick_line(648, 716, 770, 762, 62, GOLD_D)
    thick_line(660, 710, 776, 750, 44, GOLD)
    fluff_cluster(786, 742, 30, rng, n=6)
    # haunches + body
    ellipse(408, 706, 104, 92, GOLD_D)
    ellipse(616, 706, 104, 92, GOLD_D)
    ellipse(512, 648, 168, 176, GOLD)
    ellipse(512, 676, 116, 138, GOLD_L)                # chest
    ellipse(512, 700, 84, 104, CREAM)
    # front legs, straight and formal, paws together
    rrect(440, 668, 56, 148, 26, GOLD)
    rrect(528, 668, 56, 148, 26, GOLD)
    ellipse(468, 822, 46, 26, GOLD_L)
    ellipse(556, 822, 46, 26, GOLD_L)
    for x in (452, 484, 540, 572):                     # toe lines
        thick_line(x, 806, x, 834, 6, GOLD_D)
    # side paws peeking from haunches
    ellipse(376, 806, 52, 28, GOLD_L)
    ellipse(648, 806, 52, 28, GOLD_L)

    # ears first (behind head), long and floppy
    ellipse(384, 420, 62, 128, GOLD_D)
    ellipse(640, 420, 62, 128, GOLD_D)
    ellipse(392, 436, 40, 100, (172, 104, 30))
    ellipse(632, 436, 40, 100, (172, 104, 30))
    # head: big, proud, chin up
    ellipse(512, 404, 158, 146, GOLD)
    ellipse(512, 348, 128, 92, GOLD_L)                 # forehead light
    # muzzle
    ellipse(512, 478, 92, 66, CREAM)
    ellipse(512, 452, 66, 44, (255, 242, 214))
    ellipse(512, 438, 34, 24, NOSE)                    # nose
    ellipse(500, 430, 12, 8, (110, 100, 100))          # nose shine
    thick_line(512, 460, 512, 486, 7, INK)             # mouth: a flat line
    thick_line(468, 492, 556, 492, 8, INK)             # of total denial
    # eyes: half-lidded, gazing serenely off to the side
    for ex in (448, 576):
        ellipse(ex, 386, 30, 26, (255, 255, 255))
        circle(ex + 12, 388, 15, INK)                  # pupils averted
        circle(ex + 17, 382, 5, (255, 255, 255))
        polygon([(ex - 34, 362), (ex + 34, 362), (ex + 30, 380),
                 (ex - 30, 380)], GOLD)                # heavy lids
        thick_line(ex - 32, 378, ex + 32, 378, 8, INK)  # lid line
    # innocent raised brows
    arc(448, 348, 36, 20, 200, 335, 10, GOLD_D)
    arc(576, 348, 36, 20, 205, 340, 10, GOLD_D)
    # cheek blush of pure innocence
    ellipse(406, 462, 30, 18, PINK)
    ellipse(618, 462, 30, 18, PINK)
    # one incriminating puff of stuffing perched on his head
    fluff_cluster(512, 252, 40, rng, n=8)
    fluff_cluster(430, 540, 26, rng, n=6)              # ...and on his chest

    # stuffing mounded up around his base: he is sitting IN the wreckage
    for x, y, s in [(322, 780, 48), (702, 780, 48), (380, 824, 40),
                    (644, 824, 40), (512, 852, 38)]:
        fluff_cluster(x, y, s, rng)

    # ---- fluff everywhere: drift, piles, airborne evidence --------------
    for x, y, s in [(196, 640, 44), (828, 640, 44), (240, 770, 50),
                    (784, 770, 50), (150, 872, 58), (874, 872, 58),
                    (330, 892, 52), (694, 892, 52), (512, 912, 46),
                    (96, 560, 34), (928, 560, 34)]:
        fluff_cluster(x, y, s, rng)
    # airborne puffs drifting away from the blast
    for x, y, s in [(196, 300, 30), (828, 280, 34), (140, 440, 26),
                    (884, 430, 28), (300, 180, 24), (724, 168, 26),
                    (512, 128, 22), (660, 330, 22), (364, 330, 22)]:
        fluff_cluster(x, y, s, rng, n=7)
    # loose single feathers of stuffing scattered on the floor
    for _ in range(46):
        x = rng.uniform(60, 964)
        y = rng.uniform(820, 990)
        ellipse(x, y, rng.uniform(10, 24), rng.uniform(5, 10), FLUFF)
    for _ in range(26):
        x = rng.uniform(70, 954)
        y = rng.uniform(120, 720)
        if 360 < x < 664 and 240 < y < 560:            # keep the face clear
            continue
        ellipse(x, y, rng.uniform(7, 15), rng.uniform(4, 8), FLUFF)


def encode_png():
    """Downsample 2x (box filter) and encode a 1024x1024 RGB PNG."""
    raw = bytearray()
    for y in range(H):
        raw.append(0)                                  # filter: none
        top = (2 * y) * SW * 3
        bot = (2 * y + 1) * SW * 3
        line = bytearray(W * 3)
        for x in range(W):
            i = top + 6 * x
            j = bot + 6 * x
            o = 3 * x
            line[o] = (buf[i] + buf[i + 3] + buf[j] + buf[j + 3]) >> 2
            line[o + 1] = (buf[i + 1] + buf[i + 4] + buf[j + 1] + buf[j + 4]) >> 2
            line[o + 2] = (buf[i + 2] + buf[i + 5] + buf[j + 2] + buf[j + 5]) >> 2
        raw += line

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as fh:
        fh.write(encode_png())


if __name__ == "__main__":
    main()
