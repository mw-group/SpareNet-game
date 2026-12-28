import numpy as np
from glbio import load,acc,target
from collections import Counter
g,b=load(target)
prim=g['meshes'][0]['primitives'][0];attrs=prim['attributes']
tri=acc(g,b,prim['indices']).reshape(-1,3)
uv=acc(g,b,attrs['TEXCOORD_0'])*1024
pts=acc(g,b,attrs['POSITION'])
unique,weld=np.unique(pts,axis=0,return_inverse=True)
weld=weld.ravel()
w=acc(g,b,attrs['WEIGHTS_0'])
print('vertex',len(pts),'unique',len(unique),'max weight count',max((w>0).sum(1)))
e=Counter((min(i,j),max(i,j)) for a in weld[tri] for i,j in zip(a,np.roll(a,1)))
e_geometric=e
print('manifold counts',Counter(e.values()))
print('min edge',min(np.linalg.norm(unique[i]-unique[j]) for i,j in e))
a,d,c=np.moveaxis(pts[tri],1,0)
cr=np.cross(d-a,c-a)
print('area min',np.linalg.norm(cr,axis=1).min()*.5,'vol',np.sum(a*cr)/6)
# UV boundaries and chart labelling
lab=np.arange(len(pts))
for t in tri:
    q=lab[t];lab[(lab==q[0])|(lab==q[1])]=q[2]
labs,ct=np.unique(lab,return_counts=True)
print('islands',len(labs),ct)
a,d,c=np.moveaxis(uv[tri],1,0)
area=(d[:,0]-a[:,0])*(c[:,1]-a[:,1])-(d[:,1]-a[:,1])*(c[:,0]-a[:,0])
print('min UV area',min(abs(area))/2)
borders=Counter((min(i,j),max(i,j)) for a in tri for i,j in zip(a,np.roll(a,1)))
lo,hi=np.array([e for e,n in borders.items() if n==1]).T
e=uv[hi]-uv[lo]
gap=1024.
for l in labs:
    r=lab[hi]==l
    dif=uv[lo[r],None]-uv[None,lo[~r]]
    E=e[~r]
    t=np.clip((dif*E).sum(2)/(E*E).sum(1),0,1)
    ds=np.linalg.norm(dif-t[:,:,None]*E,axis=2)
    i,j=np.unravel_index(ds.argmin(),ds.shape)
    gap=min(gap,float(ds.min()))
    a=area[lab[tri[:,0]]==l]
    if min(a)*max(a)<=0:print('inversion',np.sum(a>0),np.sum(a<0),uv[lo[r]].mean(0))
print('UV gap',gap)
assert gap>=8
assert max((w>0).sum(1))<=4
assert all(n==2 for n in e_geometric.values())
assert min(np.linalg.norm(unique[i]-unique[j]) for i,j in e_geometric)>=.008
normals=acc(g,b,attrs['NORMAL'])
assert np.all((cr*normals[tri].mean(axis=1)).sum(axis=1)>0)
