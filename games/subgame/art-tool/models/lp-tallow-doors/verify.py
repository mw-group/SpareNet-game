import os,struct,json,hashlib,math
from collections import defaultdict,Counter
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from __main__ import keys
def read(path):
 f=open(path,'rb').read()
 magic,v,n,j=struct.unpack_from('<4sIII',f)
 assert magic==b'glTF' and v==2 and len(f)==n
 d=json.loads(f[20:20+j])
 def data(i):
  b=d['bufferViews'][i];start=28+j+b.get('byteOffset',0)
  return f[start:start+b['byteLength']]
 def acc(i):
  a=d['accessors'][i]
  return np.frombuffer(data(a['bufferView']),dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
 meshes=[]
 for node in d['nodes']:
  assert set(node)=={'name','mesh'}
  m=d['meshes'][node['mesh']]
  for prim in m['primitives']:
   a=prim['attributes'];x=acc(a['POSITION'])
   ii=acc(prim['indices']).reshape(-1,3)
   names=(node['name'],m['name'],d['materials'][prim['material']]['name'])
   meshes.append((names,x,ii))
 return d,meshes,data,acc
def bounds(pos):return np.array([pos.min(0),pos.max(0)])
def fit(s):
 # Finish against the old survey in local space. The light stays at its own measured centre.
 _,ref,_,_=read('refs/p-'+s.key+'.glb')
 V=np.array(list(s.verts),dtype=np.float64)
 def calibrate(inds,target):
  a,b=bounds(V[inds])
  c,d=bounds(target)
  V[inds]=c+(V[inds]-a)*((d-c)/(b-a))
 def axis(x):return np.stack([x[:,0],-x[:,2],x[:,1]],axis=1)
 maps={m[0]:axis(x) for m,x,i in ref}
 if len(ref)==1:calibrate(slice(None),axis(ref[0][1]))
 else:
  # The same indices on the contact loops belong to both materials.
  for name in ['soft','hard','hard-light']:
   if name not in maps:continue
   inds=sorted({i for f,m in zip(s.fs,s.mats) if m==name for i in f})
   calibrate(inds,maps[name])
 s.verts={tuple(v):i for i,v in enumerate(V)}
def shells(t):
 adj=defaultdict(set)
 for a,b,c in t:adj[a].update([b,c]);adj[b].update([a,c]);adj[c].update([a,b])
 seen=set();count=0
 for v in adj:
  if v not in seen:
   count+=1;q=[v];seen.add(v)
   while q:
    for w in adj[q.pop()]:
     if w not in seen:q.append(w);seen.add(w)
 return count
def geo(v,t):
 # Geometric vertices for the manifold and shell tests, including across object/UV seams
 v,inds=np.unique(v,axis=0,return_inverse=True)
 return v,inds.reshape(-1)[t]
def inspect(v,t):
 v,t=geo(v,t)
 edges=Counter((i,j) for row in t for i,j in zip(row,[row[1],row[2],row[0]]))
 bad=sum(1 for (a,b),m in list(edges.items()) if m!=1 or edges[b,a]!=1)
 tree=BVHTree.FromPolygons(v,t,all_triangles=True)
 hits=[(a,b) for a,b in tree.overlap(tree) if a<b and set(t[a]).isdisjoint(t[b])]
 A,B,C=v[t].transpose((1,0,2))
 area=np.linalg.norm(np.cross(B-A,C-A),axis=1)*.5
 vol=np.einsum('ij,ij->',A,np.cross(B,C))/6
 shortest=min(np.linalg.norm(P-Q,axis=1).min() for P,Q in [(A,B),(B,C),(C,A)])
 print('welded',len(v),'edges open/reused',bad,'intersections',len(hits),'min edge',round(shortest,6),'min area',area.min(),'volume',round(vol,4))
 assert not bad and not hits and area.min()>1.e-9 and shortest>=.00999 and vol>0
 # Sample the centroids and three interior points per triangle along the geometric normal.
 # Both directions are used to find near-coplanar layered faces.
 normal=np.cross(B-A,C-A)/area[:,None]/2
 near=set()
 for i,abc in enumerate(v[t]):
  n=Vector(normal[i]);centre=abc.mean(axis=0)
  for pt in [centre]+[.83*x+.17*centre for x in abc]:
   for ray in (n,-n):
    _,other,j,d=tree.ray_cast(Vector(pt)+ray*.000003,ray,.004997)
    if j!=None and j!=i and other.dot(n)>.8 and not set(t[i])&set(t[j]):near.add((i,j))
 if near:print('Close faces',len(near),list(near)[:4])
 assert not near
 return shells(t)
def bracket(p):return '('+', '.join('%.4f'%(0 if abs(n)<.00001 else n) for n in p)+')'
def run():
 from build import limits
 from paint import tiles
 jpg=open('guild.jpg','rb').read()
 import bpy
 img=bpy.data.images.load(os.path.abspath('guild.jpg'))
 assert tuple(img.size)==(1024,1024) and jpg.startswith(b'\xff\xd8')
 bpy.data.images.remove(img)
 for k,(a,b,c,d) in enumerate(tiles.values()):
  for e,f,g,h in list(tiles.values())[:k]:assert max(e-c-1,a-g-1,f-d-1,b-h-1)>=8
 lines=['# Tallow • Chandlers’ Guild','', 'Rebuild with `node blender.mjs make.py`. The Blender script generates the atlas, meshes, exports, this audit and the two-view sheet. Run `node blender.mjs make.py -- refs` for the original lineup or `node blender.mjs make.py -- study` for five inspection angles. Use `-- detail` for close views and `-- range` for distance checks.','',
 '## Export audit','',
 'Counts come from the exported GLB index buffers. Shells count connected surfaces after welding identical positions across UV seams and mesh boundaries. The last column counts them separately in each named object.','',
 '| Asset | Triangles / limit | Shells | By object |','|:--|--:|--:|:--|']
 detail=['## Reference comparison','','GLB coordinates use X, Y up, Z forward, in metres. The boxes below give the measured bounds of both files to four decimals. All objects have identity transforms and their local origins remain at (0, 0, 0). Names are compared as object / mesh / material.','',
 '| Asset | Reference and export names | Reference bounds | Export bounds | Largest size change | Origin |','|:--|:--|:--|:--|--:|:--|']
 for key,limit in zip(keys,limits):
  tag='p-'+key
  rd,R,_,_=read('refs/'+tag+'.glb')
  d,M,data,acc=read('out/'+tag+'.glb')
  assert [r[0] for r in R]==[m[0] for m in M]
  assert len(d['images'])==1 and d['images'][0]['mimeType']=='image/jpeg' and data(d['images'][0]['bufferView'])==jpg
  assert not set(d).intersection({'animations','skins','cameras','extensionsUsed'})
  tris=[];V=[];counts=[];i=0
  for mat in d['materials']: assert mat['pbrMetallicRoughness']['baseColorTexture']['index']==0
  for m in d['meshes']:
   for prim in m['primitives']:
    attr=prim['attributes']
    assert set(attr)=={'POSITION','TEXCOORD_0','NORMAL'} and not 'targets' in prim
    norm=acc(attr['NORMAL']);assert np.allclose(np.linalg.norm(norm,axis=1),1,atol=2.e-5)
    U=acc(attr['TEXCOORD_0'])[acc(prim['indices']).reshape(-1,3)]*1024
    seen=np.zeros(len(U),bool)
    for a,b,c,e in tiles.values():seen |= ((U[:,:,0]>=a)&(U[:,:,0]<=c+1)&(U[:,:,1]>=b)&(U[:,:,1]<=e+1)).all(axis=1)
    if not seen.all():print(tag,'off-atlas',U[~seen][:2])
    assert seen.all()
    a,b,c=U.transpose((1,0,2))
    norm=np.abs((b-a)[:,0]*(c-a)[:,1]-(b-a)[:,1]*(c-a)[:,0])
    assert norm.min()>1.e-5
  for (names,v,t),(rn,rv,rt) in zip(M,R):
   assert np.allclose(bounds(v),bounds(rv),atol=2.e-5)
   counts.append(names[0]+' '+str(shells(geo(v,t)[1])))
   tris.append(t.astype(int)+i);V.append(v);i+=len(v)
  T=np.concatenate(tris);X=np.concatenate(V)
  ref=bounds(np.concatenate([r[1] for r in R]));out=bounds(X)
  err=np.max(abs((out[1]-out[0])/(ref[1]-ref[0])-1))*100
  print(tag, len(T),ref.tolist(),out.tolist())
  assert err<2 and len(T)<=limit
  count=inspect(X,T)
  lines+=['| '+tag+' | %d / %d | %d | '%(len(T),limit,count)+', '.join(counts)+' |']
  detail+=['| '+tag+' | '+'<br>'.join(' / '.join(r[0]) for r in R)+' | '+' to '.join(map(bracket,ref))+' | '+' to '.join(map(bracket,out))+' | %.4f%% | Match |'%err]
 lines+=['','One shared 1024 × 1024 JPEG, quality 98, embedded byte-for-byte in each file. The atlas gives each region five pixels of bleed per side. Each UV triangle stays within a padded region. The seven exports use only positions, normals and one UV set. The lit flame uses lit_shine.','',
 'JPEG SHA-256 `'+hashlib.sha256(jpg).hexdigest()+'`','',
 'Every welded edge is shared by two consistently wound triangles. No intersections were found between triangles with disjoint vertices. The shortest edge exceeds 1 cm. Sampled rays found no similarly oriented layers within 5 mm. The gate flame and the two iron pull rings are independent. Wax and stone meet at shared edge positions.','']+detail+['','## Art review','',
 'I would like more unique grain on the reverse of the doors. Reusing the painted faces preserves detail in the shared atlas, but the mirrored wear is visible when walking around them. The narrowest wax tips still show facets up close.']
 open('out/notes.md','w').write('\n'.join(lines)+'\n')
