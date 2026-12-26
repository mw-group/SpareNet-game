import casting
from proof import *
from collections import Counter
def test(x,f):
    tri=x[f]
    lo=tri.min(1);hi=tri.max(1)
    i=[];j=[]
    for k,L in enumerate(lo):
        j1=np.where(((hi[k]>=lo[:k])&(hi[:k]>=L)).all(1))[0]
        j.extend(j1);i.extend([k]*len(j1))
    i=np.array(i);j=np.array(j)
    valid=~np.any(f[i,:,None]==f[j,None,:],axis=(1,2))
    i=i[valid];j=j[valid]
    def check(i,j):
        tr=tri[i];b=tri[j]
        e=b[:,1]-b[:,0];g=b[:,2]-b[:,0]
        dot=lambda x,y:np.einsum('ij,ij->i',x,y)
        flag=False
        for k in range(3):
            p=tr[:,k];d=tr[:,k-1]-p
            h=np.cross(d,g);a=dot(e,h)
            iz=np.where(abs(a)>1e-12,1/(a+1e-25),0)
            s=p-b[:,0];u=iz*dot(s,h)
            q=np.cross(s,e);v=iz*dot(d,q);r=iz*dot(g,q)
            flag=flag|((u>=0)&(v>=0)&(u+v<=1)&(r>0)&(r<1))
        return flag
    hits=check(i,j)|check(j,i)
    return np.stack([i[hits],j[hits]],1)
if __name__=='__main__':
    mm=casting.model();d,rects=layout(mm)
    labels=[n for m in mm for n,f,u in m.faces]
    for n in ['rest','towers','crouches','spreads']:
        xx=d[0][:,:3] if n=='rest' else skin(d,pose(n))
        hit=test(xx,d[2])
        print(n,len(hit),Counter(tuple(sorted((labels[i],labels[j]))) for i,j in hit))
        if n=='rest':
            for i,j in hit[::4]: print(labels[i],labels[j],i,j,xx[d[2][[i,j]]].mean(1).round(2).flatten())

def margin(data):
    # Check actual UV connected components, independent of the atlas packer's inputs.
    a=data[3].reshape(-1,2)
    _,ids=np.unique(a,axis=0,return_inverse=True)
    ids=ids.ravel()
    adj={int(i):set() for i in ids}
    for tri in ids.reshape(-1,3):
        for i in tri:adj[i].update(tri)
    rects=[]
    todo=set(adj)
    while todo:
        v=todo.pop()
        q=[v]
        for i in q:
            found=adj[i]&todo
            q.extend(found);todo-=found
        p=a[np.isin(ids,q)]
        rects.append((p.min(0),p.max(0)))
    print('UV charts',len(rects),'minimum box separation',round(float(min(np.linalg.norm(np.maximum(0,np.maximum(l-h1,l1-h))) for j,(l,h) in enumerate(rects) for l1,h1 in rects[:j])),4),'px')
