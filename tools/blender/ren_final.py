# Quality gate pictures of phases 2 and 3, the finished files, and a check of the exported file after reading it back.
import bpy, bmesh, sys, os, json, shutil
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ren_view as V, ren_audit as A, ren_phase2 as P2, ren_phase3 as P3
from mathutils.bvhtree import BVHTree
W = V.W; F = os.path.join(W, 'final'); os.makedirs(F, exist_ok=True); GATES = ('front', 'three', 'side', 'back', 'head_front', 'head_three', 'head_side', 'head_right', 'face', 'face_three')
def gates(o, ex, folder):
    os.makedirs(folder, exist_ok=True); V.setup(samples=56); w = V.wire_copy(o, .00016); wf = V.wire_copy(o, .0004); cl = V.clay()
    for v in GATES:
        p = os.path.join(folder, v); keep = [x.data.materials[:] for x in ex]; V.shoot(o, v, p + '_tex.png', res=1000, extra=ex); V.shoot(o, v, p + '_clay.png', cl, res=1000, extra=[x for x in ex if 'Lash' not in x.name]); V.shoot(wf if v in ('front', 'three', 'side', 'back') else w, v, p + '_wire.png', res=1000, extra=ex)
    for x in (w, wf): bpy.data.objects.remove(x)
o = P2.load(); gates(o, [bpy.data.objects['EYE_L'], bpy.data.objects['EYE_R']], os.path.join(W, 'renders', 'p2_after'))
o, ex = P3.load()
for x in ex: x.visible_shadow = 'Eye' not in x.name
gates(o, ex, os.path.join(W, 'renders', 'p3_after'))
# finished files
o.name = o.data.name = 'Ren_Body'; me = o.data
for n in ('kind', 'part', 'mat', 'old_uv'):
    if n in me.attributes: me.attributes.remove(me.attributes[n])
for d in ('phase2', 'phase3'):
    for f in os.listdir(os.path.join(W, d)):
        if f.endswith('.png'): shutil.copy2(os.path.join(W, d, f), F)
for i in bpy.data.images:
    q = os.path.join(F, os.path.basename(i.filepath)) if i.filepath else ''
    if q and os.path.exists(q): i.filepath = q
for x in list(bpy.data.objects):
    if x is not o and x not in ex: bpy.data.objects.remove(x)
for x in [o] + ex: x.scale = (1.78,) * 3; x.location = x.location * 1.78
bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in [o] + ex]; bpy.context.view_layer.objects.active = o; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(F, 'Ren_Final.blend'), copy=True, compress=True)
bpy.ops.export_scene.fbx(filepath=os.path.join(F, 'Ren_Final.fbx'), use_selection=True, object_types={'MESH'}, mesh_smooth_type='FACE', add_leaf_bones=False, bake_anim=False, use_mesh_modifiers=False, path_mode='RELATIVE')
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(F, 'Ren_Final.fbx')); R = {}
for x in bpy.data.objects:
    bm = bmesh.new(); bm.from_mesh(x.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7); t = bpy.data.meshes.new('t'); bm.to_mesh(t); q = A.audit(t, x.name); R[x.name] = {k: v for k, v in q.items() if not isinstance(v, (list, dict))}; R[x.name]['size'] = [round(d, 4) for d in x.dimensions]; R[x.name]['materials'] = [m.name for m in x.data.materials]; print('EB', x.name, R[x.name])
json.dump(R, open(os.path.join(F, 'numbers.json'), 'w'), indent=1)
