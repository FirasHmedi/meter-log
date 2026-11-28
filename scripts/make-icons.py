"""Draws the app icon (a meter gauge) and writes every icon asset.

Same style as the other Pomwik apps: one green glyph with thick rounded strokes
on the paper background. Run from the project root: python3 scripts/make-icons.py
(needs Pillow).
"""
import math

from PIL import Image, ImageDraw

GREEN = (31, 111, 80)
PAPER = (246, 245, 241)
SS = 4  # supersampling factor
STROKE = 70
# Adaptive icon layers: keep the glyph inside the 66dp safe circle of the 108dp layer.
ADAPTIVE_SCALE = 0.94


def glyph_mask(size):
    """Glyph drawn on a 1024 grid, scaled by size / 1024 around the centre."""
    big = size * SS
    k = big / 1024
    mask = Image.new('L', (big, big), 0)
    d = ImageDraw.Draw(mask)
    w = STROKE * k

    def p(x, y):
        return (x * k, y * k)

    def stroke(points, closed=False):
        """Thick line with round joins and caps."""
        pts = [p(x, y) for x, y in points]
        if closed:
            pts = pts + pts[:1]
        # Discs stamped every w/16 along the path: exact width, round joins.
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            n = max(1, int(((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5 / (w / 16)))
            for i in range(n + 1):
                x, y = x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n
                d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=255)

    # Gauge: an open ring (gap at the bottom), a needle and its hub.
    cx, cy, r = 512, 550, 285
    arc = []
    for i in range(0, 271, 3):
        t = math.radians(135 + i)
        arc.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    stroke(arc)
    # Short marks at the start, middle and end of the scale.
    for deg in (180, 270, 360):
        t = math.radians(deg)
        stroke([(cx + 205 * math.cos(t), cy + 205 * math.sin(t)), (cx + 175 * math.cos(t), cy + 175 * math.sin(t))])
    t = math.radians(-40)
    stroke([(cx, cy), (cx + 175 * math.cos(t), cy + 175 * math.sin(t))])
    hub = 58 * k
    d.ellipse((cx * k - hub, cy * k - hub, cx * k + hub, cy * k + hub), fill=255)
    return mask.resize((size, size), Image.LANCZOS)


def place(canvas, scale, color, background=None):
    """Glyph scaled by `scale` (relative to the canvas) and centred."""
    size = round(canvas * scale)
    m = glyph_mask(size)
    full = Image.new('L', (canvas, canvas), 0)
    off = (canvas - size) // 2
    full.paste(m, (off, off))
    img = Image.new('RGBA', (canvas, canvas), background + (255,) if background else (0, 0, 0, 0))
    img.paste(Image.new('RGBA', (canvas, canvas), color + (255,)), (0, 0), full)
    return img


def main():
    place(1024, 1.0, GREEN, PAPER).convert('RGB').save('assets/icon.png')
    place(512, ADAPTIVE_SCALE, GREEN).save('assets/android-icon-foreground.png')
    Image.new('RGBA', (512, 512), PAPER + (255,)).save('assets/android-icon-background.png')
    place(432, ADAPTIVE_SCALE, (255, 255, 255)).save('assets/android-icon-monochrome.png')
    place(1024, 1.0, GREEN).save('assets/splash-icon.png')
    place(48, 1.0, GREEN, PAPER).save('assets/favicon.png')


if __name__ == '__main__':
    main()
