from proof import *
from collections import Counter
def intersect(p):
    lo=p.min(1);hi=p.max(1)
    i,j=np.nonzero(((lo[:,None]<=hi[None,:]+1e-7)&(hi[:,None]>=lo[None,:]-1e-7)).all(2))
    a,b,c=p[j].transpose(1,0,2)
    u=b-a;v=c-a
    dot=lambda x,y: np.einsum('ij,ij->i',x,y)
    pairs=set()
    for t in range(3):
        start=p[i,t];end=p[i,(t+1)%3]
        d=end-start
        w=start-a
        h=np.cross(d,v)
        q=np.cross(w,u)
        f=dot(h,u)
        f=np.where(abs(f)<1e-9,np.nan,f)
        U=dot(w,h)/f;V=dot(d,q)/f;s=dot(q,v)/f
        ok=(U>1e-6)&(V>1e-6)&(U+V<1-1e-6)&(s>1e-6)&(s<1-1e-6)
        pairs.update(tuple(sorted(ab)) for ab in zip(i[ok].tolist(),j[ok].tolist()))
    return pairs
def coverage(n):
    ious=[]
    for az,el in [(0,0),(90,0),(0,89.99),(45,15),(-45,15),(135,25)]:
        r=Render(600,600,1);r.auto(n,az,el,.9)
        im=[]
        for k in [n,n+'-far']:
            img=Image.new('1',(600,600));draw=ImageDraw.Draw(img)
            p,uv,f,_=models[k]
            xy=(p@r.R)[:,:2]*r.scale+r.center
            for t in f:draw.polygon(list(map(tuple,xy[t])),fill=1)
            im.append(np.asarray(img))
        ious.append(round(100*(im[0]&im[1]).sum()/(im[0]|im[1]).sum()))
    return ious
def check(n,detail=False):
    pos,uv,idx,k=models[n]
    p=pos[idx]
    a=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)
    e=uv[idx]*1024
    s=e[:,1:]-e[:,:1]
    D=p[:,1:]-p[:,:1]
    m=np.linalg.pinv(D)@s
    den=np.linalg.svd(m,compute_uv=False)
    rat=den[:,0]/(den[:,1]+1e-6)
    bright=0.
    for wt in [[.333,.333,.334],[.7,.15,.15],[.15,.7,.15],[.15,.15,.7]]:
        x,y=(np.array(wt)@e).astype(int).T
        bright+=(maps[k][0][y,x].mean(-1)*a).sum()/a.sum()/4
    bb=np.round(np.stack([pos.min(0),pos.max(0)]),3)
    bad=intersect(p)
    print(n,len(p),'bounds',bb.flatten(),'grey',round(bright),'overlap',coverage(n) if not n.endswith('-far') else '','UV min',round(den[:,1].min()),'stretch',round(rat.max(),1),'crossings',len(bad))
    if bad and detail:
        for a,b in sorted(bad)[:7]:print(a,b,p[a].round(3).tolist(),p[b].round(3).tolist())
    if detail and 'uv' in sys.argv:
        for i in np.where((den[:,1]<98)|(rat>1.51))[0][:20]:print(i,p[i].round(3).tolist(),den[i].round(),round(rat[i],2))
if __name__=='__main__':
    read()
    for n in models:check(n,n in sys.argv)

def statistics(n,budget):
    from collections import defaultdict
    p,uv,faces,_=models[n]
    assert len(faces)<=budget and not intersect(p[faces])
    v,indices=np.unique(p,axis=0,return_inverse=True)
    edges=defaultdict(list)
    for i,loop in enumerate(indices[faces]):
        for a,b in zip(loop,np.roll(loop,-1)):
            edges[min(a,b),max(a,b)].append((i,a<b))
    adj=defaultdict(set)
    border=[]
    for e,users in edges.items():
        if len(users)==1:
            border.append(tuple(sorted(tuple(pt) for pt in v[list(e)])))
        else:
            (a,j),(b,k)=users
            assert j!=k
            adj[a].add(b);adj[b].add(a)
    if n.startswith('rim'):
        assert len(border)==8
        assert all(abs(a[0])==1 and a[0]==b[0] for a,b in border)
    else:assert not border
    unseen=set(range(len(faces)));count=0
    while unseen:
        work=[unseen.pop()]
        for a in work:
            work.extend(adj[a]&unseen)
            unseen-=adj[a]
        count+=1
    P=p[faces];T=uv[faces]*1024
    den=np.linalg.svd(np.linalg.pinv(P[:,1:]-P[:,:1])@(T[:,1:]-T[:,:1]),compute_uv=False)
    assert den[:,1].min()>=100 and max(den[:,0]/den[:,1])<1.5
    return len(faces),count,sorted(border)
def notes():
    limits=[(700,60),(220,44),(160,36),(90,18),(140,28),(90,18),(90,18),(120,22)]
    lines=['# The High Pan · VII','','All sixteen GLBs use the same embedded 1024 × 1024 JPEG. Each has one unlit material `set` and one mesh `hard`. Shells are connected surfaces counted after welding coincident positions at UV seams.','',
           '| Asset | Near tris | Far tris | Near shells | Far shells | Lowest overlap |',
           '|---|---:|---:|---:|---:|---:|']
    borders=[]
    for name,(near,far) in zip(names,limits):
        a,b,c=statistics(name,near)
        d,e,f=statistics(name+'-far',far)
        assert c==f
        if c:borders.append(c)
        lines.append(f'| sw-{name} | {a} | {d} | {b} | {e} | {min(coverage(name))}% |')
    assert len(borders)==2 and borders[0]==borders[1]
    lines+=['','Overlap is rounded silhouette intersection over union in six orthographic views, sampled at 600 × 600. Rail ends are intentionally open. The wall, floor, scale figures and vertical ties appear only in the sheet.','',
            '## Limitations','',
            'The 28-triangle ring keeps a hole, but the outline falls short of 85%. Its plate and link remain separate. The far gap also keeps the slab and two rail ends separate. The far winch loses the spaces inside the trestles. Some brightness change remains on the timber. I have not verified the switch at 45 m in the game engine.','',
            'The high latch, stud heads and fourteen turns are painted. The grip turns inwards for clearance. The linen and spare boards remain in the atlas.']
    Path('out/notes.md').write_text('\n'.join(lines)+'\n')
