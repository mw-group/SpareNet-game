from common import *
import mathutils as mu
g,_=glb('refs/arms-police.glb');geo=np.load('tmp/lo.npz')
l=local(g)
p=json.load(open('tmp/parts.json'))
a=np.load('tmp/actions.npz')
for action,frames in [('fire',range(0,9)),('reload-empty',[1,2,3,13,19,24,27,60,61,62,63])]:
 for f in frames:
  t=a[action][f]
  points=[];trees=[]
  for j,(name,m,bn,*_) in enumerate(p):
   k=next(i for i in range(49) if g['nodes'][i]['name']==bn)
   M=t[k]@np.linalg.inv(l[k]) if k!=38 else np.eye(4)
   v=(geo[str(j)+'v']*[1,-1,1])@M[:3,:3].T+M[:3,3]*1000
   faces=geo[str(j)+'f']
   trees.append(mu.bvhtree.BVHTree.FromPolygons(v.tolist(),faces.tolist(),all_triangles=True))
   points.append(v)
   for i in range(j):
    if p[i][2]==bn:continue
    if np.any((points[i].min(0)>v.max(0))|(points[i].max(0)<v.min(0))):continue
    hits=trees[i].overlap(trees[j])
    if hits:print(action,f,p[i][0],name,len(hits))
