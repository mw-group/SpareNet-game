import numpy as np
import heapq,math
def simplify(t,target):
    fs=t[:,26:29].astype(int);charts=t[:,25].astype(int)
    uv=t[:,19:25].reshape(-1,3,2);P=t[:,1:10].reshape(-1,3,3)
    N=t[:,10:19].reshape(-1,3,3)
    n=fs.max()+1
    v=np.zeros((n,3));v[fs]=P
    norm=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])
    a=np.linalg.norm(norm,axis=1);norm/=a[:,None]
    plane=np.c_[norm,-(norm*P[:,0]).sum(1)]
    q=np.zeros((n,4,4));w=plane[:,:,None]*plane[:,None,:]*np.clip(a,.1,8)[:,None,None]
    for i in range(3):np.add.at(q,fs[:,i],w)
    uvtable={};links=[set() for _ in v];uvs=[set() for _ in v]
    nt={}
    for j,f in enumerate(fs):
        for k,i in enumerate(f):
            uvtable[i,charts[j]]=uv[j,k]
            nt[i,charts[j]]=N[j,k]
            links[i].add(j);uvs[i].add(charts[j])
    faces=fs.tolist();Q=[];versions=[0]*n
    def add(i):
        versions[i]+=1
        neigh=set(x for f in links[i] for x in faces[f])-{i}
        if not neigh:return
        js=np.array(sorted(neigh));p=v[js];d=p-v[i]
        score=np.sum((p@q[i,:3,:3])*p,1)+2*p@q[i,:3,3]+q[i,3,3]+.000004*np.sum(d*d,1)
        for s,j in zip(score,js.tolist()):
            if uvs[i]<=uvs[j]:
                heapq.heappush(Q,(s,i,j,versions[i]))
    for i in range(n):add(i)
    left=len(faces)
    while Q and left>target:
        s,i,j,version=heapq.heappop(Q)
        if versions[i]!=version or not links[i] or not links[j]:continue
        common=links[i]&links[j]
        if len(common)!=2:continue
        near=set(x for f in links[i] for x in faces[f])
        if len(near.intersection(x for f in links[j] for x in faces[f]))!=4:continue
        # Don't fold the one-ring or invalidate a chart
        valid=True
        for f in links[i]-common:
            c=charts[f];a,b,d=faces[f]
            va,vb,vd=[uvtable[x if x!=i else j,c] for x in (a,b,d)]
            if (vb[0]-va[0])*(vd[1]-va[1])-(vb[1]-va[1])*(vd[0]-va[0])<.0001:
                valid=False;break
        if not valid:continue
        for f in common:
            for x in faces[f]:
                if x!=i:links[x].remove(f)
            faces[f]=None
        for f in links[i]-common:
            faces[f][faces[f].index(i)]=j;links[j].add(f)
        links[i].clear();q[j]+=q[i]
        left-=2
        for x in near-{i}:add(x)
    keep=[i for i,f in enumerate(faces) if f]
    out=t[keep].copy()
    for k,i in enumerate(keep):
        f=faces[i];c=charts[i]
        out[k,26:]=f;out[k,1:10]=v[f].reshape(-1)
        out[k,19:25]=np.array([uvtable[x,c] for x in f]).ravel()
        out[k,10:19]=np.array([nt[x,c] for x in f]).ravel()
    # Restore flat machined lands where a rounded bevel was collapsed into the flats
    kind=int(t[0,0])
    for r in out:
        p=r[1:10].reshape(3,3);n=r[10:19].reshape(3,3)
        g=np.cross(p[1]-p[0],p[2]-p[0])
        if abs(g[0])<.976*np.linalg.norm(g):continue
        sx=np.sign(g[0]);x=p[:,0]*sx
        flat={0:[10.5,6.4],4:[11.25,12.5,10.18,11.42],8:[3.8],9:[3.45]}
        if any(np.max(abs(x-dist))<.123 for dist in flat.get(kind,[])):
            n[:]=[sx,0,0]
    return out
if __name__=='__main__':
    t=np.fromfile('tmp/low.bin','f').reshape(-1,29)
    result=[]
    for i,target in enumerate([1240,80,398,398,2550,570,210,88,686,194,146,132,78,202]):
        k=simplify(t[t[:,0]==i],target);print(i,len(k),flush=True);result.append(k)
    out=np.vstack(result);print('world',len(out));out.tofile('tmp/world.bin')
