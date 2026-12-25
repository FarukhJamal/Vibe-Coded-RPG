# Phase 1, step 4: the rebuilt faces get their own texture sheet, copied from the high model. Kept faces keep the original textures.
import bpy, bmesh, sys, os, math, json, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ren_view as V, ren_audit as A
T0 = time.time(); log = lambda *a: print('EB %5.0fs' % (time.time() - T0), *a, flush=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(V.W, 'ren_stage_b.blend')); D = bpy.data.objects; hi, o, src = D['REN_HIGH'], D['REN_REPAIRED'], D['REN_RETOPO_SRC']; OUT = os.path.join(V.W, 'phase1'); os.makedirs(OUT, exist_ok=True)
for x in list(D):
    if x not in (hi, o, src): bpy.data.objects.remove(x)
me = o.data; print('EB materials', [m.name for m in me.materials], '| high', [m.name for m in hi.data.materials]); V.setup(samples=8); S = bpy.context.scene
for x in D: x.hide_render = x is not o and x is not hi; x.hide_viewport = False; x.hide_set(False); x.select_set(False)
# second material for the rebuilt faces
m2 = bpy.data.materials.new('Ren_Rebuilt'); m2.use_nodes = True; nt = m2.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); me.materials.append(m2); slot = len(me.materials) - 1
tag = np.empty(len(me.polygons), 'i4'); me.attributes['repair'].data.foreach_get('value', tag); mi = np.where(tag > 0, slot, 0).astype('i4'); me.polygons.foreach_set('material_index', mi); me.update()
bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.context.tool_settings.mesh_select_mode = (False, False, True); bpy.ops.mesh.select_all(action='DESELECT'); o.active_material_index = slot; bpy.ops.object.material_slot_select()
bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=.0025, area_weight=.3, correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); log('unwrapped', int((tag > 0).sum()), 'faces')
R = 4096; im = {}
for n, cs in (('BaseColor', 'sRGB'), ('Roughness', 'Non-Color'), ('Metallic', 'Non-Color'), ('Normal', 'Non-Color')): im[n] = bpy.data.images.new('Ren_Rebuilt_' + n, R, R, alpha=False); im[n].colorspace_settings.name = cs
tex = nt.nodes.new('ShaderNodeTexImage'); nt.nodes.active = tex
m1 = me.materials[0]; dummy = m1.node_tree.nodes.new('ShaderNodeTexImage'); dummy.image = bpy.data.images.new('dummy', 8, 8); keep_active = m1.node_tree.nodes.active; m1.node_tree.nodes.active = dummy
hm = hi.data.materials[0]; ht = hm.node_tree; hb = next(n for n in ht.nodes if n.type == 'BSDF_PRINCIPLED'); outn = next(n for n in ht.nodes if n.type == 'OUTPUT_MATERIAL'); em = ht.nodes.new('ShaderNodeEmission'); hi.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o
B = dict(use_selected_to_active=True, cage_extrusion=.0022, max_ray_distance=.0055, margin=12, margin_type='EXTEND', use_clear=True)
S.cycles.samples = 4
for n, sock in (('BaseColor', 'Base Color'), ('Roughness', 'Roughness'), ('Metallic', 'Metallic')):
    L = hb.inputs[sock].links; [ht.links.remove(l) for l in list(em.inputs['Color'].links)]
    if L: ht.links.new(L[0].from_socket, em.inputs['Color'])
    else: v = hb.inputs[sock].default_value; em.inputs['Color'].default_value = tuple(v) if sock == 'Base Color' else (v, v, v, 1)
    ht.links.new(em.outputs[0], outn.inputs['Surface']); tex.image = im[n]; bpy.ops.object.bake(type='EMIT', **B); log('copied', n, 'linked' if L else 'constant')
ht.links.new(hb.outputs[0], outn.inputs['Surface']); ht.nodes.remove(em); tex.image = im['Normal']; bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT', **B); log('copied Normal')
nt.nodes.remove(tex); m1.node_tree.nodes.remove(dummy); m1.node_tree.nodes.active = keep_active
T = {}
for n in im:
    im[n].filepath_raw = os.path.join(OUT, f'Ren_Rebuilt_{n}.png'); im[n].file_format = 'PNG'; im[n].save(); t = nt.nodes.new('ShaderNodeTexImage'); t.image = im[n]; T[n] = t
nt.links.new(T['BaseColor'].outputs[0], bs.inputs['Base Color']); nt.links.new(T['Roughness'].outputs[0], bs.inputs['Roughness']); nt.links.new(T['Metallic'].outputs[0], bs.inputs['Metallic']); nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(T['Normal'].outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], bs.inputs['Normal'])
# faces without texture: black spots in the copied colour
px = np.empty(R * R * 4, 'f4'); im['BaseColor'].pixels.foreach_get(px); px = px.reshape(R, R, 4)[:, :, :3]; uv = np.empty(len(me.loops) * 2, 'f4'); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); bad = 0
for p in me.polygons:
    if tag[p.index]: c = uv[list(p.loop_indices)].mean(0); bad += px[min(int(c[1] * R), R - 1), min(int(c[0] * R), R - 1)].max() < .004
log('rebuilt faces whose middle got no colour', bad)
for x in D: x.hide_render = False; x.select_set(False)
bpy.data.images.remove(bpy.data.images['dummy']); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(V.W, 'ren_phase1.blend'), copy=True)
o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, 'Ren_Phase1_Repaired.fbx'), use_selection=True, object_types={'MESH'}, mesh_smooth_type='FACE', add_leaf_bones=False, bake_anim=False, use_mesh_modifiers=False); log('saved')
