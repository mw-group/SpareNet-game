from motion import *
def trim(m,budget):
    # paired edge collapses inside regular charts with identical UV borders
    V=np.array(m.V)
    T=np.array(m.T)
    U=np.array(m.uv)
    tags=np.array(m.tag)
    for repeat in range(12):
        if len(T)<=budget:break
        E=np.concatenate([T[:,[i,(i+1)%3]] for i in range(3)])
        edges,mult=np.unique(np.sort(E,axis=-1),axis=0,return_counts=True)
        x,y=edges[mult==2].T
        locked=np.zeros(len(V),bool)
        seam=np.zeros(len(V),bool)
        uv=np.zeros((len(V),2))
        uv[T]=U
        seam[T[(abs(uv[T]-U)>.00001).any(2)]]=True
        for k in range(3):
            seam[T[:,k][(abs(uv[T[:,k]]-U[:,k])>.001).any(1)]]=True
        locked[T[np.isin(tags,['face','cowl','skirts','robe','jaw','page','pin','inkstone','digitR0','digitR1'])]]=True
        locked|=seam
        locked[edges[mult!=2]]=True
        N=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]])
        N/=np.maximum(.001,np.linalg.norm(N,axis=1)[:,None])
        Q=np.zeros((len(V),3,3))
        for j in range(3):np.add.at(Q,T[:,j],N[:,:,None]*N[:,None,:])
        delta=V[x]-V[y]
        score=np.einsum('ni,nij,nj->n',delta,Q[x]+Q[y],delta)+.013*(delta**2).sum(1)
        score[locked[x]|locked[y]]=1e20
        incidence=[set() for _ in V]; hits=[[] for _ in V]
        for i,vs in enumerate(T):
            for a in vs:incidence[a].update(vs);hits[a].append(i)
        redirect=np.arange(len(V));stale=set();count=0;nu=U.copy()
        for idx in np.argsort(score):
            if score[idx]>1e18:break
            a,b=x[idx],y[idx]
            if a in stale or b in stale:continue
            if len(incidence[a]&incidence[b])!=4:continue
            q=.5*(uv[a]+uv[b])
            faces=list(set(hits[a]+hits[b])-set(hits[a]).intersection(hits[b]))
            local=U[faces].copy()
            local[(T[faces]==a)|(T[faces]==b)]=q
            area=lambda x:(x[:,1,0]-x[:,0,0])*(x[:,2,1]-x[:,0,1])-(x[:,2,0]-x[:,0,0])*(x[:,1,1]-x[:,0,1])
            if np.min(area(local)/np.maximum(1e-10,abs(area(U[faces])))*np.sign(area(U[faces])))<.14:continue
            nu[faces]=local
            V[a]=(V[a]+V[b])*.5
            nw={n:.5*(m.W[a].get(n,0)+m.W[b].get(n,0)) for n in set(m.W[a])|set(m.W[b])}
            m.W[a]=nw
            redirect[b]=a; stale.update(incidence[a]|incidence[b]);count+=2
            if len(T)-count<=budget:break
        T=redirect[T]; mask=(np.diff(np.sort(T,axis=1),axis=1)!=0).all(1)
        T=T[mask];U=nu[mask];tags=tags[mask]
    used,inv=np.unique(T,return_inverse=True)
    m.V=list(V[used]);m.W=[m.W[i] for i in used]
    m.T=inv.reshape(-1,3);m.uv=U;m.tag=list(tags)
def pack(ms):
    raw={s:m.chart[s] for m in ms for s in m.chart}
    def place(f,mode):
        put={};free=[(0,0,1024,1024)]
        for key,(w,h) in sorted(raw.items(),key=lambda item:-max(item[1])**1.2*min(item[1])**(.38 if mode else 0)):
            options=[]
            for rot,(a,b) in enumerate([(w,h),(h,w)]):
                a,b=round(f*a)+10,round(f*b)+10
                for x,y,W,H in free:
                    if W>=a and H>=b:options.append((min(W-a,H-b),max(W-a,H-b),y,x,a,b,rot))
            if not options:return
            _,_,y,x,a,b,rot=min(options)
            put[key]=(x+5,y+5,a-10,b-10,rot)
            remaining=[]
            for i,j,u,v in free:
                if i>=x+a or x>=i+u or j>=y+b or y>=j+v:
                    remaining.append((i,j,u,v));continue
                if i<x:remaining.append((i,j,x-i,v))
                if j<y:remaining.append((i,j,u,y-j))
                if i+u>x+a:remaining.append((x+a,j,i+u-x-a,v))
                if j+v>y+b:remaining.append((i,y+b,u,j+v-y-b))
            free=[r for r in set(remaining) if not any(o!=r and o[0]<=r[0] and o[1]<=r[1] and o[0]+o[2]>=r[0]+r[2] and o[1]+o[3]>=r[1]+r[3] for o in remaining)]
        return put
    for s in range(100,70,-1):
        where=place(s*.01,0) or place(s*.01,1)
        if where:break
    print('atlas scale',s)
    for m in ms:
        m.UV=np.zeros_like(m.uv)
        for i,(tag,uv) in enumerate(zip(m.tag,m.uv)):
            x,y,w,h,sw=where[tag]
            m.UV[i]=(x,y)+(uv[:,::-1] if sw else uv)*(w,h)
def bary(v,maxw,maxh):
    a,b,c=v
    x,y=np.maximum(0,np.ceil(v.min(0))).astype(int)
    r,h=np.minimum([maxw,maxh],np.floor(v.max(0))+1).astype(int)
    if r<=x or h<=y:return None
    u,v=a-c,b-c;det=u[0]*v[1]-u[1]*v[0]
    if abs(det)<1e-8:return None
    Y,X=np.ogrid[y:h,x:r]
    A=((X-c[0])*v[1]-(Y-c[1])*v[0])/det
    B=((Y-c[1])*u[0]-(X-c[0])*u[1])/det
    j,i=np.where((A>=-1e-7)&(B>=-1e-7)&(A+B<=1.0000001))
    return j+y,i+x,np.array([A[j,i],B[j,i],1-A[j,i]-B[j,i]]).T
def normals(m,points):
    t=points[m.T]
    N=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    N=N/np.maximum(1e-6,np.linalg.norm(N,axis=1)[:,None])
    out=np.zeros_like(points)
    for k in range(3):np.add.at(out,m.T[:,k],N)
    return out/np.maximum(1e-6,np.linalg.norm(out,axis=1)[:,None])
