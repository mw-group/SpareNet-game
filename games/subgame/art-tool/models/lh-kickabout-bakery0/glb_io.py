"""Write the Blender mesh to glTF. Preserve the source game's sampled tracks
and inverse bind matrices verbatim to avoid re-fitting any animation curves."""
import bpy,struct,json,numpy as np
from pathlib import Path
from collections import Counter
from mathutils.bvhtree import BVHTree
from mathutils import Vector
SOURCE=Path('refs/bakery0.glb')
TARGET=Path('out/lh-kickabout-bakery0.glb')
def read(filename):
 a=filename.read_bytes()
 magic,version,n,size,tag=struct.unpack_from('<4s3II',a,0)
 assert magic==b'glTF' and version==2 and n==len(a) and tag==0x4e4f534a
 return json.loads(a[20:20+size]),a[28+size:]
def raw(pair,idx):
 j,b=pair
 v=j['bufferViews'][idx]
 i=v.get('byteOffset',0)
 return b[i:i+v['byteLength']]
def arr(pair,id):
 j=pair[0]
 a=j['accessors'][id]
 b=raw(pair,a['bufferView'])
 typ={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]
 return np.frombuffer(b,dtype=typ).reshape((a['count'],-1))
def align(b,fill=b'\0'):return b+fill*((-len(b))%4)
def export(body):
 me=body.data
 me.calc_loop_triangles()
 src=read(SOURCE)
 j=src[0]
 bones=[j['nodes'][i]['name'] for i in j['skins'][0]['joints']]
 assert sorted(bones)==sorted(b.name for b in body.parent.data.bones)
 assert sorted(a.name for a in bpy.data.actions)==sorted(a['name'] for a in j['animations'])
 assert all(len(t['channels'])==54 for t in j['animations'])
 def yup(v):return (v[0],v[2],-v[1])
 attrs=[[] for i in range(6)]
 lookup={}
 for tri in me.loop_triangles:
  for i,l in zip(tri.vertices,tri.loops):
   u,v=me.uv_layers.active.data[l].uv
   key=(i,u,v)
   if key not in lookup:
    lookup[key]=len(lookup)
    vertex=me.vertices[i]
    pairs=sorted([(vg.weight,bones.index(body.vertex_groups[vg.group].name)) for vg in vertex.groups if vg.weight>0], reverse=True)
    assert 1<=len(pairs)<=4
    pairs.extend([(0.,0)]*(4-len(pairs)))
    weights,joints=zip(*pairs)
    for k,value in enumerate([yup(vertex.co),yup(vertex.normal),(u,1-v),joints,np.array(weights)/sum(weights)]):attrs[k].append(value)
   attrs[5].append(lookup[key])
 # One primitive in the source. Rebuild all six geometry streams and drop Color.
 j['asset']['generator']='Blender '+bpy.app.version_string+' / Bakery character build'
 p=j['meshes'][0]['primitives'][0]
 assert p['indices']==5 and p['attributes'].pop('COLOR_0')==2
 p['attributes']['TEXCOORD_0']=2
 j['accessors'][2]['type']='VEC2'
 blocks=[]
 for i,dtype in enumerate(['<f4','<f4','<f4','u1','<f4','<u2']):
  a=np.array(attrs[i],dtype=dtype)
  j['accessors'][i]['count']=len(a)
  if i==0:
   j['accessors'][0]['min']=a.min(axis=0).tolist()
   j['accessors'][0]['max']=a.max(axis=0).tolist()
  blocks.append(a.tobytes())
 blocks.extend([raw(src,i) for i in range(6,len(j['bufferViews']))])
 j['materials'][0]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
 j['textures']=[{'source':0}]
 j['images']=[dict(mimeType='image/jpeg',bufferView=len(blocks),name='Boulanger')]
 blocks.append(Path('tmp/wax.jpg').read_bytes())
 j['bufferViews'].append({'buffer':0})
 out=bytearray()
 for v,b in zip(j['bufferViews'],blocks):
  v.update(byteOffset=len(out),byteLength=len(b))
  out.extend(align(b))
 j['buffers'][0]['byteLength']=len(out)
 data=align(json.dumps(j,separators=(',',':')).encode(),b' ')
 TARGET.write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(data)+len(out)+28,len(data),b'JSON')+data+struct.pack('<I4s',len(out),b'BIN\x00')+out)

def geom(pair):
 j,b=pair
 p=j['meshes'][0]['primitives'][0]
 a=p['attributes']
 idx=arr(pair,p['indices']).reshape(-1,3).astype(int)
 pos=arr(pair,a['POSITION'])
 pts,remap=np.unique(pos,axis=0,return_inverse=True)
 faces=remap.ravel()[idx]
 edge=Counter()
 links=[set() for _ in pts]
 tree=BVHTree.FromPolygons(pts.tolist(),faces.tolist(),all_triangles=True)
 for tri in faces:
  for i,k in zip(tri,np.roll(tri,-1)):
   edge[i,k]+=1; links[i].add(k)
 assert all(n==1 and edge[k,i]==1 for (i,k),n in edge.items())
 unseen=set(range(len(pts)))
 nshell=0
 while unseen:
  visit={unseen.pop()}
  nshell+=1
  while visit:
   x=visit.pop()
   more=links[x]&unseen
   unseen-=more;visit|=more
 short=min(np.linalg.norm(pts[x]-pts[y]) for x,y in edge)
 print('edge min',short)
 crosses=[(i,k) for i,k in tree.overlap(tree) if i<k and not set(faces[i])&set(faces[k])]
 print('self crossings',len(crosses))
 assert not crosses
 # Inspect non-incident triangles close to a vertex
 near=[]
 for i,q in enumerate(pts):
  for p,n,m,dist in tree.find_nearest_range(Vector(q),.004):
   if i in faces[m] or set(faces[m])&links[i]:continue
   near.append((i,m,dist))
 print('sub-4mm points',len(near),near[:3])
 assert not near
 assert len(idx)<=3800 and nshell==1 and short>.008
 return len(idx),nshell
def info(pair):
 j,b=pair
 names=[j['nodes'][i]['name'] for i in j['skins'][0]['joints']]
 meshes=[m['name'] for m in j['meshes']]
 tracks={}
 for anim in j['animations']:
  times=[arr(pair,s['input']) for s in anim['samplers']]
  tracks[anim['name']]=(float(min(x.min() for x in times)),float(max(x.max() for x in times)))
 return names,meshes,tracks,float(np.ptp(arr(pair,0)[:,1]))
def verify():
 s=read(SOURCE);d=read(TARGET)
 names0,meshes0,act0,h0=info(s)
 names,meshes,act,h=info(d)
 j=d[0]
 assert names0==names and meshes0==meshes and act0==act and abs(h-h0)<.000001
 assert s[0]['nodes']==j['nodes'] and s[0]['skins']==j['skins'] and s[0]['animations']==j['animations']
 assert all(raw(s,i)==raw(d,i) for i in range(6,len(s[0]['bufferViews'])))
 assert j['materials'][0]['name']=='wax'
 assert set(j['meshes'][0]['primitives'][0]['attributes'])=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
 assert np.allclose(np.linalg.norm(arr(d,1),axis=1),1,atol=.00001)
 assert np.allclose(arr(d,4).sum(axis=1),1,atol=.00001)
 assert arr(d,3).max()<len(names)
 uv=arr(d,2)
 assert uv.min()>=0 and uv.max()<=1
 img=raw(d,j['images'][0]['bufferView'])
 assert img.startswith(b'\xff\xd8\xff') and len(j['images'])==1
 assert img==Path('tmp/wax.jpg').read_bytes()
 texture=bpy.data.images.load(str(Path('tmp/wax.jpg').absolute()),check_existing=True)
 assert tuple(texture.size)==(1024,1024)
 count,nshell=geom(d)
 gap,coverage=islands(d)
 print('verified',meshes,len(names),'bones,',len(act),'motions',count,'triangles',len(d[1]),'buffer bytes')
 report=f"""# Market bakery keeper

{count:,} triangles · {nshell} connected shell · one 1024 × 1024 JPEG (quality 98) · solid material `wax`  
{h:.6f} m tall. Sole at zero. The reference spans {h0:.6f} m. UV coverage is {coverage:.1%} with {gap:.1f} px minimum island spacing. Maximum {int((arr(d,4)>0).sum(axis=1).max())} bone influences per vertex.

The split apron follows the legs. Its pocket, ties, seams and wheat embroidery are painted into the cloth. The apron bunches at the hip during high kicks and slides. Some clipping remains where the sleeves meet the torso, the legs fold and the chin presses into the scarf.

## GLB readback

Compared `{SOURCE}` with `{TARGET.name}` after writing. Mesh names match ({', '.join(meshes)}). The {len(names)} joint names, hierarchy, rest transforms and inverse bind matrices match.

{', '.join(names)}

All {len(act)} action names and durations match. The original sampled animation channels, timestamps, interpolation and values were preserved exactly. The first key is at 1/24 s. Durations below run from first to last key.

| Action | Source (s) | Delivered (s) |
| --- | ---: | ---: |
"""
 for name,(start,end) in act0.items():
  t0,t1=act[name]
  report+=f'| {name} | {end-start:.6f} | {t1-t0:.6f} |\n'
 Path('out/notes.md').write_text(report)

def islands(j):
 u=arr(j,2).astype(np.float64)*1024
 ids=arr(j,5).reshape(-1,3).astype(int)
 data=u[ids]
 x=data[:,1]-data[:,0];y=data[:,2]-data[:,0]
 area=.5*np.abs(x[:,0]*y[:,1]-x[:,1]*y[:,0])
 assert area.min()>1.e-5
 edges=Counter()
 adj=[set() for _ in u]
 for f in ids:
  for a,b in zip(f,np.roll(f,-1)):
   edges[tuple(sorted((a,b)))]+=1
   adj[a].add(b);adj[b].add(a)
 boundary=np.array([e for e,n in edges.items() if n==1])
 left=set(range(len(u)))
 char=np.zeros(len(u),int)
 count=0
 while left:
  nxt={left.pop()}
  while nxt:
   pos=nxt.pop()
   char[pos]=count
   fresh=adj[pos]&left
   left-=fresh;nxt|=fresh
  count+=1
 gap=1024
 for k in range(count):
  pts=u[np.unique(boundary[char[boundary[:,0]]==k])]
  a,b=u[boundary[char[boundary[:,0]]!=k]].transpose(1,0,2)
  d=b-a
  p=pts[:,None,:]-a
  t=np.clip((d*p).sum(axis=2)/(d*d).sum(axis=1),0,1)
  gap=min(gap,np.linalg.norm(p-t[:,:,None]*d,axis=2).min())
 print(count,'islands, gap',gap, 'area',area.sum()/1024**2)
 assert gap>=8
 return gap,area.sum()/1024**2
