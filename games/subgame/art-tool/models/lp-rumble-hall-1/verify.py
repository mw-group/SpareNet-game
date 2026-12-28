import struct,json,numpy as np
from collections import Counter
def read(path):
 d=open(path,'rb').read()
 assert d[:4]==b'glTF'
 l=struct.unpack_from('<I',d,12)[0]
 j=json.loads(d[20:20+l])
 def buf(i):
  v=j['bufferViews'][i]
  off=28+l+v.get('byteOffset',0)
  return d[off:off+v['byteLength']]
 def get(i):
  a=j['accessors'][i]
  return np.frombuffer(buf(a['bufferView']),offset=a.get('byteOffset',0),dtype={5126:'<f',5123:'<H',5125:'<I'}[a['componentType']]).reshape(a['count'],-1)
 meta={};obs=[]
 for n in j['nodes']:
  assert set(n)=={'name','mesh'}
  m=j['meshes'][n['mesh']];pr,=m['primitives']
  mat=j['materials'][pr['material']]
  pts=get(pr['attributes']['POSITION']).astype(float)
  ts=get(pr['indices']).reshape(-1,3).astype(int)
  meta[n['name']]=(m['name'],mat['name'])
  print(path,n['name'],meta[n['name']],pts.min(0),pts.max(0),np.ptp(pts,axis=0),len(ts))
  if 'out/' in path:
   assert 'targets' not in pr and set(pr['attributes'])=={'NORMAL','POSITION','TEXCOORD_0'}
   assert abs(np.linalg.norm(get(pr['attributes']['NORMAL']),axis=1)-1).max()<1.e-5
   assert j['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]['source']==0
   uv=get(pr['attributes']['TEXCOORD_0'])[ts].astype(float)
   assert uv.min()>0 and uv.max()<1
   delta=uv[:,1:]-uv[:,0:1]
   area=np.abs(np.linalg.det(delta))
   assert area.min()>1.e-12

  obs.append((pts,ts))
 if 'out/' in path:
  pic,=j['images']
  assert pic['mimeType']=='image/jpeg'
  assert buf(pic['bufferView'])==open('tmp/Aurora.jpg','rb').read()
  assert not set(j)&{'cameras','skins','animations'} and j['extensionsUsed']==['KHR_materials_unlit']
 return meta,obs
def weld(data):
 v=np.concatenate([p for p,t in data])
 t=np.concatenate([t+sum(len(p) for p,ts in data[:i]) for i,(_,t) in enumerate(data)])
 pos,fac=np.unique(v,axis=0,return_inverse=True)
 return pos,fac.flatten()[t]
def shells(pt):
 p,t=weld([pt]);parent=list(range(len(p)))
 def root(i):
  while parent[i]!=i:
   parent[i]=parent[parent[i]];i=parent[i]
  return i
 for a,b,c in t:
  parent[root(b)]=root(a);parent[root(c)]=root(a)
 groups=Counter(root(i) for i in range(len(p)))
 print(len(groups),'shells')
 return len(groups)
def checkpairs(obs):
 from mathutils.bvhtree import BVHTree
 v,t=weld(obs)
 # broad phase. Coplanar contact and projected overlaps tested on the stored triangles.
 tree=BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True,epsilon=.00505)
 pairs=np.array(tree.overlap(tree))
 rec=pairs[pairs[:,0]<pairs[:,1]]
 geom=v[t]
 def normal(a):
  return np.cross(a[...,1,:]-a[...,0,:],a[...,2,:]-a[...,0,:])
 def unit(n):return n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1.e-20)
 def dot(x,y):return (x*y).sum(-1)
 n=normal(geom);print('minimum face area',np.linalg.norm(n,axis=-1).min()/2)
 nn=unit(n)
 edges={}
 for j,row in enumerate(t):
  for a,b in zip(row,np.roll(row,-1)):
   edges.setdefault((min(a,b),max(a,b)),[]).append((a,j))
 errs=[]
 for e,l in edges.items():
  if len(l)==2 and l[0][0]==l[1][0] or len(l)>2:errs.append(l)
 print('edge winding mismatches',len(errs))
 if errs:
  for l in errs[:4]:print('winding',l,geom[[i for a,i in l]].round(4))
 def overlap(A,B):
  a=A[:,:,:,None];b=B[:,:,:,None]
  ax=unit(np.cross(np.roll(A,-1,axis=1)-A,unit(normal(A))[:,None,:]))
  ay=unit(np.cross(np.roll(B,-1,axis=1)-B,unit(normal(A))[:,None,:]))
  axes=np.concatenate((ax,ay),axis=1).transpose(0,2,1)
  a=A@axes;b=B@axes
  return np.minimum(a.max(1)-b.min(1),b.max(1)-a.min(1)).min(-1)>1.e-6
 i,j=rec.T
 same=dot(nn[i],nn[j]);gap=np.max(np.abs(dot(geom[i]-geom[j,0,None],nn[j,None])),axis=1)
 mask=((same>.994)&(gap<.004999))|((same<-.99999)&(gap<1.e-6))
 close=rec[mask];i,j=close.T
 close=close[overlap(geom[i],geom[j])]
 print('parallel overlap suspects',len(close))
 for i,j in close[:6]:print([i,j],geom[[i,j]].round(5))
 def crosses(a,b):
  n=unit(normal(b))
  d=dot(a-b[:,0,None,:],n[:,None,:]);e=np.roll(d,-1,axis=1)
  k,m=np.where((d*e<0)&(np.minimum(abs(d),abs(e))>1.e-6))
  X=a[k,m]+(a[k,(m+1)%3]-a[k,m])*(d[k,m]/(d[k,m]-e[k,m]))[:,None]
  test=dot(np.cross(unit(np.roll(b[k],-1,axis=1)-b[k]),X[:,None,:]-b[k]),n[k,None,:])
  return k[test.min(1)>1.e-6]
 i,j=rec.T
 hits=rec[np.unique(np.r_[crosses(geom[i],geom[j]),crosses(geom[j],geom[i])])]
 print('intersecting',len(hits))
 for i,j in hits[:6]:print([i,j],geom[[i,j]].round(5))
 return len(close),len(hits)
def go(test=False):
 m,r=read('refs/hall1.glb');names,obs=read('out/hall1.glb')
 assert m==names
 ss=[shells(x) for x in obs]
 if test:print(checkpairs(obs))
 return m,r,obs,ss
if __name__=='__main__':go()

def gameplay(data):
 # Cast along the three glTF axes, independently against each file.
 from mathutils.bvhtree import BVHTree
 p,t=weld(data)
 tree=BVHTree.FromPolygons(p.tolist(),t.tolist(),all_triangles=True)
 hits=[]
 def hit(pt,ax,direction):
  v=[0.,0.,0.];v[ax]=direction
  loc,n,i,dist=tree.ray_cast(pt,v)
  assert loc is not None,(pt,v)
  hits.append(loc[ax])
 for side in [-1,1]:
  for z in [-8.16,-5.22,-3.45,-.89,-.23]:
   hit((side*.331,1,z),1,-1)
  hit((side*.14,1,-.028),1,-1)
  for z in [.73,2.41,3.28,4.67,5.53,6.11,7.68,8.55,10.65,11.777,12.908,13.5,14.66,16.74,17.22]:
   hit((side*1.13,1,z),1,-1)
   hit((0,.024,z),0,side)
   hit((side*.802,1,z),1,-1)
  for z in [17.5,17.87,18.36,19.9]:
   hit((0,.317,z),0,side)
  hit((side*.37,.45,17.51),1,1)
 for y in [.201,.64,.93]:
  hit((0,y,16),2,1)
 hit((.411,.53,19.85),1,-1)
 return np.array(hits)
def finish():
 m,r,obs,ss=go()
 assert checkpairs(obs)==(0,0)
 def bbox(p):return np.array([p.min(0),p.max(0)])
 a=gameplay(r);b=gameplay(obs)
 err=max(abs(a-b))
 print('Contact tests',len(a),'max delta',err)
 assert err<1.e-5
 delta=max(np.max(np.abs(bbox(p)-bbox(q))) for (p,_),(q,_) in zip(r,obs))
 assert delta<1.e-6
 total=sum(len(t) for p,t in obs)
 assert total<=14550
 def triple(v):return ', '.join(f'{x:.6f}' for x in v)
 rows=[]
 for i,(name,(mesh,mat)) in enumerate(m.items()):
  p,t=obs[i]
  rows.append(f'| `{name}` | `{mesh}` | `{mat}` | {len(t):,} | {ss[i]} |')
 box=bbox(np.concatenate([q for q,t in obs]))
 dims=box[1]-box[0]
 text=f"""# hall1

{total:,} triangles of 14,550. Both materials share one embedded 2048 × 2048 JPEG atlas, quality 96 with 12 px between painted regions. All shading is in base colour.

| Object | Mesh | Material | Triangles | Shells |
| --- | --- | --- | ---: | ---: |
{chr(10).join(rows)}

{sum(ss)} loose shells counted by shared position within each object, joining UV and normal splits. The glow mesh holds the lamps and crystal clusters.

## File comparison

`verify.py` read both GLBs. Object, mesh and material names match. Both files use +Y up, identity transforms and origins at (0, 0, 0). Each object's bounds match within 0.001 mm.

| glTF XYZ in metres | Reference and export |
| --- | --- |
| Minimum | {triple(box[0])} |
| Maximum | {triple(box[1])} |
| Size | {triple(dims)} |

All {len(a)} sampled contacts agree within 0.01 mm across the approach, foul line, walks, rails, pinsetter, kickbacks, cushion and pit. The centre lane opening is intentional and matches the reference. No intersecting triangles or parallel face overlaps were found in the export checks.

## Art review

I still see the ice facets repeat on the long outside view. The ball highlights are painted, so they stay fixed as the camera moves.

Rebuild with `node blender.mjs make.py`. The sheet uses flat, textured Blender renders of the reimported GLB.
"""
 open('out/notes.md','w').write(text)
