import struct,os,numpy as np,json
from check import read
def shells(faces):
 groups={}
 def find(v):
  while groups.setdefault(v,v)!=v:
   groups[v]=groups[groups[v]]
   v=groups[v]
  return v
 for a,b,c in faces:
  groups[find(b)]=find(a);groups[find(c)]=find(a)
 from collections import Counter
 return Counter(find(a) for a,b,c in faces)
def glb(body,far):
 src,buf=read('refs/cv-moves.glb')
 data=bytearray()
 G={'asset':{'version':'2.0','generator':'Blender 5.1 / Driver character pipeline'},'buffers':[{}],'bufferViews':[],'accessors':[],'materials':[],'textures':[],'images':[],'meshes':[{'name':'body','primitives':[]}]}
 for k in ('nodes','scene','scenes','skins'):G[k]=src[k]
 def view(raw):
  data.extend(b'\0'*(-len(data)%4))
  G['bufferViews'].append(dict(byteOffset=len(data),byteLength=len(raw),buffer=0))
  data.extend(raw)
  return len(G['bufferViews'])-1
 remap={}
 def copyacc(i):
  if i not in remap:
   a=src['accessors'][i].copy()
   b=src['bufferViews'][a['bufferView']]
   off=b.get('byteOffset',0)
   a['bufferView']=view(buf[off:off+b['byteLength']])
   remap[i]=len(G['accessors']);G['accessors'].append(a)
  return remap[i]
 G['skins'][0]['inverseBindMatrices']=copyacc(0)
 if not far:
  G['animations']=src['animations']
  for a in G['animations']:
   for s in a['samplers']:
    for k in ('input','output'):s[k]=copyacc(s[k])
 def acc(values,dt='f',bbox=False):
  v=np.array(values,dt)
  count=len(v)
  typ='SCALAR' if v.ndim==1 else 'VEC'+str(v.shape[1])
  att=dict(componentType={'f':5126,'B':5121,'H':5123}[dt],count=count,type=typ,bufferView=view(v.tobytes()))
  if bbox:att.update(min=v.min(0).tolist(),max=v.max(0).tolist())
  G['accessors'].append(att);return len(G['accessors'])-1
 def tex(path):
  k=len(G['images'])
  G['images'].append(dict(mimeType='image/jpeg',bufferView=view(open(path,'rb').read())))
  G['textures'].append({'source':k});return {'index':k}
 mesh=body.data;mesh.calc_loop_triangles();uv=mesh.uv_layers.active.data
 names={src['nodes'][n]['name']:i for i,n in enumerate(src['skins'][0]['joints'])}
 bone={group.index:names.get(group.name,0) for group in body.vertex_groups}
 def xyz(a):return (a[0],a[2],-a[1])
 for mat,name in enumerate(['body'] if far else ['body','head']):
  col,nor,orm=[tex('tmp/'+k+('far' if far else str(mat))+'.jpg') for k in ['color','normal','orm']]
  G['materials'].append(dict(name=name,pbrMetallicRoughness=dict(baseColorTexture=col,metallicRoughnessTexture=orm),normalTexture=nor,occlusionTexture=orm))
  vert={};positions=[];ns=[];st=[];joints=[];weights=[];idx=[]
  for f in mesh.loop_triangles:
   if f.material_index!=mat and not far:continue
   for l in f.loops:
    i=mesh.loops[l].vertex_index;p=mesh.vertices[i];u,v=uv[l].uv;key=i,u,v
    if key not in vert:
     vert[key]=len(vert)
     positions.append(xyz(p.co));ns.append(xyz(p.normal));st.append([u,1-v])
     w=sorted([(g.weight,bone[g.group]) for g in p.groups if g.weight>0],reverse=True)[:4]
     if not w:w=[(1,1)]
     w+=[(0.,0)]*(4-len(w));s=sum(t for t,b in w)
     joints.append([b for t,b in w]);weights.append([t/s for t,b in w])
    idx.append(vert[key])
  att=dict(POSITION=acc(positions,bbox=True),NORMAL=acc(ns),TEXCOORD_0=acc(st),JOINTS_0=acc(joints,'B'),WEIGHTS_0=acc(weights))
  G['meshes'][0]['primitives'].append(dict(attributes=att,indices=acc(idx,'H'),material=mat))
 data.extend(b'\0'*(-len(data)%4));G['buffers'][0]['byteLength']=len(data)
 js=json.dumps(G,separators=(',',':')).encode();js+=b' ' * (-len(js)%4)
 filename='out/cv-rob-4'+('-far' if far else '')+'.glb'
 with open(filename,'wb') as f:
  f.write(struct.pack('<4sIIII',b'glTF',2,28+len(js)+len(data),len(js),0x4e4f534a));f.write(js)
  f.write(struct.pack('<II',len(data),0x004e4942));f.write(data)
 parts=shells([tuple(t.vertices) for t in mesh.loop_triangles])
 print(filename,len(mesh.loop_triangles),len(parts),parts.most_common(4),os.path.getsize(filename),flush=True)
 return [len(mesh.loop_triangles),len(parts)]
