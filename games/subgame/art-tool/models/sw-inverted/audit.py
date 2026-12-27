"""Asset acceptance tests beyond the Blender build. Use python3 audit.py."""
from verify import *
from uvcheck import coverage
a=Actor()
g=a.g
names={n['name']:i for i,n in enumerate(g['nodes'])}
assert set(names)==set(parents)|{'sw-inverted','body'}
assert len(g['meshes'])==len(g['materials'])==len(g['images'])==1
assert g['images'][0]['mimeType']=='image/jpeg' and a.tex.shape==(1024,1024)
assert not g.get('cameras') and len(a.f)<=2800
pr=g['meshes'][0]['primitives'][0]
assert not pr.get('targets') and set(pr['attributes'])=={'POSITION','NORMAL','TEXCOORD_0','WEIGHTS_0','JOINTS_0'}
assert not pr.get('extensions') and len(a.js)==28
assert g['meshes'][0]['name']=='body'
assert g['nodes'][names['root']].get('translation',[0,0,0])==[0,0,0]
assert np.max(np.abs(a.w.sum(1)-1))<1e-5
src=np.load('tmp/unwrap.npz')
p=a.skin()[a.uni]
assert np.linalg.norm(src['P']-p,axis=1).max()<1.e-5
print('glb bind bounds (Blender)',p.min(0),p.max(0))
arcs=Counter((int(i),int(j)) for tri in a.weld for i,j in zip(tri,np.roll(tri,1)))
assert all(k==1 and arcs[j,i]==1 for (i,j),k in arcs.items())
edges=np.array(list(arcs))
print('min edge',np.min(np.linalg.norm(p[edges[:,0]]-p[edges[:,1]],axis=1)))
seen=set();loose=0
for j in range(len(p)):
    if j in seen:continue
    loose+=1;stack=[j];seen.add(j)
    for k in stack:
        for i in edges[edges[:,0]==k,1]:
            if i not in seen:stack.append(i);seen.add(i)
print('shells',loose,'weights',np.max((a.w>0).sum(1)))
assert loose==1 and set(a.channels)==set(lengths)
for n,e in lengths.items():
    ch=a.channels[n]
    assert all((names[k],'rotation') in ch for k in parents)
    assert np.allclose(np.diff(ch[names['root'],'rotation'][1],axis=0),0)
    for t,q in ch.values():
        assert np.all(t[1:]>t[:-1]) and abs(t[-1]-e)<.0001 and np.max(abs(q[0]-q[-1]))<.00001
        if q.shape[1]==4:
            assert np.min((q[:-1]*q[1:]).sum(1))>.8 and np.max(abs(np.linalg.norm(q,axis=1)-1))<.00001
    p0,p1,p2=[a.skin(n,t) for t in [0,.05,e-.05]]
    print(n,'seam central second difference',np.max(np.linalg.norm(2*p0-p1-p2,axis=1)))
    if n=='clasps':
        # Segment-square intersection in plan, including edges near post corners.
        center=a.skin(n,0)
        grip=[i for i,j in enumerate(a.j) if a.names[j[a.w[i].argmax()]]=='handL']
        print('grip travel',np.median((center-a.skin(n,40))[grip,2]))
        for t in range(e+1):
            v=a.skin(n,t)[a.uni]
            x=v[edges[:,0],:2];delta=v[edges[:,1],:2]-x
            delta=np.where(np.abs(delta)<1.e-12,1.e-12,delta)
            f=(-.15-x)/delta;b=(.15-x)/delta
            enter=np.maximum(0,np.minimum(f,b).max(1))
            leave=np.minimum(1,np.maximum(f,b).min(1))
            assert not (enter<=leave).any()
        print('post clear')
m=model()
for n in ['hang','turn','hug','flag']:
    P=m.deformed(pose(n))
    print('stress test',n,crosses(P,a.weld,a.group))
coverage()
inspect()
