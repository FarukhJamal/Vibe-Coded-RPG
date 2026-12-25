# Splits a surface into calm pieces for a texture sheet: pieces grow over faces that look the same way, so cuts fall on the edges of the locks.
import heapq, numpy as np
def charts(bm, faces, K=420, rounds=7, seed=3):
    fs = list(faces); ix = {f: i for i, f in enumerate(fs)}; n = len(fs); N = np.array([f.normal[:] for f in fs]); C = np.array([f.calc_center_median()[:] for f in fs]); A = np.array([f.calc_area() for f in fs]); nb = [[(ix[g], e.calc_length()) for e in f.edges for g in e.link_faces if g is not f and g in ix] for f in fs]; size = A.sum() / K
    g = np.random.default_rng(seed); seeds = list(g.choice(n, K, replace=False, p=A / A.sum())); 
    for r in range(rounds):
        lab = np.full(n, -1); k = len(seeds); PN = N[seeds].copy() if r == 0 else PN; q = []
        for c, s in enumerate(seeds): heapq.heappush(q, (0., s, c))
        while q:
            d, i, c = heapq.heappop(q)
            if lab[i] >= 0: continue
            lab[i] = c
            for j, _ in nb[i]:
                if lab[j] < 0: w = 1 - N[j] @ PN[c]; heapq.heappush(q, (w * w * A[j] + .02 * A[j] * np.linalg.norm(C[j] - C[seeds[c]]) / size ** .5, j, c))
        for i in np.nonzero(lab < 0)[0]:
            if lab[i] < 0:
                st = [i]; lab[i] = k
                while st:
                    a = st.pop()
                    for j, _ in nb[a]:
                        if lab[j] < 0: lab[j] = k; st.append(j)
                k += 1
        PN = np.zeros((k, 3)); [np.add.at(PN[:, c], lab, N[:, c] * A) for c in range(3)]; PN /= np.linalg.norm(PN, axis=1)[:, None] + 1e-20
        if r < rounds - 1:
            err = (1 - (N * PN[lab]).sum(1)) ** 2; ns = []
            for c in range(k):
                m = np.nonzero(lab == c)[0]
                if len(m): ns.append((m[np.argmin(err[m] + .05 * np.linalg.norm(C[m] - C[m].mean(0), axis=1) / size ** .5)], c))
            # one more piece where the fit is worst
            bad = [int(np.argmax(np.where(lab == c, err, -1))) for c in np.argsort(-np.bincount(lab, err * A, k))[:12]]; seeds = [a for a, _ in ns] + [b for b in bad if b not in [a for a, _ in ns]]; PN = np.r_[PN[[c for _, c in ns]], N[seeds[len(ns):]]]
    # faces turned too far from their piece, or tiny pieces, move to the neighbour that suits them
    while True:
        ar = np.bincount(lab, A, lab.max() + 1); cnt = np.bincount(lab, minlength=lab.max() + 1); small = [c for c in np.argsort(ar) if cnt[c] and (cnt[c] < 6 or ar[c] < size * .06)]; done = 0
        for c in small:
            m = np.nonzero(lab == c)[0]; w = {}
            for i in m:
                for j, l in nb[i]:
                    if lab[j] != c: w[lab[j]] = w.get(lab[j], 0) + l * max(.05, .3 + N[i] @ PN[lab[j]])
            if w: lab[m] = max(w, key=w.get); done += 1; break
        if not done: break
    for i, f in enumerate(fs):
        for e in f.edges: e.seam = any(gf not in ix or lab[ix[gf]] != lab[i] for gf in e.link_faces if gf is not f) or len(e.link_faces) != 2
    return lab
