"""Ren for Unity: body on its skeleton, the move library on his proportions, cloth data. Writes EclipsedBloodlines/Assets/Art/Ren/."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ren_move as M, ren_cloth as K, ren_bones as R, anim, bpy, json, numpy as np
A = np.array; OUT = os.path.abspath('EclipsedBloodlines/Assets/Art/Ren')+'/'; os.makedirs(OUT, exist_ok=True)
def fbx(path, objs, an):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.fbx(filepath=OUT+path, use_selection=True, object_types={'ARMATURE', 'MESH'}, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', bake_space_transform=False, mesh_smooth_type='OFF', add_leaf_bones=False, use_armature_deform_only=False, bake_anim=an, bake_anim_use_all_actions=an, bake_anim_use_nla_strips=False, bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0.0, path_mode='STRIP')
# ---- body
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('BlenderSource/Ren/Ren_Rig.blend')); rig = bpy.data.objects['Rig']; parts = [o for o in bpy.data.objects if o.type == 'MESH']
for o in parts:
    bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); me = o.data; use = np.zeros(len(me.vertices), bool); vi = np.empty(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', vi); use[vi] = 1
    if not use.all(): bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.delete_loose(use_verts=True, use_edges=True, use_faces=False); bpy.ops.object.mode_set(mode='OBJECT')
fbx('Ren.fbx', [rig]+parts, False); tris = sum(len(p.vertices)-2 for o in parts for p in o.data.polygons); print('EB body', len(parts), 'parts', tris, 'triangles')
# ---- moves: the body only; hair, cloth and fingers are moved in the game
for o in parts: bpy.data.objects.remove(o)
loose = [b for b in M.ORDER if b not in R.CORE]; bpy.context.view_layer.objects.active = rig; rig.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); [rig.data.edit_bones.remove(rig.data.edit_bones[b]) for b in loose if b in rig.data.edit_bones]; bpy.ops.object.mode_set(mode='OBJECT')
bpy.context.scene.render.fps = 30; s = M.solver(); rig.animation_data_create(); bones = list(R.CORE); info = []
for pb in rig.pose.bones: pb.rotation_mode = 'QUATERNION'
for cn, (L, f) in anim.CL.items():
    n = max(2, round(L*30)+1); Q = {b: np.zeros((n, 4)) for b in bones}; H = np.zeros((n, 3))
    for i in range(n):
        P = f(min(L, i/(n-1)*L)); G, Rw = M.world(s, P, M.hold(cn, P))
        for b in bones: Q[b][i] = anim.q2(Rw[b] if b == 'root' else Rw[M.PAR[b]].T@Rw[b])
        H[i] = Rw['root'].T@G['hips']-R.J['hips']
    act = bpy.data.actions.new(cn); act.use_fake_user = True; slot = act.slots.new('OBJECT', 'Rig'); bag = anim.anim_utils.action_ensure_channelbag_for_slot(act, slot)
    def cur(path, k, v):
        x = np.arange(n, dtype=float)
        if np.ptp(v) < 1e-6: x, v = x[[0, -1]], v[[0, -1]]
        c = bag.fcurves.new(path, index=k); c.keyframe_points.add(len(x)); c.keyframe_points.foreach_set('co', np.stack([x, v], 1).ravel()); c.keyframe_points.foreach_set('interpolation', [1]*len(x))
    for b in bones:
        q = Q[b]
        for i in range(1, n):
            if q[i]@q[i-1] < 0: q[i] *= -1
        [cur(f'pose.bones["{b}"].rotation_quaternion', k, q[:, k]) for k in range(4)]
    [cur('pose.bones["hips"].location', k, H[:, k]) for k in range(3)]; act.frame_start = 0; act.frame_end = n-1; act.use_frame_range = True
rig.animation_data.action = bpy.data.actions['idle']; rig.animation_data.action_slot = bpy.data.actions['idle'].slots[0]; fbx('Ren_Moves.fbx', [rig], True); print('EB moves', len(anim.CL))
# ---- cloth: rest shape in Unity's axes (x right, y up, z forward)
u = lambda p: dict(zip('xyz', (round(float(v), 5) for v in (-p[0], p[2], -p[1])))); cl = K.Cloth(M.ORDER, M.PAR, M.JJ); ix = {c['n']: i for i, c in enumerate(cl.ch)}; out = []
for c in cl.ch:
    sk = c['k'] in K.SK; out.append(dict(name=c['n'], kind=c['k'], parent=c['par'], pull=c['pull'], keep=c['keep'], fall=c['grav'], follow=c['fol'], limit=round(float(np.degrees(c['mx'])), 1), over=ix['tab'+c['n'][4]+'_'] if c['n'].startswith(('coatL4', 'coatR4')) else -1, rest=[u(p) for p in c['r']],
        legs=[round(float(x), 4) for x in c['lw'].ravel()] if sk else [], outward=[u(v) for v in c['n_']] if sk else [], under=[round(float(x), 4) for q, w in c['S'] for x in w.ravel()] if sk else []))
T_ = A([[-1, 0, 0], [0, 0, 1], [0, -1, 0]], float); uq = lambda Rm: (lambda q: dict(x=round(float(q[1]), 5), y=round(float(q[2]), 5), z=round(float(q[3]), 5), w=round(float(q[0]), 5)))(anim.q2(T_@Rm@T_.T))
fing = []
for sd in 'LR':
    a, b = {}, {}; M.grip(a, sd, .15); M.grip(b, sd, 1); fing += [dict(name=k, open=uq(a[k]), closed=uq(b[k])) for k in a]
json.dump(dict(fingers=fing, holds=[dict(clip=c, l=M.hold(c, f(0.))[0], r=M.hold(c, f(0.))[1]) for c, (L, f) in anim.CL.items()], joints=[dict(name=b, at=u(R.J[b])) for b in R.CORE], chains=out, links=[dict(a=ix[a['n']], b=ix[b['n']], length=[round(float(x), 5) for x in L]) for a, b, L in cl.links], hand=u(R.HAND)), open(OUT+'Ren_Cloth.json', 'w')); print('EB cloth', len(out), 'chains', sum(len(c['rest'])-1 for c in out), 'bones')
