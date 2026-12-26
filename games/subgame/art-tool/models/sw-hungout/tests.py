from cloth import *
def inspect(m):
    edges=Counter();v=[];ar=[];flips=[];tiny=[]
    for j,(idx,t,k,a) in enumerate(m.faces):
        for e in paired(idx):edges[tuple(sorted(e))]+=1
        p=m.P[idx]
        if k in ['front','back'] and area(p[:,[0,2]])*([1,-1][k=='back'])<=0:flips.append((idx,k,'flat',p[:,[0,2]]))
        if k in ['front','back'] and area(t)*([-1,1][k=='back'])<=0:flips.append((idx,k,'atlas',t))
        ar.append(abs(area(t)))
        if ar[-1]<1:tiny.append((k,idx))
    print('edges',Counter(edges.values()),'area',sum(ar)/2/512**2,'flips',len(flips),flips[:4],'tiny uv',tiny[:5])
    es=np.array(list(edges))
    l=np.linalg.norm(m.P[es[:,0]]-m.P[es[:,1]],axis=1)
    print('short',len(l[l<.01199]),es[l<.01199][:15])
    # Cluster along shared UV edges first, then measure vertex-to-edge
    # distances between distinct charts (concave regions of one chart are continuous).
    parts=list(range(len(m.faces)));lines={}
    def root(a):
        while parts[a]!=a:a=parts[a]
        return a
    for num,(idx,t,k,a) in enumerate(m.faces):
        for i,j in paired(list(range(3))):
            e=tuple(sorted((tuple(t[i]),tuple(t[j]))))
            if e in lines:parts[root(num)]=root(lines.pop(e))
            else:lines[e]=num
    ids=np.array([root(i) for i in lines.values()])
    A=np.array(list(lines))
    s=A[:,0];d=A[:,1]-s
    def nearest(v):
        t=((v[:,None]-s[None,:])*d[None,:]).sum(2)/(d*d).sum(1)
        g=np.linalg.norm(v[:,None]-s[None,:]-np.clip(t,0,1)[:,:,None]*d[None,:],axis=2)
        return g[ids[None,:]!=ids[:,None]].min()
    gap=min(nearest(A[:,i]) for i in range(2))
    print('atlas islands',len(set(ids)),'margin_px',gap)
    assert gap>=8 and not len(flips)
if __name__=='__main__':inspect(make())

def probes(m,points,label='',pr=True):
    # Non-neighbour triangle/triangle intersections, both directions, in evaluated coordinates
    f=np.array([p[0] for p in m.faces])
    p=points[f]
    lo=p.min(1);hi=p.max(1)
    i,j=np.where((lo[:,0,None]<=hi[:,0])&(hi[:,0,None]>=lo[:,0])&(lo[:,2,None]<=hi[:,2])&(hi[:,2,None]>=lo[:,2]))
    t=(i<j)&(lo[i,1]<=hi[j,1])&(hi[i,1]>=lo[j,1])
    i,j=i[t],j[t]
    t=~(f[i,:,None]==f[j,None,:]).any((1,2))
    i,j=i[t],j[t]
    def passes(a,b):
        o,e,h=b.transpose(1,0,2);e=e-o;h=h-o
        def dot(x,y):return (x*y).sum(-1)
        hit=np.zeros(len(a),bool)
        for k in range(3):
            orig=a[:,k];d=a[:,(k+1)%3]-orig
            r=orig-o;v=np.cross(d,h);w=np.cross(r,e)
            det=dot(e,v)
            inv=np.divide(1.,det,out=np.zeros_like(det),where=abs(det)>1e-11)
            x=dot(r,v)*inv;y=dot(d,w)*inv;z=dot(h,w)*inv
            hit|=(x>=0)&(y>=0)&(x+y<=1)&(z>=0)&(z<=1)&(inv!=0)
        return hit
    use=passes(p[i],p[j])|passes(p[j],p[i])
    pairs=list(zip(i[use],j[use]))
    if pr:print(label,len(pairs),[(f[u].tolist(),f[v].tolist()) for u,v in pairs[:6]])
    return pairs
if __name__=='__main__':
    import rig
    m=make()
    probes(m,m.P,'bind')
    for name,p in rig.testposes().items():probes(m,p.deform(m),name)
    for t in (0,41,69,88,119):probes(m,rig.hangs(t).deform(m),'f%d'%t)
