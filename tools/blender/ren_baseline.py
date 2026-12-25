# Phase 1, step 2: pictures of the untouched sources.
import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ren_view as V
bpy.ops.wm.open_mainfile(filepath=os.path.join(V.W, 'ren_sources.blend')); V.setup(); R = os.path.join(V.W, 'renders', 'p1_before'); os.makedirs(R, exist_ok=True)
H, L = bpy.data.objects['REN_HIGH'], bpy.data.objects['REN_RETOPO_SRC']; want = sys.argv[sys.argv.index('--') + 1:] or list(V.VIEWS)
for n, o in (('high', H), ('low', L)):
    for v in want: V.shoot(o, v, f'{R}/{v}_{n}_clay.png', V.clay()); V.shoot(o, v, f'{R}/{v}_{n}_tex.png')
w = V.wire_copy(L)
for v in want: V.shoot(w, v, f'{R}/{v}_low_wire.png')
print('EB done')
