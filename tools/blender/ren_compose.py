# Phase 2, step 7 (plain Python): finished texture sheets from the raw copies.
# The face takes brows, lids, lips, nostrils and skin tone from the owner's own head reference, projected from the front and lined up with the model's lids, lips and brows.
import numpy as np, sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ren_locks
from PIL import Image, ImageDraw; from scipy import ndimage as I; from scipy.interpolate import RBFInterpolator
W = 'Work/Ren/'; RAW = W + 'phase2/raw/'; OUT = W + 'phase2/'; R = 4096
L = lambda n: np.load(RAW + n + '.npy')[::-1, :, :3].astype('f4')
def fill(a, ok):
    i = I.distance_transform_edt(~ok, return_distances=False, return_indices=True); return a[i[0], i[1]]
def save(n, a): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(OUT + n + '.png', compress_level=4); print(n)
lin2s = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-9, None) ** (1 / 2.4) - .055)
# ---- the reference: one clean, symmetrical front view of the face without hair in front of it
ref = np.asarray(Image.open('Incoming/Ren/Ren_Head_With_Hair.png').convert('RGB')).astype('f4') / 255; H, Wd = ref.shape[:2]; AX = 616.7
S3 = 2650 / 2576 / 3; pt = lambda *q: [(400 + x * S3, 600 + y * S3) for x, y in q]
m = Image.new('L', (Wd, H), 0); d = ImageDraw.Draw(m)
for q in (pt((272, -700), (272, 0), (292, 250), (312, 345), (322, 372), (334, 345), (350, 250), (385, 150), (470, -10), (560, -700)),      # lock over his right brow
          pt((-600, -700), (560, -700), (300, -60), (215, 60), (130, 160), (85, 245), (62, 262), (66, 420), (74, 560), (120, 690), (186, 780), (100, 720), (75, 760), (105, 960), (160, 1105), (60, 1000), (-600, 1400)),
          pt((1080, -700), (1100, 0), (1140, 130), (1158, 300), (1168, 392), (1186, 330), (1206, 200), (1206, 460), (1188, 620), (1092, 772), (1200, 700), (1200, 830), (1160, 960), (1090, 1112), (1200, 1040), (1900, 1400), (1900, -700))): d.polygon(q, fill=255)
hair = I.binary_dilation(np.asarray(m) > 0, iterations=9)
xx = np.arange(Wd); mir = np.stack([I.map_coordinates(ref[..., c], np.meshgrid(np.arange(H), 2 * AX - xx, indexing='ij'), order=1, mode='nearest') for c in range(3)], -1); mh = I.map_coordinates(hair.astype('f4'), np.meshgrid(np.arange(H), 2 * AX - xx, indexing='ij'), order=1, mode='nearest') > .02
a = I.gaussian_filter((~hair).astype('f4'), 2.5) * ~hair; b = I.gaussian_filter((~mh).astype('f4'), 2.5) * ~mh; wa = np.where(a > .999, 1, a); wb = (1 - wa) * b; tot = wa + wb; face = (ref * wa[..., None] + mir * wb[..., None]) / np.maximum(tot, 1e-3)[..., None]; good = tot > .5
face = fill(face, good); known = I.gaussian_filter(I.binary_erosion(good, iterations=6).astype('f4'), 6)
lum = face @ np.array([.3, .59, .11], 'f4'); skinpx = good & (lum > .55) & (face[..., 0] - face[..., 2] > .13); base = np.median(face[600:1060, 440:800][skinpx[600:1060, 440:800]], 0); print('reference skin', (base * 255).round())
k = skinpx.astype('f4'); low = np.stack([I.gaussian_filter(face[..., c] * k, 38) for c in range(3)], -1) / np.maximum(I.gaussian_filter(k, 38), 1e-3)[..., None]; tone = np.clip(face * (base / np.maximum(low, .05)) ** .62, 0, 1)      # the light painted into the picture is mostly taken out
Image.fromarray((np.clip(tone, 0, 1) * 255).astype('u1')[560:1100, 400:840]).save(W + 'renders/wip/ref_sym.png')
# ---- model (x, z) to picture (px), lined up at the lids, lips and nostrils
g = lambda x, z: (AX + x / .1614e-3, 750 + (.8706 - z) / .151e-3); P0, P1 = [], []
def tie(x, z, px, py):
    for s in (1, -1): P0.append(g(s * x, z)); P1.append((AX + s * (px - AX), py))
for x, z, px, py in ((10.0, 868.7, 675.5, 768.5), (13.6, 872.0, 694, 750), (16.5, 873.0, 709, 741.5), (22.5, 873.75, 738, 737.5), (28.3, 873.0, 791, 742), (14.0, 867.6, 698, 770.5), (19.5, 867.45, 727, 771), (24.0, 868.5, 757, 767), (26.6, 870.4, 778, 757)): tie(x * 1e-3, z * 1e-3, px, py)
for x, z, px, py in ((0, 837.7, AX, 970.5), (5, 837.4, 648, 970), (10.8, 836.8, 691, 974.5), (0, 840.0, AX, 957), (3, 840.0, 634, 954.5), (0, 833.3, AX, 998), (6, 834.2, 655, 992), (3.6, 847.6, 641.5, 902.5), (0, 844.5, AX, 915)): tie(x * 1e-3, z * 1e-3, px, py)
for x, z in ((0, .92), (.03, .92), (.036, .87), (.033, .845), (.0, .805), (.025, .81), (0, .885), (0, .865), (.012, .885), (.028, .889), (.018, .857), (.02, .84)): q = g(x, z); tie(x, z, *q)
P0, P1 = np.array(P0), np.array(P1); u_, ix = np.unique(P0.round(3), axis=0, return_index=True); rbf = RBFInterpolator(P0[ix], (P1 - P0)[ix], kernel='thin_plate_spline', smoothing=.5)
# ---- colour of the head: every texel asks the nearest point of the high model that faces the same way.
# (Rays, as used for the normals, met a lock hanging just above the skin first and left its colour on the skin.)
from scipy.spatial import cKDTree
_z, _q = np.load(W + 'head_clean.npz'), np.load(W + 'head_paint.npz'); HP, HN = _z['P'].astype('f8'), np.load(W + 'head_colour.npz')['N'].astype('f4'); HT = cKDTree(HP)
def ask(nm, cov):
    ps, on = L(nm + '_pos')[cov], L(nm + '_ons')[cov]; on /= np.linalg.norm(on, axis=1)[:, None] + 1e-9; out = [np.zeros((*cov.shape, 3), 'f4'), np.zeros((*cov.shape, 3), 'f4'), np.zeros(cov.shape, 'f4')]; res = [np.zeros((len(ps), 3), 'f4'), np.zeros((len(ps), 3), 'f4'), np.zeros(len(ps), 'f4')]
    for a in range(0, len(ps), 400000):
        b = slice(a, a + 400000); d, i = HT.query(ps[b], k=14, workers=-1); dot = np.einsum('nkc,nc->nk', HN[i], on[b]); f = np.clip((dot - .15) / .35, 0, 1); d2 = np.where(f > 0, d, 9.); m = d2.min(1); none = m > 8; f[none] = 1; m[none] = d[none, 0]; w = f * np.exp(-(d ** 2 - (m ** 2)[:, None]) / (2 * .00038 ** 2)); w = np.clip(w, 0, 1); w /= w.sum(1)[:, None] + 1e-12
        res[0][b] = np.einsum('nk,nkc->nc', w, _q['SK'][i]); res[1][b] = np.einsum('nk,nkc->nc', w, _q['HA'][i]); res[2][b] = (w * _q['sm'][i]).sum(1)
    ed = ren_locks.edge(ps, on, HP); res[2] = np.where(ed >= 0, .5 + (ed - .5) / 9, res[2])      # the drawn outlines give a clean edge
    for o_, r_ in zip(out, res): o_[cov] = r_
    out[2] = out[2] * .5 + .5; wrong = cov & (np.abs(out[2] - L(nm + '_skin')[..., 0]) > .12); print(nm, 'texels that had met another surface', int(wrong.sum()), 'of', int(cov.sum())); return (*out, I.binary_dilation(wrong, iterations=6))
# ---- face
pos = L('face_pos'); cov = L('face_cov')[..., 0] > .5; nr = L('face_nrm'); col, hac, sk, wrong = ask('face', cov); ok = cov; hit = cov & (sk > .72) & ~wrong
gy, gx = np.mgrid[380:1240:8, 380:860:8]; dd = rbf(np.c_[gx.ravel(), gy.ravel()].astype('f8')).reshape(*gx.shape, 2)
gain = base / np.array([217, 181, 158], 'f4') * 255; print('skin tone change', gain.round(3))
def paint(pos, ons, clean):
    "the reference laid on from the front, faded out where the skin turns away or a lock covers the picture"
    X, Y = g(pos[..., 0], pos[..., 2]); cy, cx = (Y - 380) / 8, (X - 380) / 8; X = X + I.map_coordinates(dd[..., 0], [cy, cx], order=1, mode='nearest'); Y = Y + I.map_coordinates(dd[..., 1], [cy, cx], order=1, mode='nearest')
    pr = np.stack([I.map_coordinates(tone[..., c], [Y, X], order=1, mode='nearest') for c in range(3)], -1); kn = I.map_coordinates(known, [Y, X], order=1, mode='nearest'); ax = np.abs(pos[..., 0]); front = np.clip((-ons[..., 1] - .42) / .3, 0, 1); front = front * front * (3 - 2 * front)
    edge = np.clip((.0315 - ax) / .005, 0, 1) * np.clip((.899 - pos[..., 2]) / .012, 0, 1) * np.clip((pos[..., 2] - .8165) / .006, 0, 1) * np.clip((-.030 - pos[..., 1]) / .006, 0, 1); feat = np.clip(1 - np.hypot((ax - .019) / .0135, (pos[..., 2] - .8765) / .0125), 0, 1) * 4
    base_ = np.clip((.0095 - ax) / .002, 0, 1) * np.clip(1.6 - np.abs(pos[..., 2] - .8468) / .0032, 0, 1); front = np.maximum(front, base_)      # the underside of the nose
    w = np.clip(np.maximum(front, np.minimum(feat, 1) * np.clip((-ons[..., 1] - .1) / .2, 0, 1)) * edge * kn, 0, 1)[..., None]; return clean * (1 - w) + pr * w
clean = np.clip(fill(col, ok) * gain, 0, 1); ax = np.abs(pos[..., 0]); hs = I.gaussian_filter(np.clip((.75 - fill(sk, ok)) * 18 + .5, 0, 1) * (ax > .0245), 1.5)[..., None]; c = paint(pos, L('face_ons'), clean)
kind = L('face_in')      # red: lid edge and socket, green: mouth pocket
wet = np.clip(kind[..., 0], 0, 1)[..., None]; up = (pos[..., 2] > .8697 + (ax - .010) * .16)[..., None]; c = c * (1 - wet) + np.where(up, np.array([.17, .11, .12]), np.array([.80, .53, .47])) * wet
no = np.clip(kind[..., 2] * 1.1, 0, 1)[..., None]; c = c * (1 - no * .8) + np.array([.36, .17, .13]) * no * .8; mo = np.clip(kind[..., 1], 0, 1)[..., None]; c = c * (1 - mo) + np.array([.30, .12, .12]) * mo; c = c * (1 - hs) + fill(hac, ok) * hs; c = fill(c, cov); save('Ren_Face_BaseColor', c)
lips = np.clip(1.25 - np.hypot(pos[..., 0] / .0098, (pos[..., 2] - .8367) / .0034), 0, 1); save('Ren_Face_Roughness', fill(.56 - .16 * np.minimum(lips * 3, 1) - .25 * wet[..., 0], cov))
def normals(n, bad, soft=0):
    v = n * 2 - 1; v[bad] = (0, 0, 1); return v
hit &= ~I.binary_dilation(cov & ~hit, iterations=34); v = normals(nr, ~hit | (nr[..., 2] < .72)); calm = np.clip(1.5 - np.hypot((ax - .019) / .0125, (pos[..., 2] - .8707) / .0062), 0, 1) + np.clip(1.6 - np.hypot(ax / .0125, (pos[..., 2] - .837) / .0045), 0, 1) + wet[..., 0] + mo[..., 0]; calm = np.clip(calm * 2, 0, 1)[..., None]; v = v * (1 - calm) + np.array([0, 0, 1.]) * calm
v = np.stack([I.gaussian_filter(v[..., i], 7) for i in range(3)], -1); v /= np.linalg.norm(v, axis=-1, keepdims=True); save('Ren_Face_Normal', fill(v, cov) * .5 + .5); save('Ren_Face_AO', fill(.35 + .65 * L('face_ao')[..., 0], cov))
# ---- hair, ears, neck
cov = L('hair_cov')[..., 0] > .5; nr = L('hair_nrm'); sc, hc, sk, wrong = ask('hair', cov); ok = cov; s = np.clip((fill(sk, ok) * 2 - 1.5) * 9 + .5, 0, 1)[..., None]; hp = fill(L('hair_pos'), cov); s = np.maximum(s, ((hp[..., 2] < .8235) & (hp[..., 1] < -.012) & (np.abs(hp[..., 0]) < .0205))[..., None]); c = fill(hc, ok) * (1 - s) + paint(fill(L('hair_pos'), cov), fill(L('hair_ons'), cov), np.clip(fill(sc, ok) * gain, 0, 1)) * s; save('Ren_Hair_BaseColor', c); save('Ren_Hair_Roughness', .60 - .03 * s[..., 0])
v = normals(nr, ~ok | wrong | (nr[..., 2] < .74) | (hp[..., 2] < .8165) & (hp[..., 1] < -.012)); save('Ren_Hair_Normal', fill(v / np.linalg.norm(v, axis=-1, keepdims=True), cov) * .5 + .5); save('Ren_Hair_AO', fill(.3 + .7 * L('hair_ao')[..., 0], cov))
# ---- body
cov = L('body_cov')[..., 0] > .5; c = fill(L('body_col'), cov); c = lin2s(c) if os.environ.get('LIN', '1') == '1' else c; 
# skin of the body: the same tone as the face. The throat below the joint had smears of collar colour
bp = fill(L('body_pos'), cov); C3 = c; lu = c @ np.array([.3, .59, .11]); skin = np.clip((c[..., 0] - c[..., 2] - .16) / .06, 0, 1) * np.clip((lu - .42) / .1, 0, 1); z_ = bp[..., 2]; limb = (z_ > .78) | (np.abs(bp[..., 0]) > .20) & (z_ < .56) | (z_ < .075); cream = (c[..., 0] - c[..., 2]) / np.maximum(c[..., 0], .01) < .20
skin = I.gaussian_filter(np.where(limb & ~cream, skin, 0), 2); thr = (z_ > .775) & (np.abs(bp[..., 0]) < (z_ - .787) * .66) & (bp[..., 1] < -.018) & (bp[..., 1] > -.052) & (lu > .24); print('throat texels', int((thr & cov).sum()), 'skin texels', int(((skin > .5) & cov).sum()), 'mean', (c[(skin > .5) & cov].mean(0) * 255).round())
q = c[(skin > .8) & cov & (z_ < .56)]; sg = base * .97 / np.median(q, 0); print('hand and foot tone change', sg.round(3)); c = c * (1 - skin[..., None]) + np.clip(c * sg, 0, 1) * skin[..., None]; t_ = I.gaussian_filter((thr & cov).astype('f4'), 1.5)[..., None]; c = c * (1 - t_) + base * .97 * t_; save('Ren_Body_BaseColor', c)
v = L('body_nrm') * 2 - 1; v = np.where(v[..., 2:] < 0, -v, v); v = v * (1 - t_) + np.array([0, 0, 1.]) * t_; save('Ren_Body_Normal', fill(v, cov) * .5 + .5)
for n, q in (('Roughness', 'rgh'), ('Metallic', 'met')): save('Ren_Body_' + n, fill(L('body_' + q)[..., 0], cov))
save('Ren_Body_AO', fill(.3 + .7 * L('body_ao')[..., 0], cov))
