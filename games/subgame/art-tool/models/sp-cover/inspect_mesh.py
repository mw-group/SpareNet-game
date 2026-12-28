import numpy as np
def check_space(m):
    # Minimum separation between nonincident triangles with similar normals
    T=m.v[np.array(m.f)]
    a,b,c=T.transpose(1,0,2)
    N=np.cross(b-a,c-a)
    N/=np.linalg.norm(N,axis=1)[:,None]
    lo=T.min(axis=1);hi=T.max(axis=1)
    fl=np.array(m.f)
    take=np.triu(N@N.T>0,k=1)
    for i in range(3):
        ok=lo[:,i,None]<hi[None,:,i]+.012
        take&=ok&ok.T
    l,r=np.where(take)
    ok=~(fl[l,:,None]==fl[r,None,:]).any(axis=(1,2))
    l,r=l[ok],r[ok]
    if not len(l):return
    def dot(p,q):return np.sum(p*q,axis=-1)
    possibilities=[]
    for Q,V,nn in [(T[l],T[r],N[r]),(T[r],T[l],N[l])]:
        for j,p in enumerate(Q.transpose(1,0,2)):
            inside=np.ones(len(p),bool)
            for i,u in enumerate(V.transpose(1,0,2)):
                d=V[:,i-1]-u
                v=p-u
                h=dot(d,v)/dot(d,d)
                possibilities.append(np.linalg.norm(v-d*np.clip(h,0,1)[:,None],axis=1))
                inside&=dot(np.cross(d,v),nn)<=0
                e=Q[:,j-1]-p
                t=np.cross(d,e)
                tx=dot(t,t)+1.e-26
                s1=dot(np.cross(v,e),t)/tx
                s2=dot(np.cross(v,d),t)/tx
                spans=(s1>=0)&(s1<=1)&(s2>=0)&(s2<=1)&(tx>1.e-22)
                possibilities.append(np.where(spans,abs(dot(v,t))/np.sqrt(tx),1))
            possibilities.append(np.where(inside,abs(dot(p-V[:,0],nn)),1))
    distances=np.min(possibilities,axis=0)
    bad=np.where(distances<.01)[0]
    print('same-facing',m.name,len(bad),'close pairs')
    for i in bad[:5]:
        print(l[i],r[i],N[l[i]]@N[r[i]],distances[i],T[l[i]].round(4),T[r[i]].round(4))
    return len(bad)
if __name__=='__main__':
    import shape
    shape.build()
    for m in shape.models.values():
        check_space(m)

def islands(model):
    import collections
    edges=collections.defaultdict(list);adj=collections.defaultdict(list)
    for i,(k,uv) in enumerate(model.maps):
        for j in range(3):
            e=tuple(sorted(((model.f[i][j],uv[j]),(model.f[i][j-1],uv[j-1]))))
            edges[(k,e)].append(i)
    for atoms in edges.values():
        if len(atoms)==2:
            i,j=atoms;adj[i].append(j);adj[j].append(i)
    seen=set();g=collections.defaultdict(list)
    for i,(k,uv) in enumerate(model.maps):
        if i in seen:continue
        q=[i];seen.add(i)
        for j in q:
            for z in adj[j]:
                if z not in seen:q.append(z);seen.add(z)
        g[k].append(len(q))
    print('split charts',model.name,{k:v for k,v in g.items() if len(v)>1})
    return g

def validate(models,layout):
    limits={'wall-low':(2.4,.5,.8),'wall-high':(2.4,.5,1.5),'wall-corner':(1.5,1.5,.8),
            'wall-broken':(2.4,.5,.4),'snowman':(1.1,None,1.6),'hay':(1.3,None,1.2),
            'logs':(2.,.8,.8),'crates':(1.4,None,.8)}
    used=set()
    for m in models.values():
        for got,target in zip(m.size,limits[m.name]):
            if target is not None: assert abs(got-target)<=.05*target
        assert m.min_edge>=.02
        assert m.shells==(3 if m.name=='crates' else 1)
        assert not check_space(m)
        assert (m.v[np.array(m.f)][:,:,2].max(1)>-.1).all()
        charts=islands(m)
        for k,v in charts.items():
            assert len(v)==1 and k not in used
            used.add(k)
            assert all(0<=u<=1 and 0<=v<=1 for name,uv in m.maps if k==name for u,v in uv)
    assert set(layout)==used
    for k,(x,y,w,h,_) in layout.items():
        for l,(a,b,c,d,_) in layout.items():
            if k==l:continue
            assert max(a-x-w,b-y-h,x-a-c,y-b-d)>=10
