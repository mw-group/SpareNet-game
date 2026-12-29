"""Nested Catmull-Clark cage, with common parametric coordinates at all four levels.
Keep the finer samples that contribute most to the outline or the relief."""
import numpy as np
import form, layout, surface
from collections import defaultdict
def orient():
    adj=defaultdict(list)
    for k,f in enumerate(form.F):
        for a,b in zip(f,f[1:]+f[:1]):adj[min(a,b),max(a,b)].append((k,a<b))
    assert all(len(e)==2 for e in adj.values())
    reverse={0:False} # first band bottom to top, from -X towards -Y
    todo=[0]
    while todo:
        k=todo.pop();f=form.F[k]
        for a,b in zip(f,f[1:]+f[:1]):
            for i,j in adj[min(a,b),max(a,b)]:
                if i==k:continue
                r=reverse[k]^(j==(a<b))
                if i in reverse:assert reverse[i]==r
                else:reverse[i]=r;todo.append(i)
    assert len(reverse)==len(form.F)
    return reverse

def init():
    rev=orient()
    faces=[];uv=[]
    for k,(f,c,n) in enumerate(zip(form.F,form.UV,form.zones)):
        u,v=layout.mapuv(n,*np.array(c).T);t=np.stack([u,v],-1)
        faces.append(list(reversed(f)) if rev[k] else list(f))
        uv.append(t[::-1] if rev[k] else t)
    names=sorted(set(q for w in form.W for q in w))
    p=np.array(form.V)*1000
    weights=np.array([[w.get(n,0) for n in names] for w in form.W])
    return p,weights,names,faces,uv,np.array([layout.names.index(n) for n in form.zones],np.int16)

def split(p,w,f,t,zone,first=False):
    nv=len(p);nf=len(f)
    if first:
        count=np.array([len(g) for g in f])
        start=np.cumsum(count)-count;index=np.repeat(np.arange(nf),count)
        a=np.concatenate(f);uv=np.concatenate(t)
        nxt=np.arange(1,len(a)+1);nxt[start+count-1]=start
        prev=np.arange(len(a))-1;prev[start]=start+count-1
        def means(x):return np.add.reduceat(x,start,axis=0)/count[:,None]
    else:
        a=f.ravel();uv=t.reshape(-1,2)
        index=np.arange(len(a))//4
        nxt=index*4+((np.arange(len(a))+1)%4)
        prev=index*4+((np.arange(len(a))-1)%4)
        def means(x):return x.reshape(nf,4,-1).mean(axis=1)
    b=a[nxt];key=np.minimum(a,b)*nv+np.maximum(a,b)
    order=np.argsort(key).reshape(-1,2)
    assert (key[order[:,0]]==key[order[:,1]]).all()
    l,r=order.T
    edge=np.empty(len(a),int);edge[l]=edge[r]=np.arange(len(l))+nv
    center=index+nv+len(l)
    q=np.stack([a,edge,center,edge[prev]],axis=-1)
    mid=(uv+uv[nxt])*.5
    outuv=np.stack([uv,mid,means(uv)[index],mid[prev]],axis=1)
    n=np.bincount(a)[:,None]
    def sub(x):
        c=means(x[a]);e=(x[a[l]]+x[b[l]]+c[index[l]]+c[index[r]])*.25
        accum=np.zeros_like(x)
        np.add.at(accum,a,c[index]+x[b])
        moved=(1-2/n)*x+accum/(n*n)
        return np.concatenate([moved,e,c])
    return sub(p),sub(w) if w is not None else None,q,outuv,zone[index],(f,t,zone,edge,center,index)
def unit(x):return x/np.maximum(1.e-11,np.linalg.norm(x,axis=-1,keepdims=True))
def norm(p,f):
    a,b,c,d=f.T
    x=unit(np.cross(p[c]-p[a],p[d]-p[b]))
    m=np.zeros_like(p)
    for i in f.T:np.add.at(m,i,x)
    return unit(m)
def attenuate(p0,p,faces):
    # restrict displacements in pinched inside bends
    for _ in range(4):
        a,b,c,d=faces.T
        n=np.cross(p0[c]-p0[a],p0[d]-p0[b])
        now=np.cross(p[c]-p[a],p[d]-p[b])
        mask=np.sum(n*now,axis=1)<.15*np.sum(n*n,axis=1)
        if not mask.any():break
        ids=np.unique(faces[mask]);p[ids]=p[ids]*.58+p0[ids]*.42
def build(level=4):
    p,w,bones,f,t,z=init()
    stages=[]
    for i in range(level):
        p,w,f,t,z,con=split(p,w,f,t,z,not i)
        if i<2:stages.append((con,w))
        if i==1:w=None
    print('Sculpt',len(f)*2,flush=True)
    normals=norm(p,f)
    dh=np.zeros(len(p));cnt=dh.copy()
    for k,name in enumerate(layout.names):
        mask=z==k;ids=f[mask].ravel()
        # one sample per vertex per chart, except that a cut has two sides
        tex=t[mask].reshape(-1,2)*4096
        _,ii=np.unique(ids*2+(tex[:,0]>layout.rect[name][0]+layout.rect[name][2]*.5),return_index=True)
        ids=ids[ii];u,v=layout.local(name,*tex[ii].T)
        h=surface.detail(name,u,v)
        np.add.at(dh,ids,h)
        np.add.at(cnt,ids,1)
    high=p+normals*(dh/cnt)[:,None]
    attenuate(p,high,f)
    # preserve sole and crown datum
    high[:,2]-=high[:,2].min()
    high[:,2]*=1780/high[:,2].max()
    high*=.001
    normals=norm(high,f)
    for head in [0,1]:
        mask=np.isin(z,[0,1])==head
        q=f[mask];uv=t[mask]
        j=np.array([0,1,2,0,2,3])
        tri=q[:,j].reshape(-1,3)
        with open('hd/high%d.bin'%head,'wb') as out:
            np.array([len(high),len(tri)],'i').tofile(out)
            high.astype('f').tofile(out);normals.astype('f').tofile(out)
            tri.astype('i').tofile(out);uv[:,j].astype('f').tofile(out)
    return high,stages,bones

def reduce(data,far=False):
    p,stages,names=data
    (faces,t,z,edges,centers,index),weights=stages[0 if far else 1]
    old=edges.min()
    pts=np.concatenate(faces) if far else faces.ravel()
    cnt=np.array([len(g) for g in faces])
    start=np.cumsum(cnt)-cnt
    nxt=np.arange(1,len(pts)+1);nxt[start+cnt-1]=start
    c=centers[start]
    a=p[pts];b=p[pts[nxt]]
    dist=np.linalg.norm(b-a,axis=1)
    dev=np.linalg.norm(p[edges]-(a+b)*.5,axis=1)
    errc=np.linalg.norm(p[c]-np.add.reduceat(a,start,axis=0)/cnt[:,None],axis=1)
    # reward clean boundaries on tailored details and folds
    mult=np.choose(np.isin(z,[0,1]).astype(int),[1.,1.45])
    error=np.zeros(len(weights))
    np.maximum.at(error,edges,(dev+.022*dist)*np.sqrt(dist+.001)*mult[index])
    mean=np.add.reduceat(dist,start)/cnt
    error[c]=(errc+.023*mean)*np.sqrt(mean+.001)*mult
    error[c[cnt>4]]=1
    # In a transition cell use an interior fan to avoid collapsed UV edges.
    lo=0.;hi=error[old:].max()
    for _ in range(40):
        cut=(lo+hi)/2
        keep=error>=cut
        keep[:old]=True
        keep[c]|=np.logical_or.reduceat(keep[edges],start)
        if keep.sum()>(4482 if far else 19982):lo=cut
        else:hi=cut
    out=[];uv=[];zones=[]
    for i,(g,t0) in enumerate(zip(faces,t)):
        j=c[i]
        if not keep[j]:
            out.append(list(g));uv.append(t0);zones.append(z[i]);continue
        v=[];s=[];tc=t0.mean(0)
        for r,l in enumerate(g):
            v.append(l);s.append(t0[r])
            e=edges[start[i]+r]
            if keep[e]:v.append(e);s.append((t0[r]+t0[(r+1)%len(g)])*.5)
        for r in range(len(v)):
            out.append([v[r-1],v[r],j]);uv.append([s[r-1],s[r],tc]);zones.append(z[i])
    re=np.cumsum(keep)-1
    out=[[int(re[k]) for k in g] for g in out]
    v=p[:len(keep)][keep].copy()
    v[:,2]-=v[:,2].min();v[:,2]*=1.78/v[:,2].max()
    print('retopo',len(v),'v',sum(len(q)-2 for q in out),'tris')
    return v,weights[keep],names,out,uv,zones

def soften(v,w,f,bones):
    # Spread flexion across the sewn-in gussets. Keep the hard carrier, roll,
    # waistband, boot, outer pads and the head independent of this pass.
    edge=np.unique(np.sort([(a,c) for g in f for a,c in zip(g,g[1:]+g[:1])],axis=1),axis=0)
    a,c=np.concatenate([edge,edge[:,::-1]]).T
    dist=np.linalg.norm(v[a]-v[c],axis=1)
    x,y,h=v.T*1000
    x=abs(x)
    clamp=lambda x:np.minimum(1,np.maximum(x,0))
    shoulder=clamp((x-126)/48)*clamp((297-x)/72)*clamp((h-1110)/102)*clamp((1430-h)/82)*clamp((165-abs(y))/56)
    gusset=clamp((172-x)/69)*clamp((h-654)/95)*clamp((1000-h)/120)
    strength=(np.maximum(shoulder,gusset)*.76)[:,None]
    # Soft constraint to the painted weights, normalized Laplace relaxation
    local=1/np.maximum(.007,dist)**.25
    local/=np.bincount(a,weights=local)[a]
    sel=strength[a,0]>0
    a,c,local=a[sel],c[sel],local[sel]
    start=w.copy()
    for _ in range(50 if len(v)>9000 else 9):
        adj=np.zeros_like(w)
        np.add.at(adj,a,w[c]*local[:,None])
        w=w+(adj-w)*strength
        w=w*.995+start*.005
    # Coalesce nearby spine influences before the four-weight cut. Avoid
    # exchanging a trunk influence for an elbow influence in a single edge.
    for suffix in ('L','R'):
        upper=bones.index('arm1.'+suffix)
        fore=bones.index('arm2.'+suffix)
        chest=bones.index('chest')
        thorax=bones.index('chest2')
        move=w[:,chest]*clamp((w[:,upper]+w[:,fore]-.12)/.26)
        w[:,chest]-=move
        w[:,thorax]+=move
    order=np.argsort(-w,axis=1)
    np.put_along_axis(w,order[:,4:],0.,axis=1)
    return w/w.sum(axis=1,keepdims=True)
