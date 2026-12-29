"""Read back the GLB. Compare the visible envelope to the plan, and cast from walkable space."""
from pathlib import Path
import math,struct,json,random
from collections import Counter,defaultdict
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import geo,deliver
shells={}
def readback(info,basecounts):
 b=deliver.path.read_bytes()
 magic,version,size,n,tt=struct.unpack_from('<4sIIII',b)
 assert (magic,version,size,tt)==(b'glTF',2,len(b),0x4e4f534a)
 startbin=n+28;g=json.loads(b[20:20+n])
 def block(i):
  v=g['bufferViews'][i];start=startbin+v['byteOffset']
  return b[start:start+v['byteLength']]
 def arr(i):
  a=g['accessors'][i]
  return np.frombuffer(block(a['bufferView']),{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
 for item in g['images']:
  im=block(item['bufferView'])
  assert im[:2]==b'\xff\xd8' and im[-2:]==b'\xff\xd9'
  start=im.index(b'\xff\xc0')
  assert struct.unpack_from('>HH',im,start+5)==(2048,2048)
 assert len(g['materials'])==14 and len(g['images'])==42
 for mat in g['materials']:
  assert mat['occlusionTexture']==mat['pbrMetallicRoughness']['metallicRoughnessTexture']
  assert 'normalTexture' in mat
 assert {q['name'] for q in g['nodes']}=={'room-'+s for s in geo.rooms}
 result={};edges=Counter();dupe=set()
 for mesh in g['meshes']:
  vert={};tris=[];body=[]
  name=mesh['name'][5:]
  v,t,u,meta=info[name]
  matCounts=Counter(m[0] for m in meta[:basecounts[name]])
  for prim in mesh['primitives']:
   at=prim['attributes'];p,n,u,c=[arr(at[k]) for k in ('POSITION','NORMAL','TEXCOORD_0','COLOR_0')]
   tangent=arr(at['TANGENT'])
   assert abs(np.linalg.norm(tangent[:,:3],axis=1)-1).max()<1.e-4
   assert np.all(abs(tangent[:,3])==1)
   assert np.isfinite(p).all() and np.isfinite(u).all()
   assert c.min()>=57 and g['accessors'][at['COLOR_0']]['normalized']
   assert np.abs(np.linalg.norm(n,axis=1)-1).max()<1e-4
   ix=arr(prim['indices']).reshape(-1,3)
   assert np.min(np.abs(np.linalg.det(u[ix][:,1:]-u[ix][:,:1])))>1.e-10
   a,h,j=p[ix].transpose(1,0,2)
   assert np.min(np.sum(np.cross(h-a,j-a)*n[ix[:,0]],axis=1))>1e-9
   lut=np.array([vert.setdefault(tuple(v.tolist()),len(vert)) for v in p])
   tris.extend(lut[ix].tolist())
   body.extend(lut[ix[:matCounts[prim['material']]]].tolist())
  vs=list(vert)
  graph=defaultdict(set)
  for i,j,k in tris:
   canonical=tuple(sorted((vs[i],vs[j],vs[k])))
   assert canonical not in dupe
   dupe.add(canonical)
   for a,h in ((i,j),(j,k),(k,i)):
    graph[a].add(h);graph[h].add(a)
  for i,j,k in body:
   for a,h in ((i,j),(j,k),(k,i)):edges[tuple(sorted((vs[a],vs[h])))]+=1
  left=set(graph);cnt=0;components=[]
  while left:
   st=[left.pop()];cnt+=1;part=set(st)
   while st:
    for t in graph[st.pop()]:
     if t in left:left.remove(t);st.append(t);part.add(t)
   components.append(np.array([vs[k] for k in part]))
  name=mesh['name'][5:]
  print('joined',name,len(tris),cnt)
  shells[name]=cnt
  bodyverts=set().union(*(set(t) for t in body))
  graph2=defaultdict(set)
  for i,j,k in body:
   graph2[i].update((j,k));graph2[j].update((i,k));graph2[k].update((j,i))
  components=[]
  while bodyverts:
   p=bodyverts.pop();q=[p];vset={p}
   while q:
    i=q.pop()
    for j in graph2[i]:
     if j in bodyverts:bodyverts.remove(j);vset.add(j);q.append(j)
   components.append(np.array([vs[k] for k in vset]))
  assert len(components)==(3 if name=='yard' else 1)
  if name=='yard':
   returns=sorted(components,key=len)[:2]
   assert {float(w[0,2]) for w in returns}=={-10.,10.}
   for w in returns:
    assert np.ptp(w[:,2])==0 and np.allclose(w[:,:2].min(axis=0),[-5,0]) and np.allclose(w[:,:2].max(axis=0),[7,2.6])
  result[name]=(vs,tris)
 assert len(dupe)<=220000
 # Every exposed boundary edge is at a joining plane, or the free crest of the rock.
 bad=[]
 for (p,q),v in edges.items():
  if v==2:continue
  if v!=1:bad.append((p,q,v));continue
  if p[2]==q[2] and abs(p[2])==10:continue
  if p[0]==q[0]==21 or (min(p[0],q[0])>=21 and p[1]==q[1]==0):continue
  if max(p[0],q[0])<-30.02 and min(p[1],q[1])>6.8:continue
  bad.append((p,q,v))
 print('edges',Counter(edges.values()),'unexpected',len(bad),bad[:5])
 assert not bad
 return result,len(dupe)
def bvh(v,t):
 return BVHTree.FromPolygons(v,t,all_triangles=True,epsilon=0.0)
def merged(data):
 v=[];t=[]
 for vs,ts in data.values():
  t.extend((np.array(ts)+len(v)).tolist());v.extend(vs)
 return bvh(v,t)
def model_plan():
 vs=[];ts=[];refs=[]
 for i,(r,l,h) in geo.solids.items():
  n=len(vs)
  for x in (l[0],h[0]):
   for y in (l[1],h[1]):
    for z in (l[2],h[2]):vs.append((x,y,z))
  for a,b,c,d in [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]:
   ts.extend([(n+a,n+b,n+c),(n+a,n+c,n+d)]);refs.extend([r]*2)
 for ramp in geo.plan['ramps']:
  if ramp['object']!='room-yard':continue
  n=len(vs);l,h=ramp['min'],ramp['max']
  for z in (l[2],h[2]):vs.extend([(l[0],0,z),(h[0],0,z),(h[0],3,z)])
  for a,b,c in [(0,2,1),(3,4,5),(0,3,5),(0,5,2),(1,2,5),(1,5,4)]:
   ts.append((n+a,n+b,n+c));refs.append('yard')
 return bvh(vs,ts),refs
def envelope(data):
 tests=0;worst=0;solids=0
 boxes=[(l,h) for _,l,h in geo.solids.values()]
 box=np.array(boxes)
 trees={r:bvh(v,t) for r,(v,t) in data.items()}
 for i,(room,l,h) in geo.solids.items():
  if room not in trees:continue
  samples=[];solids+=1
  for k,(a,b) in enumerate(geo.axes):
   if k!=1 and h[1]<=0:continue
   for d in [-1,1]:
    z=l[k] if d<0 else h[k]
    if k==1 and z<0 or k==0 and z==-31:continue
    def rng(i):
     return np.linspace(l[i]+.006,h[i]-.006,math.ceil((h[i]-l[i])/.19)+1)
    xy=np.stack(np.meshgrid(rng(a),rng(b)),axis=-1).reshape(-1,2)
    pts=np.zeros((len(xy),3));pts[:,k]=z;pts[:,a]=xy[:,0];pts[:,b]=xy[:,1]
    mask=np.ones(len(xy),dtype=bool)
    for j,(_,lo,hi) in geo.solids.items():
     if lo[k]<z+d*.001<hi[k]:
      mask&=~((pts[:,a]>lo[a])&(pts[:,a]<hi[a])&(pts[:,b]>lo[b])&(pts[:,b]<hi[b]))
    x,y,zz=pts.T
    if i==1 and k==1:mask&=x>=-30.095
    if i in (137,138,149,142,153):
     mask&=~((abs(zz)>=6.2)&(abs(zz)<=9)&(x>=-4.5)&(x<=1.5)&(y<.5*(x+4.5)))
    if i in (138,149) and k==2 and abs(z)==10:mask&=~((x>=-11)&(x<=-5)&(y<.5*(x+11)))
    samples.extend(pts[mask].tolist())
  assert samples,i
  ds=[trees[room].find_nearest(p)[3] for p in samples]
  if max(ds)>.03001:print('BAD',i,max(ds),samples[ds.index(max(ds))])
  tests+=len(ds);worst=max(worst,max(ds))
 for sign in [-1,1]:
  for x in np.linspace(-4.5,1.5,121):
   for z in np.linspace(6.2,9,26):
    d=trees['yard'].find_nearest((x,(x+4.5)*.5,sign*z))[3];worst=max(worst,d);tests+=1
 print('envelope',solids,tests,worst)
 assert worst<=.03001
 return solids,tests,worst
def rays(data):
 scene=merged(data)
 grey,owner=model_plan()
 rng=random.Random(1910)
 seen=Counter();miss=[];total=0
 for room in geo.rooms:
  spec=next(r for r in geo.plan['rooms'] if r['name']==room)
  a,b=spec['box']
  while seen[room]<50:
   x=rng.uniform(a[0]+.37,b[0]-.37);z=rng.uniform(a[2]+.37,b[2]-.37)
   y=spec['floor']
   if room=='yard' and abs(z)>6.2 and -4.5<x<6.2:y=min(3.,(x+4.5)*.5)
   if any(l['min'][1]<y+1.8 and l['max'][1]>y+.01 and l['min'][0]-.35<x<l['max'][0]+.35 and l['min'][2]-.35<z<l['max'][2]+.35 for l in geo.plan['solids']):continue
   eye=Vector((x,y+1.65,z));seen[room]+=1
   for d in range(512):
    elev=(d+.5)/256-1
    r=math.sqrt(1-elev*elev);phi=d*2.39996323+seen[room]*.028
    direction=Vector((r*math.cos(phi),elev,r*math.sin(phi)))
    loc,normal,idx,dist=grey.ray_cast(eye,direction,100)
    if idx is None or owner[idx] not in data:continue
    total+=1
    p,n,f,t=scene.ray_cast(eye,direction,100)
    if f is None or n.dot(direction)>0:
     # At shared seams a ray may meet a neighbour or touch an edge tangentially.
     miss.append((list(eye),list(loc),owner[idx],list(p) if p else None))
 print('ray views',seen,total,'miss',len(miss),miss[:6])
 assert not miss
 return sum(seen.values()),total
def run(info,basecounts):
 result,count=readback(info,basecounts)
 env=envelope(result)
 vis=rays(result)
 return count,env,vis
def smoke_test(total):
 """Import a clean copy of the binary with Blender's glTF reader."""
 import bpy
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(deliver.path.absolute()))
 scene=bpy.context.scene
 assert {o.name for o in scene.objects}=={'room-'+r for r in geo.rooms}
 assert sum(len(o.data.polygons) for o in scene.objects)==total
 for obj in scene.objects:
  assert obj.type=='MESH' and obj.data.uv_layers and obj.data.color_attributes
  assert all(abs(v)<1.e-6 for v in obj.location)
 print('Round trip passed',total,flush=True)
