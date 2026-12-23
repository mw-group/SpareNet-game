"""Blender export and lossless round trip of the authored animation streams."""
import os,bpy,json,struct,numpy as np
from inspectglb import read
from preserve import clips,curves,stream,region
import rig
def export(o,arm):
 rig.action(arm,None,1)
 bpy.ops.object.select_all(action='DESELECT')
 for ob in (arm,o):ob.select_set(True)
 bpy.context.view_layer.objects.active=arm
 arm.data.pose_position='POSE'
 bpy.ops.export_scene.gltf(filepath=os.path.abspath("tmp/model.glb"),use_selection=True,export_format='GLB',
    export_apply=False,export_yup=True,export_force_sampling=True,export_animation_mode='ACTIONS',export_animations=True,
    export_frame_step=1,export_frame_range=False,export_morph=False,export_lights=False,export_cameras=False,export_anim_single_armature=True,
    export_texcoords=True,export_normals=True,export_vertex_color='NONE',export_skins=True,export_influence_nb=4,
    export_optimize_animation_size=False,export_rest_position_armature=True,export_image_format='JPEG',export_loglevel=-1)
 rig.action(arm,None,1)
 model,bin0=read('tmp/model.glb')
 ref,b=read('refs/hanne.glb')
 assert clips(model)==clips(ref),(clips(model),clips(ref))
 assert curves(model).keys()==curves(ref).keys()
 assert [model['nodes'][j]['name'] for j in model['skins'][0]['joints']]==[ref['nodes'][j]['name'] for j in ref['skins'][0]['joints']]
 assert len(model['meshes'])==len(model['materials'])==len(model['images'])==1
 assert model['materials'][0]['name']=='body'
 # Blender and glTF can disagree in the least significant bits of a quaternion.
 # Retain the exact action samples and inverse binds after checking names and times.
 p=model['meshes'][0]['primitives'][0]
 attrib=p['attributes']
 assert set(attrib)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
 new=[attrib[k] for k in ('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0')]+[p['indices']]
 assert all(a['bufferView']==i for i,a in enumerate(ref['accessors']))
 dst=dict(ref)
 for key in ['materials','images','textures','samplers','meshes','asset']:
  if key in model:dst[key]=model[key]
  elif key in dst:del dst[key]
 dst['meshes'][0]['name']='body'
 p['attributes']={k:new.index(i) for k,i in attrib.items()}
 p['indices']=5
 data=bytearray()
 def append(chunk):
  data.extend(chunk);data.extend(b'\0'*(-len(data)%4))
 views=[];access=[]
 for j in range(len(ref['accessors'])):
  g,d,i=(model,bin0,new[j]) if j<6 else (ref,b,j)
  a=g['accessors'][i];v=a['bufferView']
  views.append(dict(g['bufferViews'][v],byteOffset=len(data)))
  access.append(dict(a,bufferView=j))
  append(d[region(g,v)])
 img=open('tmp/paint.jpg','rb').read()
 assert img[:2]==b'\xff\xd8' and len(img)<=260000
 dst['images']=[dict(name='Hanne',mimeType='image/jpeg',bufferView=len(views))]
 views.append(dict(buffer=0,byteOffset=len(data),byteLength=len(img)))
 append(img)
 dst['bufferViews']=views;dst['accessors']=access
 dst['buffers']=[dict(byteLength=len(data))]
 header=json.dumps(dst,separators=(',',':')).encode()
 header+=b' '*(-len(header)%4)
 path='out/hanne.glb'
 with open(path,'wb') as f:
  f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(data),len(header),b'JSON'))
  f.write(header);f.write(struct.pack('<I4s',len(data),b'BIN\0'));f.write(data)
 verify(path)
def verify(path):
 original,src=read('refs/hanne.glb')
 g,b=read(path)
 assert g['skins']==original['skins'] and g['nodes']==original['nodes']
 assert g['animations']==original['animations']
 print('Action names and lengths from both files, seconds')
 for name,(start,end) in clips(original).items():
  t,u=clips(g)[name]
  print(name,end-start,u-t)
 assert clips(g)==clips(original)
 for i in range(6,len(g['accessors'])):assert np.array_equal(stream(g,b,i),stream(original,src,i)),i
 assert len(g['skins'][0]['joints'])==18
 assert 'cameras' not in g and 'extensionsRequired' not in g
 assert np.max(abs(stream(g,b,4).sum(1)-1))<.00001
 assert np.max(abs(np.linalg.norm(stream(g,b,1),axis=1)-1))<.0001
 assert stream(g,b,2).min()>0 and stream(g,b,2).max()<1
 print('GLB bytes',os.path.getsize(path),'JPEG bytes',g['bufferViews'][-1]['byteLength'],'triangles',len(stream(g,b,5))//3,'bounds',stream(g,b,0).min(0),stream(g,b,0).max(0))
 assert abs(stream(g,b,0)[:,1].max()-1.69)<.0001
 assert len(stream(g,b,5))<=3500*3
 assert os.path.getsize(path)<500000
def reopen():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene;sc.render.fps=24
 bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/hanne.glb'))
 o=bpy.data.objects['body'];arm=bpy.data.objects['hanne']
 assert len(arm.data.bones)==18 and o.parent==arm
 assert not o.data.color_attributes and not o.data.shape_keys
 assert len(o.data.uv_layers)==1 and len(o.data.materials)==1
 assert max(len(v.groups) for v in o.data.vertices)<=4
 assert len(bpy.data.actions)==3
 assert o.data.materials[0].name=='body'
 tex=next(n.image for n in o.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
 assert tuple(tex.size)==(1024,1024)
 rig.action(arm,None,1)
 return o,arm

def report():
 g,b=read('out/hanne.glb')
 pos=stream(g,b,0)
 faces=stream(g,b,5).reshape(-1,3)
 uv=stream(g,b,2)*1024
 _,weld=np.unique(pos,axis=0,return_inverse=True)
 def groups(ids):
  adj=[set() for _ in range(ids.max()+1)]
  for tri in ids:
   for i in tri:adj[i].update(tri)
  free=set(range(len(adj)))
  while free:
   chunk=[free.pop()]
   for j in chunk:
    ns=free&adj[j];chunk.extend(ns);free-=ns
   yield chunk
 islands=list(groups(faces))
 bounds=[(uv[ix].min(0),uv[ix].max(0)) for ix in islands]
 gap=min(np.linalg.norm(np.maximum(np.maximum(a-d,c-b),0)) for i,(a,b) in enumerate(bounds) for c,d in bounds[:i])
 assert gap>=8
 chunks=list(groups(weld.reshape(-1)[faces]))
 assert len(chunks)==2
 # Every edge, including the ones split at texture seams, has precisely
 # one partner with opposite winding in the exported file.
 vf=weld.reshape(-1)[faces]
 e=np.stack((vf,vf[:,[1,2,0]]),axis=-1).reshape(-1,2)
 assert len(np.unique(e,axis=0))==len(e)
 assert np.all(np.unique(np.sort(e,axis=1),axis=0,return_counts=True)[1]==2)
 assert np.all(np.ptp(pos,axis=0)>0) and abs(pos[:,1].min())<1e-6
 counts=sorted((int(np.sum(np.isin(weld.reshape(-1)[faces[:,0]],ix))) for ix in chunks),reverse=True)
 a,d,c=pos[faces].transpose(1,0,2)
 assert np.all((np.cross(d-a,c-a)*stream(g,b,1)[faces].mean(1)).sum(1)>0)
 assert np.linalg.norm(pos[faces]-pos[faces[:,[1,2,0]]],axis=2).min()>=.01
 print('Shell faces',counts,'atlas charts',len(islands),'spacing',gap)
 jpeg=g['bufferViews'][g['images'][0]['bufferView']]['byteLength']
 with open('out/notes.md','w') as f:
  f.write(f"""# Hanne · Smith and dealer

{len(faces):,} triangles across two closed shells. The continuous figure uses {counts[0]:,} triangles and the hip hammer with its leather keeper uses {counts[1]}. One mesh and one material, both named `body`.

The {os.path.getsize('out/hanne.glb'):,}-byte GLB contains one 1024 × 1024 base colour JPEG of {jpeg:,} bytes. Its {len(islands)} UV islands have at least {gap:.0f} pixels between them.

Hanne stands 1.69 m tall. The export matches all 18 original bones, inverse binds and animation samples. The loops are `idle` (4 s), `talk` (2.75 s) and `wave` (1.25 s).

**What I'd refine**  
The lock tips still show a few flat edges in profile. The glove fingers rely on painted grooves, and the original rig leaves the smile fixed during `talk`.

Rebuild from the project folder with `node blender.mjs make.py`. The sheet shows the reimported GLB unlit. Its top row uses frame 70 of `idle`.
""")
