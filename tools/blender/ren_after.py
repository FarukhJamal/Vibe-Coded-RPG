import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ren_view as V
bpy.ops.wm.open_mainfile(filepath=os.path.join(V.W, 'ren_phase1.blend')); V.setup(samples=48); D = bpy.data.objects; R = os.path.join(V.W, 'renders', 'p1_after'); os.makedirs(R, exist_ok=True); o = D['REN_REPAIRED']; w = V.wire_copy(o)
for v in ('front', 'three', 'side', 'back', 'head_front', 'head_three', 'head_side', 'head_right', 'head_back', 'face', 'face_three'):
    V.shoot(o, v, f'{R}/{v}_fix_clay.png', V.clay()); V.shoot(o, v, f'{R}/{v}_fix_tex.png'); V.shoot(w, v, f'{R}/{v}_fix_wire.png')
