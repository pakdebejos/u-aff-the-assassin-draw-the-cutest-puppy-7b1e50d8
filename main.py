#!/usr/bin/env python3
"""Draw the Cutest Puppy — entry program.

Draws one endearing kitten picture, a ginger kitten on a coral rug, reaching for a ball of blue yarn, with a small
signed-distance rasteriser in pure Python (no dependencies), and writes
it to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).
Deterministic: two runs produce byte-identical PNG files.
"""
import math, os, struct, zlib

W = H = 1024
SCENE = "a"

# ---------- tiny PNG writer ----------
def png_write(path, w, h, rgb):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    blob = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(blob)

# ---------- canvas with smooth shapes ----------
class Canvas:
    def __init__(self, w, h, top, bottom):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        for y in range(h):
            t = y / (h - 1)
            r = int(top[0] + (bottom[0] - top[0]) * t)
            g = int(top[1] + (bottom[1] - top[1]) * t)
            b = int(top[2] + (bottom[2] - top[2]) * t)
            row = y * w * 3
            for x in range(w):
                i = row + x * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = r, g, b

    def blend(self, x, y, color, a):
        if 0 <= x < self.w and 0 <= y < self.h and a > 0.0:
            i = (y * self.w + x) * 3
            ia = 1.0 - a
            self.px[i] = int(self.px[i] * ia + color[0] * a)
            self.px[i + 1] = int(self.px[i + 1] * ia + color[1] * a)
            self.px[i + 2] = int(self.px[i + 2] * ia + color[2] * a)

    def _fill(self, bbox, dist, color):
        x0, y0, x1, y1 = bbox
        for y in range(max(0, y0), min(self.h, y1)):
            for x in range(max(0, x0), min(self.w, x1)):
                d = dist(x, y)
                a = 0.5 - d
                if a > 0.0:
                    self.blend(x, y, color, min(1.0, a))

    def circle(self, cx, cy, r, color):
        self._fill((int(cx - r - 2), int(cy - r - 2), int(cx + r + 3), int(cy + r + 3)),
                   lambda x, y: math.hypot(x - cx, y - cy) - r, color)

    def ellipse(self, cx, cy, rx, ry, color):
        m = max(rx, ry)
        self._fill((int(cx - rx - 2), int(cy - ry - 2), int(cx + rx + 3), int(cy + ry + 3)),
                   lambda x, y: (math.hypot((x - cx) / rx, (y - cy) / ry) - 1.0) * m, color)

    def triangle(self, p1, p2, p3, color):
        def sd(x, y):
            def seg(px, py, ax, ay, bx, by):
                vx, vy = px - ax, py - ay
                wx, wy = bx - ax, by - ay
                t = max(0.0, min(1.0, (vx * wx + vy * wy) / (wx * wx + wy * wy)))
                return math.hypot(vx - wx * t, vy - wy * t)
            d = min(seg(x, y, *p1, *p2), seg(x, y, *p2, *p3), seg(x, y, *p3, *p1))
            s = ((p2[0] - p1[0]) * (y - p1[1]) - (p2[1] - p1[1]) * (x - p1[0]))
            s2 = ((p3[0] - p2[0]) * (y - p2[1]) - (p3[1] - p2[1]) * (x - p2[0]))
            s3 = ((p1[0] - p3[0]) * (y - p3[1]) - (p1[1] - p3[1]) * (x - p3[0]))
            inside = (s >= 0 and s2 >= 0 and s3 >= 0) or (s <= 0 and s2 <= 0 and s3 <= 0)
            return -d if inside else d
        xs = [p1[0], p2[0], p3[0]]; ys = [p1[1], p2[1], p3[1]]
        self._fill((int(min(xs) - 2), int(min(ys) - 2), int(max(xs) + 3), int(max(ys) + 3)), sd, color)

    def rrect(self, x0, y0, x1, y1, r, color):
        def sd(x, y):
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            hx, hy = (x1 - x0) / 2, (y1 - y0) / 2
            qx, qy = abs(x - cx) - (hx - r), abs(y - cy) - (hy - r)
            return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - r
        self._fill((x0 - 2, y0 - 2, x1 + 3, y1 + 3), sd, color)

    def line(self, x1, y1, x2, y2, wdt, color):
        def sd(x, y):
            vx, vy = x - x1, y - y1
            wx, wy = x2 - x1, y2 - y1
            t = max(0.0, min(1.0, (vx * wx + vy * wy) / (wx * wx + wy * wy)))
            return math.hypot(vx - wx * t, vy - wy * t) - wdt / 2
        self._fill((int(min(x1, x2) - wdt), int(min(y1, y2) - wdt),
                    int(max(x1, x2) + wdt + 1), int(max(y1, y2) + wdt + 1)), sd, color)

CREAM = (255, 243, 224); PEACH = (255, 214, 178)
GINGER = (240, 165, 90); GINGER_D = (214, 128, 58); GINGER_L = (250, 196, 130)
WHITE = (255, 251, 245); PINK = (244, 154, 164); PINK_D = (226, 106, 122)
BROWN = (96, 58, 40); EYE = (64, 120, 74); EYE_D = (30, 62, 40)


GOLD = (238, 178, 96); GOLD_D = (206, 142, 66); GOLD_L = (250, 205, 140)

def draw_puppy(c, cx, cy, s, body=None, dark=None):
    body = body or GOLD; dark = dark or GOLD_D
    # tail wagging up
    c.ellipse(cx + 300 * s, cy + 150 * s, 110 * s, 38 * s, body)
    c.circle(cx + 392 * s, cy + 128 * s, 36 * s, body)
    # body
    c.ellipse(cx, cy + 195 * s, 240 * s, 180 * s, body)
    c.ellipse(cx, cy + 240 * s, 150 * s, 120 * s, WHITE)
    # paws, one lifted in a wave
    c.ellipse(cx - 155 * s, cy + 345 * s, 62 * s, 34 * s, body)
    c.ellipse(cx + 215 * s, cy + 235 * s, 40 * s, 58 * s, body)
    # floppy ears
    c.ellipse(cx - 218 * s, cy - 30 * s, 62 * s, 130 * s, dark)
    c.ellipse(cx + 218 * s, cy - 30 * s, 62 * s, 130 * s, dark)
    # head
    c.circle(cx, cy, 215 * s, body)
    # spot behind one eye (drawn first so the eye stays visible)
    c.ellipse(cx - 92 * s, cy - 30 * s, 58 * s, 54 * s, dark)
    # muzzle (longer, puppy-proud)
    c.ellipse(cx, cy + 105 * s, 128 * s, 84 * s, GOLD_L)
    # nose + open smile + tongue
    c.ellipse(cx, cy + 52 * s, 40 * s, 28 * s, BROWN)
    c.line(cx - 60 * s, cy + 118 * s, cx + 60 * s, cy + 118 * s, 7 * s, BROWN)
    c.ellipse(cx, cy + 152 * s, 34 * s, 44 * s, PINK_D)
    c.line(cx, cy + 122 * s, cx, cy + 140 * s, 5 * s, PINK)
    # big round eyes
    for sgn in (-1, 1):
        ex = cx + sgn * 88 * s
        c.ellipse(ex, cy - 22 * s, 40 * s, 48 * s, BROWN)
        c.ellipse(ex, cy - 22 * s, 18 * s, 28 * s, (40, 24, 16))
        c.circle(ex - 12 * s, cy - 44 * s, 12 * s, WHITE)
        c.circle(ex + 11 * s, cy - 2 * s, 6 * s, WHITE)
        # raised happy brows
        c.line(ex - 30 * s, cy - 88 * s, ex + 30 * s, cy - 96 * s, 9 * s, dark)
    for sgn in (-1, 1):
        c.ellipse(cx + sgn * 148 * s, cy + 60 * s, 32 * s, 18 * s, PINK)

def grass_scene():
    c = Canvas(W, H, (214, 240, 250), (196, 232, 196))
    c.ellipse(512, 880, 450, 120, (160, 205, 140))
    draw_puppy(c, 500, 420, 1.0)
    # tennis ball
    c.circle(816, 806, 62, (196, 224, 84))
    c.line(772, 762, 860, 850, 7, WHITE)
    c.line(860, 762, 772, 850, 7, WHITE)
    # grass tufts
    for gx in (120, 240, 880, 950, 60, 700):
        for k in (-1, 0, 1):
            c.line(gx + k * 12, 940, gx + k * 22, 892, 6, (120, 175, 105))
    return c

def beach_scene():
    c = Canvas(W, H, (190, 226, 250), (250, 230, 180))
    c.ellipse(512, 880, 460, 120, (244, 214, 150))
    c.circle(150, 150, 70, (255, 226, 130))
    draw_puppy(c, 512, 430, 0.98, body=(250, 250, 246), dark=(120, 120, 128))
    # starfish + shell
    for a in range(5):
        c.ellipse(806 + 40 * math.cos(a * 1.2566 + 0.4), 856 + 40 * math.sin(a * 1.2566 + 0.4), 20, 14, (244, 140, 90))
    c.circle(806, 856, 16, (250, 170, 110))
    c.ellipse(210, 870, 44, 30, PINK)
    return c

def rug_scene():
    c = Canvas(W, H, (252, 240, 226), (248, 214, 186))
    c.ellipse(512, 872, 430, 118, (150, 110, 170))
    c.ellipse(512, 872, 350, 88, (172, 132, 192))
    draw_puppy(c, 512, 420, 1.0, body=(150, 104, 74), dark=(110, 74, 48))
    # rope toy
    c.line(730, 830, 850, 790, 16, (226, 106, 122))
    c.circle(726, 832, 22, (226, 106, 122))
    c.circle(854, 788, 22, (226, 106, 122))
    for hx, hy, hs in ((170, 200, 24), (862, 180, 18)):
        c.circle(hx - hs * 0.45, hy, hs * 0.62, PINK)
        c.circle(hx + hs * 0.45, hy, hs * 0.62, PINK)
        c.triangle((hx - hs, hy + hs * 0.1), (hx + hs, hy + hs * 0.1), (hx, hy + hs * 1.35), PINK)
    return c

def main():
    scene = {"a": grass_scene, "b": beach_scene, "c": rug_scene}[SCENE]()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    png_write(os.path.join(out_dir, "entry.png"), W, H, scene.px)

if __name__ == "__main__":
    main()
