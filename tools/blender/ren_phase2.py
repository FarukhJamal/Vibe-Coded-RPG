# Phase 2, step 8: the model with its finished sheets, saved as ren_phase2.blend. Pictures: ren_phase2.py -- views...
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ren_view as V
W = V.W; T = os.path.join(W, 'phase2')
def material(m, folder=T):
    nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(b.outputs[0], o.inputs[0]); o.location.x = 300
    def tex(n, cs):
        p = os.path.join(folder, f'{m.name}_{n}.png')
        if not os.path.exists(p): return None
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p, check_existing=True); t.image.colorspace_settings.name = cs; t.location = (-700, -300 * len(nt.nodes)); return t.outputs[0]
    nt.links.new(tex('BaseColor', 'sRGB'), b.inputs['Base Color']); nt.links.new(tex('Roughness', 'Non-Color'), b.inputs['Roughness']); me_ = tex('Metallic', 'Non-Color')
    if me_: nt.links.new(me_, b.inputs['Metallic'])
    n = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tex('Normal', 'Non-Color'), n.inputs['Color']); nt.links.new(n.outputs[0], b.inputs['Normal']); b.inputs['Specular IOR Level'].default_value = .35
def load():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(W, 'ren_uv.blend')); o = bpy.data.objects['REN']
    for x in list(bpy.data.objects):
        if x is not o: bpy.data.objects.remove(x)
    import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update()      # points of two locks that lie exactly on each other move apart, or an importer would weld them
    for a, b in bmesh.ops.find_doubles(bm, verts=bm.verts, dist=2e-6)['targetmap'].items(): print('EB points moved apart at', a.co[:]); a.co += a.normal * 2e-5; b.co += b.normal * 2e-5
    bm.to_mesh(o.data); bm.free()
    for m in o.data.materials: material(m)
    c = (.0168, -.0400, .8706)
    for sd, nm in ((1, 'L'), (-1, 'R')): bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=.0132, location=(c[0] * sd, *c[1:]), rotation=(math.pi / 2, 0, 0)); e = bpy.context.object; e.name = 'EYE_' + nm; bpy.ops.object.shade_smooth(); e.data.materials.append(V.flat('EYE_WAIT', (.75, .73, .71), .5))
    return o
if __name__ == '__main__':
    o = load(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(W, 'ren_phase2.blend'), copy=True); a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; V.setup(samples=40); V.VIEWS.update(nk1=(62, .855, .10, 1.3, 0), nk2=(-62, .855, .10, 1.3, 0), eyes=(8, .872, .072, 1.6, 0)); e = [bpy.data.objects['EYE_L'], bpy.data.objects['EYE_R']]
    for v in a: V.shoot(o, v, os.path.join(W, 'renders', 'wip', 'p2_' + v + '.png'), res=1000, extra=e)
