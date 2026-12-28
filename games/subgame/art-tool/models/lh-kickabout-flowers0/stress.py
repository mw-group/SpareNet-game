from collections import Counter,defaultdict
from mathutils.bvhtree import BVHTree
import sculpt
polys=[list(t.vertices) for t in mesh.loop_triangles]
ts=np.array(polys)
tsets=[set(t) for t in polys];ti=[t.polygon_index for t in mesh.loop_triangles]
def points(o):
 p=np.empty(len(o.data.vertices)*3,np.float32)
 o.data.vertices.foreach_get('co',p)
 return p.reshape(-1,3)
def area(p):
 tri=p[ts];e=tri[:,1:]-tri[:,0,None,:]
 return np.linalg.norm(np.cross(e[:,0],e[:,1]),axis=1)
def spot(i):
 if final:return ti[i]
 k,vs,uvs=sculpt.F[ti[i]]
 return k+str(tuple(map(round,np.mean([sculpt.P[v] for v in vs],axis=0))))
def issue(p,log=False):
 tree=BVHTree.FromPolygons(p.tolist(),polys,all_triangles=True)
 hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not tsets[i].intersection(tsets[j])]
 parts=Counter('/'.join([sculpt.F[ti[i]][0],sculpt.F[ti[j]][0]]) for i,j in hits) if not final else Counter({'self':len(hits)} if hits else {})
 if log:
  for i,j in hits[::max(1,len(hits)//12)]:print(spot(i),spot(j))
 return hits,parts
base=points(body)
area0=area(base)
checked=0;total_hits=0
substeps=4
for act in bpy.data.actions:
 name=act.name;bad=Counter();mn=2;where=0;peak=0
 for step in range(substeps,int(act.frame_range[1])*substeps+1):
  fr=step/substeps
  p=points(pose(name,fr))
  ratio=area(p)/area0
  if ratio.min()<mn:mn=ratio.min();which=ratio.argmin();when=fr
  hits,parts=issue(p)
  checked+=int(step%substeps==0);total_hits+=len(hits)
  if len(hits)>peak:peak=len(hits);where=fr
  bad|=parts
 print(name,peak,where,dict(bad),'min area',round(mn,3),spot(which),when)
 if name in ['cheer','diveR','kick','sad','sprint'] and peak and 'details' in args:issue(points(pose(name,where)),True)

print('Inspected',checked,'whole frames and intermediate poses.',total_hits,'crossings')
if final:
 assert total_hits==0
 package_model.check(fit,checked)
