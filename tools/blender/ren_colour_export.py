# Phase 2, step 4: colour of the high model per point, and how deep the head is below each point (thin = lock of hair or ear)
import bpy, sys, os, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ren_view as V
W = V.W; bpy.ops.wm.open_mainfile(filepath=os.path.join(W, 'ren_sources.blend')); me = bpy.data.objects['REN_HIGH'].data; z = np.load(os.path.join(W, 'head_clean.npz')); w = np.load(os.path.join(W, 'high_weld.npz'))
co = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', co); P, inv = np.unique(np.round(co.reshape(-1, 3), 7), axis=0, return_inverse=True); inv = inv.reshape(-1); assert len(P) == len(w['P'])
f = np.empty(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', f); uv = np.empty(len(f) * 2, 'f4'); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
b = next(n for n in me.materials[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); n = b.inputs['Base Color'].links[0].from_node
while n.type != 'TEX_IMAGE': n = n.inputs[0].links[0].from_node if n.inputs[0].links else n.inputs[1].links[0].from_node
W_, H_ = n.image.size; px = np.empty(W_ * H_ * 4, 'f4'); n.image.pixels.foreach_get(px); px = px.reshape(H_, W_, 4)[..., :3]; q = px[np.clip((uv[:, 1] * H_).astype(int), 0, H_ - 1), np.clip((uv[:, 0] * W_).astype(int), 0, W_ - 1)]
s = np.zeros((len(P), 3)); k = np.zeros(len(P)); g = inv[f]; [np.add.at(s[:, c], g, q[:, c]) for c in range(3)]; np.add.at(k, g, 1); C = (s / np.maximum(k, 1)[:, None]).astype('f4')
HP, HF, ids = z['P'], z['F'], z['ids']; B = BVHTree.FromPolygons(HP.tolist(), HF.tolist(), all_triangles=True); N = np.zeros_like(HP); fn = np.cross(HP[HF[:, 1]] - HP[HF[:, 0]], HP[HF[:, 2]] - HP[HF[:, 0]]); [np.add.at(N, HF[:, i], fn) for i in range(3)]; N /= np.linalg.norm(N, axis=1)[:, None] + 1e-20; D = np.zeros(len(HP), 'f4')
for i in range(len(HP)):
    p, d = Vector(HP[i]), -Vector(N[i]); h = B.ray_cast(p + d * .0004, d, .06); D[i] = h[3] if h[0] else .06
np.savez(os.path.join(W, 'head_colour.npz'), C=C[ids], N=N, D=D); np.save(os.path.join(W, 'high_inv.npy'), inv); print('EB points', len(ids), 'depth quantiles', np.quantile(D, [.1, .25, .5, .75, .9]).round(4))
