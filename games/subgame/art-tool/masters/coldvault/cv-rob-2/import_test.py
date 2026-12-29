from math import radians,cos,sin,pi,floor
import json
exec(open("pose.py").read())
def getarr(seq,prop,n=1,typ=np.float32):
 a=np.empty(len(seq)*n,typ);seq.foreach_get(prop,a);return a.reshape(-1,n)
for far in (False,True):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene;sc.render.fps=30
 bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/cv-rob-2'+('-far' if far else '')+'.glb'),bone_heuristic='BLENDER')
 ob=next(o for o in sc.objects if o.type=='MESH')
 rig=next(o for o in sc.objects if o.type=='ARMATURE')
 print('Re-import',ob.name,'vertices',len(ob.data.vertices),'faces',len(ob.data.polygons),'bones',len(rig.data.bones),'actions',len(bpy.data.actions))
 assert len(rig.data.bones)==40 and len(bpy.data.actions)==(0 if far else 42)
 for m in ob.data.materials:
  nodes=m.node_tree.nodes
  bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
  nodes.active=bs.inputs['Base Color'].links[0].from_node
 rig.animation_data_clear();rig.data.pose_position='REST'
 exec(open('stage.py').read())
 wb()
 shot('return'+str(int(far)),7,520,980)
 for az in [-44,0,125]:
  for d in [15,40]:
   shot('distance%d_%d_%d'%(d,az,int(far)),az,int(1280/d),int(1920/d),2.)
 if not far:
  for j,name in enumerate(['rifle-fire','crouch-f','glad','out-back']):
   pose(name,.36)
   h,target=fitcam(-38,5,1.09,.76)
   shot('roundtrip'+str(j),-38,456,600,h,target,5)
