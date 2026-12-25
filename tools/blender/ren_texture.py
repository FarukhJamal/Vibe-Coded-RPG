# Phase 2, step 6: three texture sheets (body, face, hair with ears and neck) copied from the high model.
# Colour of the head comes from the cleaned colours (ren_colour_clean.py), the body from the phase 1 textures of the very same faces.
import bpy, sys, os, math, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ren_view as V
W = V.W; T0 = time.time(); log = lambda *a: print('EB %5.0fs' % (time.time() - T0), *a, flush=True); R = 4096; OUT = os.path.join(W, 'phase2'); RAW = os.path.join(OUT, 'raw'); os.makedirs(RAW, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(W, 'ren_head.blend')); D = bpy.data.objects; o = D['REN']; me = o.data
for x in list(D):
    if x is not o and x.type == 'MESH': bpy.data.objects.remove(x)
for c in ('CAM', 'LIGHTS'): pass
V.setup(samples=1); S = bpy.context.scene; S.cycles.samples = 1; S.cycles.use_denoising = False
old = o.copy(); old.data = me.copy(); old.name = 'OLD'; S.collection.objects.link(old)
n = len(me.polygons); part = np.empty(n, 'i4'); me.attributes['part'].data.foreach_get('value', part); mat = np.empty(n, 'i4'); me.attributes['mat'].data.foreach_get('value', mat); ouv = np.empty(n, 'i4'); me.attributes['old_uv'].data.foreach_get('value', ouv); slot = np.where(part == 1, 1, np.where(part >= 2, 2, 0)).astype('i4'); log('body faces without a texture place', int(((slot == 0) & (ouv == 0)).sum()))
me.materials.clear(); M = []
for nm in ('Ren_Body', 'Ren_Face', 'Ren_Hair'): m = bpy.data.materials.new(nm); m.use_nodes = True; me.materials.append(m); M.append(m)
me.polygons.foreach_set('material_index', slot); me.polygons.foreach_set('use_smooth', np.ones(n, bool)); me.update()
bpy.context.view_layer.objects.active = o; o.select_set(True); old.select_set(False); bpy.context.tool_settings.mesh_select_mode = (False, False, True)
def edit(k, fn): bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); o.active_material_index = k; bpy.ops.object.material_slot_select(); bpy.ops.mesh.hide(unselected=True); fn(); bpy.ops.mesh.reveal(select=False); bpy.ops.object.mode_set(mode='OBJECT')
# hair: cut where the surface folds; face: one piece, no cuts; body: the places it had, packed together
import bmesh, ren_charts; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); lab = ren_charts.charts(bm, [f for f in bm.faces if slot[f.index] == 2]); log('hair pieces', len(set(lab))); bm.to_mesh(me); bm.free()
edit(2, lambda: (bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=.002), bpy.ops.uv.select_all(action='SELECT'), bpy.ops.uv.average_islands_scale(), bpy.ops.uv.pack_islands(rotate=True, margin=.0016, shape_method='CONCAVE')))
bm = bmesh.new(); bm.from_mesh(me); [setattr(e, 'seam', False) for e in bm.edges]; bm.to_mesh(me); bm.free()
edit(1, lambda: (bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=.004), bpy.ops.uv.select_all(action='SELECT')))
sel = (part == 0) & (mat == 1); u = np.empty(len(me.loops) * 2, 'f4'); me.uv_layers['UVMap'].data.foreach_get('uv', u); u = u.reshape(-1, 2); lp = np.repeat(np.arange(n), [p.loop_total for p in me.polygons]); u[sel[lp], 0] += 1.05; me.uv_layers['UVMap'].data.foreach_set('uv', u.ravel())      # the two old sheets side by side, then packed
edit(0, lambda: (bpy.ops.uv.select_all(action='SELECT'), bpy.ops.uv.average_islands_scale(), bpy.ops.uv.pack_islands(rotate=True, margin=.0012, shape_method='CONCAVE'))); log('laid out')

# the face stands upright and fills its sheet
u = np.empty(len(me.loops) * 2, 'f4'); me.uv_layers['UVMap'].data.foreach_get('uv', u); u = u.reshape(-1, 2); f = (slot == 1)[lp]; li = np.empty(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', li); co = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); c = u[f] - u[f].mean(0); h = co[li[f]][:, [0, 2]]; h = h - h.mean(0); q, _, r = np.linalg.svd(h.T @ c); rot = q @ r
if np.linalg.det(rot) < 0: log('the face sheet is mirrored')
c = c @ rot.T; c -= c.min(0); u[f] = c / c.max() * .992 + .004; me.uv_layers['UVMap'].data.foreach_set('uv', u.ravel()); u = np.empty(len(me.loops) * 2, 'f4'); me.uv_layers['UVMap'].data.foreach_get('uv', u); u = u.reshape(-1, 2)
for k, nm in enumerate(('body', 'face', 'hair')):
    q = u[(slot == k)[lp]]; A = 0.
    for p in me.polygons:
        if slot[p.index] == k: c = u[list(p.loop_indices)]; x, y = c[:, 0], c[:, 1]; A += abs((x * np.roll(y, -1) - y * np.roll(x, -1)).sum()) / 2
    log(nm, 'sheet from', q.min(0).round(3), 'to', q.max(0).round(3), 'used', round(A, 3))
# the high head with its clean colours
z = np.load(os.path.join(W, 'head_clean.npz')); pc = np.load(os.path.join(W, 'head_paint.npz')); hm = bpy.data.meshes.new('hh'); hm.from_pydata(z['P'].tolist(), [], z['F'].tolist()); hm.shade_smooth(); hh = bpy.data.objects.new('HH', hm); S.collection.objects.link(hh)
hm.normals_split_custom_set_from_vertices(pc['N'].tolist())
for nm, val in (('Skc', pc['SK']), ('Hac', pc['HA']), ('Skin', np.repeat(pc['sm'][:, None] * .5 + .5, 3, 1))): at = hm.color_attributes.new(nm, 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.c_[val, np.ones(len(val))].astype('f4').ravel())
mh = bpy.data.materials.new('HH'); mh.use_nodes = True; hm.materials.append(mh); nt = mh.node_tree; ot = next(x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL'); pb = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); em = nt.nodes.new('ShaderNodeEmission'); vc = nt.nodes.new('ShaderNodeVertexColor'); nt.links.new(vc.outputs[0], em.inputs[0])
tx = []
for m in M: t = m.node_tree.nodes.new('ShaderNodeTexImage'); m.node_tree.nodes.active = t; tx.append(t)
dm = bpy.data.images.new('dummy', 8, 8)
def bake(k, name, src, typ, **kw):
    im = bpy.data.images.new('b', R, R, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Non-Color'
    for i, t in enumerate(tx): t.image = im if i == k else dm
    for x in D: x.select_set(False); x.hide_render = x is not o and x is not src
    o.select_set(True); bpy.context.view_layer.objects.active = o
    if src: src.select_set(True); kw = dict(use_selected_to_active=True, **kw)
    bpy.ops.object.bake(type=typ, margin=0, use_clear=True, **kw); a = np.empty(R * R * 4, 'f4'); im.pixels.foreach_get(a); a = a.reshape(R, R, 4); np.save(os.path.join(RAW, name + '.npy'), a.astype('f4' if name.endswith('pos') else 'f2')); log(name, 'texels', int((a[..., 3] > .5).sum())); bpy.data.images.remove(im); [setattr(t, 'image', None) for t in tx]
head = dict(cage_extrusion=.0016, max_ray_distance=.0045)
for k, nm in ((1, 'face'), (2, 'hair')):
    nt.links.new(em.outputs[0], ot.inputs[0])
    vc.layer_name = 'Skc'; bake(k, nm + '_skc', hh, 'EMIT', **head); vc.layer_name = 'Hac'; bake(k, nm + '_hac', hh, 'EMIT', **head); vc.layer_name = 'Skin'; bake(k, nm + '_skin', hh, 'EMIT', **head)
    nt.links.new(pb.outputs[0], ot.inputs[0]); bake(k, nm + '_nrm', hh, 'NORMAL', normal_space='TANGENT', **head)
# the body copies its own old textures
em2 = []
for m in old.data.materials:
    q = m.node_tree; b = next(x for x in q.nodes if x.type == 'BSDF_PRINCIPLED'); ou = next(x for x in q.nodes if x.type == 'OUTPUT_MATERIAL'); e = q.nodes.new('ShaderNodeEmission'); em2.append((q, b, ou, e))
for sock, nm in (('Base Color', 'col'), ('Roughness', 'rgh'), ('Metallic', 'met')):
    for q, b, ou, e in em2:
        [q.links.remove(l) for l in list(e.inputs[0].links)]; L = b.inputs[sock].links
        if L: q.links.new(L[0].from_socket, e.inputs[0])
        else: v = b.inputs[sock].default_value; e.inputs[0].default_value = tuple(v) if sock == 'Base Color' else (v, v, v, 1)
        q.links.new(e.outputs[0], ou.inputs[0])
    bake(0, 'body_' + nm, old, 'EMIT', cage_extrusion=.00004, max_ray_distance=.0001)
for q, b, ou, e in em2: q.links.new(b.outputs[0], ou.inputs[0])
bake(0, 'body_nrm', old, 'NORMAL', normal_space='TANGENT', cage_extrusion=.00004, max_ray_distance=.0001)
# where each texel lies, and how open it is
bpy.data.objects.remove(old); hh.hide_render = True
for m in M: q = m.node_tree; e = q.nodes.new('ShaderNodeEmission'); g = q.nodes.new('ShaderNodeNewGeometry'); q.links.new(g.outputs['Position'], e.inputs[0]); q.links.new(e.outputs[0], next(x for x in q.nodes if x.type == 'OUTPUT_MATERIAL').inputs[0]); m['e'] = 1
bake(1, 'face_pos', None, 'EMIT'); bake(2, 'hair_pos', None, 'EMIT'); bake(0, 'body_pos', None, 'EMIT')
for m in M: q = m.node_tree; q.links.new(next(x for x in q.nodes if x.type == 'NEW_GEOMETRY').outputs['Normal'], next(x for x in q.nodes if x.type == 'EMISSION').inputs[0])
bake(1, 'face_ons', None, 'EMIT'); bake(2, 'hair_ons', None, 'EMIT')
kd = [x.value if isinstance(x.value, str) else x.value.decode() for x in me.attributes['kind'].data]; at = me.color_attributes.new('In', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.array([(k in ('margin', 'socket'), k[:3] in ('in1', 'in2'), {'nos1': .55, 'nos2': 1.}.get(k, 0), 1) for k in kd], 'f4').ravel())
for m in M: q = m.node_tree; v = q.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'In'; q.links.new(v.outputs[0], next(x for x in q.nodes if x.type == 'EMISSION').inputs[0])
bake(1, 'face_in', None, 'EMIT'); me.color_attributes.remove(me.color_attributes['In'])
for m in M: q = m.node_tree; e = next(x for x in q.nodes if x.type == 'EMISSION'); [q.links.remove(l) for l in list(e.inputs[0].links)]; e.inputs[0].default_value = (1, 1, 1, 1)
for k, nm in enumerate(('body', 'face', 'hair')): bake(k, nm + '_cov', None, 'EMIT')
S.cycles.samples = 48; S.world.light_settings.distance = .03
for k, nm in enumerate(('body', 'face', 'hair')): bake(k, nm + '_ao', None, 'AO')
bpy.data.objects.remove(hh); [m.node_tree.nodes.clear() for m in M]; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(W, 'ren_uv.blend'), copy=True); log('saved')
