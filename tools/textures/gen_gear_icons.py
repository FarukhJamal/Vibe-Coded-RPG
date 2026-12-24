"""White silhouettes for the equipment slots and the weapon families that had none. Drawn, not sampled."""
import math, os
from PIL import Image, ImageDraw
O = os.path.join(os.path.dirname(__file__), '../../EclipsedBloodlines/Assets/Resources/UI'); N = 512; W = (255, 255, 255, 255)
def new(): im = Image.new('RGBA', (N, N), (255, 255, 255, 0)); return im, ImageDraw.Draw(im)
def save(im, n): im.resize((128, 128), Image.LANCZOS).save(f'{O}/i_{n}.png')
def rot(pts, a, c=(256, 256)): s, k = math.sin(a), math.cos(a); return [(c[0] + x * k - y * s, c[1] + x * s + y * k) for x, y in pts]
A = math.radians(40)
def blade(d, pts): d.polygon(rot(pts, A), fill=W)
im, d = new(); blade(d, [(-13, 110), (13, 110), (20, -60), (8, -190), (-14, -225), (-10, -100)]); blade(d, [(-46, 104), (46, 104), (46, 122), (-46, 122)]); blade(d, [(-12, 128), (12, 128), (12, 235), (-12, 235)]); save(im, 'nodachi')
im, d = new(); blade(d, [(-40, 90), (40, 90), (44, -150), (0, -225), (-44, -150)]); blade(d, [(-84, 92), (84, 92), (70, 122), (-70, 122)]); blade(d, [(-13, 126), (13, 126), (13, 205), (-13, 205)]); d.ellipse([*rot([(0, 218)], A)[0], *rot([(0, 218)], A)[0]], fill=W); p = rot([(0, 216)], A)[0]; d.ellipse([p[0] - 22, p[1] - 22, p[0] + 22, p[1] + 22], fill=W); d.line(rot([(0, 70), (0, -140)], A), fill=(255, 255, 255, 90), width=12); save(im, 'greatsword')
im, d = new(); blade(d, [(-8, 240), (8, 240), (8, -110), (-8, -110)]); blade(d, [(0, -240), (28, -150), (14, -108), (-14, -108), (-28, -150)]); blade(d, [(-26, -100), (26, -100), (20, -80), (-20, -80)]); blade(d, [(12, -78), (44, -20), (22, -30), (8, 0)]); save(im, 'spear')
im, d = new(); blade(d, [(-9, 240), (9, 240), (9, -60), (-9, -60)]); blade(d, [(-14, -60), (18, -60), (46, -110), (50, -170), (14, -240), (16, -160), (-14, -110)]); blade(d, [(-30, -58), (34, -58), (26, -36), (-22, -36)]); blade(d, [(-14, -80), (-50, -100), (-44, -74), (-14, -58)]); save(im, 'glaive')
im, d = new(); blade(d, [(-13, 230), (13, 230), (13, -90), (-13, -90)]); blade(d, [(-104, -210), (104, -210), (116, -150), (104, -90), (-104, -90), (-116, -150)]); blade(d, [(-122, -196), (-106, -196), (-106, -104), (-122, -104)]); save(im, 'maul')
im, d = new()
for i in range(7):
    a0, a1 = math.radians(200 + i * 20), math.radians(200 + i * 20 + 17); c = (256, 400); d.polygon([(c[0] + math.cos(a) * r, c[1] + math.sin(a) * r) for a, r in ((a0, 90), (a0, 290), ((a0 + a1) / 2, 304), (a1, 290), (a1, 90))], fill=W); m = (a0 + a1) / 2; d.line([(c[0], c[1]), (c[0] + math.cos(m) * 100, c[1] + math.sin(m) * 100)], fill=W, width=9)
d.ellipse([236, 380, 276, 420], fill=W); save(im, 'fan')
im, d = new()
for sg in (-1, 1):
    out = [(256 + sg * (30 + 150 * math.sin(math.radians(a))), 236 - 150 * math.cos(math.radians(a))) for a in range(-10, 150, 8)]; inn = [(256 + sg * (30 + 118 * math.sin(math.radians(a))), 222 - 118 * math.cos(math.radians(a))) for a in range(140, -12, -8)]; d.polygon(out + inn, fill=W); e = out[-1]; d.line([e, (256 + sg * 40, 460)], fill=W, width=22)
save(im, 'sickles')
im, d = new(); d.polygon([(110, 110), (230, 80), (300, 200), (330, 330), (250, 380), (170, 300)], fill=W); d.polygon([(258, 392), (338, 342), (400, 392), (392, 440), (330, 452), (276, 430)], fill=W); d.line([(150, 190), (276, 150)], fill=(0, 0, 0, 0), width=12); d.line([(196, 270), (312, 224)], fill=(0, 0, 0, 0), width=12); save(im, 'arms')
im, d = new(); d.polygon([(120, 80), (392, 80), (400, 140), (376, 440), (290, 440), (262, 210), (250, 210), (222, 440), (136, 440), (112, 140)], fill=W); d.line([(114, 140), (398, 140)], fill=(0, 0, 0, 0), width=12); d.line([(130, 330), (232, 330)], fill=(0, 0, 0, 0), width=10); d.line([(280, 330), (382, 330)], fill=(0, 0, 0, 0), width=10); save(im, 'legs')
im, d = new(); d.polygon([(150, 70), (290, 70), (284, 270), (330, 320), (420, 350), (436, 410), (150, 410)], fill=W); d.rectangle([140, 422, 440, 446], fill=W); d.line([(150, 130), (288, 130)], fill=(0, 0, 0, 0), width=12); d.line([(150, 280), (286, 280)], fill=(0, 0, 0, 0), width=10); save(im, 'feet')
print('icons ok')
