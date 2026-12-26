"""Clean copy of the finished Ren for the repository: unused data removed, textures found next to the file."""
import bpy, os
D=os.path.abspath('BlenderSource/Ren')+'/'
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('Work/Ren/final/Ren_Final.blend'))
for i in list(bpy.data.images):
    if i.source=='FILE' and not i.users: bpy.data.images.remove(i)
bpy.data.orphans_purge(do_recursive=True)
for i in bpy.data.images:
    if i.source=='FILE': i.filepath='//'+os.path.basename(i.filepath.replace('\\','/'))
for o in bpy.data.objects: o.hide_render=o.hide_viewport=False; o.hide_set(False)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=D+'Ren_Final.blend',relative_remap=False)
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects: o.select_set(o.name.startswith('Ren_'))
bpy.ops.export_scene.fbx(filepath=D+'Ren_Final.fbx',use_selection=True,object_types={'MESH'},path_mode='STRIP',mesh_smooth_type='FACE',use_tspace=False,axis_forward='-Z',axis_up='Y')
print('EB',[(i.name,i.filepath) for i in bpy.data.images])
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=D+'Ren_Final.fbx')
print('EB back',[(o.name,sum(len(p.vertices)-2 for p in o.data.polygons),[round(v,3) for v in o.dimensions]) for o in bpy.data.objects if o.type=='MESH'])
