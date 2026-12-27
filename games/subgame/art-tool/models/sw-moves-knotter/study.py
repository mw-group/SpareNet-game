from choreography import *
def bounds(a,b):
    return np.minimum.reduce(a,axis=1),np.maximum.reduce(a,axis=1)
def hits(xyz,detail=0):
    # Bottom-up bounding boxes on neighbouring strips of faces.
    a=xyz[m.f]
    count=len(a)
    n=1
    lo,hi=bounds(a,None)
    pyramid=[]
    for j in range(6):
        pyramid.append((lo,hi))
        if len(lo)%2:lo=np.vstack([lo,lo[-1]]);hi=np.vstack([hi,hi[-1]])
        lo=np.minimum(lo[::2],lo[1::2]);hi=np.maximum(hi[::2],hi[1::2])
    i,j=np.triu_indices(len(lo))
    for lo,hi in pyramid[::-1]:
        i,j=np.stack([i,i,i,i],1).ravel()*2+np.tile([0,0,1,1],len(i)),np.stack([j,j,j,j],1).ravel()*2+np.tile([0,1,0,1],len(j))
        k=(i<=j)&(j<len(lo));i=i[k];j=j[k]
        for row in [0,1,2]:
            k=(lo[i,row]<=hi[j,row])&(lo[j,row]<=hi[i,row])
            i=i[k];j=j[k]
    u=m.f[i];w=m.f[j]
    k=(i<j)
    for x in range(3):
        for y in range(3):k &= u[:,x]!=w[:,y]
    i=i[k];j=j[k]
    def test(i,j):
        b,c=a[i],a[j]
        d=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0])
        q=np.einsum('nij,nj->ni',c-b[:,:1],d)
        return (q.min(1)<1e-12)&(q.max(1)>-1e-12)
    for _ in range(2):
        k=test(i,j);i,j=j[k],i[k]
    b,c=a[i],a[j]
    d=b[:,[1,2,0]]-b;e=c[:,[1,2,0]]-c
    ax=np.cross(d[:,:,None],e[:,None]).reshape(len(i),9,3).transpose(0,2,1)
    A=b@ax;B=c@ax
    k=((A.min(1)<=B.max(1)+1e-14)&(A.max(1)>=B.min(1)-1e-14)).all(1)
    i,j=i[k],j[k]
    if detail:
        groups=defaultdict(list)
        for x,y in zip(i,j):groups['/'.join([str(m.names[x]),str(m.names[y])])].append((int(x),int(y)))
        for a1,jj in groups.items():
            if detail!=1 and not any(x in a1 for x in detail):continue
            x,y=jj[len(jj)//2]
            print(a1,len(jj),x,y,'world',a[x].mean(0).round(2),'orig',m.p[m.f[x]].mean(0).round(2),m.p[m.f[y]].mean(0).round(2))
    return Counter('/'.join(sorted([str(m.names[x]),str(m.names[y])])) for x,y in zip(i,j))
def sample(n,step=2,detail=0):
    print(n)
    for t in np.arange(0,lengths[n]+.001,step):
        p=pose(n,t);a=deformed(m,p)
        c=hits(a,detail)
        if not c and a[:,2].min()>-.002:continue
        print('%4.1f'%t,int(a[:,2].min()*1000),*(k+':'+str(i) for k,i in c.items()))
if __name__=='__main__':
    for n in sys.argv[1:]:
        if ':' in n:
            n,t=n.split(':');print(n,t);hits(deformed(m,pose(n,float(t))),1)
        else:sample(n)
