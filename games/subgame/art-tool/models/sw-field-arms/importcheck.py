# Round trip through Blender's stock importer, independently of the proof stage.
import bpy
from pathlib import Path
for key in makers:
 path=Path('out/sw-'+key+'.glb').resolve()
 data,attr,_=read(path)
 assert len(data['nodes'])==len(data['meshes'])
 assert not (set(data)&{'lights','cameras','skins','animations'})
 assert all('KHR_materials_unlit' in m['extensions'] for m in data['materials'])
 assert all(set(n)=={'mesh','name'} for n in data['nodes'])
 assert all('targets' not in m['primitives'][0] for m in data['meshes'])
 bpy.ops.wm.read_factory_settings(use_empty=True)
 result=bpy.ops.import_scene.gltf(filepath=str(path),merge_vertices=True)
 assert 'FINISHED' in result
 objects=[o for o in bpy.data.objects if o.type=='MESH']
 assert objects
 for ob in objects:
  assert ob.data.uv_layers and not ob.data.color_attributes
  assert not ob.data.shape_keys
  assert abs(ob.scale.length-3**.5)<.00001
  print('IMPORTED',key,ob.name,len(ob.data.polygons), [round(d,4) for d in ob.dimensions])
 print('SCENES',data['scenes'])
