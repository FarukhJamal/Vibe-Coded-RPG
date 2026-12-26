# Phase 2, step 5 (plain Python): which part of the head is hair and which is skin, decided along the creases of the surface,
# and the colour of the high model with skin-coloured hair tips and hair-coloured smears on the skin filled in from clean neighbours.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ren_locks
import numpy as np, scipy.sparse as S; from scipy.spatial import cKDTree; from scipy.sparse.linalg import cg
W = 'Work/Ren/'; z = np.load(W + 'head_clean.npz'); P, F = z['P'].astype('f8'), z['F']; q = np.load(W + 'head_colour.npz'); C, N, D = q['C'].astype('f8'), q['N'].astype('f8'), q['D']; l = np.load(W + 'low_tris.npz'); n = len(P)
sk = (C[:, 0] > .40) & (C[:, 0] - C[:, 2] > .10); lum = C @ [.3, .59, .11]
def close_to(part, r, dot):
    T = l['v'][l['t'][part]]; g = np.random.default_rng(1); w = g.dirichlet((1, 1, 1), (len(T), 40)); X = np.einsum('nkc,ncd->nkd', w, T).reshape(-1, 3); fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-20; d, i = cKDTree(X).query(P); return (d < r) & ((np.repeat(fn, 40, 0)[i] * N).sum(1) > dot)
near = close_to(l['p'] == 1, .0019, .2) | (np.abs(P[:, 0]) < .031) & (P[:, 1] < -.04) & (np.abs(P[:, 2] - .8705) < .0045) & close_to(l['p'] == 1, .006, .2)
e = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); dP = P[e[:, 1]] - P[e[:, 0]]; L = np.linalg.norm(dP, axis=1); hollow = np.maximum(0, -((N[e[:, 1]] - N[e[:, 0]]) * dP).sum(1) / L)
def lap(w): A = S.coo_matrix((w, (e[:, 0], e[:, 1])), (n, n)); A = (A + A.T).tocsr(); return S.diags(np.asarray(A.sum(1)).ravel()) - A
def spread(K, known, val):
    "values between known points, as smooth as the weights allow"
    u = ~known; A = K[u][:, u] + S.identity(int(u.sum())) * 1e-9; B = -K[u][:, known] @ val[known]; out = val.copy(); M = S.diags(1 / A.diagonal()); B = B.reshape(len(B), -1); r = np.zeros_like(B)
    for k in range(B.shape[1]): r[:, k], info = cg(A, B[:, k], rtol=1e-5, maxiter=3000, M=M)
    out[u] = r.reshape(out[u].shape); return out
ax = np.abs(P[:, 0]); ear = (ax > .0325) & (((P[:, 1] + .006) / .0105) ** 2 + ((P[:, 2] - .8685) / .0185) ** 2 < 1); around = (ax > .027) & (P[:, 1] > -.022) & (P[:, 1] < .012) & (P[:, 2] > .843) & (P[:, 2] < .892)
centre = near & (ax < .023) & (P[:, 2] < .897); side = near & ~centre & (P[:, 2] < .897) & (sk | (P[:, 2] > .868)) & (D > .012)
skin0 = centre | side | sk & ear | sk & (D > .03) & (P[:, 2] < .842) & (np.hypot(P[:, 0], P[:, 1] + .005) < .036) & (P[:, 1] > -.03) | (P[:, 2] < .826) & sk & (D > .02)
lock = (P[:, 0] < -.029) & (P[:, 1] > -.0062) & (P[:, 1] < .004) & (P[:, 2] < .857) & (P[:, 2] > .838) & (D < .012); skin0 &= ~lock
top_ = around & (P[:, 2] > .8828); skin0 &= ~top_
hair0 = ~skin0 & ((~sk & (lum < .42) & ~around & ((P[:, 2] > .84) | (D < .02))) | (D < .010) & ~ear & ~around | around & ~ear & (D < .006) | lock | top_ | around & ~ear & ~sk & (lum < .36) & (P[:, 1] > .001) & (P[:, 2] < .888))
hp, sp = ren_locks.mask(P, ren_locks.HAIR, N=N), ren_locks.mask(P, ren_locks.SKIN, N=N); sp &= ~hp; band = ren_locks.mask(P, ren_locks.HAIR, 1.1, N=N) & ~hp & ~sp      # drawn outlines come first; the narrow band between them is left to the creases
skin0 = (skin0 & ~hp & ~band) | sp; hair0 = (hair0 & ~sp & ~band) | hp; print('drawn hair', hp.sum(), 'skin', sp.sum(), 'left to the creases', band.sum())
print('seeds skin', skin0.sum(), 'hair', hair0.sum(), 'open', (~skin0 & ~hair0).sum())
v = np.where(skin0, 1., 0.); v = spread(lap(np.exp(-hollow * 40) + 1e-5), skin0 | hair0, v); skin = v > .5
from scipy.sparse.csgraph import connected_components
for val in (True, False):      # no specks
    m = (skin[e[:, 0]] == val) & (skin[e[:, 1]] == val); k, lab = connected_components(S.coo_matrix((np.ones(m.sum()), (e[m, 0], e[m, 1])), (n, n)), False); c = np.bincount(lab); skin[(c[lab] < 900) & (skin == val)] = not val
A = S.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)); A = (A + A.T).tocsr(); dg = np.asarray(A.sum(1)).ravel(); sm = skin.astype('f8')
for _ in range(10): sm = .5 * sm + .5 * (A @ sm) / dg      # a calm border
skin = sm > .5; print('skin points', skin.sum())
K = lap(1 / np.maximum(L, 1e-5) * 1e-4)
ref = np.median(C[~skin & ~sk], 0); rl = ref @ [.3, .59, .11]; print('hair colour', (ref * 255).round()); bad = ~skin & (sk | (C[:, 0] - C[:, 2] > .02) | (lum < rl * .74) | (lum > rl * 1.45))
def rings(m, k): A = abs(K); return (S.linalg.matrix_power(S.identity(n) + 0 * A, 1) @ m if False else _r(m, k))
def _r(m, k):
    for _ in range(k): m = m.copy(); h = m[e[:, 0]] | m[e[:, 1]]; m[e[h].ravel()] = True
    return m
tie = (C[:, 0] > .28) & (C[:, 0] - C[:, 1] > .13) & (C[:, 1] - C[:, 2] < .12) & (P[:, 2] > .925) & (P[:, 1] > .0)      # the red band that holds the ponytail keeps its own colour
for _ in range(2): tie = _r(tie, 3)
for _ in range(2): tie = ~_r(~tie, 3)
k, lab = connected_components(S.coo_matrix((np.ones(len(e)) * (tie[e[:, 0]] & tie[e[:, 1]]), (e[:, 0], e[:, 1])), (n, n)).tocsr().astype(bool), False); cn = np.bincount(lab[tie]); tie &= lab == cn.argmax(); print('hair tie points', tie.sum(), 'colour', (np.median(C[tie], 0) * 255).round(), P[tie].min(0).round(3), P[tie].max(0).round(3))
tbad = tie & ((C[:, 0] - C[:, 1] < .12) | _r(~tie, 3)); TC = spread(K, tie & ~tbad, C); hb = _r(bad | tie, 3) & ~skin; seam = _r(~skin, 3) & _r(skin, 3); hb |= seam & ~skin; C2 = spread(K, ~skin & ~hb, C); H = np.where(skin[:, None], 0, C2)
sref = np.median(C[skin & sk & (lum > .5)], 0); print('skin colour', (sref * 255).round()); sbad = skin & (~sk | (lum < .50) | (C[:, 0] - C[:, 2] < .16)); front = near & (P[:, 1] < -.03)
box = lambda x0, x1, z0, z1: front & (ax >= x0) & (ax <= x1) & (P[:, 2] >= z0) & (P[:, 2] <= z1)
feat = box(0, .036, .8655, .8855) | box(0, .013, .8325, .841) | box(0, .008, .8425, .8495)      # eyes and brows, lips, nostrils: painted anew afterwards
sb = (_r(sbad, 5) | feat | seam) & skin
C3 = spread(K, skin & ~sb, C)
# even out what is left of the brush marks: average along the surface, skin only
A = S.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)); A = (A + A.T).tocsr(); m = skin.astype('f8'); C4 = C3 * m[:, None]
for _ in range(60): C4 = (A @ (C4 * m[:, None]) + C4) / ((A @ m) + 1)[:, None] * m[:, None]
med = np.median(C4[skin], 0); C4 = np.where(skin[:, None], C4 * .35 + med * .65, 0)      # one calm skin tone: the light and shade painted into the original stay only as a hint
SK = spread(K, _r(~skin, 0) == False, C4); HA = spread(K, ~skin, H)      # both colours continued under each other, so that the border can be drawn sharp in the texture
sm = skin.astype('f8')
for _ in range(16): sm = .5 * sm + .5 * (A @ sm) / dg
u = dP / L[:, None]; bend = ((N[e[:, 1]] - N[e[:, 0]]) * u).sum(1) / L; cav = np.zeros(n); np.add.at(cav, e[:, 0], bend); np.add.at(cav, e[:, 1], bend); cav /= dg      # hollows between the locks a little darker, ridges a little lighter
for _ in range(30): cav = (cav + A @ cav) / (dg + 1)
HA = HA * (1 + np.clip(cav / 200, -.20, .14))[:, None]; tm_ = tie.astype('f8')
for _ in range(8): tm_ = .5 * tm_ + .5 * (A @ tm_) / dg
HA = np.where(tm_[:, None] > .5, TC, HA); SN = N.copy()
for _ in range(7): SN = SN + A @ SN; SN /= np.linalg.norm(SN, axis=1)[:, None]
out = np.where(sm[:, None] > .5, SK, HA); np.save(W + 'vc.npy', np.clip(out, 0, 1)); print('bend', np.quantile(cav, [.02, .1, .5, .9, .98]).round())
np.savez(W + 'head_paint.npz', skin=skin, sm=sm.astype('f4'), SK=np.clip(SK, 0, 1).astype('f4'), HA=np.clip(HA, 0, 1).astype('f4'), N=SN.astype('f4')); print('filled hair', hb.sum(), 'skin', sb.sum())
