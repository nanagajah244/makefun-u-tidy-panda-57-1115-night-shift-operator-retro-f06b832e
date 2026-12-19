#!/usr/bin/env python3
"""Night Shift Operator - retro-futuristic mission patch.

Pure-stdlib deterministic renderer: draws at 2x, box-downsamples to
1024x1024, writes a PNG to /output/entry.png (or ./output/entry.png
when /output is not writable, for local runs).
"""
import math
import os
import struct
import zlib

S = 2                 # supersample factor
W = 1024 * S
H = 1024 * S

NAVY = (10, 16, 42)
NAVY2 = (16, 27, 66)
INK = (7, 10, 28)
CREAM = (246, 231, 199)
PAPER = (255, 244, 214)
ORANGE = (240, 102, 40)
RED = (214, 58, 44)
TEAL = (32, 178, 170)
TEAL_D = (18, 110, 116)
GOLD = (250, 183, 49)

buf = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(c)


def hline(x0, x1, y, c):
    if y < 0 or y >= H:
        return
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def fill_rect(x0, y0, x1, y1, c):
    for y in range(int(y0 * S), int(y1 * S)):
        hline(int(x0 * S), int(x1 * S), y, c)


def circle(cx, cy, r, c):
    cx, cy, r = cx * S, cy * S, r * S
    for y in range(int(cy - r), int(cy + r) + 1):
        dy = y - cy
        dx = math.sqrt(max(0.0, r * r - dy * dy))
        hline(int(cx - dx), int(cx + dx), y, c)


def ring(cx, cy, r_out, r_in, c):
    cx, cy = cx * S, cy * S
    ro, ri = r_out * S, r_in * S
    for y in range(int(cy - ro), int(cy + ro) + 1):
        dy = y - cy
        dxo = math.sqrt(max(0.0, ro * ro - dy * dy))
        if abs(dy) < ri:
            dxi = math.sqrt(ri * ri - dy * dy)
            hline(int(cx - dxo), int(cx - dxi), y, c)
            hline(int(cx + dxi), int(cx + dxo), y, c)
        else:
            hline(int(cx - dxo), int(cx + dxo), y, c)


def polygon(pts, c):
    p = [(x * S, y * S) for x, y in pts]
    ys = [q[1] for q in p]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(p)
        for i in range(n):
            x0, y0 = p[i]
            x1, y1 = p[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            hline(int(xs[i]), int(xs[i + 1]), y, c)


def thick_line(x0, y0, x1, y1, w, c):
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L * w / 2, dx / L * w / 2
    polygon([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
             (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], c)
    circle(x0, y0, w / 2, c)
    circle(x1, y1, w / 2, c)


def rrect(x0, y0, x1, y1, r, c):
    fill_rect(x0 + r, y0, x1 - r, y1, c)
    fill_rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, c)


def star4(cx, cy, r, c, waist=0.22):
    pts = []
    for i in range(8):
        ang = -math.pi / 2 + i * math.pi / 4
        rad = r if i % 2 == 0 else r * waist
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    polygon(pts, c)


def star5(cx, cy, r, c):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    polygon(pts, c)


# 5x7 bitmap font (rows top->bottom, '#' = ink)
FONT = {
    'A': [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    'B': ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    'C': [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    'D': ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    'E': ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    'F': ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    'G': [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    'H': ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    'I': ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    'J': ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    'K': ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    'L': ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    'M': ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    'N': ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    'O': [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    'P': ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    'Q': [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    'R': ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    'S': [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    'T': ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    'U': ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    'V': ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    'W': ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    'X': ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    'Y': ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    'Z': ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    '0': [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    '1': ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", "#####"],
    '2': [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    '3': ["#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."],
    '4': ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    '5': ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    '6': [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    '7': ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    '8': [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    '9': [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    '-': [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    '.': [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    '*': [".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."],
    ' ': ["....."] * 7,
}


def draw_char_rot(cx, cy, ch, cell, rot, c):
    """Draw one glyph centred at (cx,cy), rotated by rot radians."""
    glyph = FONT.get(ch, FONT[' '])
    cosr, sinr = math.cos(rot), math.sin(rot)
    for row in range(7):
        for col in range(5):
            if glyph[row][col] != '#':
                continue
            lx = (col - 2) * cell
            ly = (row - 3) * cell
            # rotated square cell
            pts = []
            for ox, oy in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)):
                px, py = lx + ox * cell * 1.04, ly + oy * cell * 1.04
                pts.append((cx + px * cosr - py * sinr,
                            cy + px * sinr + py * cosr))
            polygon(pts, c)


def arc_text(text, cx, cy, radius, cell, c, top=True, span=None):
    n = len(text)
    step = (6.4 * cell) / radius
    total = step * (n - 1)
    if span is not None:
        step = span / max(1, n - 1)
        total = span
    for i, ch in enumerate(text):
        t = -total / 2 + i * step
        if top:
            ang = -math.pi / 2 + t
            rot = t
        else:
            ang = math.pi / 2 - t
            rot = -t
        x = cx + radius * math.cos(ang)
        y = cy + radius * math.sin(ang)
        if ch != ' ':
            draw_char_rot(x, y, ch, cell, rot, c)


def straight_text(text, cx, cy, cell, c):
    w = len(text) * 6.4 * cell
    x = cx - w / 2 + 3.2 * cell
    for ch in text:
        if ch != ' ':
            draw_char_rot(x, cy, ch, cell, 0.0, c)
        x += 6.4 * cell


def clip_circle(cx, cy, r, bg):
    """Repaint everything outside circle (cx,cy,r) with bg (scanline)."""
    for yi in range(H):
        y = yi / S
        dy = y - cy
        if abs(dy) >= r:
            hline(0, W - 1, yi, bg)
        else:
            dx = math.sqrt(r * r - dy * dy)
            hline(0, int((cx - dx) * S), yi, bg)
            hline(int((cx + dx) * S), W - 1, yi, bg)


def main():
    # ---- ground: deep navy, sparse deterministic stars ----
    fill_rect(0, 0, 1024, 1024, NAVY)
    seed = 2087
    for _ in range(140):
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        x = seed % 1024
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        y = seed % 1024
        if math.hypot(x - 512, y - 512) > 500:
            put(x * S, y * S, (90, 110, 170))
            put(x * S + 1, y * S, (90, 110, 170))

    cx = cy = 512

    # ---- patch body ----
    circle(cx, cy, 496, CREAM)            # outer stitched edge
    circle(cx, cy, 478, ORANGE)           # lettering band
    circle(cx, cy, 392, NAVY2)            # inner field
    ring(cx, cy, 392, 380, CREAM)         # inner pinstripe
    # stitch dashes on the cream edge
    for i in range(72):
        a = i * 2 * math.pi / 72
        x0, y0 = cx + 484 * math.cos(a), cy + 484 * math.sin(a)
        x1, y1 = cx + 484 * math.cos(a + 0.045), cy + 484 * math.sin(a + 0.045)
        thick_line(x0, y0, x1, y1, 5, NAVY)

    # ---- inner scene (clipped to field later by repainting band) ----
    # crescent moon, upper left behind the operator
    circle(338, 330, 118, GOLD)
    circle(392, 298, 104, NAVY2)
    # retro sun stripes lower field
    for i, (yy, cc) in enumerate([(742, TEAL_D), (766, TEAL_D), (790, TEAL_D)]):
        fill_rect(190, yy, 834, yy + 10, cc)
    # stars in field
    for (x, y, r, cc) in [(268, 470, 20, CREAM), (760, 300, 24, CREAM),
                          (700, 470, 15, GOLD), (300, 640, 14, TEAL),
                          (742, 640, 16, CREAM), (640, 238, 14, TEAL),
                          (402, 232, 13, CREAM)]:
        star4(x, y, r, cc)
    for (x, y) in [(240, 380), (800, 420), (660, 700), (360, 720), (790, 540)]:
        circle(x, y, 6, CREAM)

    # orbit ring (tilted ellipse) behind head, front arc redrawn later
    def orbit(front_only):
        pts = []
        for i in range(121):
            t = i / 120 * 2 * math.pi
            ex, ey = 330 * math.cos(t), 104 * math.sin(t)
            rot = math.radians(-18)
            x = cx + ex * math.cos(rot) - ey * math.sin(rot)
            y = 548 + ex * math.sin(rot) + ey * math.cos(rot)
            pts.append((x, y, t))
        for i in range(len(pts) - 1):
            x0, y0, t = pts[i]
            x1, y1, _ = pts[i + 1]
            front = math.sin(t) > 0
            if front == front_only:
                thick_line(x0, y0, x1, y1, 13, TEAL if front else TEAL_D)
    orbit(False)

    # ---- operator ----
    # shoulders / flight suit
    polygon([(356, 812), (400, 688), (624, 688), (668, 812)], TEAL_D)
    polygon([(356, 812), (400, 688), (470, 688), (452, 812)], TEAL)
    polygon([(452, 812), (470, 688), (554, 688), (572, 812)], NAVY)
    # chest badge + signal bars
    circle(512, 748, 30, ORANGE)
    star5(512, 748, 19, CREAM)
    for i, h in enumerate((16, 28, 40)):
        fill_rect(596 + i * 22, 782 - h, 610 + i * 22, 782, GOLD)
    # collar
    polygon([(452, 690), (572, 690), (540, 726), (484, 726)], ORANGE)
    # ear caps
    circle(344, 520, 52, ORANGE)
    circle(680, 520, 52, ORANGE)
    circle(344, 520, 26, NAVY)
    circle(680, 520, 26, NAVY)
    circle(344, 520, 10, GOLD)
    circle(680, 520, 10, GOLD)
    # helmet / head
    rrect(368, 330, 656, 686, 96, CREAM)
    rrect(368, 330, 656, 686, 96, CREAM)
    # helmet stripe
    fill_rect(484, 330, 540, 414, ORANGE)
    # visor
    rrect(404, 420, 620, 606, 72, INK)
    # glass shine, kept inside the visor
    polygon([(448, 450), (502, 450), (470, 502), (436, 502)], (36, 58, 112))
    polygon([(524, 450), (548, 450), (516, 502), (494, 502)], (36, 58, 112))
    # eyes: warm lamps
    circle(468, 512, 30, GOLD)
    circle(556, 512, 30, GOLD)
    circle(468, 512, 15, ORANGE)
    circle(556, 512, 15, ORANGE)
    circle(476, 503, 6, PAPER)
    circle(564, 503, 6, PAPER)
    # mouth grille
    for i in range(5):
        x = 472 + i * 20
        thick_line(x, 562, x, 584, 9, TEAL)
    # cheek rivets
    circle(408, 648, 9, ORANGE)
    circle(616, 648, 9, ORANGE)
    # antenna + star beacon
    thick_line(512, 332, 512, 262, 14, CREAM)
    star4(512, 232, 38, GOLD)
    circle(512, 232, 9, ORANGE)

    orbit(True)
    # satellite riding the orbit, lower right
    sx, sy = 806, 646
    polygon([(sx - 34, sy + 10), (sx + 6, sy - 26), (sx + 34, sy + 2),
             (sx - 6, sy + 38)], CREAM)
    circle(sx, sy + 4, 11, ORANGE)
    thick_line(sx - 18, sy - 14, sx - 58, sy - 48, 10, TEAL)
    polygon([(sx - 92, sy - 78), (sx - 44, sy - 96), (sx - 30, sy - 56),
             (sx - 78, sy - 38)], TEAL)

    # ---- restore band + field edge over scene spill ----
    ring(cx, cy, 496, 478, CREAM)
    ring(cx, cy, 478, 392, ORANGE)
    ring(cx, cy, 392, 380, CREAM)
    for i in range(72):
        a = i * 2 * math.pi / 72
        x0, y0 = cx + 487 * math.cos(a), cy + 487 * math.sin(a)
        x1, y1 = cx + 487 * math.cos(a + 0.045), cy + 487 * math.sin(a + 0.045)
        thick_line(x0, y0, x1, y1, 5, NAVY)
    clip_circle(cx, cy, 496, NAVY)
    # re-add faint outer stars after clip
    seed = 2087
    for _ in range(140):
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        x = seed % 1024
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        y = seed % 1024
        if math.hypot(x - 512, y - 512) > 505:
            circle(x, y, 2, (90, 110, 170))

    # ---- lettering on the orange band ----
    arc_text("NIGHT SHIFT OPERATOR", cx, cy, 435, 8.6, PAPER, top=True)
    arc_text("AUTONOMOUS UNIT - 2087", cx, cy, 435, 8.6, PAPER, top=False)
    star5(92, 512, 26, PAPER)
    star5(932, 512, 26, PAPER)

    # ---- downsample 2x and write PNG ----
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        r0 = (2 * y) * W * 3
        r1 = (2 * y + 1) * W * 3
        o = y * 1024 * 3
        for x in range(1024):
            i0 = r0 + 2 * x * 3
            i1 = r1 + 2 * x * 3
            for ch in range(3):
                out[o + x * 3 + ch] = (buf[i0 + ch] + buf[i0 + 3 + ch] +
                                       buf[i1 + ch] + buf[i1 + 3 + ch]) // 4
    raw = bytearray()
    for y in range(1024):
        raw.append(0)
        raw += out[y * 1024 * 3:(y + 1) * 1024 * 3]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    dest = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
        with open(dest, "wb") as f:
            f.write(png)
    except OSError:
        os.makedirs("output", exist_ok=True)
        with open("output/entry.png", "wb") as f:
            f.write(png)


if __name__ == "__main__":
    main()
