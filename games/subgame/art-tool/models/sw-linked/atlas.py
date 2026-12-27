"""Seam-bounded conformal charts. Keep the facial plane large and use the triangular spaces
between arms and sleeves to carry the smaller scraps and fingertips."""
import numpy as np
from collections import defaultdict
from check import tris
def det(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def neighbours(f,seams):
    ed=defaultdict(list);adj=defaultdict(list)
    for i,(a,b,c) in enumerate(f):
        for x,y in ((a,b),(b,c),(c,a)):
            k=min(x,y),max(x,y)
            if k not in seams:ed[k].append(i)
    for j in ed.values():
        if len(j)==2:
            x,y=j;adj[x].append(y);adj[y].append(x)
    return adj
def patches(ids,adj):
    unseen=set(ids)
    while unseen:
        q=[min(unseen)];unseen.remove(q[0])
        for j in q:
            for k in adj[j]:
                if k in unseen:q.append(k);unseen.remove(k)
        yield np.array(q)
def conform(v,f):
    # Complex form of the least-squares Cauchy-Riemann equations
    ids,idx=np.unique(f,return_inverse=True);idx=idx.reshape(f.shape)
    p=v[ids];n=len(p)
    a,b,c=p[idx].transpose(1,0,2)
    u=b-a;w=c-a
    area=np.linalg.norm(np.cross(u,w),axis=-1)
    d=np.linalg.norm(u,axis=-1);z=((u*w).sum(1)+1j*area)/d
    mat=np.zeros((len(f),n),complex)
    mat[np.arange(len(f))[:,None],idx]=np.array([d-z,z,-d]).T/np.sqrt(area[:,None])
    x,y=np.unravel_index(np.argmax(((p[None]-p[:,None])**2).sum(2)),(n,n))
    free=np.setdiff1d(np.arange(n),[x,y])
    uv=np.zeros(n,complex);uv[y]=1
    m=mat[:,free]
    uv[free]=np.linalg.solve(m.conj().T@m+1e-12*np.eye(len(free)),m.conj().T@(-mat[:,y]))
    q=np.stack([uv.real,uv.imag],1)[idx]
    a,b,c=q.transpose(1,0,2)
    ar=det(b-a,c-a)
    q*=np.sqrt(area.sum()/max(1.e-9,ar.sum()))
    bad=min(ar/area)<.028*ar.sum()/area.sum()
    # Positive local maps can still have a crossing along a concave boundary.
    e=idx[:,[0,1,2,0]]
    unique,cnt=np.unique(np.sort(np.stack([e[:,:-1],e[:,1:]],2).reshape(-1,2)),axis=0,return_counts=True)
    u,v=unique[cnt==1].T
    w=np.stack([uv.real,uv.imag],1)
    r=w[u];s=w[v]
    a=det((s-r)[None],r[:,None]-r[None]);b=det((s-r)[None],s[:,None]-r[None])
    k=(a*b< -1e-16)
    return q, bad or np.any(k & k.T)
def arrange(v,f,t,seams):
    adj=neighbours(f,seams)
    def charts(indices):
        q,bad=conform(v,f[indices])
        if bad and len(indices)>1:
            # split a folded chart and solve the smaller sub-charts
            p=v[f[indices]].mean(1);p=p-p.mean(0)
            sel=np.argsort(p@np.linalg.svd(p,full_matrices=False)[2][0])
            for group in np.array_split(indices[sel],2):
                for ids in patches(group,adj):yield from charts(ids)
            return
        tag=t[indices[0]]
        bias=1.
        if tag=='d head':bias=2.5 if (v[f[indices]].mean((0,1))[1]<.012 and len(indices)>15) else 1.26
        elif 'palm' in tag:bias=1.42
        elif 'digit' in tag:bias=1.2
        elif 'rag' in tag:bias=.83
        elif 'knee' in tag:bias=.91
        a=np.arange(60)*np.pi/120;s,c=np.sin(a),np.cos(a)
        R=np.array([[c,s],[-s,c]]).transpose(2,0,1)
        box=np.ptp(q.reshape(-1,2)@R,axis=1)
        j=np.argmin(box.prod(1)+.028*box.sum(1))
        q=q@R[j]*bias
        if box[j,1]>box[j,0]:q=q[...,::-1]*[-1,1]
        yield (indices,q-q.min((0,1)))
    return sorted((x for p in patches(range(len(f)),adj) for x in charts(p)),key=lambda e:-max(e[1].max((0,1))))
def pack(charts,n,scale,pad=9):
    # Horizontal shelves follow the projected hull of the last chart in each column.
    # Expand both ends of each scan line including its neighbouring rows by pad.
    top=np.full(1024,4.)
    out=np.zeros((n,3,2))
    for ids,q0 in charts:
        best=None
        for rotation in (0,1):
            q=(q0[...,::-1]*[-1,1] if rotation else q0)*scale
            q=q-q.min((0,1))
            p=q.reshape(-1,2)
            w=int(np.ceil(p[:,0].max()))+1
            if w>1016:return None
            x=np.arange(w)
            def edge(py):
                # piecewise linear lower chain
                chain=[]
                for j in np.lexsort((py,p[:,0])):
                    h,l=p[j,0],py[j]
                    if len(chain) and chain[-1][0]==h:continue
                    while len(chain)>1:
                        a,b=chain[-2];c,d=chain[-1]
                        if (h-c)*(d-b)<(l-d)*(c-a):break
                        chain.pop()
                    chain.append((h,l))
                a,b=zip(*chain)
                return np.minimum(np.interp(x-1,a,b),np.interp(x+1,a,b))
            low=edge(p[:,1]);high=-edge(-p[:,1])
            pts=np.lib.stride_tricks.sliding_window_view(top[4:-4],w)
            for inv in (0,1):
                bot,hi=(low,high) if not inv else (-high[::-1],-low[::-1])
                y=(pts-bot).max(1)
                cost=y+hi.max()+.046*(y+hi.mean()-pts.mean(1))
                x0=cost.argmin()
                if best is None or cost[x0]<best[0]:best=(cost[x0],int(x0)+4,y[x0],q,hi,inv)
        _,x,y,q,h,inv=best
        if y+h.max()>1020:return None
        if inv:q=[q.max(),0]-q;q[:,:,0]-=q[:,:,0].min()
        out[ids]=q+[x,y]
        for offset in range(-pad,pad+1):
            start=max(x+offset,0);end=min(1024,x+offset+len(h))
            top[start:end]=np.maximum(top[start:end],y+h[start-x-offset:end-x-offset]+pad)
    return out
def unwrap(ms):
    data=[tris(m) for m in ms]
    charts=[];n=0
    for m,(f,t) in zip(ms,data):
        charts.extend((ids+n,q) for ids,q in arrange(m.v,f,t,m.seams));n+=len(f)
    charts.sort(key=lambda c:-c[1].max())
    print('charts',len(charts))
    lo,hi=55,280;out=None
    for _ in range(6):
        scale=.5*(lo+hi)
        uv=pack(charts,n,scale,10)
        if uv is None:hi=scale
        else:lo=scale;out=uv
    assert out is not None
    print('atlas pixels per metre',lo)
    a,b,c=out.transpose(1,0,2)
    print('UV area',abs(det(b-a,c-a)).sum()*.5/1024**2,'smallest',min(det(b-a,c-a))*.5)
    start=0
    for m,(f,t) in zip(ms,data):
        m.F=f;m.T=t;m.uv=out[start:start+len(f)]/1024;start+=len(f)
    return ms
if __name__=='__main__':
    import figure,time
    t=time.time()
    ms=unwrap(figure.build())
    print(time.time()-t)
    from PIL import Image,ImageDraw
    im=Image.new('RGB',(1024,1024),'#343333');p=ImageDraw.Draw(im)
    for m in ms:
        for tri,tag in zip(m.uv,m.T):p.polygon(list(map(tuple,tri*1024)),fill=['#d2d1c0','#bca5a5','#d3d1d1','#b2c3ce']['abcd'.index(tag[0])],outline='#766764')
    im.save('tmp/uv.png')
