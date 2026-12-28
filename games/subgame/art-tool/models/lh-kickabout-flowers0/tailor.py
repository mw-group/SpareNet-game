import sculpt as m
from mathutils.bvhtree import BVHTree
# Find a smooth weight falloff at the shoulder while accounting for twists
mp={k:i for i,k in enumerate(sorted(set(i for k,vs,uvs in m.F for i in vs)))}
sel=[t for t in mesh.loop_triangles if all(mesh.vertices[i].co.x<-.06 for i in t.vertices) and all(mesh.vertices[i].co.z>.83 for i in t.vertices) and all(mesh.vertices[i].co.z<1.2 for i in t.vertices)]
ix=sorted(set(i for t in sel for i in t.vertices))
tri=np.array([[ix.index(i) for i in t.vertices] for t in sel])
polys=tri.tolist()
TS=[set(t) for t in polys]
p0=np.array([mesh.vertices[i].co for i in ix])
def shape(p):
 a,b,c=p[...,tri[:,0],:],p[...,tri[:,1],:],p[...,tri[:,2],:]
 return np.linalg.norm(np.cross(b-a,c-a),axis=-1)
area0=shape(p0)
loop=[[ix.index(mp[i]) for i in row] for row in m.A[:2]]
frames=[('cheer',9),('cheer',15),('cheer',5),('cheer',1),('diveR',5),('diveL',6),('diveL',8),('diveR',13),('catch',1),('catch',3),('hold',1),('run',4),('run',6),('sprint',6),('sprint',11),('throw',5),('throw',9),('sad',9),('idle',1)]
centers=[];deltas=[]
for name,fr in frames:
 ob=pose(name,fr)
 p=np.array([ob.data.vertices[i].co for i in ix])
 def mat(k):
  b=rig.pose.bones[k]
  return np.array(b.matrix@b.bone.matrix_local.inverted())
 c,a=mat('chest'),mat('armL')
 q=np.c_[p0[loop].reshape(-1,3),np.ones(20)]
 p[loop]=(q@c.T)[:,:3].reshape(2,10,3);centers.append(p)
 deltas.append((q@(a-c).T)[:,:3].reshape(2,10,3))
centers=np.array(centers);deltas=np.array(deltas)
def cost(w):
 p=centers.copy()
 p[:,loop]+=deltas*w[None,:,:,None]
 area=shape(p)/area0
 score=-min(.45,area.min())*4+np.sum(np.maximum(.38-area,0)**2)*1.6+np.sum(np.maximum(area-1.85,0)**2)*.1
 for pt in p:
  tree=BVHTree.FromPolygons(pt.tolist(),polys,all_triangles=True)
  for i,j in tree.overlap(tree):
   if i<j and not TS[i].intersection(TS[j]):score+=10
 return score
a=np.arange(-1,9)*pi/5
w=np.array([[.11,.12,.11,.14,.25,.28,.35,.28,.25,.14],.61-.09*np.cos(a)-.03*np.sin(a)])
best=cost(w)
rng=np.random.default_rng(19)
for j in range(550):
 factor=.052*.993**j+.007
 w1=np.clip(w+rng.normal(0,factor,(2,10)),[[.045],[.44]],[[.46],[.77]])
 price=cost(w1)
 if price<best:
  w=w1;best=price
print('Shoulder',best,w.round(4).tolist())
