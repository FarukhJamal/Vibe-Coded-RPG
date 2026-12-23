"""Painted pattern sheet for clothing and armour, imported by Unity as a texture array (6 x 3 cells).
R = accent dye or lacing, G = painted light and dark (128 is neutral), B = gold thread or metal.
Cells 1..8 are hems: they repeat sideways and are used once, upwards from the edge of the cloth (bottom of the cell).
Cells 9..17 tile in both directions. The ids match the constants in tools/blender/hero.py."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../EclipsedBloodlines/Assets/Art/Textures')
C, S = 512, 2; N = C * S; TAU = math.tau
rng = np.random.default_rng(11)

class Cell:
    def __init__(s): s.ch = [Image.new('L', (N, N), v) for v in (0, 128, 0)]; s.d = [ImageDraw.Draw(c) for c in s.ch]
    def wrap(s, fn):
        for ox in (-N, 0, N): fn(ox)
    def line(s, c, pts, w, v=255):
        """brush stroke with tapering width, repeated so the cell tiles sideways"""
        pts = np.asarray(pts, float) * N; w = np.atleast_1d(np.asarray(w, float)) * N; k = max(24, int(np.abs(np.diff(pts, axis=0)).sum() / 3)); t = np.linspace(0, 1, k); u = np.linspace(0, 1, len(pts))
        x, y = np.interp(t, u, pts[:, 0]), np.interp(t, u, pts[:, 1]); r = np.interp(t, np.linspace(0, 1, len(w)), w) / 2
        for ox in (-N, 0, N):
            for a, b, q in zip(x, y, r): s.d[c].ellipse([a - q + ox, b - q, a + q + ox, b + q], fill=v)
    def poly(s, c, pts, v=255):
        p = np.asarray(pts, float) * N
        for ox in (-N, 0, N): s.d[c].polygon([(a + ox, b) for a, b in p], fill=v)
    def disc(s, c, x, y, r, v=255, ry=None):
        ry = r if ry is None else ry
        for ox in (-1, 0, 1): s.d[c].ellipse([(x - r + ox) * N, (y - ry) * N, (x + r + ox) * N, (y + ry) * N], fill=v)
    def ring(s, c, x, y, r, w, v=255):
        for ox in (-1, 0, 1): s.d[c].ellipse([(x - r + ox) * N, (y - r) * N, (x + r + ox) * N, (y + r) * N], outline=v, width=max(1, int(w * N)))
    def out(s): return Image.merge('RGB', [c.resize((C, C), Image.LANCZOS) for c in s.ch])

def arc(x, y, r, a, b, n=40): t = np.linspace(a, b, n); return np.stack([x + np.cos(t) * r, y + np.sin(t) * r], 1)
def spiral(x, y, r, turns, a0=0., sg=1, n=60): t = np.linspace(0, 1, n); a = a0 + sg * t * turns * TAU; return np.stack([x + np.cos(a) * r * (1 - t * .88), y + np.sin(a) * r * (1 - t * .88)], 1)
def bez(*p, n=40): p = np.array(p, float); t = np.linspace(0, 1, n)[:, None]; m = len(p) - 1; return sum(math.comb(m, i) * (1 - t) ** (m - i) * t ** i * p[i] for i in range(m + 1))

def wave():
    c = Cell(); rows = [(.40, .17, .5), (.55, .19, 0), (.72, .21, .5), (.90, .23, 0), (1.08, .25, .5)]
    for i, (y, r, o) in enumerate(rows):
        for k in range(3):
            x = (k + o) / 3; h = y - .03 * math.sin(k * 2.1 + i)
            for ch, v in ((0, 70 + i * 10), (1, 150)): c.disc(ch, x, h, r, v)
            for q in (1., .76, .53, .32): c.ring(0, x, h, r * q, .017 if q == 1 else .011, 255)
    for k in range(3): x = k / 3 + .12; c.line(0, spiral(x, .2 + .03 * (k % 2), .075, 1.15, 2.6, -1), [.018, .012, .006]); c.line(0, bez((x - .07, .23), (x - .13, .3), (x - .16, .36)), [.016, .004])
    return c
def swirl():
    c = Cell()
    for x, y, r, sg in ((.16, .78, .15, 1), (.5, .72, .19, -1), (.84, .8, .14, 1), (.32, .52, .1, -1), (.68, .47, .11, 1), (.02, .5, .08, -1)):
        c.line(0, spiral(x, y, r, 1.35, .3, sg), [.034, .028, .014]); c.line(0, spiral(x, y, r * 1.28, .55, 2.4, sg), [.006, .022, .005])
    for k in range(4): x = k / 4 + .06; c.line(0, bez((x, 1.02), (x + .03, .9), (x + .13, .92), (x + .16, 1.02)), [.02, .026, .02])
    for k in range(3): x = k / 3 + .18; c.line(0, bez((x, .42), (x + .05, .3), (x - .02, .2), (x + .03, .08)), [.02, .014, .003])
    return c
def leafy(c, ch, x, y, a, L, w, v=255):
    d, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); t = np.linspace(0, 1, 14); pr = np.sin(t ** .8 * math.pi) * w; p = np.array([x, y])
    c.poly(ch, np.vstack([p + d * L * t[:, None] + n * pr[:, None], (p + d * L * t[:, None] - n * pr[:, None])[::-1]]), v)
def vine():
    c = Cell()
    for k in range(2):
        x = k / 2 + .1; st = bez((x, 1.02), (x + .26, .82), (x - .16, .55), (x + .16, .34), (x + .02, .08)); c.line(2, st, [.02, .015, .005])
        for i in range(5, 38, 4): p, q = st[i], st[i + 1]; a = math.atan2(*(q - p)[::-1]); sg = 1 if (i // 4) % 2 else -1; leafy(c, 2, *p, a + sg * .85, .15 * (1.15 - i / 50), .032)
    for x0 in (.04, .54): c.line(2, spiral(x0 + .3, .84, .07, 1.1, 1, 1), [.014, .004])
    c.line(2, [(0, .975), (1, .975)], .022); c.line(2, [(0, .93), (1, .93)], .008); return c
def flower(c, ch, x, y, r, a0, v=255, core=2):
    for k in range(5):
        a = a0 + k * TAU / 5; d = np.array([math.cos(a), math.sin(a)]); n = np.array([-d[1], d[0]]); p = np.array([x, y])
        c.poly(ch, [p, p + d * r * .55 + n * r * .33, p + d * r * .95 + n * r * .2, p + d * r * .84, p + d * r * .95 - n * r * .2, p + d * r * .55 - n * r * .33], v)
    c.disc(core, x, y, r * .17, 255); [c.disc(core, x + math.cos(a0 + .6 + k * TAU / 5) * r * .36, y + math.sin(a0 + .6 + k * TAU / 5) * r * .36, r * .05, 255) for k in range(5)]
def bloom():
    c = Cell(); br = bez((-.05, .97), (.3, .8), (.42, .98), (.7, .66), (.98, .5)); c.line(1, br, [.03, .02, .008], 70)
    for i in (12, 20, 28): p = br[i]; c.line(1, bez(p, p + [.05, -.1], p + [.02, -.2]), [.014, .005], 76)
    for x, y, r, a in ((.14, .84, .15, .2), (.43, .74, .125, 1.), (.72, .85, .16, .5), (.9, .6, .11, .1), (.6, .52, .09, .8), (.26, .55, .085, .3), (.05, .42, .06, .9), (.46, .32, .055, .4), (.8, .3, .05, 0.)): flower(c, 0, x, y, r, a)
    for x, y in ((.33, .2), (.62, .15), (.92, .12), (.12, .22)): leafy(c, 0, x, y, x * 9, .05, .014)
    return c
def flame():
    c = Cell()
    for k in range(6):
        x = k / 6; h = .16 + .22 * ((k * .618) % 1); w = .075
        c.poly(0, np.vstack([bez((x - w, 1.02), (x - w * 1.2, .7), (x + w * .9, .6), (x - .02, h)), bez((x - .02, h), (x + w * 1.6, .55), (x + w * .5, .8), (x + w * 1.1, 1.02))]), 175)
        c.line(0, bez((x - w, 1.02), (x - w * 1.2, .7), (x + w * .9, .6), (x - .02, h)), [.018, .014, .004])
    return c
def peak():
    c = Cell()
    for q, w in ((0, .024), (.085, .013), (.17, .009)): c.line(2, [(0, .92 - q), (.125, .72 - q), (.25, .92 - q), (.375, .72 - q), (.5, .92 - q), (.625, .72 - q), (.75, .92 - q), (.875, .72 - q), (1, .92 - q)], w)
    for x in (.25, .75): c.poly(2, [(x, .30), (x + .055, .40), (x, .50), (x - .055, .40)]); c.poly(2, [(x, .345), (x + .03, .40), (x, .455), (x - .03, .40)], 0); c.line(2, [(x - .16, .47), (x, .2), (x + .16, .47)], .014)
    c.line(2, [(0, .975), (1, .975)], .026); return c
def cloud():
    c = Cell()
    for x, y, r, sg in ((.2, .76, .13, 1), (.45, .82, .1, -1), (.72, .72, .15, -1), (.95, .8, .1, 1)): c.line(2, spiral(x, y, r, 1.3, .2, sg), [.02, .017, .007]); c.line(2, bez((x + sg * r, y), (x + sg * r * 1.9, y - .06), (x + sg * r * 2.3, y + .03)), [.017, .004])
    c.line(2, [(0, .975), (1, .975)], .02)
    for k in range(5): c.disc(2, k / 5 + .07, .4 + .06 * (k % 2), .011)
    return c
def crest():
    c = Cell(); c.ring(2, .5, .56, .3, .022); flower(c, 2, .5, .56, .25, -math.pi / 2, core=1)
    for x in (.12, .88): c.line(2, [(x, .97), (x, .12)], .012)
    c.line(2, [(0, .975), (1, .975)], .024); return c
def plate():
    """lamellar rows: narrow plates, each row laced over the next"""
    c = Cell(); R, K = 4, 6
    for r in range(R):
        y = r / R; h = 1 / R
        for k in range(K):
            x = (k + .5) / K; w = 1 / K
            c.poly(1, [(x - w * .5, y), (x + w * .5, y), (x + w * .5, y + h), (x - w * .5, y + h)], 126); c.poly(1, [(x - w * .42, y + .03), (x + w * .30, y + .03), (x + w * .30, y + h * .9), (x - w * .42, y + h * .9)], 146); c.line(1, [(x - w * .36, y + .045), (x - w * .36, y + h * .82)], .012, 190); c.line(1, [(x + w * .46, y), (x + w * .46, y + h)], .016, 66)
            c.line(0, [(x - w * .16, y + h * .30), (x - w * .16, y + h * .52)], .022, 235); c.line(0, [(x + w * .16, y + h * .30), (x + w * .16, y + h * .52)], .022, 235)
        c.line(1, [(0, y + .004), (1, y + .004)], .03, 44); c.line(1, [(0, y + h * .955), (1, y + h * .955)], .014, 196)
    return c
def shingles(R, K, L, tip, hi, rib=False):
    c = Cell()
    for r in range(R + 3, -3, -1):
        y = r / R
        for k in range(K):
            x = (k + (.5 if r % 2 else 0)) / K; w = .62 / K; t = np.linspace(0, 1, 14); pr = np.where(t < .5, 1, np.sqrt(np.clip(1 - ((t - .5) / .5) ** tip, 0, 1))) * w; P = lambda q, dy=0: np.vstack([np.stack([x - pr * q, y - L + L * t + dy], 1), np.stack([x + pr * q, y - L + L * t + dy], 1)[::-1]])
            c.poly(1, P(1, .02), 58); c.poly(1, P(.97), 112 + int(16 * math.sin(k * 2.3 + r))); c.poly(1, P(.68, -.03), 134); c.poly(1, P(.34, -.06), hi)
            if rib: c.line(1, [(x, y - L), (x, y - .02)], .006, 74)
    return c
def scale(): return shingles(6, 6, .3, 2., 170)
def plume(): return shingles(3, 6, .62, 2.6, 150, True)
def pelt():
    c = Cell()
    for _ in range(900): x, y = rng.random(2); L = rng.uniform(.05, .13); b = rng.uniform(-.03, .03); v = int(rng.uniform(78, 186)); [c.line(1, bez((x, y + o), (x + b, y + L * .5 + o), (x + b * 1.6, y + L + o), n=8), [.011, .002], v) for o in ((0, -1) if y + L > 1 else (0,))]
    return c
def fili():
    """ornamental band: v runs once across the strip"""
    c = Cell()
    for y, w in ((.09, .05), (.91, .05), (.2, .014), (.8, .014)): c.line(2, [(0, y), (1, y)], w)
    for k in range(4): x = (k + .5) / 4; sg = 1 if k % 2 else -1; c.line(2, spiral(x, .5, .13, 1.2, .5, sg), [.026, .018, .008]); c.line(2, bez((x - .125, .5 + sg * .14), (x - .06, .5 + sg * .26), (x, .5 + sg * .14)), [.008, .022, .008])
    return c
def tool():
    c = Cell(); a = np.asarray(c.ch[1], float); n = sum(np.sin(TAU * (np.arange(N)[None] / N * fx + np.arange(N)[:, None] / N * fy) + p) * m for fx, fy, p, m in [(int(rng.integers(-9, 9)), int(rng.integers(-9, 9)), rng.uniform(0, 6), rng.uniform(1, 5)) for _ in range(26)]); c.ch[1] = Image.fromarray(np.clip(a + n * .9, 40, 215).astype(np.uint8)); c.d[1] = ImageDraw.Draw(c.ch[1])
    for y in (.1, .9):
        c.line(1, [(0, y + .025), (1, y + .025)], .016, 80); [c.line(1, [(k / 14 + .012, y), (k / 14 + .05, y)], .018, 205) for k in range(14)]
    return c
def wicker():
    c = Cell(); K = 8
    for r in range(K):
        for k in range(K): x, y = k / K, r / K; q = 1 / K; o = (r + k) % 2; c.poly(1, [(x, y), (x + q, y), (x + q, y + q), (x, y + q)], 70); (c.poly(1, [(x + .008, y + .02), (x + q - .008, y + .02), (x + q - .008, y + q - .02), (x + .008, y + q - .02)], 152) if o else c.poly(1, [(x + .02, y + .008), (x + q - .02, y + .008), (x + q - .02, y + q - .008), (x + .02, y + q - .008)], 116)); c.line(1, [(x + .02, y + .034), (x + q - .02, y + .034)] if o else [(x + .034, y + .02), (x + .034, y + q - .02)], .01, 200)
    return c
def twist():
    c = Cell()
    for k in range(-4, 8): c.line(1, [(k / 4, 0), (k / 4 + .5, 1)], .05, 62); c.line(1, [(k / 4 + .1, 0), (k / 4 + .6, 1)], .05, 176); c.line(1, [(k / 4 + .17, 0), (k / 4 + .67, 1)], .012, 100)
    return c
def wear():
    """brushwork for plain cloth"""
    c = Cell()
    for _ in range(420): x, y = rng.random(2); L = rng.uniform(.1, .34); v = int(rng.normal(128, 17)); [c.line(1, [(x + rng.uniform(-.01, .01), y + o), (x + rng.uniform(-.02, .02), y + L + o)], [.004, .022, .004], v) for o in ((0, -1) if y + L > 1 else (0,))]
    c.ch[1] = c.ch[1].filter(ImageFilter.GaussianBlur(5)); return c

CELLS = [Cell, wave, swirl, vine, bloom, flame, peak, cloud, crest, plate, scale, plume, pelt, fili, tool, wicker, twist, wear]
if __name__ == '__main__':
    im = Image.new('RGB', (C * 6, C * 3))
    for i, f in enumerate(CELLS): im.paste(f().out(), ((i % 6) * C, (i // 6) * C))
    im.save(os.path.join(OUT, 'patterns.png')); im.resize((1536, 768)).save(os.path.join(OUT, '../../../../Shots/patterns_preview.png')); print('patterns', len(CELLS))
