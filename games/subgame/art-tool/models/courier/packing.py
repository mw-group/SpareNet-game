"""Reserve a thin strip for small, disconnected UV patches left by decimation.
Treat both LODs together so each uses exactly the same image."""
import numpy as np

def sets(obj):
    m=obj.data
    uv=np.array([l.uv[:] for l in m.uv_layers.active.data])*[1024,-1024]+[0,1024]
    seen=set()
    edges={}
    neighbors=[set() for p in m.polygons]
    for p in m.polygons:
        k=p.index
        for j in range(3):
            a=p.loop_start+j;b=p.loop_start+(j+1)%3
            key=tuple(sorted([(m.loops[i].vertex_index,tuple(uv[i])) for i in (a,b)]))
            if key in edges:
                n=edges[key];neighbors[k].add(n);neighbors[n].add(k)
            else:edges[key]=k
    groups={}
    for v in range(len(neighbors)):
        if v in seen:continue
        seen.add(v);component=[v]
        for f in component:
            for j in neighbors[f]:
                if j not in seen:seen.add(j);component.append(j)
        ix=np.array([l for f in component for l in m.polygons[f].loop_indices])
        groups.setdefault(m.attributes['cloth'].data[v].value,[]).append(ix)
    return uv,[ix for segs in groups.values() for ix in sorted(segs,key=len,reverse=True)[1:]],groups

def sample(a,x,y):
    x=np.clip(x-.5,0,1022.999);y=np.clip(y-.5,0,1022.999)
    i=x.astype(int);j=y.astype(int)
    u=(x-i)[...,None];v=(y-j)[...,None]
    return (1-v)*((1-u)*a[j,i]+u*a[j,i+1])+v*((1-u)*a[j+1,i]+u*a[j+1,i+1])

def layout(objects,paint):
    groups=[sets(o) for o in objects]
    amount=sum(len(q[1]) for q in groups)
    print('additional charts',amount)
    step=1024//max(1,amount)
    assert step>=19
    width=42
    start=1024-width
    shrink=(start-312)/(1024-312)
    output=paint.copy()
    X=np.arange(312,start)+.5
    output[:,312:start]=sample(paint,312+(X[None,:]-312)/shrink,np.arange(1024)[:,None]+.5)
    k=0
    for o,(uv,small,_) in zip(objects,groups):
        new=uv.copy()
        new[:,0]=np.where(uv[:,0]<312,uv[:,0],312+(uv[:,0]-312)*shrink)
        for ix in small:
            region=uv[ix]
            lo,hi=region.min(0),region.max(0)
            wh=np.maximum(hi-lo,1)
            ratio=np.array([width-12,step-12])/wh
            new[ix]=(uv[ix]-lo)*ratio+[start+6,k*step+6]
            yy,xx=np.mgrid[:step,:width]
            tile=lo+(np.stack([xx,yy],axis=-1)-5.5)/ratio
            tile=np.clip(tile,lo+.1,hi-.1)
            output[k*step:k*step+step,start:]=sample(paint,tile[:,:,0],tile[:,:,1])
            k+=1
        o.data.uv_layers.active.data.foreach_set('uv',np.ascontiguousarray((new-[0,1024])/[1024,-1024],dtype='f').ravel())
        o.data.update()
        pts,_,lookup=sets(o)
        bounds=[(pts[index].min(0),pts[index].max(0)) for segs in lookup.values() for index in segs]
        sep=min(np.linalg.norm(np.maximum(np.maximum(a-d,c-b),0)) for i,(a,b) in enumerate(bounds) for c,d in bounds[:i])
        print('UV island count',len(bounds),'minimum gap',round(sep,2))
        assert sep>=8
    return output
