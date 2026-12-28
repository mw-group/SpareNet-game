from mathutils.bvhtree import BVHTree
import numpy as np
from mathutils import Vector as V
from survey import read,components
def check(name):
    g,v,f,ac=read('out/'+name+'.glb')
    cs=components(v,f);part=np.zeros(len(v),int)
    for i,pts in enumerate(cs):part[pts]=i
    groups=part[f[:,0]]
    vs,inv=np.unique(v.round(6),axis=0,return_inverse=True)
    inv=inv.ravel()
    bvh=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
    linked=[set() for c in cs];selfs=[0]*len(cs)
    for a,b in bvh.overlap(bvh):
        if a<b and not set(inv[f[a]])&set(inv[f[b]]):
            i=groups[a];j=groups[b]
            if i==j:
                if len(cs[i])>1000:print('self',a,b,v[f[a]].mean(0).round(3),v[f[b]].mean(0).round(3))
                selfs[i]+=1
            else:linked[i].add(int(j));linked[j].add(int(i))
    a,b,c=v[f].transpose((1,0,2))
    norm=np.cross(b-a,c-a);norm/=np.linalg.norm(norm,axis=1)[:,None]
    a0,b0,c0=ac(g['meshes'][0]['primitives'][0]['attributes']['TEXCOORD_0'])[f].transpose((1,0,2))
    uvs=(b0-a0)*(c0-a0)[:,::-1];areas=abs(uvs[:,0]-uvs[:,1])*1024**2/2
    print('CHECK',name,len(cs),'shells, tiny UVs',sum(areas<.001),'min',areas.min())
    for i,pts in enumerate(cs):
        if not linked[i] or selfs[i]:
            print(i,len(pts),v[pts].mean(axis=0).round(2),'self',selfs[i],'touch',sorted(linked[i]))
    close=[]
    for pts in ((a+b+c)/3, .65*a+.2*b+.15*c, .65*b+.2*c+.15*a,.65*c+.2*a+.15*b):
      for k,(p,n) in enumerate(zip(pts,norm)):
        for sign in (-1,1):
            point,normal,face,dist=bvh.ray_cast(p+sign*n*.00003,n*sign,.005)
            if face!=None and face!=k and norm[face]@n>.98 and groups[k]!=groups[face]:
                close.append((int(groups[k]),int(groups[face]),k,face,p.round(3)))
    if close: print('near',len(close),close[:14])
    assert sum(selfs)==0 and not close and min(areas)>.001
