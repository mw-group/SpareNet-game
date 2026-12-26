from sheet import *
from collections import Counter
names='gable mattress table mat mirror deck rope knot plot crate-open marks line'.split()
def hits(p):
    lo=p.min(1);hi=p.max(1)
    i,j=np.where(np.all((lo[:,None]<=hi+1e-8)&(hi[:,None]>=lo-1e-8),axis=2))
    ok=i!=j;i=i[ok];j=j[ok]
    x,y,z=p[j].transpose(1,0,2)
    a,b=y-x,z-x
    def dp(u,v):return np.sum(u*v,axis=-1)
    bad=set()
    for k in range(3):
        origin=p[i,k];v=p[i,(k+1)%3]-origin
        h=np.cross(v,b)
        det=dp(a,h)
        t=origin-x
        cross=np.cross(t,a)
        r=np.divide(1,det,out=np.zeros_like(det),where=np.abs(det)>1e-10)
        A=r*dp(t,h);B=r*dp(v,cross);C=r*dp(b,cross)
        eps=.00001
        sel=np.where((A>eps)&(B>eps)&(A+B<1-eps)&(C>eps)&(C<1-eps))[0]
        for l in sel:bad.add(tuple(sorted((int(i[l]),int(j[l])))))
    return sorted(bad)
def shell(p):
    edges=Counter()
    graph={}
    for tri in p:
        for x,y in zip(tri,np.roll(tri,-1,axis=0)):
            x=tuple(x);y=tuple(y)
            graph.setdefault(x,set()).add(y)
            graph.setdefault(y,set()).add(x)
            edges[x,y]+=1
    assert max(edges.values())==1
    n=0
    while graph:
        pending={next(iter(graph))}
        while pending:pending.update(v for v in graph.pop(pending.pop()) if v in graph)
        n+=1
    return n,[(x,y) for x,y in edges if (y,x) not in edges]
def report(name):
    stats=[]
    for n in (name,name+'-far'):
        p,u=read(n)
        bad=hits(p)
        if bad:print(n,'hits',len(bad),bad[:15])
        ns,edge=shell(p)
        if name not in ('mat','deck','knot','rope','line'):assert not edge
        J=np.linalg.pinv(p[:,1:]-p[:,:1])@(u[:,1:]-u[:,:1])
        sv=np.linalg.svdvals(J)
        stretch=(sv[:,0]/sv[:,1]).max()
        if stretch>1.501 or u.min()<0 or u.max()>1024:print(n,'UV',stretch,u.min(),u.max())
        stats.append((len(p),ns,edge))
    proj=[]
    for az,el in ((0,0),(180,0),(90,0),(-90,0),(45,0),(0,90),(32,18),(-42,31)):
        q=[read(n)[0]@matrix(az,el) for n in (name,name+'-far')]
        a=np.concatenate(q)
        center=(a.max((0,1))+a.min((0,1)))*.5
        sc=390/np.ptp(a,axis=(0,1))[:2].max()
        masks=[];cols=[]
        for k,n in enumerate((name,name+'-far')):
            f=Film(400,400,1)
            f.draw((q[k]-center)*sc+[200,200,0],read(n)[1])
            b=f.z>-1.e7
            masks.append(b)
            cols.append(int(f.c[b].mean()) if b.any() else -1)
        s,t=masks
        iou=round((s&t).sum()/max(1,(s|t).sum())*100)
        proj.append((iou,*cols))
    print(name,[(n,s,len(e)) for n,s,e in stats], 'iou',[p[0] for p in proj], 'values', [p[1:] for p in proj][::2])
    return stats,proj
if __name__=='__main__':
    for n in (sys.argv[1:] or names):report(n)

def distance_test():
    # 1600-pixel frame, horizontal 70 degree field of view, at 45 metres.
    f=Film(1600,910,3)
    for i,n in enumerate(names):
        for k in [0,1]:
            model=n+('-far' if k else '')
            scale=800/tan(radians(35))/45
            p,u=read(model)
            q=p@matrix(18,6 if n not in ('deck','line','mat') else 19)
            q-=np.array([0,0,0])
            center=(q.max((0,1))+q.min((0,1)))*.5
            f.draw((q-center)*scale+[(i%3)*530+140+255*k,(i//3)*215+135,0],u)
    f.image().save('tmp/distance.png')
