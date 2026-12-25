# Matched renders of Ren: same cameras, same neutral light, same materials for every model.
import bpy, os, math
from mathutils import Vector
W = os.path.join(os.path.abspath('.'), 'Work', 'Ren')
# name: (yaw from front toward his left, target height, width of the picture in model units, aspect w/h, pitch)
VIEWS = dict(front=(0, .5, 1.06, .62, 0), three=(40, .5, 1.06, .62, 0), side=(90, .5, 1.06, .62, 0), back=(180, .5, 1.06, .62, 0),
             head_front=(0, .905, .23, 1, 0), head_three=(40, .905, .23, 1, 0), head_side=(90, .905, .23, 1, 0), head_back=(180, .905, .23, 1, 0), head_right=(-90, .905, .23, 1, 0), head_three_r=(-40, .905, .23, 1, 0),
             face=(0, .88, .105, 1.25, 0), face_three=(40, .88, .105, 1.25, 0))
def setup(engine='CYCLES', samples=48):
    s = bpy.context.scene; s.render.engine = engine
    if engine == 'CYCLES':
        p = bpy.context.preferences.addons['cycles'].preferences
        for t in ('OPTIX', 'CUDA'):
            try:
                p.compute_device_type = t; p.get_devices(); ok = [d for d in p.devices if d.type == t]
                if ok:
                    for d in p.devices: d.use = d.type == t
                    s.cycles.device = 'GPU'; break
            except Exception as e: print('EB no', t, e)
        s.cycles.samples = samples; s.cycles.use_denoising = True; s.cycles.max_bounces = 3
    s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'; s.render.film_transparent = False; s.render.image_settings.file_format = 'PNG'
    w = s.world or bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); b.inputs[0].default_value = (.62, .62, .62, 1); b.inputs[1].default_value = .55
    c = bpy.data.objects.get('CAM') or bpy.data.objects.new('CAM', bpy.data.cameras.new('CAM'))
    if c.name not in s.collection.objects: s.collection.objects.link(c)
    c.data.type = 'ORTHO'; s.camera = c
    rig = bpy.data.objects.get('LIGHTS') or bpy.data.objects.new('LIGHTS', None)
    if rig.name not in s.collection.objects:
        s.collection.objects.link(rig)
        for n, rot, e in (('key', (52, 0, 38), 2.1), ('fill', (68, 0, -52), .75), ('rim', (60, 0, 170), .6)):
            l = bpy.data.objects.new('L_' + n, bpy.data.lights.new('L_' + n, 'SUN')); l.data.energy = e; l.data.angle = .35; l.rotation_euler = [math.radians(a) for a in rot]; l.parent = rig; s.collection.objects.link(l)
def flat(name, col, rough=.75):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .25; return m
def clay(): return flat('CLAY', (.50, .47, .44))
def shoot(o, view, out, mat=None, wire=None, res=900, light_follow=True, extra=()):
    s = bpy.context.scene; keep = [m for m in o.data.materials]
    for x in s.objects:
        if x.type == 'MESH': x.hide_render = x is not o and x not in extra
    s.view_layers[0].material_override = mat
    yaw, z, wd, asp, pitch = VIEWS[view]; c = s.camera; a = math.radians(yaw); d = Vector((math.sin(a), -math.cos(a), 0)); c.location = Vector((0, 0, z)) + d * 3; c.rotation_euler = (math.radians(90), 0, a); full = asp < 1
    # orthographic scale follows the longer side of the picture
    if full: s.render.resolution_y = int(res * 1.35); s.render.resolution_x = int(res * 1.35 * asp)
    else: s.render.resolution_x = int(res * asp); s.render.resolution_y = res
    c.data.ortho_scale = wd * (asp if asp > 1 else 1); s.render.resolution_percentage = 100
    c.data.clip_start = .01; c.data.clip_end = 10
    bpy.data.objects['LIGHTS'].rotation_euler = (0, 0, a if light_follow else 0); s.render.filepath = out; bpy.ops.render.render(write_still=True); s.view_layers[0].material_override = None
def wire_copy(o, thick=.00022):
    "a copy whose edges are real thin bars, so that the wire is hidden correctly by the surface"
    w = o.copy(); w.data = o.data.copy(); w.name = o.name + '_WIRE'; bpy.context.scene.collection.objects.link(w); w.data.materials.clear(); w.data.materials.append(flat('WIRE_FACE', (.60, .60, .62), .9)); w.data.materials.append(flat('WIRE_LINE', (.02, .03, .06), 1))
    m = w.modifiers.new('w', 'WIREFRAME'); m.use_replace = False; m.thickness = thick; m.use_even_offset = False; m.material_offset = 1; m.use_boundary = True; return w
