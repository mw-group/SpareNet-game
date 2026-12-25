"""Minimum gutter measured in texels, using distances to boundary segments."""
import numpy as np
def measure():
    islands=[]
    for ob in ('body','table'):
        uv=np.load('tmp/'+ob+'.npz')['uv']*1024.
        edge={}
        point={}
        for j,tr in enumerate(uv):
            for a,b in zip(tr,np.roll(tr,1,axis=0)):
                a=tuple(a);b=tuple(b)
                point.setdefault(a,set()).add(j)
                edge.setdefault(tuple(sorted((a,b))),[]).append(j)
        seen=set();tags={}
        for j in range(len(uv)):
            if j in seen:continue
            seen.add(j);group=[j]
            for k in group:
                tags[k]=len(islands)
                for v in uv[k]:
                    for z in point[tuple(v)]:
                        if z not in seen:group.append(z);seen.add(z)
            islands.append([])
        for e,tri in edge.items():
            if len(tri)==1:islands[tags[tri[0]]].append(e)
    all_edges=np.concatenate(islands)
    tags=np.repeat(np.arange(len(islands)),[len(v) for v in islands])
    result=1024
    for k,edges in enumerate(islands):
        p=np.unique(np.array(edges).reshape(-1,2),axis=0)
        others=all_edges[tags!=k]
        a,b=others.transpose(1,0,2);u=b-a
        d=p[:,None,:]-a[None,:,:]
        t=np.clip((u*d).sum(2)/(u*u).sum(1),0,1)
        result=min(result,np.linalg.norm(d-t[...,None]*u,axis=2).min())
    print(len(islands),'islands, gutter',result)
    return result
if __name__=='__main__':measure()

