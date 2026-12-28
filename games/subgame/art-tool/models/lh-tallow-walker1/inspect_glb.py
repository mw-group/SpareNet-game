"""Binary delivery check independent of Blender's object names and animation time rounding."""
from collections import Counter,defaultdict
from pathlib import Path
from package import read,data,SRC,OUT
from mathutils.bvhtree import BVHTree
import numpy as np

def movements(j,raw):
 def d(k):return data(j,raw,k)
 anims={}
 for a in j['animations']:
  start=min(d(k['input'])[0,0] for k in a['samplers'])
  end=max(d(k['input'])[-1,0] for k in a['samplers'])
  signature=[(c['target'],q.get('interpolation','LINEAR'),d(q['input']).tobytes(),d(q['output']).tobytes()) for c in a['channels'] for q in [a['samplers'][c['sampler']]]]
  anims[a['name']]=float(end)-float(start),signature
 return anims
def topology(j,raw):
 # Components after welding coincident UV/normals splits within each object
 V=[];F=[];U=[];parts=[];totalweights=0
 for mesh in j['meshes']:
  ids={};first=len(F)
  def index(x):
   if x not in ids:ids[x]=len(V);V.append(x)
   return ids[x]
  for p in mesh['primitives']:
   geo={key:data(j,raw,val) for key,val in p['attributes'].items()}
   assert set(geo)==set(['POSITION','NORMAL','TEXCOORD_0','WEIGHTS_0','JOINTS_0'])
   assert np.max(abs(np.linalg.norm(geo['NORMAL'],axis=1)-1))<1e-4
   assert np.max(abs(geo['WEIGHTS_0'].sum(axis=1)-1))<1e-5
   totalweights=max(totalweights,int(np.sum(geo['WEIGHTS_0']>0,axis=1).max()))
   inds=data(j,raw,p['indices']).reshape(-1,3)
   local=np.array([index(tuple(v.tolist())) for v in geo['POSITION']])
   F.extend(local[inds].tolist())
   U.extend((geo['TEXCOORD_0'][inds]*1024).tolist())
  parts.append((len(F)-first,len(ids)))
 def components(ff):
  nbr=defaultdict(set)
  for t in ff:
   for i in t:nbr[i].update(t)
  groups=[]
  while nbr:
   k=next(iter(nbr));todo={k};g=set()
   while todo:
    i=todo.pop()
    if i in g:continue
    g.add(i);todo.update(nbr.pop(i)-g)
   groups.append(g)
  return groups
 shells=len(components(F))
 whole={x:i for i,x in enumerate(V)}
 F=np.array([[whole[V[i]] for i in f] for f in F])
 assert len(components(F))==1
 edges=Counter((f[i-1],f[i]) for f in F for i in range(3))
 assert all(edges[b,a]==n==1 for (a,b),n in edges.items())
 assert len(whole)-len(edges)//2+len(F)==2
 V=np.array(V)
 l=np.linalg.norm(V[F]-V[np.roll(F,1,axis=1)],axis=-1)
 print('Mesh',parts,'shells',shells,'minimum edge',1000*l.min(),'height',np.ptp(V[:,1]))
 tree=BVHTree.FromPolygons(V,F,all_triangles=True,epsilon=.004)
 near=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(F[a])&set(F[b])]
 print('4 mm candidates',len(near),near[:10])
 if near:
  # Exact point-triangle distances and skew edge pair distances
  from mathutils.geometry import closest_point_on_tri,intersect_line_line
  from mathutils import Vector
  hits=[]
  for a,b in near:
   P,Q=[[Vector(v) for v in V[F[k]]] for k in (a,b)]
   def pd(P,Q):return min((v-closest_point_on_tri(v,*Q)).length for v in P)
   d=min(pd(P,Q),pd(Q,P))
   for i in range(3):
    for k in range(3):
     pq=intersect_line_line(P[i-1],P[i],Q[k-1],Q[k])
     if pq:
      x,y=pq
      if (x-P[i-1]).dot(x-P[i])<0 and (y-Q[k-1]).dot(y-Q[k])<0:d=min(d,(x-y).length)
   if d<.004:hits.append((a,b,round(d*1000,3)))
  print('close pairs',len(hits),hits[:12])
  assert not hits
 tree=BVHTree.FromPolygons(V,F,all_triangles=True)
 assert not [(a,b) for a,b in tree.overlap(tree) if a<b and not set(F[a])&set(F[b])]
 # UV chart bounding boxes provide a conservative lower bound on edge distance
 U=np.array(U)
 islands=components([[tuple(x) for x in f] for f in U])
 boxes=[(np.min(list(c),axis=0),np.max(list(c),axis=0)) for c in islands]
 gap=min(np.linalg.norm(np.maximum(0,np.maximum(a-d,c-b))) for i,(a,b) in enumerate(boxes) for c,d in boxes[:i])
 a=U[:,1]-U[:,0];b=U[:,2]-U[:,0]
 area=abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]).sum()/2/1024**2
 print('UV',len(islands),gap,area)
 assert len(F)<=3200 and l.min()>=.008 and gap>=8 and totalweights<=4
 return parts,shells,totalweights,len(islands),gap,area
def compare():
 o,old=read(SRC);j,raw=read(OUT)
 def names(j,k):return [a['name'] for a in j[k]]
 def bones(j):return [j['nodes'][i]['name'] for i in j['skins'][0]['joints']]
 assert j['nodes']==o['nodes'] and bones(j)==bones(o)
 assert names(j,'meshes')==names(o,'meshes') and names(j,'materials')==names(o,'materials')
 def binds(j,buf):return data(j,buf,j['skins'][0]['inverseBindMatrices'])
 assert np.array_equal(binds(o,old),binds(j,raw))
 A=movements(o,old);B=movements(j,raw)
 assert A==B
 assert len(j['images'])==len(j['textures'])==1 and j['images'][0]['mimeType']=='image/jpeg'
 assert 'cameras' not in j and 'extensionsUsed' not in j
 bv=j['bufferViews'][j['images'][0]['bufferView']]
 jpg=raw[bv['byteOffset']:bv['byteOffset']+bv['byteLength']]
 assert jpg==Path('tmp/paint.jpg').read_bytes() and jpg[:2]==b'\xff\xd8'
 sof=jpg.index(b'\xff\xc0')
 assert jpg[sof+5:sof+9]==b'\x04\x00\x04\x00'
 parts,shells,mx,charts,gap,area=topology(j,raw)
 def height(doc):
  ys=[doc['accessors'][p['attributes']['POSITION']] for m in doc['meshes'] for p in m['primitives']]
  return max(a['max'][1] for a in ys)-min(a['min'][1] for a in ys)
 assert abs(height(o)-height(j))<1e-6
 notes=f"""# Tallow walker 1

{sum(x for x,y in parts):,} triangles ({parts[0][0]:,} body, {parts[1][0]} glow). One 1024 × 1024 JPEG in both base colour slots. {charts} UV islands cover {area*100:.1f}% of the atlas with at least {gap:.0f} px between islands.

{shells} loose shells across the two mesh objects. The body is continuous. Two lit eye patches meet open socket rims with identical positions and weights. The complete surface is closed when welded across the material boundary. At most {mx} weights per corner.

Standing height is {height(j):.6f} m in both files. The old soles dipped 16.45 mm below ground. I set the soles on the ground and carried that height into the candle, keeping the joint positions.

## Binary comparison

Read `refs/walker1.glb` and `{OUT}` after export. All {len(bones(j))} bone names, node transforms, hierarchy and inverse bind matrices match. Both mesh names match ({', '.join(names(j,'meshes'))}). Both material names match ({', '.join(names(j,'materials'))}).

{', '.join(bones(j))}

All six action names match. The original sampled channels, times and values are identical.

| Action | Source (s) | Export (s) |
| --- | ---: | ---: |
"""
 for key,(length,_) in A.items():notes+=f'| {key} | {length:.6f} | {B[key][0]:.6f} |\n'
 notes+="""
## Limitations

At 48 checks per second, the reimported body showed no intersections in idle, walk, attack or hit. The shoulder narrows at the top of attack. In melt and rise the rig crosses the ankles and flattens the figure. The boots, bent legs, apron and tucked head intersect during that compression. The painted pocket and tapers read best from the front.
"""
 Path('out/notes.md').write_text(notes)
 print('Animation and rig data verified')
