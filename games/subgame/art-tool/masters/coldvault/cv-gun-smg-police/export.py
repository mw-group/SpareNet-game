"""Emit Blender loop triangles without changing joint axes or re-sampling the shared bind pose."""
import struct,json,math,os
from mathutils import Matrix
import numpy as np
from rig import arms,acc,bind,gunbind,basis,vec,mat,nodes,names

def export(shapes,clips=None):
 first=clips is not None
 label=('vm' if first else 'w')+'-smg-police'
 g={'asset':{'version':'2.0','generator':'Blender 5.1 / Indigo'},'scene':0,
 'scenes':[{'nodes':[0] if first else []}],'nodes':nodes.copy() if first else [],
 'accessors':[],'bufferViews':[],'meshes':[],
 'materials':[{'name':'Indigo steel','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicRoughnessTexture':{'index':2}},'normalTexture':{'index':1},'occlusionTexture':{'index':2}}],
 'textures':[{'source':j} for j in range(3)]}
 blob=bytearray()
 def pad():
  blob.extend(b'\0'*(-len(blob)%4))
 def push(data):
  pad()
  i=len(g['bufferViews']);g['bufferViews'].append({'buffer':0,'byteOffset':len(blob),'byteLength':len(data)})
  blob.extend(data)
  return i
 def array(a,dtype='f',bounds=False):
  array=np.asarray(a,dtype=dtype)
  kind={1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4',16:'MAT4'}[array.shape[-1] if array.ndim==2 else 1]
  b=push(array.tobytes())
  attr={'type':kind,'bufferView':b,'componentType':{'f':5126,'H':5123,'B':5121}[dtype],'count':len(array)}
  if bounds:
   attr['min']=np.atleast_1d(array.min(axis=0)).tolist()
   attr['max']=np.atleast_1d(array.max(axis=0)).tolist()
  g['accessors'].append(attr)
  return len(g['accessors'])-1
 if first:
  g['skins']=[dict(arms[0]['skins'][0],inverseBindMatrices=array(acc(arms,0)))]
  g['animations']=[]
  for name,clip in clips.items():
   a={'name':name,'channels':[],'samplers':[]}
   times=array(np.arange(len(clip))/30,bounds=True)
   for j in range(len(nodes)):
    q=np.array([Matrix(t[:3,:3].tolist()).to_quaternion()[:] for t in clip[:,j]])[:,[1,2,3,0]]
    for i in range(1,len(q)):
     if q[i-1]@q[i]<0:q[i]*=-1
    for path,d in [('translation',clip[:,j,:3,3]),('rotation',q)]:
     a['channels'].append({'target':{'node':j,'path':path},'sampler':len(a['samplers'])})
     a['samplers'].append({'input':times,'output':array(d),'interpolation':'LINEAR'})
   g['animations'].append(a)
 g['images']=[{'name':n,'bufferView':push(open('tmp/'+n+'.jpg','rb').read()),'mimeType':'image/jpeg'} for n in ('Indigo','Relief','Response')]
 trans=basis@gunbind if first else basis
 for group in ([[p] for p in shapes] if first else [shapes]):
  name='gun-'+group[0].name if first else label
  data=[];idx=[];lookup={}
  for p in group:
   pos=vec(trans,p.pos*.001)
   nor=p.cn@trans[:3,:3].T
   tang=p.tan[:,:,:3]@trans[:3,:3].T
   for k,face in enumerate(p.tri):
    for i,v in enumerate(face):
     a,b=p.uv[k,i]
     n=nor[k,i]
     t=tang[k,i]
     w=p.tan[k,i,3]
     key=(p.name,v,a,b,*n,*t,w)
     if key not in lookup:
      lookup[key]=len(data)
      data.append([*pos[v],*n,a,1-b,*t,w])
     idx.append(lookup[key])
  data=np.array(data)
  assert len(data)<65536
  at={'POSITION':array(data[:,:3],bounds=True),'NORMAL':array(data[:,3:6]),'TEXCOORD_0':array(data[:,6:8]),'TANGENT':array(data[:,8:12])}
  obj={'name':name,'mesh':len(g['meshes'])}
  if first:
   at['JOINTS_0']=array(np.tile([names.index(group[0].joint),0,0,0],(len(data),1)),'B')
   at['WEIGHTS_0']=array(np.tile([1.,0.,0.,0.],(len(data),1)))
   obj['skin']=0
  g['meshes'].append({'name':name,'primitives':[{'indices':array(idx,'H'),'attributes':at,'material':0}]})
  g['scenes'][0]['nodes'].append(len(g['nodes']));g['nodes'].append(obj)
 pad()
 g['buffers']=[{'byteLength':len(blob)}]
 s=json.dumps(g,separators=(',',':'),allow_nan=False).encode()
 s+=b' '*(-len(s)%4)
 with open('out/'+label+'.glb','wb') as f:
  f.write(struct.pack('<4sIIII',b'glTF',2,28+len(s)+len(blob),len(s),0x4e4f534a))
  f.write(s);f.write(struct.pack('<I4s',len(blob),b'BIN\0'));f.write(blob)
