"""Independent checks on serialized glTF data. Run with python3 verify.py."""
from audit import *
from collections import Counter
stats=json.loads(Path('tmp/stats.json').read_text())
sizes=[(1.3,1.3,.35),(.75,1,.32),(.7,.7,.24),(.8,1.1,.60),(.25,.25,.45),(.3,.25,.3),(.3,(-.5,0),3),(.4,.4,(-1.5,0)),(.6,.6,.4),(.3,.15,(-.05,.16)),(.2,.2,(-.05,.22)),(2,1.25,(-.4,1.5))]
clearances={0:(.85,.85),1:(.475,.725),2:(.4,.4),8:(.15,.15)}
limits=[300,300,300,180,50,50,220,120,140,60,60,200,60,60,60,30,9,9,40,24,28,12,12,30]
assert len(list(Path('out').glob('*.glb')))==len(stats)==24
data=[]
for i,(name,count,shells) in enumerate(stats):
    v,f,q,pic=read(name)
    im=Image.open(io.BytesIO(pic))
    assert im.size==(1024,1024) and im.format=='JPEG'
    assert count==len(f)<=limits[i]
    edges=Counter();links=[set() for x in v]
    for tri in f:
        for a,b in zip(tri,np.roll(tri,1)):
            edges[a,b]+=1
            links[a].add(b);links[b].add(a)
    assert max(edges.values())==1
    boundary=sum((b,a) not in edges for a,b in edges)
    if i%12<3:assert boundary in [64,30]
    else:assert not boundary
    pending=set(range(len(v)));loose=0
    while pending:
        stack=[pending.pop()];loose+=1
        while stack:
            nexts=pending.intersection(links[stack.pop()])
            stack.extend(nexts);pending-=nexts
    assert loose==shells
    box=np.array([a if isinstance(a,tuple) else (-a if j<2 else 0,a) for j,a in enumerate(sizes[i%12])]).T
    assert np.allclose([v.min(0),v.max(0)],box,atol=.0001),(name,v.min(0),v.max(0))
    if i%12 in clearances:
        r=clearances[i%12]
        p=v[f,:2]/r;d=np.roll(p,1,axis=1)-p
        t=np.clip(-np.sum(d*p,axis=2)/np.maximum(1e-12,np.sum(d*d,axis=2)),0,1)
        radius=np.linalg.norm(p+d*t[:,:,None],axis=2).min()
        assert radius>=.99999,(name,radius)
    density,ratio,bright,vol=metrics((v,f,q,pic))
    data.append((density,ratio))
    assert density>=100 and ratio<=1.501 and vol>0
    print(f'{name:24} {count:3}t    {loose} shells     density {density:5.1f}    stretch {ratio:.3f}')
print('Minimum',min(d[0] for d in data),'maximum',max(d[1] for d in data))
im=Image.open('out/sheet.png');assert im.size==(1600,3693)
im.verify()
