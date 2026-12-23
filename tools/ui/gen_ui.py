"""Original UI art for Eclipsed Bloodlines: washi panels, ink strokes, icons, crests and the logo. All drawn from code."""
import math, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
OUT = 'EclipsedBloodlines/Assets/Resources/UI'; os.makedirs(OUT, exist_ok=True); FONT = 'EclipsedBloodlines/Assets/Resources/Fonts/ShipporiMinchoB1-SemiBold.ttf'
rng = np.random.default_rng(7)
def save(im, n): im.save(f'{OUT}/{n}.png')
def white(a): a = np.clip(a, 0, 1); o = np.ones(a.shape + (4,)) * 255; o[..., 3] = a * 255; return Image.fromarray(o.astype('uint8'), 'RGBA')
def noise(h, w, s, seed=0):
    r = np.random.default_rng(seed); g = r.random((int(h / s) + 3, int(w / s) + 3)); return np.asarray(Image.fromarray((g * 255).astype('uint8')).resize((w, h), Image.BICUBIC), float) / 255
def grid(h, w): return np.mgrid[0:h, 0:w].astype(float)
def ss(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)

# ---- panel: indigo lacquered paper with notched gold hairlines (9-slice, 64px border)
def panel(name, base, edge, alpha=.93, S=192, inner=True):
    k = 3; n = S * k; im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def notch(m, c): m *= k; c *= k; q = n - 1 - m; return [(m + c, m), (q - c, m), (q - c, m + c * .5), (q - c * .5, m + c * .5), (q - c * .5, m + c), (q, m + c), (q, q - c), (q - c * .5, q - c), (q - c * .5, q - c * .5), (q - c, q - c * .5), (q - c, q), (m + c, q), (m + c, q - c * .5), (m + c * .5, q - c * .5), (m + c * .5, q - c), (m, q - c), (m, m + c), (m + c * .5, m + c), (m + c * .5, m + c * .5), (m + c, m + c * .5)]
    d.polygon(notch(4, 18), fill=base + (int(255 * alpha),)); im = im.resize((S, S), Image.LANCZOS); a = np.asarray(im, float); no = noise(S, S, 3, 1) * .5 + noise(S, S, 14, 2) * .5; a[..., :3] *= (.9 + .2 * no)[..., None]
    l = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(l); p = notch(4, 18); d.line(p + p[:2], fill=edge + (255,), width=int(1.7 * k), joint='curve')
    if inner: p = notch(10, 17); d.line(p + p[:2], fill=edge + (105,), width=int(.9 * k), joint='curve')
    im = Image.fromarray(np.clip(a, 0, 255).astype('uint8'), 'RGBA'); im.alpha_composite(l.resize((S, S), Image.LANCZOS)); save(im, name)
panel('panel', (20, 16, 40), (214, 174, 98)); panel('panel_soft', (24, 20, 48), (120, 104, 160), .8, inner=False); panel('panel_light', (238, 226, 204), (150, 96, 70), .97)
# slot frame
def slot(name, fill, edge, S=128):
    k = 4; n = S * k; im = Image.new('RGBA', (n, n)); d = ImageDraw.Draw(im); c = n * .16; m = 5 * k
    p = [(m + c, m), (n - m - c, m), (n - m, m + c), (n - m, n - m - c), (n - m - c, n - m), (m + c, n - m), (m, n - m - c), (m, m + c)]; d.polygon(p, fill=fill); d.line(p + p[:2], fill=edge, width=3 * k, joint='curve'); save(im.resize((S, S), Image.LANCZOS), name)
slot('slot', (22, 18, 42, 225), (214, 174, 98, 255)); slot('slot_fill', (255, 255, 255, 255), (255, 255, 255, 255)); slot('slot_edge', (0, 0, 0, 0), (255, 255, 255, 255))
# ---- brush stroke highlight
h, w = 96, 768; y, x = grid(h, w); v = (y - h / 2) / (h / 2); e = .62 + .3 * noise(h, w, 40, 3) - .1; fib = noise(h, w // 24 + 2, 2.2, 4); fib = np.asarray(Image.fromarray((fib * 255).astype('uint8')).resize((w, h), Image.BICUBIC), float) / 255
a = ss(e + .12, e - .12, np.abs(v)) * ss(0, 40, x) * (1 - ss(w * .5, w, x + 160 * fib)) * (.72 + .5 * fib); save(white(a), 'brush')
a = ss(.98, .8, np.abs(v)) * ss(0, 30, x) * ss(w, w - 30, x) * (.85 + .2 * fib); save(white(a), 'stroke')
# title rule: long tapered line with centre diamond
h, w = 24, 1024; y, x = grid(h, w); t = 1 - np.abs(x - w / 2) / (w / 2); a = ss(1.3 * t + .4, 1.3 * t - .4, np.abs(y - h / 2)) * t ** .5; dm = ss(9, 7.5, np.abs(x - w / 2) + np.abs(y - h / 2)); gap = ss(14, 18, np.abs(x - w / 2)); save(white(np.maximum(a * gap, dm)), 'rule')
# ---- bars
h, w = 40, 512; y, x = grid(h, w); sl = (y - h / 2) * .55; ins = lambda m: ss(-1, 1, x - m - 12 + sl) * ss(-1, 1, w - m - 12 - x + sl) * ss(-1, 1, h / 2 - m - np.abs(y - h / 2))
save(white(ins(2)), 'bar'); save(white(ins(2) - ins(5) * 1), 'bar_edge'); g = ins(6) * (.72 + .28 * ss(.75, .2, y / h)); r = white(ins(6)); r = np.array(r); r[..., :3] = (255 * (.68 + .32 * ss(.7, .15, y / h)))[..., None]; save(Image.fromarray(r), 'bar_fill')
# ---- radial shapes
S = 256; y, x = grid(S, S); r = np.hypot(x - 127.5, y - 127.5) / 128; th = np.arctan2(y - 127.5, x - 127.5)
save(white(ss(1, .97, r)), 'disc'); save(white(ss(.99, .965, r) * ss(.9, .925, r)), 'ring'); save(white(ss(1, 0, r) ** 1.7), 'soft'); save(white(ss(.99, .97, r) * ss(.955, .97, r)), 'ring_thin'); c = ss(.94, .915, r) * ss(.80, .83, np.hypot(x - 158, y - 108) / 128 * 1.12); save(white(c), 'crescent')
S = 512; y, x = grid(S, S); r = np.hypot((x - 255.5) / 256, (y - 255.5) / 256); save(white(ss(.55, 1.38, r)), 'vignette'); y, x = grid(64, 256); save(white(1 - x / 255), 'fade_r'); y, x = grid(256, 16); save(white((y / 255) ** 1.4), 'fade_d')
# compass / glyph circle
def draw(S, f, k=4):
    im = Image.new('L', (S * k, S * k)); d = ImageDraw.Draw(im); f(d, S * k); return im.resize((S, S), Image.LANCZOS)
def mask(im, n): o = Image.new('RGBA', im.size, (255, 255, 255, 0)); o.putalpha(im); save(o, n)
def glyph(d, n):
    c = n / 2
    for rr, w in ((.97, .008), (.86, .004), (.6, .006)): d.ellipse([c - c * rr, c - c * rr, c + c * rr, c + c * rr], outline=255, width=max(1, int(n * w)))
    for i in range(12):
        a = i * math.pi / 6; X, Y = c + math.cos(a) * c * .73, c + math.sin(a) * c * .73; q = c * .085; d.ellipse([X - q, Y - q, X + q, Y + q], outline=255, width=int(n * .006)); ph = i / 12 * 2 * q; d.ellipse([X - q * .7 + ph * .4, Y - q * .7, X + q * .7, Y + q * .7], fill=200)
        a += math.pi / 12; d.line([c + math.cos(a) * c * .62, c + math.sin(a) * c * .62, c + math.cos(a) * c * .84, c + math.sin(a) * c * .84], fill=160, width=int(n * .004))
    for s in range(3): d.polygon([(c + math.cos(a) * c * .6, c + math.sin(a) * c * .6) for a in [s * math.pi / 6 + i * math.pi / 2 for i in range(4)]], outline=255, width=int(n * .004))
mask(draw(1024, glyph, 2), 'glyph')

# ---- icons, drawn on a 100 unit board -------------------------------------------------------------------------
class P:
    def __init__(s, d, n): s.d, s.k = d, n / 100
    def poly(s, *p, f=255): s.d.polygon([(x * s.k, y * s.k) for x, y in p], fill=f)
    def line(s, *p, w=6, f=255):
        q = [(x * s.k, y * s.k) for x, y in p]; s.d.line(q, fill=f, width=int(w * s.k), joint='curve')
        for x, y in (q[0], q[-1]): r = w * s.k / 2; s.d.ellipse([x - r, y - r, x + r, y + r], fill=f)
    def disc(s, x, y, r, f=255, ry=None): ry = ry or r; s.d.ellipse([(x - r) * s.k, (y - ry) * s.k, (x + r) * s.k, (y + ry) * s.k], fill=f)
    def ring(s, x, y, r, w=5, ry=None): ry = ry or r; s.d.ellipse([(x - r) * s.k, (y - ry) * s.k, (x + r) * s.k, (y + ry) * s.k], outline=255, width=int(w * s.k))
    def arc(s, x, y, r, a, b, w=5): s.d.arc([(x - r) * s.k, (y - r) * s.k, (x + r) * s.k, (y + r) * s.k], a, b, fill=255, width=int(w * s.k))
    def star(s, x, y, R, r, n=4, rot=-90, f=255): s.poly(*[(x + (R if i % 2 == 0 else r) * math.cos(math.radians(rot + i * 180 / n)), y + (R if i % 2 == 0 else r) * math.sin(math.radians(rot + i * 180 / n))) for i in range(n * 2)], f=f)
    def drop(s, x, y, r, f=255): s.disc(x, y, r, f); s.poly((x - r * .93, y - r * .4), (x, y - r * 2.3), (x + r * .93, y - r * .4), f=f)
    def curve(s, a, b, c, w0=6, w1=1, f=255, n=26):
        for i in range(n + 1): t = i / n; X = (1 - t) ** 2 * a[0] + 2 * t * (1 - t) * b[0] + t * t * c[0]; Y = (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * b[1] + t * t * c[1]; s.disc(X, Y, (w0 + (w1 - w0) * t) / 2, f)
I = {}
def ic(f): I[f.__name__[1:]] = f; return f
@ic
def _cone(p): p.arc(30, 72, 52, -78, 8, 13); p.disc(30, 72, 0); p.arc(30, 72, 34, -70, 0, 6); p.line((14, 86), (34, 66), w=8)
@ic
def _nova(p): p.star(50, 50, 44, 14, 8); p.disc(50, 50, 13, 0); p.disc(50, 50, 7)
@ic
def _bolt(p): p.disc(68, 32, 17); p.curve((62, 38), (40, 50), (12, 90), 24, 2); p.curve((70, 46), (56, 66), (40, 88), 11, 1); p.curve((54, 30), (34, 34), (12, 56), 11, 1)
@ic
def _volley(p):
    for dx, dy in ((0, 0), (-22, 14), (18, 24)): p.line((26 + dx + 4, 66 + dy - 6), (64 + dx, 28 + dy - 6), w=5); p.poly((60 + dx, 18 + dy), (76 + dx, 14 + dy), (72 + dx, 30 + dy))
@ic
def _dash(p):
    for i in range(3): x = 14 + i * 24; p.poly((x, 22 + i * 0), (x + 14, 22), (x + 36, 50), (x + 14, 78), (x, 78), (x + 20, 50), f=130 + i * 62)
@ic
def _leap(p): p.arc(46, 62, 34, 185, 330, 8); p.poly((60, 50), (92, 44), (78, 74)); p.star(74, 84, 20, 5, 5); p.line((14, 88), (46, 88), w=6)
@ic
def _buff(p): p.poly((50, 8), (82, 44), (62, 44), (62, 66), (38, 66), (38, 44), (18, 44)); p.line((30, 78), (70, 78), w=7); p.line((38, 91), (62, 91), w=6)
@ic
def _heal(p): p.curve((50, 92), (46, 60), (52, 14), 8, 3); p.poly((50, 62), (20, 56), (12, 30), (38, 36)); p.poly((51, 46), (62, 18), (90, 14), (80, 42)); p.poly((50, 82), (66, 62), (88, 64), (72, 82))
@ic
def _summon(p): p.poly((22, 18), (78, 18), (82, 50), (62, 84), (50, 92), (38, 84), (18, 50)); p.poly((30, 42), (46, 48), (34, 54), f=0); p.poly((70, 42), (54, 48), (66, 54), f=0); p.line((44, 72), (56, 72), w=4, f=0); p.line((50, 18), (50, 34), w=3, f=0)
@ic
def _zone(p): p.ring(50, 56, 42, 6, 28); p.ring(50, 56, 24, 4, 15); p.disc(50, 56, 6, 255, 4); [p.line((50 + a, 38), (50 + a, 10 + abs(a) * .3), w=5) for a in (-22, 0, 22)]
@ic
def _beam(p): p.poly((10, 78), (22, 90), (94, 22), (78, 6)); p.star(18, 82, 20, 6, 4, 0); p.line((44, 78), (86, 40), w=4); p.line((22, 54), (60, 14), w=4)
@ic
def _drain(p): p.drop(50, 62, 22); p.disc(44, 64, 6, 0); p.arc(50, 56, 43, 200, 290, 6); p.arc(50, 56, 43, 20, 110, 6); p.poly((62, 4), (72, 18), (56, 22)); p.poly((38, 108), (28, 92), (46, 90))
@ic
def _blink(p): p.disc(28, 50, 16, 90); p.disc(50, 50, 16, 160); p.disc(74, 50, 18); p.line((8, 22), (42, 22), w=4); p.line((18, 78), (56, 78), w=4)
@ic
def _rain(p):
    for x, y, l in ((26, 14, 34), (50, 24, 40), (74, 10, 36), (36, 56, 26), (66, 58, 26)): p.poly((x - 5, y), (x + 5, y), (x, y + l)); p.disc(x, y, 5)
    p.ring(50, 88, 38, 4, 8)
@ic
def _lock(p): p.ring(50, 36, 20, 8); p.poly((24, 42), (76, 42), (76, 88), (24, 88)); p.disc(50, 60, 7, 0); p.line((50, 62), (50, 74), w=5, f=0)
@ic
def _dew(p): p.drop(50, 62, 27); p.arc(50, 62, 16, 60, 140, 5); p.disc(41, 58, 6, 0)
@ic
def _ink(p): p.poly((36, 30), (64, 30), (80, 48), (80, 88), (20, 88), (20, 48)); p.poly((38, 12), (62, 12), (62, 25), (38, 25)); p.arc(50, 66, 13, 40, 300, 6) if False else p.disc(50, 66, 13, 0); p.disc(56, 62, 10)
@ic
def _tonic(p): p.poly((14, 46), (86, 46), (72, 80), (28, 80)); p.poly((36, 82), (64, 82), (68, 92), (32, 92)); p.curve((38, 38), (28, 26), (40, 10), 6, 2); p.curve((60, 38), (50, 26), (62, 10), 6, 2)
@ic
def _salve(p): p.poly((38, 12), (62, 12), (62, 38), (88, 38), (88, 62), (62, 62), (62, 88), (38, 88), (38, 62), (12, 62), (12, 38), (38, 38)); p.ring(50, 50, 9, 3) if False else p.disc(50, 50, 8, 0)
@ic
def _ore(p): p.poly((30, 16), (66, 10), (90, 42), (72, 86), (30, 88), (10, 52)); p.line((30, 16), (44, 46), (30, 88), w=3, f=0); p.line((44, 46), (90, 42), w=3, f=0); p.line((44, 46), (72, 86), w=3, f=0)
@ic
def _tear(p): p.drop(50, 64, 24); p.star(50, 64, 17, 5, 4, -90, 0); p.star(82, 22, 13, 3, 4); p.star(20, 34, 9, 2, 4)
@ic
def _scroll(p): p.poly((24, 20), (76, 20), (76, 80), (24, 80)); p.line((16, 20), (84, 20), w=11); p.line((16, 80), (84, 80), w=11); [p.line((34, y), (66, y), w=3, f=0) for y in (36, 48, 60)]
@ic
def _samurai(p): p.curve((14, 86), (52, 66), (90, 10), 7, 3); p.line((24, 66), (38, 88), w=6); p.line((10, 92), (28, 78), w=9)
@ic
def _assassin(p):
    for f in (1, -1): X = lambda x: 50 + (x - 50) * f; p.poly((X(84), 8), (X(80), 34), (X(42), 66), (X(36), 60)); p.line((X(30), 56), (X(48), 74), w=6); p.line((X(36), 68), (X(20), 86), w=8)
@ic
def _berserker(p): p.line((22, 92), (70, 20), w=7); p.poly((52, 30), (44, 8), (74, 6), (92, 26), (94, 54), (72, 48)); p.disc(66, 30, 5, 0)
@ic
def _paladin(p): p.poly((50, 8), (86, 20), (82, 60), (50, 94), (18, 60), (14, 20)); p.line((50, 24), (50, 76), w=6, f=0); p.line((32, 42), (68, 42), w=6, f=0)
@ic
def _ranger(p): p.arc(28, 50, 44, -72, 72, 8); p.line((41, 9), (41, 91), w=3); p.line((14, 50), (82, 50), w=5); p.poly((78, 38), (96, 50), (78, 62)); p.poly((8, 40), (20, 50), (8, 60))
@ic
def _mage(p): p.line((30, 94), (54, 42), w=7); p.arc(62, 28, 22, -20, 230, 7); p.star(64, 26, 13, 4, 4)
@ic
def _necromancer(p): p.line((30, 94), (58, 16), w=6); p.curve((58, 14), (20, 0), (8, 44), 13, 1); p.curve((58, 18), (30, 10), (8, 44), 10, 1)
@ic
def _monk(p): p.poly((24, 40), (74, 34), (82, 62), (64, 86), (32, 86), (20, 66)); [p.line((30 + i * 13, 38 - i), (30 + i * 13, 58), w=3, f=0) for i in (1, 2, 3)]; p.poly((14, 52), (40, 58), (38, 72), (18, 70)); p.line((38, 58), (62, 62), w=3, f=0); [p.disc(30 + i * 13, 34, 7.5) for i in range(4)]
@ic
def _spellblade(p): p.line((24, 78), (90, 10), w=5); p.arc(28, 74, 20, 90, 330, 5); p.line((8, 94), (24, 78), w=8); p.star(66, 66, 16, 4, 4); p.star(38, 28, 11, 3, 4)
@ic
def _druid(p): p.curve((34, 94), (40, 60), (54, 36), 9, 6); p.curve((54, 36), (62, 14), (84, 16), 7, 2); p.curve((52, 38), (34, 26), (30, 8), 7, 2); p.poly((62, 48), (72, 32), (94, 36), (84, 54)); p.poly((40, 62), (18, 62), (10, 44), (30, 46))
@ic
def _armor(p): p.poly((30, 12), (44, 12), (50, 34), (56, 12), (70, 12), (96, 40), (84, 56), (74, 46), (74, 92), (26, 92), (26, 46), (16, 56), (4, 40)); p.line((50, 34), (44, 60), w=3, f=0); p.line((26, 64), (74, 64), w=8, f=0); p.line((26, 64), (74, 64), w=3)
@ic
def _charm(p): p.line((50, 4), (50, 26), w=4); p.ring(50, 32, 9, 4); p.disc(50, 64, 25); p.disc(41, 58, 7, 0); p.disc(59, 58, 7, 0); p.disc(41, 58, 3); p.disc(59, 58, 3); p.poly((46, 68), (54, 68), (50, 78), f=0); p.poly((26, 52), (28, 36), (42, 42)); p.poly((74, 52), (72, 36), (58, 42))
@ic
def _mask(p): p.poly((14, 10), (34, 28), (66, 28), (86, 10), (84, 54), (50, 92), (16, 54)); p.poly((26, 46), (44, 54), (30, 60), f=0); p.poly((74, 46), (56, 54), (70, 60), f=0); p.disc(50, 78, 4, 0)
@ic
def _coin(p): p.disc(50, 50, 40); p.ring(50, 50, 32, 3) ; p.poly((40, 40), (60, 40), (60, 60), (40, 60), f=0)
@ic
def _lamp(p): p.poly((26, 28), (74, 28), (66, 14), (34, 14)); p.poly((30, 32), (70, 32), (74, 74), (26, 74)); p.poly((30, 78), (70, 78), (66, 90), (34, 90)); p.drop(50, 60, 9, 0)
@ic
def _gate(p): p.line((8, 20), (92, 20), w=9); p.line((18, 38), (82, 38), w=6); p.line((28, 20), (24, 92), w=8); p.line((72, 20), (76, 92), w=8)
@ic
def _talk(p): p.disc(50, 42, 38, 255, 30); p.poly((28, 62), (50, 68), (24, 92)); [p.disc(x, 42, 5, 0) for x in (32, 50, 68)]
@ic
def _quest(p): p.star(50, 50, 46, 15, 4); p.star(50, 50, 24, 12, 4, -45); p.disc(50, 50, 7, 0)
@ic
def _boss(p): p.poly((12, 16), (32, 38), (50, 12), (68, 38), (88, 16), (80, 62), (20, 62)); p.poly((20, 68), (80, 68), (80, 80), (20, 80)); p.disc(50, 50, 6, 0)
@ic
def _chest(p): p.poly((12, 44), (88, 44), (88, 84), (12, 84)); p.poly((16, 38), (24, 18), (76, 18), (84, 38)); p.poly((42, 38), (58, 38), (58, 58), (42, 58), f=0); p.poly((46, 42), (54, 42), (54, 54), (46, 54))
@ic
def _you(p): p.poly((50, 6), (82, 90), (50, 70), (18, 90))
@ic
def _foe(p): p.star(50, 50, 40, 14, 4, -45)
@ic
def _book(p): p.poly((8, 22), (46, 30), (46, 86), (8, 76)); p.poly((92, 22), (54, 30), (54, 86), (92, 76)); [p.line((16, y), (38, y + 5), w=3, f=0) for y in (38, 50, 62)]
@ic
def _fuse(p): p.ring(36, 50, 30, 8); p.ring(64, 50, 30, 8); p.star(50, 50, 13, 4, 4)
@ic
def _hammer(p): p.line((28, 92), (56, 44), w=9); p.poly((32, 26), (48, 8), (92, 34), (78, 54))
# bloodline crests
@ic
def _human(p): p.poly((30, 34), (70, 34), (78, 58), (70, 84), (30, 84), (22, 58)); p.line((34, 26), (66, 26), w=6); p.arc(50, 24, 14, 180, 360, 4); p.drop(50, 66, 10, 0); p.line((50, 86), (50, 96), w=4)
@ic
def _elf(p): p.poly((50, 4), (74, 34), (70, 66), (50, 88), (30, 66), (26, 34)); p.line((50, 22), (50, 98), w=4, f=0); [p.line((50, y), (50 + s * 15, y - 13), w=3, f=0) for y in (46, 62) for s in (1, -1)]; p.line((50, 86), (50, 97), w=4)
@ic
def _dwarf(p): p.poly((8, 28), (90, 28), (84, 44), (62, 50), (62, 66), (80, 78), (80, 90), (20, 90), (20, 78), (40, 66), (40, 52), (22, 46)); p.star(50, 14, 10, 3, 4)
@ic
def _goblin(p): p.disc(50, 56, 22); p.poly((32, 46), (2, 24), (30, 70)); p.poly((68, 46), (98, 24), (70, 70)); p.poly((36, 52), (48, 58), (38, 62), f=0); p.poly((64, 52), (52, 58), (62, 62), f=0); p.line((42, 70), (58, 70), w=3, f=0)
@ic
def _hobgoblin(p): p.line((26, 6), (26, 96), w=7); p.poly((30, 12), (90, 12), (74, 34), (90, 56), (30, 56)); p.disc(52, 34, 9, 0)
@ic
def _ogre(p): p.curve((36, 84), (6, 60), (20, 14), 22, 2); p.curve((64, 84), (94, 60), (80, 14), 22, 2); p.poly((32, 74), (68, 74), (62, 92), (38, 92))
@ic
def _vampire(p): p.poly((50, 34), (58, 24), (62, 34), (96, 20), (88, 56), (74, 52), (64, 66), (50, 58), (36, 66), (26, 52), (12, 56), (4, 20), (38, 34), (42, 24)); p.drop(50, 86, 8)
@ic
def _demon(p): p.curve((42, 56), (6, 50), (18, 8), 20, 2); p.curve((58, 56), (94, 50), (82, 8), 20, 2); p.drop(50, 80, 14); p.star(50, 80, 7, 3, 4, -90, 0)
@ic
def _celestial(p): p.ring(50, 28, 30, 6, 11); p.poly((50, 50), (92, 34), (84, 62), (62, 78), (50, 94), (38, 78), (16, 62), (8, 34)); p.line((50, 56), (50, 88), w=3, f=0)
@ic
def _kitsune(p): [p.curve((50, 92), (50 + a * 1.7, 66), (50 + a * 1.25, 12 + abs(a) * .6), 14, 8 if a else 10) for a in (-34, -17, 0, 17, 34)]; [p.drop(50 + a * 1.25, 18 + abs(a) * .6, 6) for a in (-34, 0, 34)]
@ic
def _dragonkin(p): [p.poly((x, y), (x + 15, y + 9), (x + 10, y + 30), (x, y + 38), (x - 10, y + 30), (x - 15, y + 9), f=v) for x, y, v in ((34, 6, 170), (66, 6, 170), (18, 32, 210), (50, 32, 210), (82, 32, 210), (34, 58, 255), (66, 58, 255))]
@ic
def _revenant(p): p.disc(50, 42, 32, 255, 32); p.poly((32, 62), (68, 62), (64, 90), (36, 90)); p.disc(37, 44, 9, 0); p.disc(63, 44, 9, 0); p.poly((50, 54), (45, 65), (55, 65), f=0); [p.line((x, 76), (x, 90), w=3, f=0) for x in (43, 50, 57)]
for n, f in I.items(): mask(draw(128, lambda d, k: f(P(d, k))), 'i_' + n)
sheet = Image.new('RGB', (13 * 100, (len(I) // 13 + 1) * 100), (30, 24, 54))
for i, n in enumerate(I): t = Image.open(f'{OUT}/i_{n}.png').resize((84, 84)); sheet.paste((240, 220, 180), ((i % 13) * 100 + 8, i // 13 * 100 + 8), t.split()[3])
sheet.save('Shots/ui_icons.png')

# ---- logo: gold type over an eclipse
W, H = 1500, 660; im = Image.new('RGBA', (W, H)); y, x = grid(H, W); cx, cy, R = W / 2, 300, 168; r = np.hypot(x - cx, y - cy); a = np.arctan2(y - cy, x - cx); ray = (noise(4, 720, 6, 9)[1][((a + math.pi) / (2 * math.pi) * 719).astype(int)]); cor = ss(R * 1.75, R * .98, r) ** 2.2 * (.55 + .7 * ray) * ss(R * .93, R * 1.0, r)
A = np.zeros((H, W, 4)); A[..., 0] = 255; A[..., 1] = 205 + 40 * ss(R * 1.4, R, r); A[..., 2] = 150 + 90 * ss(R * 1.2, R, r); A[..., 3] = 235 * np.clip(cor, 0, 1); im.alpha_composite(Image.fromarray(A.astype('uint8'), 'RGBA')); D = np.zeros((H, W, 4)); D[..., :3] = (22, 14, 44); D[..., 3] = 225 * ss(R + 1, R - 1, r); im.alpha_composite(Image.fromarray(D.astype('uint8'), 'RGBA'))
def text(s, size, cy, track):
    f = ImageFont.truetype(FONT, size); ws = [f.getlength(c) + track for c in s]; X = (W - sum(ws) + track) / 2; m = Image.new('L', (W, H)); d = ImageDraw.Draw(m)
    for c, q in zip(s, ws): d.text((X, cy), c, font=f, fill=255, anchor='lm'); X += q
    sh = m.filter(ImageFilter.GaussianBlur(9)).point(lambda v: min(255, int(v * 1.7))); im.paste(Image.new('RGBA', (W, H), (14, 8, 34, 255)), (0, 0), sh) if False else im.alpha_composite(Image.merge('RGBA', (Image.new('L', (W, H), 14), Image.new('L', (W, H), 8), Image.new('L', (W, H), 34), sh)))
    t = np.clip((y - (cy - size * .45)) / (size * .9), 0, 1)[..., None]; g = np.array([255, 246, 220]) * (1 - t) + np.array([226, 160, 82]) * t; G = np.dstack([g, np.asarray(m, float)]); im.alpha_composite(Image.fromarray(G.astype('uint8'), 'RGBA'))
text('ECLIPSED', 176, 314, 16); text('BLOODLINES', 118, 466, 24); save(im, 'logo'); bg = Image.new('RGBA', (W, H), (38, 90, 96, 255)); bg.alpha_composite(im); bg.convert('RGB').save('Shots/ui_logo.png'); print('EB ui', len(os.listdir(OUT)))
