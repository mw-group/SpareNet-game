import bpy,struct,json,os,numpy as np
from inspectref import read
path='out/lh-answerisle-ines.glb'
def unpack(p):
 raw=open(p,'rb').read();n=struct.unpack_from('<I',raw,12)[0]
 return json.loads(raw[20:20+n]),bytearray(raw[28+n:])
def glb(p,g,bin):
 bin+=bytes(-len(bin)%4)
 g['buffers']=[{'byteLength':len(bin)}]
 header=json.dumps(g,separators=(',',':')).encode()
 header+=b' '*(-len(header)%4)
 with open(p,'wb') as f:
  f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(bin),len(header),b'JSON'))
  f.write(header);f.write(struct.pack('<I4s',len(bin),b'BIN\x00'));f.write(bin)
def export(obj,rig):
 bpy.ops.object.select_all(action='DESELECT')
 obj.select_set(True);rig.select_set(True)
 bpy.context.view_layer.objects.active=rig
 rig.data.pose_position='POSE'
 bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/scene.glb'),use_selection=True,export_cameras=False,export_lights=False,export_format='GLB',export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_step=1,export_yup=True,export_image_format='JPEG',export_jpeg_quality=99,export_morph=False,export_tangents=False)
 g,b=unpack('tmp/scene.glb');src,sb=unpack('refs/ines.glb')
 print('blender output',g['meshes'],g['materials'],g['skins'],[n['name'] for n in g['nodes']],[(a['name'],len(a['samplers'])) for a in g['animations']])
 # Preserve original samples verbatim, including subframe end times and constant STEP channels.
 # Repack using the exported Blender surface, and the source's exact bind matrices and actions.
 out=dict(asset={'version':'2.0','generator':'Blender 5.1 / Ines'},accessors=[],bufferViews=[],meshes=g['meshes'],scene=src['scene'],scenes=src['scenes'],nodes=src['nodes'],skins=src['skins'],animations=src['animations'],images=g['images'],textures=g['textures'],materials=g['materials'])
 if 'samplers' in g:out['samplers']=g['samplers']
 buf=bytearray()
 def view(data,v):
  buf.extend(bytes(-len(buf)%4))
  out['bufferViews'].append(dict(v,buffer=0,byteOffset=len(buf),byteLength=len(data)))
  buf.extend(data)
  return len(out['bufferViews'])-1
 cache={}
 def copy(i,original=True,joints=False):
  key=(i,original)
  if key in cache:return cache[key]
  js,bb=(src,sb) if original else (g,b)
  access=js['accessors'][i];v=js['bufferViews'][access['bufferView']];off=v.get('byteOffset',0)
  data=bb[off:off+v['byteLength']]
  if joints:
   order=[src['nodes'][j]['name'] for j in src['skins'][0]['joints']]
   remap=[order.index(g['nodes'][j]['name']) for j in g['skins'][0]['joints']]
   q=np.frombuffer(data,dtype={5121:'u1',5123:'<u2'}[access['componentType']])
   data=np.array(remap,dtype=q.dtype)[q].tobytes()
  out['accessors'].append(dict(access,bufferView=view(data,v)))
  cache[key]=len(out['accessors'])-1
  return cache[key]
 for me in out['meshes']:
  me['name']='body'
  for prm in me['primitives']:
   prm['attributes']={name:copy(i,False,name=='JOINTS_0') for name,i in prm['attributes'].items()}
   prm['indices']=copy(prm['indices'],False)
 for skin in out['skins']:skin['inverseBindMatrices']=copy(skin['inverseBindMatrices'])
 for a in out['animations']:
  for s in a['samplers']:
   for k in ['input','output']:s[k]=copy(s[k])
   # Required glTF time bounds are metadata. Keep original time arrays byte for byte.
   a_in=out['accessors'][s['input']]
   start=out['bufferViews'][a_in['bufferView']]['byteOffset']+a_in.get('byteOffset',0)
   a_in.update(min=[struct.unpack_from('<f',buf,start)[0]],
               max=[struct.unpack_from('<f',buf,start+4*(a_in['count']-1))[0]])
 for im in out['images']:
  im['bufferView']=view(open('tmp/paint.jpg','rb').read(),{})
  im['mimeType']='image/jpeg';im['name']='Ines'
 glb(path,out,buf)
 verify()
def verify():
 g,get=read(path);s,ref=read('refs/ines.glb')
 bones=lambda g:[g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
 names=lambda g,k:[a['name'] for a in g[k]]
 assert bones(s)==bones(g) and s['nodes']==g['nodes'] and names(s,'meshes')==names(g,'meshes') and names(s,'materials')==names(g,'materials')
 assert np.array_equal(get(g['skins'][0]['inverseBindMatrices']),ref(s['skins'][0]['inverseBindMatrices']))
 assert names(g,'animations')==names(s,'animations')
 table=[]
 for anim,orig in zip(g['animations'],s['animations']):
  assert anim['channels']==orig['channels']
  def length(a,getter):return max(float(getter(p['input']).max()) for p in a['samplers'])
  for sam,sm in zip(anim['samplers'],orig['samplers']):
   assert sam.get('interpolation')==sm.get('interpolation')
   for k in ['input','output']:assert np.array_equal(get(sam[k]),ref(sm[k]))
  table.append('| %s | %.6f | %.6f |'%(anim['name'],length(orig,ref),length(anim,get)))
 p=g['meshes'][0]['primitives'][0];a=p['attributes']
 assert set(a)=={'POSITION','NORMAL','JOINTS_0','WEIGHTS_0','TEXCOORD_0'}
 assert np.allclose(get(a['WEIGHTS_0']).sum(1),1,atol=1e-5)
 pts=get(a['POSITION'])
 tri=len(get(p['indices']))//3
 (_,ind)=np.unique(pts,axis=0,return_inverse=True)
 ids=ind.reshape(-1)[get(p['indices']).reshape(-1,3)]
 from collections import Counter
 edges=Counter(tuple(sorted([f[j-1],f[j]])) for f in ids for j in range(3))
 assert set(edges.values())=={2}
 adj=[set() for _ in range(ind.max()+1)]
 for i,j in edges:adj[i].add(j);adj[j].add(i)
 left=set(range(len(adj)));ns=0
 while left:
  stack=[left.pop()];ns+=1
  while stack:
   i=stack.pop()
   for k in adj[i].intersection(left):stack.append(k);left.remove(k)
 print('readback',tri,'triangles',pts.min(0),pts.max(0),ns,'shells')
 text=f"""# Ines

{tri:,} triangles in {ns} connected, closed shell after welding UV splits. Height {np.ptp(pts[:,1]):.6f} m. One embedded 1024 × 1024 JPEG supplies the base colour. All highlights and shadows are painted into it.

## GLB comparison

Read back both files. Both have the mesh `body` and material `wax`. Both use the same seven bones ({', '.join(bones(g))}). Parentage, rest transforms and inverse bind matrices match. The ten actions match in name, channel targets, interpolation, sample times and values. The lengths below run from time zero to the last sample, in seconds.

| Action | Reference | Delivered |
| --- | ---: | ---: |
"""+"\n".join(table)+"\n"
 text+="""
## Art notes

I interpreted the tan front panel as a gardener’s apron pocket and repeated the gold flower clip in its embroidery. The fingers still read as a group from behind. I’d like a softer bend at the shoulders when both arms go up.

Rebuild with `node blender.mjs make.py` from the project folder. The script bakes the texture, exports the skinned mesh, preserves the reference animation samples, reads back the GLB and renders the sheet.
"""
 with open('out/notes.md','w') as f:f.write(text)
