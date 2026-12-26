import bpy,os,sys
from movement import *
def verify():
 doc,buff=glb('out/sw-grinder.glb')
 print('joints match',all(doc['nodes'][i]==nodes[i] for i in skin['joints']),flush=True)
 for mm in doc['meshes']:
  print(mm['name'],doc['accessors'][mm['primitives'][0]['indices']]['count']//3)
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
 scene.render.fps=30;scene.view_settings.view_transform='Standard'
 scene.render.engine='BLENDER_WORKBENCH';scene.display.shading.light='FLAT';scene.display.shading.color_type='TEXTURE'
 bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/sw-grinder.glb'))
 rig=bpy.data.objects['sw-human']
 print([(a.name,tuple(a.frame_range),[s.name_display for s in a.slots]) for a in bpy.data.actions])
 print('arm',len(rig.data.bones),[(t.name,t.mute) for t in rig.animation_data.nla_tracks])
 print('mesh',[(o.name,o.type,len(o.data.vertices) if o.type=='MESH' else None) for o in scene.objects])
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 for key,time in [('stay',0),('stay',150),('talk2',70),('gives',46)]:
  act=next(a for a in bpy.data.actions if a.name.split('_')[0]==key or a.name.split('|')[0]==key)
  rig.animation_data.action=act
  scene.frame_set(time)
  print('bone pos',key,time)
  for bone in ['handL','handR','head','foreL']:
   p=rig.pose.bones[bone].head
   print(bone,tuple(np.round(np.array(p)*[1000,-1000,1000],2)),motion(key,time)[1][bone].round(2))
