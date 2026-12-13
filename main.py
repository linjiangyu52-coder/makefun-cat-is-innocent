#!/usr/bin/env python3
"""One Image: The Cat Is Innocent.

A prim orange cat sits perfectly composed, bow tie straight, eyes serenely
closed -- while its own shadow on the wall is still frozen mid-swat over
the vase that lies tipped on the floor. Pure standard library: shapes are
rasterised by hand at 2x and downsampled, then written as a PNG.
"""
import math
import os
import struct
import zlib

SS = 2                 # supersampling factor
W = H = 1024           # final image size
CW = W * SS            # canvas size

# palette (r, g, b)
WALL = (250, 238, 214)
WALL_SHADE = (243, 226, 196)
FLOOR = (196, 141, 96)
FLOOR_LINE = (176, 122, 80)
RUG = (46, 125, 122)
RUG_EDGE = (34, 100, 97)
SHADOW = (122, 116, 142)
CAT = (240, 145, 52)
CAT_DARK = (214, 112, 34)
CAT_CREAM = (255, 240, 214)
PINK = (244, 150, 150)
INK = (58, 42, 36)
BOW = (178, 44, 62)
VASE = (64, 110, 178)
VASE_DARK = (48, 86, 144)
WATER = (140, 200, 225)
LEAF = (74, 150, 80)
FLOWER_A = (226, 74, 96)
FLOWER_B = (250, 190, 60)
FLOWER_C = (240, 240, 245)


class Canvas:
    def __init__(self):
        self.px = bytearray(CW * CW * 3)

    def span(self, y, x0, x1, color):
        if y < 0 or y >= CW:
            return
        x0 = max(0, x0)
        x1 = min(CW - 1, x1)
        if x1 < x0:
            return
        i = (y * CW + x0) * 3
        self.px[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)

    def rect(self, x, y, w, h, color):
        for yy in range(int(y * SS), int((y + h) * SS)):
            self.span(yy, int(x * SS), int((x + w) * SS) - 1, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for yy in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
            t = ((yy / SS) - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.span(yy, int((cx - dx) * SS), int((cx + dx) * SS), color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def polygon(self, pts, color):
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
            y = yy / SS
            xs = []
            for i in range(len(pts)):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % len(pts)]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.span(yy, int(xs[i] * SS), int(xs[i + 1] * SS), color)

    def thick_line(self, x1, y1, x2, y2, width, color):
        steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * SS / 2))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, color)

    def arc(self, cx, cy, rx, ry, a0, a1, width, color):
        steps = 60
        prev = None
        for i in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * i / steps)
            p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
            if prev:
                self.thick_line(prev[0], prev[1], p[0], p[1], width, color)
            prev = p


def draw_room(c):
    c.rect(0, 0, W, 760, WALL)
    c.rect(0, 760, W, H - 760, FLOOR)
    for x in range(0, W, 128):
        c.rect(x, 760, 5, H - 760, FLOOR_LINE)
    c.rect(0, 752, W, 10, WALL_SHADE)
    # picture frame on the wall, slightly crooked
    c.polygon([(96, 120), (330, 104), (338, 300), (104, 318)], (150, 104, 62))
    c.polygon([(116, 138), (312, 124), (318, 282), (122, 298)], (214, 232, 238))
    c.circle(258, 180, 34, FLOWER_B)
    c.polygon([(122, 298), (200, 218), (262, 298)], LEAF)
    c.polygon([(206, 298), (272, 232), (318, 282), (318, 298)], (58, 128, 70))
    # rug
    c.ellipse(500, 905, 430, 96, RUG_EDGE)
    c.ellipse(500, 900, 408, 86, RUG)
    c.ellipse(500, 900, 330, 62, (56, 138, 134))


def draw_shadow(c):
    """The cat's shadow on the wall, still mid-swat over the fallen vase."""
    col = SHADOW
    # tail curling up the wall, ending well above the floor
    c.arc(776, 600, 98, 120, -50, 78, 27, col)
    # body and head, shifted right and up from the real cat, flat on wall
    c.ellipse(650, 598, 148, 172, col)
    c.rect(502, 598, 296, 154, col)          # body meets the skirting board
    c.circle(650, 386, 116, col)
    c.polygon([(558, 328), (536, 205), (636, 276)], col)   # left ear
    c.polygon([(742, 328), (766, 205), (666, 276)], col)   # right ear
    # one front leg planted on the skirting, the other raised in a swat
    c.ellipse(596, 706, 37, 50, col)
    c.thick_line(742, 542, 858, 400, 55, col)
    c.circle(868, 390, 42, col)
    for dx, dy in ((-27, -29), (1, -42), (29, -27)):
        c.circle(868 + dx, 390 + dy, 15, col)
    # motion arcs where the paw just swung through
    c.arc(868, 390, 88, 88, -128, -38, 9, col)
    c.arc(868, 390, 120, 120, -120, -48, 9, col)


def draw_cat(c):
    cx = 430
    # body: a prim pear
    c.ellipse(cx, 700, 168, 185, CAT)
    c.ellipse(cx, 742, 104, 128, CAT_CREAM)
    # haunches
    c.ellipse(cx - 150, 812, 72, 84, CAT)
    c.ellipse(cx + 150, 812, 72, 84, CAT)
    # front legs together, paws side by side like a statue
    c.ellipse(cx - 44, 790, 40, 92, CAT)
    c.ellipse(cx + 44, 790, 40, 92, CAT)
    c.ellipse(cx - 44, 878, 46, 26, CAT_CREAM)
    c.ellipse(cx + 44, 878, 46, 26, CAT_CREAM)
    for dx in (-58, -30, 30, 58):
        c.thick_line(cx + dx, 866, cx + dx, 886, 5, CAT_DARK)
    # head
    c.polygon([(cx - 118, 372), (cx - 140, 218), (cx - 18, 292)], CAT)
    c.polygon([(cx + 118, 372), (cx + 140, 218), (cx + 18, 292)], CAT)
    c.polygon([(cx - 108, 348), (cx - 120, 252), (cx - 44, 300)], PINK)
    c.polygon([(cx + 108, 348), (cx + 120, 252), (cx + 44, 300)], PINK)
    c.circle(cx, 420, 148, CAT)
    # forehead stripes
    for dx in (-52, 0, 52):
        c.thick_line(cx + dx, 292, cx + dx, 338, 13, CAT_DARK)
    # cream muzzle and cheeks
    c.ellipse(cx, 492, 92, 62, CAT_CREAM)
    c.circle(cx - 108, 472, 30, (250, 190, 160))
    c.circle(cx + 108, 472, 30, (250, 190, 160))
    # serenely closed eyes
    c.arc(cx - 66, 428, 34, 22, 15, 165, 9, INK)
    c.arc(cx + 66, 428, 34, 22, 15, 165, 9, INK)
    # nose and a tiny, blameless mouth
    c.polygon([(cx - 15, 476), (cx + 15, 476), (cx, 494)], (214, 92, 104))
    c.arc(cx - 17, 496, 17, 13, 0, 150, 6, INK)
    c.arc(cx + 17, 496, 17, 13, 30, 180, 6, INK)
    # whiskers, perfectly symmetrical
    for s in (-1, 1):
        for dy, tilt in ((-16, -14), (0, 0), (16, 14)):
            c.thick_line(cx + s * 78, 486 + dy,
                         cx + s * 196, 486 + dy + tilt, 5, (190, 160, 140))
    # the bow tie: straight, of course
    c.polygon([(cx - 8, 572), (cx - 78, 540), (cx - 78, 606)], BOW)
    c.polygon([(cx + 8, 572), (cx + 78, 540), (cx + 78, 606)], BOW)
    c.circle(cx, 572, 17, (150, 34, 50))
    # tail curled neatly around the front, striped, tip tucked in
    c.arc(cx, 856, 212, 52, 8, 172, 40, CAT_DARK)
    c.arc(cx, 852, 212, 52, 8, 172, 34, CAT)
    c.circle(cx + 206, 876, 25, CAT_CREAM)


def draw_evidence(c):
    """The tipped vase, spilled water and scattered flowers."""
    c.ellipse(838, 892, 150, 34, WATER)
    c.ellipse(772, 872, 70, 20, (170, 216, 235))
    # vase on its side, mouth toward the cat
    c.polygon([(742, 838), (902, 800), (928, 862), (768, 902)], VASE)
    c.ellipse(748, 870, 20, 34, VASE_DARK)
    c.ellipse(748, 870, 11, 22, (30, 54, 96))
    c.polygon([(820, 818), (884, 806), (896, 846), (832, 858)], (120, 160, 215))
    # stems and flowers spilling out
    flowers = [(700, 852, FLOWER_A), (656, 884, FLOWER_B),
               (724, 906, FLOWER_C), (618, 850, FLOWER_A),
               (676, 820, FLOWER_C)]
    for x, y, col in flowers:
        c.thick_line(742, 862, x, y, 7, LEAF)
    for x, y, col in flowers:
        for a in range(0, 360, 72):
            c.circle(x + 17 * math.cos(math.radians(a)),
                     y + 17 * math.sin(math.radians(a)), 15, col)
        c.circle(x, y, 11, FLOWER_B if col != FLOWER_B else FLOWER_A)
    # one droplet still falling from the vase mouth
    c.circle(716, 906, 9, WATER)
    c.polygon([(709, 906), (723, 906), (716, 884)], WATER)


def downsample(c):
    out = bytearray(W * H * 3)
    px = c.px
    for y in range(H):
        r0 = (2 * y) * CW * 3
        r1 = r0 + CW * 3
        o = y * W * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            j = o + 3 * x
            out[j] = (px[i0] + px[i0 + 3] + px[i1] + px[i1 + 3]) // 4
            out[j + 1] = (px[i0 + 1] + px[i0 + 4] + px[i1 + 1] + px[i1 + 4]) // 4
            out[j + 2] = (px[i0 + 2] + px[i0 + 5] + px[i1 + 2] + px[i1 + 5]) // 4
    return out


def write_png(path, rgb):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    c = Canvas()
    draw_room(c)
    draw_shadow(c)
    draw_cat(c)
    draw_evidence(c)
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    size = write_png(out, downsample(c))
    print(f"wrote {out} ({size} bytes)")


if __name__ == "__main__":
    main()
