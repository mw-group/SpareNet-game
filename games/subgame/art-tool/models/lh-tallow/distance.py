# Exhaustive proximity check for non-neighbouring triangles.
def proximity(points,faces):
    tris=points[np.array(faces)]*1000
    cross=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0])
    nor=cross/np.linalg.norm(cross,axis=1,keepdims=True)
    lo=tris.min(1);hi=tris.max(1)
    pairs=[]
    for n in range(len(tris)):
        close=np.where(np.all((lo[n+1:]<=hi[n]+4)&(hi[n+1:]>=lo[n]-4),axis=1))[0]+n+1
        for j in close:
            if not set(faces[n])&set(faces[j]):pairs.append((n,j))
    print('pairs',len(pairs))
    a,b=np.array(pairs).T
    t1,t2=tris[a],tris[b]
    norm1,norm2=nor[a],nor[b]
    dot=lambda a,b:np.sum(a*b,axis=-1)
    clip01=lambda v:np.clip(v,0,1)
    def ptri(x,t,n):
        d=dot(x-t[:,0],n)
        ok=np.ones(len(t),bool)
        for i in range(3):
            p=t[:,i-1]
            ok&=dot(np.cross(t[:,i]-p,x-p),n)>=0
        return np.where(ok,np.abs(d),1e10)
    def eseg(p,q,r,s):
        d=q-p;e=s-r;w=p-r
        A=dot(d,d);B=dot(d,e);C=dot(e,e);D=dot(d,w);E=dot(e,w)
        x=clip01((B*E-C*D)/np.maximum(A*C-B**2,1e-12))
        y=clip01((E+B*x)/C)
        x=clip01((B*y-D)/A)
        return np.linalg.norm(w+x[:,None]*d-y[:,None]*e,axis=1)
    m=np.minimum.reduce([ptri(t1[:,i],t2,norm2) for i in range(3)]+[ptri(t2[:,i],t1,norm1) for i in range(3)]+[eseg(t1[:,i-1],t1[:,i],t2[:,j-1],t2[:,j]) for i in range(3) for j in range(3)])
    print('near pairs',sum(m<4),sum((m<4)&(dot(norm1,norm2)>0)))
    return m.min()
minimum_distance=proximity(xyz,F)
assert minimum_distance>=4
