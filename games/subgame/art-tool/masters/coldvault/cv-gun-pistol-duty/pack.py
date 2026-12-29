"""Write GLB with the production rig's native joint indices, rest transforms and bind matrices."""
from shared import *
from form import handspace
from motion import quat
def export(parts,clips=None):
 vm=clips is not None
 title=('vm' if vm else 'w')+'-pistol-duty'
 out='out/'+title+'.glb'
 buf=bytearray()
 d={'asset':{'version':'2.0','generator':'Canyon Station / Blender 5.1'},'scene':0,'scenes':[{'nodes':[]}],
    'nodes':[],'meshes':[],'accessors':[],'bufferViews':[],'buffers':[],
    'materials':[dict(name='Blue phosphate',pbrMetallicRoughness=dict(baseColorTexture={'index':0},metallicRoughnessTexture={'index':2}),normalTexture={'index':1},occlusionTexture={'index':2})],
    'textures':[{'source':i,'sampler':0} for i in range(3)],
    'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}]}
 def view(data):
  i=len(d['bufferViews']);d['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(data)))
  buf.extend(data);buf.extend(bytes(-len(buf)%4));return i
 def add(v,dtype='<f',bounds=False):
  v=np.ascontiguousarray(v,dtype=dtype).reshape(len(v),-1)
  assert np.isfinite(v).all()
  a=dict(bufferView=view(v.tobytes()),componentType={'<f':5126,'<H':5123,'B':5121}[dtype],count=len(v),type={1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4',16:'MAT4'}[v.shape[1]])
  if bounds:a.update(min=v.min(0).tolist(),max=v.max(0).tolist())
  d['accessors'].append(a);return len(d['accessors'])-1
 d['images']=[dict(name=k,mimeType='image/jpeg',bufferView=view(open('tmp/'+k+'.jpg','rb').read())) for k in ('coating','normal','orm')]
 roots=d['scenes'][0]['nodes']
 if vm:
  d['nodes']=arms['nodes'][:49];roots.append(0)
  d['skins']=[dict(arms['skins'][0],inverseBindMatrices=add(readarms(arms['skins'][0]['inverseBindMatrices'])))]
  d['animations']=[]
  for clip,frames in clips.items():
   anim=dict(name=clip,samplers=[],channels=[]);d['animations'].append(anim)
   time=add(np.arange(len(frames),dtype=float)/30,bounds=True)
   for i,k in enumerate(names):
    T=np.array([inv(P[parents[k]])@P[k] if i else local[k] for P in frames])
    if 39<=i<=46:T=T@local[k]
    q=np.array([quat(rot(t)) for t in T])
    for f in range(1,len(q)):
     if q[f-1]@q[f]<0:q[f]*=-1
    for target,track in [('translation',T[:,:3,3]*.001),('rotation',q)]:
     anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=i,path=target)))
     anim['samplers'].append(dict(input=time,output=add(track),interpolation='LINEAR'))
 for group in ([[m] for m in parts] if vm else [parts]):
  label=group[0].name if vm else title
  coords=[];normals=[];uvs=[];ids=[];tangents=[]
  for m in group:
   verts=handspace(m.verts)
   if vm:verts=pts(rest['gun'],verts)
   verts=(verts@root)*.001
   R=np.diag([1,-1,-1])@(rot(rest['gun']).T if vm else np.eye(3))@root
   assert np.linalg.det(R)>.999
   N=m.normal@R;T=m.tangent@R;lookup={}
   for i,t in enumerate(m.tris):
    for j,a in enumerate(t):
     c=m.coords[i,j]
     # glTF has V down. Tangent +Y samples still point towards increasing Blender V.
     tangent=[*T[i,j],m.sign[i,j,0]]
     key=(a,*np.round(c,5),*np.round(N[i,j],5),*np.round(tangent,5))
     if key not in lookup:
      lookup[key]=len(coords)
      coords.append(verts[a]);normals.append(N[i,j]);uvs.append(c/4096)
      tangents.append(tangent)
     ids.append(lookup[key])
  attrs={'POSITION':add(coords,bounds=True),'NORMAL':add(normals),'TANGENT':add(tangents),'TEXCOORD_0':add(uvs)}
  if vm:
   attrs['JOINTS_0']=add(np.tile([names.index(group[0].bone),0,0,0],(len(coords),1)),'B')
   attrs['WEIGHTS_0']=add(np.tile([1,0,0,0],(len(coords),1)))
  node=dict(name=label,mesh=len(d['meshes']))
  if vm:node['skin']=0
  roots.append(len(d['nodes']));d['nodes'].append(node)
  d['meshes'].append(dict(name=label,primitives=[dict(attributes=attrs,indices=add(ids,'<H'),material=0)]))
 d['buffers']=[dict(byteLength=len(buf))]
 meta=json.dumps(d,separators=(',',':')).encode();meta+=b' '*(-len(meta)%4)
 blob=struct.pack('<4sIIII',b'glTF',2,28+len(meta)+len(buf),len(meta),0x4e4f534a)+meta+struct.pack('<I4s',len(buf),b'BIN\x00')+buf
 open(out,'wb').write(blob)
 print(out,len(blob))
 return out
