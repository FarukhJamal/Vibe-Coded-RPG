# Locks of hair that lie flat on the cheeks. In the high model their tips are painted in skin colour and run into the cheek, so neither colour nor
# distance tells them apart: their outlines are drawn here along the creases of the surface, seen from fixed directions.
# Units: mm. A view is the angle from the front toward the side of the face; r runs to the right in that view, z is the height.
import numpy as np
# (side, angle, outline)
HAIR = [(1, 45, [(-12.3, 843.9), (-11.6, 847), (-10, 850.6), (-8.6, 853.5), (-7.6, 857), (-7, 862), (2, 862), (1.5, 858.5), (-.5, 855.6), (-2.6, 852.6), (-6.5, 848.8), (-10.2, 845.9)]),
        (1, 20, [(17.9, 847), (16.9, 843), (15.6, 838), (14.8, 832), (14.7, 826), (15.2, 822.2), (15.7, 822.2), (15.9, 826), (16.6, 830), (17.6, 833.5), (18.1, 839), (18.4, 842)]),
        (1, 20, [(18.6, 843), (18.7, 836), (18.5, 833.6), (19.6, 836), (21.6, 840.5), (24, 846.5), (25.5, 850), (20, 850)]),
        (-1, 45, [(11.2, 847), (9.7, 850.5), (8.9, 854), (9.0, 858), (9.9, 862), (5, 862), (3.4, 861), (3.9, 858.2), (5, 855.6), (6.9, 852.8), (9.2, 849.9)]),
        (-1, 45, [(2.6, 857), (3.2, 850), (4, 843), (4.6, 838), (4.8, 836), (1, 836), (0, 846), (-1.5, 852), (-1, 858)]),
        (-1, 20, [(-15.6, 843), (-14.7, 837), (-13.7, 832), (-13.4, 829), (-13.4, 825.5), (-13.8, 825), (-14.6, 827), (-16.5, 831), (-19, 837), (-21, 843)]),
        (-1, 20, [(-30.5, 850.2), (-29.5, 842), (-28, 832), (-27.3, 831), (-26.4, 838), (-25.3, 844), (-25.4, 850.2)]),
        (1, 45, [(-.3, 850.5), (-.6, 847), (-1.7, 842.5), (-2.3, 840), (-2.8, 836.5), (1, 836.5), (2, 850)])]
SKIN = [(1, 45, [(-20, 850.8), (-15, 853.9), (-12.2, 857), (-10.4, 860), (-9.0, 860), (-8.9, 856), (-9.6, 852.5), (-11.2, 848.5), (-13.4, 843), (-10.2, 844.6), (-6, 847.5), (-2.6, 850.4), (-1.6, 851.0), (-1.5, 849), (-1.8, 846), (-2.8, 842), (-3.4, 840), (-4.5, 836), (-14, 836), (-30, 840), (-30, 851)]),
        (1, 20, [(8, 841), (14.8, 841), (14.2, 838), (13.7, 834), (13.6, 826), (14.2, 822.5), (14.7, 821.2), (16.2, 821.2), (16.5, 823.5), (17.0, 828), (18.0, 831.5), (20.4, 834.5), (22.4, 839), (22.6, 824), (16, 818), (0, 818), (0, 841)]),
        (1, 8, [(8, 850), (15.4, 850.8), (17.2, 855), (19.4, 859), (20.8, 863), (21.2, 866), (17, 866), (8, 862)]),
        (-1, 45, [(12.1, 845.6), (10.9, 850.5), (10.0, 854), (10.1, 858), (11, 862), (12, 865), (14.6, 865), (15.2, 861), (16, 857), (18, 851.5), (22, 846), (24, 845), (28, 840), (26, 832), (14, 830), (6.5, 836), (5.8, 840), (5.3, 844), (4.7, 848), (4.3, 852), (4.4, 854.2), (5.6, 852.5), (8, 849.3), (10.7, 846.2)]),
        (-1, 20, [(-12.5, 826), (-12.7, 831), (-13.6, 836), (-13.9, 841), (-12, 843), (0, 841), (8, 838), (8, 818), (-22, 818), (-22, 838.5), (-20.3, 837), (-17.6, 831), (-14.8, 825), (-13.6, 823.4), (-12.6, 824.5)])]
def seen(P, side, ang, tol=2.5, cell=1.0, N=None):
    "r, z in mm and whether a point is the first one met from that direction (and faces it, if normals are given)"
    a = np.radians(ang * side); r = (P[:, 0] * np.cos(a) + P[:, 1] * np.sin(a)) * 1e3; d = (P[:, 0] * np.sin(a) - P[:, 1] * np.cos(a)) * 1e3; z = P[:, 2] * 1e3
    i = np.floor(r / cell).astype(int); j = np.floor(z / cell).astype(int); i -= i.min() - 1; j -= j.min() - 1; top = np.full((i.max() + 2, j.max() + 2), -1e9); np.maximum.at(top, (i, j), d); ok = d > top[i, j] - tol
    return r, z, ok if N is None else ok & (N[:, 0] * np.sin(a) - N[:, 1] * np.cos(a) > .05)
def inside(r, z, q, grow=0.):
    "inside the outline, or no further than grow outside of it"
    q = np.array(q, float); p = np.roll(q, -1, 0); I = np.zeros(len(r), bool); D = np.full(len(r), 1e9)
    for (x0, y0), (x1, y1) in zip(q, p):
        if y0 != y1: I ^= ((y0 > z) != (y1 > z)) & (r < (x1 - x0) * (z - y0) / (y1 - y0) + x0)
        t = np.clip(((r - x0) * (x1 - x0) + (z - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1); D = np.minimum(D, np.hypot(x0 + t * (x1 - x0) - r, y0 + t * (y1 - y0) - z))
    return I | (D < grow) if grow >= 0 else I & (D > -grow)
def signed(r, z, q):
    "distance to the outline in mm, negative inside"
    q = np.array(q, float); p = np.roll(q, -1, 0); D = np.full(len(r), 1e9)
    for (x0, y0), (x1, y1) in zip(q, p): t = np.clip(((r - x0) * (x1 - x0) + (z - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1); D = np.minimum(D, np.hypot(x0 + t * (x1 - x0) - r, y0 + t * (y1 - y0) - z))
    return np.where(inside(r, z, q), -D, D)
def edge(P, N, HP, soft=.07):
    "a clean edge half way between a lock that lies flat on the cheek and the skin beside it: share of skin 0..1, or -1 where the outlines say nothing"
    out = np.full(len(P), -1.); z = P[:, 2] * 1e3
    for s, lo, hi, flat, free in ((1, 837, 861, (HAIR[0], HAIR[7]), ()), (-1, 839, 858, (HAIR[4],), (HAIR[3],))):
        an = np.radians(45 * s); co, si = np.cos(an), np.sin(an); r, d = (P[:, 0] * co + P[:, 1] * si) * 1e3, (P[:, 0] * si - P[:, 1] * co) * 1e3
        hr, hd, hz = (HP[:, 0] * co + HP[:, 1] * si) * 1e3, (HP[:, 0] * si - HP[:, 1] * co) * 1e3, HP[:, 2] * 1e3; top = np.full((90, 60), -1e9); g = (np.abs(hr) < 44) & (hz > 811) & (hz < 869); np.maximum.at(top, ((hr[g] + 45).astype(int), (hz[g] - 810).astype(int)), hd[g])
        c = np.nonzero((np.abs(r) < 40) & (P[:, 0] * s > 0) & (P[:, 1] < -.024) & (N[:, 0] * si - N[:, 1] * co > -.5) & (z > lo) & (z < hi))[0]; dp = top[(r[c] + 45).astype(int), (z[c] - 810).astype(int)] - d[c]; c, dp = c[dp < 8], dp[dp < 8]
        h = np.min([signed(r[c], z[c], q) for _, _, q in flat], 0); k = np.min([signed(r[c], z[c], q) for t, b, q in SKIN if (t, b) == (s, 45)], 0); m = (h < 2.2) & (k < 2.2) & (h + k < 2.6) | (k < 0) | (h < 0); m &= (h > k) | (dp < 2.5)      # hair only on the front surface, not on the neck behind it
        for _, _, q in free: m &= signed(r[c], z[c], q) > .9
        out[c[m]] = np.clip((h - k)[m] / (4 * soft) + .5, 0, 1)
    return out
def mask(P, shapes, grow=0., tol=2.5, N=None):
    m = np.zeros(len(P), bool); view = {}
    for s, a, q in shapes:
        if (s, a) not in view: view[s, a] = seen(P, s, a, tol, N=N)
        r, z, v = view[s, a]; b = np.array(q); c = np.nonzero(v & (r > b[:, 0].min() - 2) & (r < b[:, 0].max() + 2) & (z > b[:, 1].min() - 2) & (z < b[:, 1].max() + 2))[0]; m[c[inside(r[c], z[c], q, grow)]] = True
    return m
FLAT = [HAIR[0], HAIR[3], HAIR[4], HAIR[5]]      # those that the smooth cheek had swallowed, whole or in part: they stay geometry of their own
