"""Topology and skinned geometry diagnostics on the written file."""
import numpy as np
from collections import Counter
import package
from mathutils.bvhtree import BVHTree
def matrix(t,q,s):
    x,y,z,w=q
    m=np.eye(4)
    m[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]])*s
    m[:3,3]=t
    return m
def check():
    g,b=package.read(package.dst)
    def get(i,b=b):return package.acc(g,b,i)
    p,n,uv,j,w,tri=map(get,range(6))
    q,ind,inv=np.unique(p,axis=0,return_index=True,return_inverse=True)
    f=inv.flatten()[tri.flatten()].reshape(-1,3)
    e=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1),axis=0)
    d=np.linalg.norm(np.diff(q[e],axis=1)[:,0],axis=1)
    print('short edges',np.sum(d<.008), [(np.round(q[v].mean(axis=0)*1000).astype(int).tolist(),round(1000*float(k),2)) for v,k in zip(e,d) if k<.008][:4])
    def dots(q):
        a,b,c=q[f].transpose(1,0,2)
        norm=np.cross(b-a,c-a)
        area=np.linalg.norm(norm,axis=1)
        return (a+b+c)/3,norm/np.maximum(area[:,None],1.e-10),area
    centers,ns,area=dots(q)
    print('area',np.min(area),np.sum(area<1.e-5))
    tree=BVHTree.FromPolygons(q.tolist(),f.tolist(),all_triangles=True)
    thin=[];near=[]
    for k,(o,nn) in enumerate(zip(centers,ns)):
        v,normal,id,dist=tree.ray_cast((o-nn*.00001).tolist(),(-nn).tolist(),.008)
        if id!=None and k!=id and not set(f[k])&set(f[id]):thin.append(k)
        for v,normal,id,dist in tree.find_nearest_range(o.tolist(),.004):
            if id!=k and np.dot(nn,ns[id])>0 and not set(f[k])&set(f[id]):near.append(k)
    for i,o in enumerate(q):
        for v,normal,id,dist in tree.find_nearest_range(o.tolist(),.004):
            if i not in f[id] and np.dot(n[ind[i]],ns[id])>0:print("close",i,id,round(dist,5),np.round(q[i]*1000),np.round(q[f[id]]*1000).tolist())
    print('THIN',len(thin),len(near),[(centers[k]*1000).round().tolist() for k in (thin+near)[:20]])
    assert not thin and not near and d.min()>=.008
    # Use the same linear skinning matrices as the engine at each sampled time.
    from bind import samples
    joints=g['skins'][0]['joints']
    u=np.column_stack([q,np.ones(len(q))])
    labels=[g['nodes'][joints[j[i,0]]]['name'] for i in ind]
    tags=np.array([Counter(labels[i] for i in face).most_common()[0][0] for face in f])
    total=0
    for name,count,skin_at in samples(g,b):
        bad=Counter()
        worst=1.
        for k in range(count):
            skin=skin_at(k)
            pos=np.einsum('nij,nj->ni',(skin[j[ind]]*w[ind,:,None,None]).sum(1),u)
            tree=BVHTree.FromPolygons(pos.tolist(),f.tolist(),all_triangles=True)
            inter=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(f[a]).intersection(f[b])]
            bad.update(tuple(sorted((tags[a].item(),tags[b].item()))) for a,b in inter)
            _,_,area1=dots(pos)
            worst=min(worst,float((area1/area).min()))
        print(name,count,'minimum triangle area ratio',round(worst,3),'contacts',bad)
        total+=count
    return total
