"""Near-contact diagnostics across physical components of the game mesh."""
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import numpy as np,json,collections
p=np.load('tmp/low.npz');page=json.load(open('tmp/pages.json'))
T=p['ids'][p['tri']];M=p['mat'];v=p['vert'];uv=p['uv'][p['tri']].mean(1)*4096
a,b,c=v[T].transpose(1,0,2);ctr=(a+b+c)/3;norm=np.cross(b-a,c-a)
area=np.linalg.norm(norm,axis=1);norm/=area[:,None]
x,y=uv.T
tags=np.full(len(T),'','U24')
for j,(name,_,__,m) in enumerate(page['charts']):
    X,Y,w,h=page['box'][str(j)]
    tags[(x>=X)&(x<=X+w)&(y>=Y)&(y<=Y+h)&(m==M)]=name
parent=list(range(len(v)))
def root(i):
    while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
    return i
for i,j,k in T.tolist():parent[root(i)]=parent[root(j)]=root(k)
group=np.array([root(i) for i,j,k in T.tolist()])
tree=BVHTree.FromPolygons(v.tolist(),T.tolist(),all_triangles=True)
near=[];same=[];pairs=[]
for i,(pt,n) in enumerate(zip(ctr.tolist(),norm.tolist())):
    pt=Vector(pt);n=Vector(n)
    for h,no,j,d in tree.find_nearest_range(pt,4):
        if group[i]==group[j] or n.dot(no)<.9:continue
        if abs((pt-h).dot(no))<.05:same.append(i)
        near.append(i);pairs.append((str(tags[i]),str(tags[j]),int(d)))
        break
print('close sample',len(near),'of',len(T),100*area[near].sum()/area.sum(),collections.Counter(tags[near].tolist()))
print('coplanar sample',len(same),collections.Counter(tags[same].tolist()))
print(collections.Counter((a,b) for a,b,c in pairs).most_common(55))
json.dump(dict(triangles=len(T),close=len(near),coplanar=len(same)),open('tmp/spacing.json','w'))
