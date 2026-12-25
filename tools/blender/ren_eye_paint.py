# Phase 3, step 1 (plain Python): iris, pupil, sclera, lid shade and the highlight sheet of the clear layer. Eye sheet: straight-on view of the ball, 80 degrees to each side of the pupil.
import numpy as np, os
from PIL import Image; from scipy import ndimage as I
N = 2048; OUT = 'Work/Ren/phase3/'; os.makedirs(OUT, exist_ok=True); TH = np.radians(80); IR = np.arcsin(.0039 / .0132); PU = IR * .36; g = np.random.default_rng(11)
y, x = np.mgrid[0:N, 0:N]; u = (x + .5) / N * 2 - 1; v = 1 - (y + .5) / N * 2; r = np.hypot(u, v); th = r * TH; a = np.arctan2(v, u); q = np.clip(th / IR, 0, 3)      # 1 = edge of the iris
ss = lambda a, b, t: (lambda k: k * k * (3 - 2 * k))(np.clip((t - a) / (b - a), 0, 1)); mix = lambda A, B, t: A * (1 - t[..., None]) + np.asarray(B) * t[..., None]
# fibres of the iris: noise in angle that runs from the pupil outward and bends a little
def fibre(n, seed, sharp, bend):
    h = np.random.default_rng(seed); t = np.linspace(0, 1, 256); z = I.gaussian_filter(h.normal(size=(256, n)), (14, sharp), mode=('nearest', 'wrap')); z /= z.std(); aa = ((a + bend * np.sin(a * 3 + 1) * (q - .5)) / (2 * np.pi) % 1) * n; return I.map_coordinates(z, [np.clip((q - .3) / .7, 0, 1) * 255, aa], order=1, mode='wrap')
f1, f2, f3 = fibre(420, 1, 1.1, .05), fibre(150, 2, 1.0, .09), fibre(46, 3, 1.0, .12)
D, M, G, Y = (.20, .085, .035), (.50, .235, .055), (.80, .455, .095), (.985, .735, .27)
t = ss(.34, .62, q); c = mix(np.full((N, N, 3), 1.) * np.array(D), M, t); low = .5 - .5 * np.clip(v / np.sin(IR) * TH, -1, 1)      # brighter toward the bottom, like the light that falls through the eye
c = mix(c, G, np.clip(ss(.42, .75, q) * (.30 + .95 * low) * (.80 + .22 * f3), 0, 1)); c = mix(c, Y, np.clip(ss(.45, .72, q) * (1 - ss(.74, .96, q)) * low ** 1.5 * (.60 + .33 * f2 + .20 * f1), 0, 1)); c *= (1 + .10 * f1 + .09 * f2)[..., None]
crown = np.exp(-((q - .50 - .025 * f2) / .055) ** 2); c = mix(c, (.93, .60, .20), np.clip(crown * (.18 + .42 * low), 0, 1)); c = mix(c, D, ss(.80, 1.0, q) * .86); c *= (1 - .52 * ss(.10, 1, v / np.sin(IR) * TH * .5 + .5) * ss(.34, .5, q))[..., None]
c = mix(c, (.035, .022, .026), 1 - ss(PU / IR - .035, PU / IR + .035, q + .008 * f2))
# sclera: warm white, softer and pinker toward the corners, a few faint veins
s = np.full((N, N, 3), 1.) * np.array((.925, .895, .880)); n1 = I.gaussian_filter(g.normal(size=(N, N)), 60, mode='wrap'); s *= (1 + n1 / n1.std() * .008)[..., None]; s = mix(s, (.86, .70, .66), ss(.58, 1.0, np.abs(u) * TH / np.radians(62)) * .75); c = mix(c, s, ss(.965, 1.05, q)); c = mix(c, (.26, .15, .13), np.exp(-((q - 1.0) / .055) ** 2) * .55)
# shade of the upper lid on the ball. The lid edge in this view (his left eye; the right one is the mirror image)
UP = np.array([(10.0, 868.7), (11.6, 870.6), (12.4, 871.3), (13.5, 871.9), (14.7, 872.5), (16.1, 872.9), (17.4, 873.2), (18.7, 873.4), (20.1, 873.6), (21.7, 873.7), (23.1, 873.7), (24.4, 873.7), (25.7, 873.6), (27.0, 873.3), (28.3, 873.0)]); LO = np.array([(10.0, 868.7), (11.7, 868.0), (13.5, 867.7), (16.4, 867.4), (19.6, 867.4), (21.1, 867.6), (22.9, 868.1), (24.5, 868.8), (25.9, 869.8), (27.3, 871.4), (28.3, 873.0)])
yaw = np.arcsin(.0010 / .0132); dx, dz, dy = np.sin(th) * np.cos(a), np.sin(th) * np.sin(a), np.cos(th); X = 16.8 + 13.2 * (dx * np.cos(yaw) + dy * np.sin(yaw)); Z = 870.6 + 13.2 * dz
du = np.interp(X, UP[:, 0], UP[:, 1]) - Z; dl = Z - np.interp(X, LO[:, 0], LO[:, 1]); sh = 1 - .50 * (1 - ss(-.1, 2.1, du)) - .16 * (1 - ss(-.1, .9, dl)); sh = np.clip(sh, .3, 1); c = c * (sh[..., None] ** np.array([.82, 1.0, 1.02]))
c = mix(c, (.80, .47, .42), (1 - ss(.2, 1.9, X - 10.0)) * .8); np.clip(c, 0, 1, out=c)
sv = lambda n, z: Image.fromarray((np.clip(z, 0, 1) * 255 + .5).astype('u1')).save(OUT + n); sv('Ren_Eye_BaseColor.png', c)
hgt = I.gaussian_filter((f1 * .5 + f2 * .7) * ss(.4, .55, q) * (1 - ss(.85, 1, q)), 1.2); gy, gx = np.gradient(hgt); nv = np.stack([-gx * 1.6, gy * 1.6, np.ones_like(gx)], -1); nv /= np.linalg.norm(nv, axis=-1, keepdims=True); sv('Ren_Eye_Normal.png', nv * .5 + .5); sv('Ren_Eye_Roughness.png', .38 + .22 * (q < 1))
# clear layer: one soft window light up and to the side, a small one opposite; the rest is only shine
def spot(cx, cz, rx, rz, rot, soft): X_, Z_ = q * np.cos(a) - cx, q * np.sin(a) - cz; k, w = np.cos(rot), np.sin(rot); d = np.hypot((X_ * k + Z_ * w) / rx, (-X_ * w + Z_ * k) / rz); return 1 - ss(1 - soft, 1 + soft, d)
al = np.clip(.88 * spot(-.24, .30, .20, .15, .3, .35) + .30 * spot(.34, -.42, .17, .08, .75, .7), 0, 1); Image.fromarray((np.dstack([np.ones((N, N, 3)) * np.array((1, .985, .96)), al]) * 255 + .5).astype('u1'), 'RGBA').resize((1024, 1024), 3).save(OUT + 'Ren_Cornea_BaseColor.png')
Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')).crop((N // 2 - 700, N // 2 - 420, N // 2 + 700, N // 2 + 420)).save('Work/Ren/renders/g.jpg', quality=93); print('eye sheet done')
