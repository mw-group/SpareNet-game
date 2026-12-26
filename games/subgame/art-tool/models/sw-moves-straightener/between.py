"""Halfway playback samples. Check each pinned sole and maintained grip."""
from asset import *
def test(s,controls=None):
 from mathutils.bvhtree import BVHTree
 result={}
 m,r=s.meshes
 for n,ts in s.frames.items():
  frames=times(n)
  fs=controls[n] if controls is not None else [pose(n,t) for t in frames]
  slips=[];grips=[]
  for i in range(len(ts)-1):
   a=s.pose(n,(i,.5));ps=m.pose(a)
   tool=BVHTree.FromPolygons(r.pose(a).tolist(),r.F.tolist(),all_triangles=True)
   f,g=fs[i:i+2]
   for k in sides:
    nm='foot'+k
    if f.p[nm][2]<.14001 and g.p[nm][2]<.14001 and norm(f.p[nm]-g.p[nm])<.01:
     sole=(m.names==nm)&(m.P[:,2]<.012)
     goal=(m.P[sole]-B(nm))@f.r[nm].T+f.p[nm]
     slip=norm(ps[sole]-goal,axis=1).max()
     slips.append((slip*1000,frames[i]))
    if k in getattr(f,'grasp',{'R':0}) and k in getattr(g,'grasp',{'R':0}):
     hand=ps[np.isin(m.names,['hand'+k,'fingers'+k,'thumb'+k])]
     q=(hand-a.p['ruler'])@a.r['ruler']
     d=norm(np.maximum(abs(q-[0,0,3.2])-[.12,.03,3.2],0),axis=1)
     gap=min(tool.find_nearest(v.tolist())[3] for v in hand[d<d.min()+.016])
     grips.append((gap*1000,frames[i]))
  result[n]=(max(slips)[0],max(grips)[0])
  print(n,'midpoint slip %.2f @%g'%max(slips),'gap %.2f @%g'%max(grips))
 return result
