# Independent check of the exported file: import it again and measure it against the high model, next to the untouched retopo.
import bpy, bmesh, sys, os, json
import numpy as np
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ren_view as V, ren_audit as A, ren_holes as Ho
bpy.ops.wm.open_mainfile(filepath=os.path.join(V.W, 'ren_phase1.blend')); D = bpy.data.objects; H = Ho.high_bvh(); hm = D['REN_HIGH'].data; old = set(D); bpy.ops.import_scene.fbx(filepath=os.path.join(V.W, 'phase1', 'Ren_Phase1_Repaired.fbx')); f = next(o for o in D if o not in old and o.type == 'MESH'); f.data.transform(f.matrix_world); out = {}
rng = np.random.default_rng(3); ids = rng.choice(len(hm.polygons), 60000, replace=False)
for name, o in (('before', D['REN_RETOPO_SRC']), ('after', f)):
    r = A.audit(o.data, name); r = {k: v for k, v in r.items() if not k.endswith('list')}; bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); T = BVHTree.FromBMesh(bm); d = np.array([H.find_nearest(v.co)[3] for v in bm.verts]); r['to_high_mean'], r['to_high_p99'], r['to_high_max'] = [round(float(x), 5) for x in (d.mean(), np.percentile(d, 99), d.max())]
    miss = vis = 0; dd = []
    for i in ids:
        p = hm.polygons[int(i)]; c = p.center; q = T.find_nearest(c); dd.append(q[3])
        if q[3] > .003 or q[1].dot(p.normal) < .2: miss += 1; vis += Ho.seen(H, c, p.normal) > .08
    r['high_missed_of_60000'], r['high_missed_visible'] = miss, int(vis); r['from_high_mean'], r['from_high_p99'] = round(float(np.mean(dd)), 5), round(float(np.percentile(dd, 99)), 5)
    opp = 0
    for g in bm.faces:
        c = g.calc_center_median(); h = H.find_nearest(c); opp += h[1].dot(g.normal) < 0 and not any(q[1].dot(g.normal) > .3 for q in H.find_nearest_range(c, max(.0025, h[3] * 1.5)))
    r['faces_against_surface'] = opp; P = np.array([v.co[:] for v in bm.verts]); r['box'] = [P.min(0).round(4).tolist(), P.max(0).round(4).tolist()]; r['uv_layers'] = [u.name for u in o.data.uv_layers]; r['materials'] = [m.name for m in o.data.materials]
    for a, b in list(A.crossings(bm))[:6] if name == 'after' else []: bm.faces.ensure_lookup_table(); c = bm.faces[a].calc_center_median(); h = H.find_nearest(c); print('EB still crossing at', [round(x, 3) for x in c], 'seen %.2f' % Ho.seen(H, h[0], h[1]))
    out[name] = r; print('EB', name, r)
o = D['REN_REPAIRED']; me = o.data; t = me.attributes['repair'].data; mv = me.attributes['moved'].data; im = bpy.data.images['Ren_Rebuilt_BaseColor']; R = im.size[0]; px = np.empty(R * R * 4, 'f4'); im.pixels.foreach_get(px); px = px.reshape(R, R, 4)[..., :3]; uv = me.uv_layers.active.data; bad = []
for p in me.polygons:
    if t[p.index].value:
        c = np.mean([uv[l].uv[:] for l in p.loop_indices], 0)
        if px[min(int(c[1] * R), R - 1), min(int(c[0] * R), R - 1)].max() < .004: h = H.find_nearest(p.center); bad.append((Ho.seen(H, h[0], h[1]), p.area, [round(x, 3) for x in p.center]))
print('EB uncoloured', len(bad), 'visible', sum(b[0] > .08 for b in bad), sorted(bad, key=lambda b: -b[0] * b[1])[:8]); n = [x.value for x in t]
out['faces'] = dict(kept=n.count(0), rebuilt=n.count(1), split=n.count(2), kept_points_settled=sum(x.value for x in mv), uncoloured=len(bad), uncoloured_visible=sum(b[0] > .08 for b in bad)); print('EB', out['faces']); json.dump(out, open(os.path.join(V.W, 'verify_phase1.json'), 'w'), indent=1)
