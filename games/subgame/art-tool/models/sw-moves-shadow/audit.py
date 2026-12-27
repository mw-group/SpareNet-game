"""Read the finished glTF back from disk and measure forward kinematics and skin contacts."""
from motion import *
from collections import defaultdict
import math
def unitrot(a):
    u,s,vt=np.linalg.svd(a)
    return u@vt
def signed(f,k,prox,dist):
    return check.bend(f,prox+k,dist+k)
def rotationerr(a,b,ns=bones):
    return max(angle(unitrot(a.rot(n)).T@unitrot(b.rot(n))) for n in ns)
def inspect(n,model,trees=True):
    ts,data=model.clips[n]
    fs=[model.pose(n,t) for t in ts]
    P,J,W,F,U=model.meshes[0]
    K=np.array(model.names)[J[np.arange(len(P)),W.argmax(1)]]
    tf=K[F[:,0]];table=defaultdict(list)
    if trees:
        from mathutils.bvhtree import BVHTree
        from mathutils import Vector
    low=(100,);turn=(0,);angles=[[],[]]
    slips=[]
    # Measure the entire stance against a fixed contact point. During heel rise
    # use the toe pivot, during toe rise the heel. No external game travel.
    zones={'asks':{'L':[(0,138,0)],'R':[(0,4,0),(17,127,0),(135,138,0)]},
    'asks-on':{k:[(0,90,0)] for k in sides},
    'goes-down':{'L':[(0,52,0),(63,96,-.059)],'R':[(0,30,0),(46,96,-.059)]},
    'waits':{k:[(0,150,-.059)] for k in sides},
    'lifts':{'L':[(0,8,0),(19,139,.19),(150,156,0)],'R':[(0,17,0),(29,65.5,.19),(74,156,.19)]}}[n]
    for k,events in zones.items():
        for l,r,q in events:
            loc=[f.pos('foot'+k)+f.rot('foot'+k)@v(0,q,-.08) for f,t in zip(fs,ts) if l<=t<=r]
            slips.append(max(norm(pt-loc[0]) for pt in loc))
    for idx,(t,f) in enumerate(zip(ts,fs)):
        assert norm(f.pos('root'))<1e-7
        if t>=1 and t%1==0:
            turn=max(turn,(*check.maxturn(fs[ts.searchsorted(t-1)],f),t))
        for j,pair in enumerate([('leg','shin'),('arm','fore')]):
            for k in sides:angles[j].append(signed(f,k,*pair))
        p=model.deform(f)
        low=min(low,(p[:,2].min(),t,K[p[:,2].argmin()]))
        if trees:
            tree=BVHTree.FromPolygons(p.tolist(),F.tolist(),all_triangles=True)
            for b in list(bones)[-4:]:
                pt=f.pos(b);d=f.rot(b)@(bones[b][2]-bones[b][1])
                hit=tree.ray_cast(Vector(pt),Vector(d),norm(d))
                if hit[0] is not None:table[(b,tf[hit[2]])].append(t)
            cross=set()
            def part(k):
                if k[:-1] in ['arm','fore','hand','fingers']:return 'A'+k[-1]
                if k[:-1] in ['leg','shin','foot','toe']:return 'L'+k[-1]
                return 'trunk'
            for i,j in tree.overlap(tree):
                if i>=j:continue
                a,b=sorted([tf[i],tf[j]])
                if part(a)==part(b):continue
                if part(a)=='trunk' or part(b)=='trunk':
                    if not (a.startswith(('fore','hand','fingers','shin')) or b.startswith(('fore','hand','fingers','shin'))):continue
                if np.min(((P[F[i],None]-P[F[j]])**2).sum(2))<.0004:continue
                cross.add((a,b))
            for pair in cross:table[pair].append(t)
    print(n,'slip (mm)',round(max(slips)*1000,4),'low',low,'turn',turn,'bends',[(min(L),max(L)) for L in angles])
    for pair,t in table.items():print('  contact',*pair,min(t),max(t),len(t))
    return fs,ts,slips,low,turn,angles,table
def shells(P,F):
    # Collapse only the exact duplicates made by the atlas cuts.
    verts,idx=np.unique(P,axis=0,return_inverse=True)
    adj=[set() for pt in verts]
    for a,b,c in idx.reshape(-1)[F]:
        adj[a].update([b,c]);adj[b].update([a,c]);adj[c].update([a,b])
    missing=set(range(len(verts)));islands=[]
    while missing:
        visit=[missing.pop()]
        for a in visit:
            extra=missing.intersection(adj[a]);visit.extend(extra);missing-=extra
        islands.append(len(visit))
    return islands
def run():
    import bpy
    m=Model(out)
    P,J,W,F,U=m.meshes[0]
    geo=shells(P,F)
    assert len(geo)==1 and len(F)<5000
    assert len(m.meshes)==1 and m.g['meshes'][0]==src.g['meshes'][0]
    assert m.jpeg==src.jpeg and len(m.g['images'])==1
    assert len(m.names)==32 and set(m.names)==set(bones)
    assert (J<28).all()
    assert all(view(m.g,m.bin,i)==view(src.g,src.bin,i) for i in range(7))
    assert all(np.array_equal(src.bind[i],m.bind[i]) for i in src.joints)
    assert list(m.clips)==list(clips)
    assert all('sword'!=x['name'] for x in m.nodes)
    assert not any(k in m.g for k in ('cameras','extensionsRequired'))
    assert m.g['materials']==src.g['materials']
    assert len(m.g['materials'])==1
    for n in list(bones)[-4:]:
        node=m.ids[n];p,h,d=bones[n]
        A=np.linalg.inv(m.bind[node])
        assert node in m.nodes[m.ids[p]]['children']
        assert norm(C@A[:3,3]-h)<1e-6 and dotdeg(C@A[:3,1],d-h)<.001
    im=bpy.data.images.get('field') or next(i for i in bpy.data.images if i.packed_file)
    assert tuple(im.size)==(1024,1024)
    rows=[]
    for anim in m.g['animations']:
        n=anim['name']
        assert all(s['interpolation']=='LINEAR' for s in anim['samplers'])
        assert set(x['target']['node'] for x in anim['channels'])==set(m.joints)
        fs,ts,slips,low,turn,angles,table=inspect(n,m)
        assert ts[0]==0 and ts[-1]==duration[n] and np.all(np.diff(ts)>0)
        assert all(t in ts for t in range(duration[n]+1))
        assert max(slips)<.015 and low[0]>-.01 and turn[0]<60
        assert min(map(min,angles))>0 and max(map(max,angles))<150
        assert not any(k[0] in list(bones)[-4:] for k in table)
        if n in ('asks-on','waits'):
            # Linear translation and quaternion interpolation on constant boundary segments
            for track in m.clips[n][1].values():
                assert np.array_equal(track[0],track[-1])
                assert np.array_equal(track[0],track[1]) and np.array_equal(track[-2],track[-1])
        rows.append(f'| {n} | {ts[-1]/30:.2f} | {len(ts)} | {max(slips)*1000:.3f} | {max(0.,-low[0])*1000:.2f} | {min(angles[0]):.1f}–{max(angles[0]):.1f} | {min(angles[1]):.1f}–{max(angles[1]):.1f} | {turn[0]:.1f} |')
    # Compare every original joint in world space and verify duplicate loop channels.
    r=src.pose('ready',0)
    ready=[m.pose('asks',0),m.pose('asks',138),m.pose('goes-down',0)]
    err=max(norm(r.pos(b)-f.pos(b)) for b in src.names for f in ready)
    assert err<1e-6 and max(rotationerr(f,r,src.names) for f in ready)<.001
    ts,tracks=m.clips['asks'];repeat,again=m.clips['asks-on']
    assert np.array_equal(ts[(ts>=36)&(ts<=126)]-36,repeat)
    for key,track in tracks.items():assert np.array_equal(track[(ts>=36)&(ts<=126)],again[key])
    for n1,n2 in [('goes-down','waits'),('lifts','lifts')]:
        for key,track in m.clips[n1][1].items():
            assert np.array_equal(track[-1],m.clips[n2][1][key][0])
    f=m.pose('lifts',81)
    gap=norm(f.pos('gripR')-f.pos('gripL'))
    assert abs(gap-.22)<.0001
    ask=m.pose('asks',36)
    brow=ask.pos('head')+ask.rot('head')@v(0,.106,.097)
    centre=.5*(ask.pos('gripR')+ask.pos('gripL'))
    sag=centre[2]-min(m.pose('asks',t).pos('gripL')[2] for t in range(36,127))
    separation=norm(ask.pos('gripR')-ask.pos('gripL'))
    contact=lambda n,t,idx:1000*m.deform(m.pose(n,t))[idx,2].min()
    palm=[contact('goes-down',t,P[:,0]>.57) for t in range(55,68)]
    seat=contact('goes-down',66,(P[:,2]>.72)&(abs(P[:,0])<.22))
    knee=contact('lifts',33,(P[:,2]>.4)&(P[:,2]<.64)&(P[:,0]>0))
    assert max(abs(z) for z in palm)<2 and abs(knee)<3 and abs(seat)<2
    print('palm mm',min(palm),max(palm),'seat',seat,'knee',knee)
    report=f"""# Shadow

{len(F):,} triangles · {len(geo)} continuous shell · 1 embedded 1024 × 1024 JPEG · 32 bones · 30 fps

The body, UVs, normals, skin weights, original bind matrices and colour atlas match the accepted file byte for byte. The sword and old actions are omitted. Four unweighted cloth bones follow the torso and thighs with 3–4 frames of drag. No cloth segment crossed the skinned body at a sampled key.

## Measurements from the exported GLB

| Motion | Seconds | Keys per track | Slip mm | Below floor mm | Knees ° | Elbows ° | Peak ° per frame |
|---|---:|---:|---:|---:|---:|---:|---:|
""" + '\n'.join(rows) + f"""

Every track is linear. The tests cover every frame and the extra keys. Slip measures displacement from each plant, using a fixed heel or toe pivot during sole rolls. No clip specifies game travel. Root displacement is 0 mm. Bends are signed and turns are parent-relative at 30 fps.

- Both ends of `asks` and the start of `goes-down` match `ready` across all 28 original joints within 0.001 mm and 0.001°. The combat seams preserve the original finger pose.
- `asks-on` duplicates 1.20–4.20 s of `asks`. At 1.20 s the palms are {separation*1000:.0f} mm apart, {1000*(centre[1]-brow[1]):.0f} mm forward of the brow and level with it. They sink {sag*1000:.0f} mm.
- `goes-down` ends exactly at `waits`. The supporting palm stays within {max(abs(z) for z in palm):.1f} mm of the floor on frames 55–67. The seated pelvis clears it by {seat:.1f} mm at frame 66.
- Both loops close with 0 mm position error and zero linear and angular velocity difference. All boundary channels match.
- `lifts` uses the same relaxed pose at both ends because the references contain no `idle`. The knee is {knee:.1f} mm above the floor at 1.10 s. The grips are {gap*1000:.1f} mm apart and {f.pos('gripR')[1]*1000:.0f} mm forward at 2.70 s, behind the intended partner centred 300 mm ahead.

## Art review

Four passes of 12 samples from the side, front and rear three-quarter views. I adjusted the pickup, wrist support, seated folds and release. The main compromise is the hand silhouette. The shared finger pad opens and curls, but the thumb still merges into the palm from some angles. The game supplies the second character during the lift.
"""
    open('out/notes.md','w',encoding='utf8').write(report)
