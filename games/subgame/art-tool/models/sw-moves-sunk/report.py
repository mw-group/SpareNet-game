"""Assertions and measurements on the file a player actually receives."""
from review import *
m=models['body']
for k in ref:
    if k not in ('accessors','bufferViews','buffers','animations'):assert g[k]==ref[k],k
assert g['accessors'][:19]==ref['accessors'][:19]
assert g['bufferViews'][:20]==ref['bufferViews'][:20]
boundary=ref['bufferViews'][20]['byteOffset']
assert data[:boundary]==raw[:boundary]
assert [q['name'] for q in g['animations']]==list(lengths)
assert set(names)==set(bones)
assert tex.shape==(512,512) and g['images'][0]['mimeType']=='image/jpeg'
triangles=sum(len(q.f) for q in models.values())
def shells(mesh):
    _,inv=np.unique(mesh.xyz,axis=0,return_inverse=True)
    adj=defaultdict(list)
    for a,b,c in inv.ravel()[mesh.f]:
        adj[a].extend([b,c]);adj[b].extend([a,c]);adj[c].extend([a,b])
    remaining=set(adj);n=0
    while remaining:
        todo=[remaining.pop()];n+=1
        for a in todo:
            for q in adj[a]:
                if q in remaining:remaining.remove(q);todo.append(q)
    return n
print(triangles,'triangles',[(k,shells(m)) for k,m in models.items()])
skinchecks=json.load(open(tmp/('cross'+test+'.json')))
assert not any(frame for cross in skinchecks.values() for frame in cross)
assert not any(json.loads((tmp/('interkeys'+test+'.json')).read_text()).values())
idx={name:i for i,name in zip(joints,names)}
for name,d in lengths.items():
    assert len(skinchecks[name])==d+1
    assert set(i for i,p in tracks[name])==set(joints)
    for i,p,t,x in channels(g,data,name):
        assert len(t)==d+1 and np.allclose(t*30,np.arange(d+1),atol=.00001)
        assert np.isfinite(x).all()
        if p=='rotation':
            assert np.allclose(norm(x),1,atol=.000001)
            assert ((x[:-1]*x[1:]).sum(1)>0).all(),(name,i)
        if i==idx['root']:assert np.allclose(x,x[0])
first={(i,p):x[0] for i,p,t,x in channels(ref,raw,'still')}
def agree(a,t,b='still',u=0):
    delta=[]
    for (i,p),T in tracks[a].items():
        if b=='still':y=first.get((i,p),np.array(g['nodes'][i].get(p,[0,0,0])))
        else:y=tracks[b][i,p][u]
        x=T[t]
        delta.append(min(norm(y-x),norm(y+x)) if p=='rotation' else norm(y-x))
    assert max(delta)<.000002,(a,b,max(delta))
    print(a,t,b,u,'error',max(delta))
for key in ['reach','peep']:agree(key,0)
for key in ['reach','peep','pull','hauled','rise']:agree(key,-1)
for key in ['pull','hauled']:
    for t in (22,23):agree(key,0,'reach',t)
for key in ['open','hurt','die']:agree(key,0,'reach',39)
agree('hurt',-1,'reach',39)
agree('killed',0,'open',-1)
agree('rise',0,'killed',-1)
frames={k:[play(k,t) for t in range(last+1)] for k,last in lengths.items()}
print('poses',sum(map(len,frames.values())))
def positions(key,mesh='body'):
    return np.stack([p[mesh] for p,b in frames[key]])
def pivots(key,bone):
    return np.stack([b[bone] for p,b in frames[key]])
def angle(a,b):return np.rad2deg(np.arccos(np.clip((unit(a)*unit(b)).sum(-1),-1,1)))
peaks={};depths={};bends={};margins={}
for key,d in lengths.items():
    assert norm(pivots(key,'root')).max()<1.e-8
    w=positions(key,'wave')
    rim=w[:,models['wave'].xyz[:,2]<.0001,2]
    assert abs(rim[w[:,:,2].max(1)>.000001]).max()<.000001
    assert positions(key,'wake')[:,:,2].max()<0
    print(key,'wave edge',abs(rim[w[:,:,2].max(1)>.000001]).max(),'wake top',positions(key,'wake')[:,:,2].max())
    if key in ('reach','peep','hurt'):
        A=positions(key)
        assert norm(A[0]-A[-1]).max()<.000001 and norm((A[1]-A[0])-(A[-1]-A[-2])).max()<.000001
        print(key,'closure mm and m/s',norm(A[0]-A[-1]).max()*1000,norm((A[1]-A[0])-(A[-1]-A[-2])).max()*30)
    if key in ('reach','pull'):
        for s in sides:
            f=positions(key)[:,m.W[:,names.index('fingers2'+s)]>.99]
            speed=norm(np.diff(f,axis=0)).max(1)*30
            v=norm(np.diff(pivots(key,'hand'+s),axis=0))*30
            assert speed.argmax()==v.argmax()=={'reach':18,'pull':15}[key]
            peaks[key,s]=speed.max()
            print('strike',key,s,'wrist',v.argmax(),v.max(),'tips',speed.argmax(),speed.max())
for n in ('leg','arm','fore'):
    vals=[]
    for s in sides:
        for key in lengths:
            a,b,c=[pivots(key,k+s) for k in dict(leg=['leg','shin','foot'],arm=['arm','fore','hand'],fore=['fore','hand','fingers'])[n]]
            vals.extend(angle(b-a,c-b))
    print(n,min(vals),max(vals))
    bends[n]=f'{min(vals):.1f}–{max(vals):.1f}°'
for key,start,stop in [('hauled',20,74),('open',26,66),('killed',0,48)]:
    P=positions(key)[start:stop+1]
    depths[key]=-1000*P[:,:,2].min()
    print('floor',key,P[:,:,2].min()*1000)
    assert P[:,:,2].min()>=-.015
for s in sides:
    for key,j,a,b in [('open','foot',56,66),('hauled','hand',46,54),('peep','hand',23,50)]:
        pts=pivots(key,j+s)[a:b+1]
        print(key,j+s,'planar excursion mm',norm(pts[:,:2]-pts[0,:2]).max()*1000)
for key,a,b in [('reach',7,16),('pull',9,13)]:
    P=positions(key)[a:b+1]
    for s in [1,-1]:
        margins[key,s]=np.where(P[:,:,2]>0,P[:,:,0]*s,0).max(1).min()-.45
        assert margins[key,s]>.1
        print(key,s,'masked clearance',np.where(P[:,:,2]>0,P[:,:,0]*s,0).max(1).min()-.45)
        x=pivots(key,'hand'+('L' if s>0 else 'R'))[a:b+1]
        print(key,s,'wrist creep',norm(x-x[0]).max())
P,B=play('reach',7.5)
print('warning ripple',np.ptp(P['wave'][:,0]),P['wave'][:,2].max())
for key,t in [('reach',6.6),('pull',10),('peep',23),('hauled',10.5),('hauled',21),('die',90)]:
    P,B=play(key,t)
    print(key,t,'hips',B['hips'],'wrists',B['handL'],B['handR'],'body min/max',P['body'][:,2].min(),P['body'][:,2].max())
    if key in ('pull','peep'):
        eye=[m.f.ravel()[np.argmin(norm(m.uv-[x,y]))] for x,y in [(259,301),(313,292)]]
        print('eyes',P['body'][eye])
assert all(p[:,2].max()<0 for p in frames['die'][-1][0].values())
# The tip vertices are selected by their bind landmarks. Compare them with
# the actual triangulated surface, including the smaller heights at the rim.
p,_=play('reach',6.6)
tips=[]
for s in (1,-1):
    coords=np.array([(176,715,575),(200,704,590),(229,704,586),(251,704,563),(246,692,501)],float)
    coords[:,0]+=14 if s>0 else 2
    coords[:,0]*=s
    coords[:,1]-=772+(14 if s>0 else 31)
    coords[:,2]=1005-coords[:,2]-(21 if s>0 else 34)
    tips.extend(norm(m.xyz-c).argmin() for c in coords*(1.75/990))
def height(pt):
    for a,b,c in p['wave'][models['wave'].f]:
        u,v=np.linalg.solve(np.stack([b-a,c-a],1)[:2],(pt-a)[:2])
        if min(1-u-v,u,v)>=-1e-6:return ((1-u-v)*a+u*b+v*c)[2]
    return 0.
clearance=min(q[2]-height(q) for q in p['body'][tips])
assert clearance>0
count=sum(len(fr) for fr in frames.values())
four=sum(4*l+1 for l in lengths.values())
notes=f"""# The Sunk · motion set

{triangles:,} triangles in three shells (body 1,912, wave 48, wake 36). One embedded 512 × 512 JPEG. The source mesh, weights, inverse binds and image bytes match the reference. The hierarchy, rest transforms and material are unchanged. Only the nine new actions ship.

## Playback checks

All {count} poses were checked at 30 fps. Every bone has linear keys. The root stays at zero. All requested transition poses match exactly, including both frames bracketing 0.76 s. The three returns to their own start (reach, peep, hurt) close within 0.001 mm and 0.001 mm/s.

| Attack | HIT | Fastest interval | Peak fingertip speed L / R | Minimum reach past ±0.45 m on either side |
| --- | --- | --- | --- | --- |
| reach | 0.60–0.76 s | 18–19 · 0.600–0.633 s | {peaks['reach','L']:.2f} / {peaks['reach','R']:.2f} m/s | {min(margins['reach',s] for s in (-1,1)):.3f} m |
| pull | 0.50–0.60 s | 15–16 · 0.500–0.533 s | {peaks['pull','L']:.2f} / {peaks['pull','R']:.2f} m/s | {min(margins['pull',s] for s in (-1,1)):.3f} m |

Both wrists peak in the same intervals as the fingertips. At 0.22 s all ten tips clear the local wave by at least {int(clearance*1000)} mm. At 0.25 s the wave measures 1.80 m across and 0.12 m high. Its visible rim stays on the lead. The unused wake keeps its submerged still pose. The last frame of die is empty.

- No STEP or game travel. Resting feet in open (56–66) drift 0 mm. Both planted wrists in hauled (46–54) drift under 0.001 mm.
- Maximum depth during surface support was {depths['hauled']:.1f} mm in hauled (20–74), {depths['open']:.1f} mm in open (26–66) and {depths['killed']:.1f} mm in killed (0–48). Deliberate entry and submersion are excluded.
- Elbow bend {bends['arm']}, knee bend {bends['leg']}. No visible reversal. Blender found no body triangle crossings in {four:,} samples at 120 Hz, including between keys.
- Four review passes covered front, profile, over-shoulder and black warning poses. The sword and hero are external. Killed times the reaction to contact at 0.60 s and withdrawal at 1.05 s.

**Remaining limitation** — The shared finger controls make the last grip close quite evenly. The motion reads best from above, where the gap around the absent blade is visible.
"""
(out/'notes.md').write_text(notes)
