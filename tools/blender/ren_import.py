# Phase 1, step 1: load both source models untouched and store them in one working file.
import bpy, os, glob
from mathutils import Vector
ROOT = os.path.abspath('.'); W = os.path.join(ROOT, 'Work', 'Ren')
bpy.ops.wm.read_factory_settings(use_empty=True)
def info(o):
    me = o.data; P = [o.matrix_world @ Vector(c) for c in o.bound_box]; lo = [min(p[i] for p in P) for i in range(3)]; hi = [max(p[i] for p in P) for i in range(3)]
    n = {}; 
    for p in me.polygons: n[p.loop_total] = n.get(p.loop_total, 0) + 1
    print('EB', o.name, 'verts', len(me.vertices), 'faces', len(me.polygons), 'by sides', n, 'tris', sum(k * 0 + (k - 2) * v for k, v in n.items()), 'lo', [round(x, 5) for x in lo], 'hi', [round(x, 5) for x in hi], 'rot', tuple(round(x, 3) for x in o.rotation_euler), 'scale', tuple(o.scale), 'uv', [u.name for u in me.uv_layers], 'custom normals', me.has_custom_normals, 'mats', [m.name for m in me.materials], 'parent', o.parent)
def add(name, f):
    before = set(bpy.data.objects); f(); new = [o for o in bpy.data.objects if o not in before]; print('EB', name, 'objects', [(o.name, o.type) for o in new]); return [o for o in new if o.type == 'MESH']
hi = add('high', lambda: bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, 'Incoming', 'Ren', 'Ren.glb'), merge_vertices=False)); [info(o) for o in hi]
fbx = glob.glob(os.path.join(W, 'retopo_src', '*.fbx'))[0]
lo = add('retopo', lambda: bpy.ops.import_scene.fbx(filepath=fbx)); [info(o) for o in lo]
for o, n in ((hi[0], 'REN_HIGH'), (lo[0], 'REN_RETOPO_SRC')): o.name = o.data.name = n
for i in bpy.data.images: print('EB image', i.name, tuple(i.size), i.filepath, i.colorspace_settings.name, bool(i.packed_file))
for m in bpy.data.materials:
    print('EB mat', m.name, [(n.type, n.image.name if n.type == 'TEX_IMAGE' and n.image else '') for n in m.node_tree.nodes])
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(W, 'ren_sources.blend'), compress=False); print('EB saved')
