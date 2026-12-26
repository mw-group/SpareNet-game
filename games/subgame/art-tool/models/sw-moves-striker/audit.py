"""Read back the exported skin with linear and spherical interpolation."""
from readings import *
from pairs import collisions
from collections import Counter
def shells(m):
    idx=np.unique(m.P,axis=0,return_inverse=True)[1].reshape(-1)
    links={i:set() for i in idx}
    for a,b,c in idx[m.F]:
        links[a].update([b,c]);links[b].update([a,c]);links[c].update([a,b])
    remaining=set(idx);count=0
    while remaining:
        row=[remaining.pop()];count+=1
        for j in row:
            near=links[j]&remaining;row.extend(near);remaining.difference_update(near)
    return count
def flex(p,k,arm):
    a,b,c=[n+k for n in (('arm','fore','hand') if arm else ('leg','shin','foot'))]
    u=unit(p[b][0]-p[a][0]);w=unit(p[c][0]-p[b][0])
    cross=np.cross(u,w)
    ref=p[a][1]@np.cross(direct(a),Y)
    return degrees(atan2(norm(cross),u@w))*copysign(1,cross@ref if arm else -cross@ref)
def joint_trunk(i,j):
    a,b=body.reg[i],body.reg[j]
    def trunk(a):return a in ('hips','spine','chest')
    def limb(a):return a.startswith(('arm','fore','hand','leg','shin','foot'))
    return (limb(a) and trunk(b)) or (limb(b) and trunk(a))
def metrics(n):
    d=clips[n]
    t=np.unique(np.r_[np.arange(0,d,.125),data[n][0],d])
    ps=[decode(n,s) for s in t]
    P=np.stack([deform(body,p) for p in ps])
    Q=np.stack([deform(hammer,p) for p in ps])
    drift=slip(P,n,t)*1000
    low=1000*min(P[:,:,2].min(),Q[:,:,2].min())
    bends=np.array([[[flex(p,k,j) for k in 'RL'] for j in [False,True]] for p in ps])
    joint=bends.min((0,2)),bends.max((0,2))
    evt=Counter();trunk=Counter();tests=0
    for p,s in zip(ps,t):
        if s*2%1 and s not in data[n][0]:continue
        tests+=1
        for k,i,j in collisions(p):
            evt[k]+=1
            if not k.startswith('tool') and joint_trunk(i,j):trunk[(k,round(float(s),3))]+=1
    print(n,'slip',round(drift,3),'floor',round(low,3),'joint',joint,'trunk',trunk.most_common(15),'contacts',evt)
    assert drift<20 and low>=-15 and bends.min()>0
    row=f'| {n} | {d/30:.2f} | {drift:.2f} | {low:.2f} | {joint[0][0]:.1f}–{joint[1][0]:.1f} | {joint[0][1]:.1f}–{joint[1][1]:.1f} | {len(trunk)} |'
    attack=None
    if n in hits:
        h=hits[n];j=np.searchsorted(t,h)
        # The contact edge of the chamfer may be either of the last two rings.
        edge=np.flatnonzero(Q[j,:,2]<.0001);coords=Q[:,edge].mean(1)
        forward=coords[j,1];coords[:,1]+=[travel(n,x) for x in t]
        speed=np.linalg.norm(np.diff(coords,axis=0),axis=1)*30/np.diff(t)
        peak=t[1+speed.argmax()]
        print('attack',peak,speed.max(),forward)
        assert abs(h-peak)<.0001
        attack=f'| {n} | {peak:g} | {peak/30:.3f} | {speed.max():.2f} | {forward:.3f} |'
    return row,attack,len(t),tests,len(trunk)
def audit():
    rows=[];blows=[];ns=0;nb=0;errors=0
    for n in clips:
        row,attack,pts,tests,fail=metrics(n)
        rows.append(row);ns+=pts;nb+=tests;errors+=fail
        if attack:blows.append(attack)
    joins=[('first',36,'again',0),('first',36,'second',55.5),('first',25.5,'amiss',0),('open',66,'killed',0),('killed',48,'rise',0),('alone',0,'alone',39)]
    md=0
    for n,a,m,b in joins:
        p=decode(n,a);q=decode(m,b)
        md=max(md,max(abs(deform(mesh,p)-deform(mesh,q)).max() for mesh in ms))
    assert md<.00001
    for n,d in clips.items():
        for t,mask in [(0,('again','amiss','alone','rise','killed')),(d,('open','killed','alone','die'))]:
            if n not in mask:
                for k in names:
                    assert np.max(abs(decode(n,t)[k][0]-rest[k][0]))<.00001
    _,x,q=data['alone']
    assert all(np.max(abs(a[1]-a[0]))<1e-7 and np.max(abs(a[-1]-a[-2]))<1e-7 for a in [x,q])

    Path('out/notes.md').write_text(f"""# Striker · motion study

{sum(len(m.F) for m in ms):,} triangles. The body and hammer form {sum(shells(m) for m in ms)} connected shells after welding UV splits. One embedded 1024 × 1024 JPEG. All 14 original non-animation buffer views, including bind matrices and image, compare byte for byte. The nodes, meshes, skin and materials match the reference.

The reference controls import a missing `refs.rig` helper. The build supplies the IK and matrix math in `rig.py` and reads the approved standing pose directly from the GLB.

## Playback

12 actions at 30 fps, each with linear rotation and translation keys on all 24 bones. Root travel is zero. The game supplies 0.8 m for each of the three steps. I placed the unmarked target for `alone` 1.629 m ahead and 5 cm to the striker’s left. The hero, partner, sword and ground effect are external to these clips.

| Blow | Fastest frame | Time (s) | Edge speed (m/s) | Contact ahead (m) |
|---|---:|---:|---:|---:|
"""+'\n'.join(blows)+f"""

Speed is the incoming speed of the midpoint of the actual striking edge, including game travel. Distance is measured from the moving root. Each peak ends at first contact.

## Checks on the exported GLB

{ns:,} samples at eighth-frame intervals plus authored subframes. Slip is the largest horizontal span of a boot vertex during continuous contact within 5 mm of the floor, with game travel added. The floor column gives the lowest skinned vertex. Flexion is signed against the bend plane of the proximal bone, with zero at full extension. The last column counts limb and trunk crossings by region and sample, using triangle intersections at {nb:,} half-frame and extra key times. Shared edges are excluded.

| Action | Seconds | Slip mm | Floor mm | Knee ° | Elbow ° | Trunk |
|---|---:|---:|---:|---:|---:|---:|
"""+'\n'.join(rows)+"""

All standing endpoints match the first pose of `stands`. The joins into `again`, `amiss`, `killed` and `rise` match to under 0.01 mm. The `alone` loop closes at rest, with zero speed on both sides.

## What still shows

The apron is sewn into the same surface as the shirt. The waist straps stretch when the plate opens. Some adjacent faces overlap in tight folds at the apron hinge, elbows and wrists. The rigid fists cannot open, so the haft briefly crosses the socket rims during release and regrip.

Rebuild with `node blender.mjs make.py`. The larger strips in `tmp/` show front, side and an elevated view from behind the 1.8 m hero position. I set the hero 2.5 m ahead, with the camera another 1.73 m back and about 1.08 m above the crown.
""")
    print('Trunk samples',errors)
    assert not errors
