from model import *
from mathutils.bvhtree import BVHTree
import rig,subprocess
def scan(forms):
 for b in forms:
  me=b.ob.data;me.calc_loop_triangles()
  polys=[tuple(f.vertices) for f in me.loop_triangles]
  xyz=np.array(b.v)
  for angle in ([0] if b.who=='P' else [*range(0,176,5),175.2]):
   p=xyz.copy();i=np.array(b.bone)==45
   p[i]=p[i]@np.array(rig.rot('Y',angle))[:3,:3].T
   tree=BVHTree.FromPolygons(p.tolist(),polys,all_triangles=True)
   hits=[(a,c) for a,c in tree.overlap(tree) if a<c and not set(polys[a]).intersection(polys[c])]
   if hits:
    print('Intersections',b.who,angle,len(hits),[(np.round(p[list(polys[i])].mean(0),1),np.round(p[list(polys[j])].mean(0),1)) for i,j in hits[:4]])
  for act,t in [('draw',0),('away',1)]:
   T=rig.matrixes(rig.pose(act,t,b.who=='R'))
   d=np.array(rig.bind_transform(b.who=='R'))
   v=xyz*.001@d[:3,:3].T+d[:3,3]
   v,n=rig.skin(v,v,np.ones((len(v),1)),np.array(b.bone)[:,None],T)
   print('frustum clearance below',act,np.max(v[:,2]+.6371*v[:,1]))
   for q in rig.arms_data():
    v,n=rig.skin(q['POSITION'],q['NORMAL'],q['WEIGHTS_0'],q['JOINTS_0'],T)
    print('arm',np.max(v[:,2]+.6371*v[:,1]))

def contact(forms):
 arm=list(rig.arms_data())[1]
 for folder,b in enumerate(forms):
  k=rig.bind_transform(folder)
  h=rig.rest[22].inverted()
  m=rig.pose('idle',0,folder);T=rig.matrixes(m)
  p,n=rig.skin(arm['POSITION'],arm['NORMAL'],arm['WEIGHTS_0'],arm['JOINTS_0'],T)
  inv=np.array((rig.V.inverted()@rig.hierarchy(m)[22]@rig.grip(folder)).inverted())
  P=(p@inv[:3,:3].T+inv[:3,3])*1000
  tree=BVHTree.FromPolygons(b.v,b.f)
  for i in range(22,38):
   Q=P[arm['JOINTS_0'][np.arange(len(p)),arm['WEIGHTS_0'].argmax(1)]==i]
   if len(Q):
    D=[]
    for x in Q:
     y,n,j,d=tree.find_nearest(x)
     D.append(d if n.dot(Vector(x)-y)>0 else -d)
    print(i,Q.mean(0).round(1),np.round(np.percentile(np.abs(D),[0,10,50]),1))
