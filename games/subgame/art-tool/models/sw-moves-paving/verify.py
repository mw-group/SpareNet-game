"""Numerical playback audit in glTF space. Lengths are converted to mm after skinning."""
from choreography import *
from crossings import contacts
def bends(p):
    out=[]
    for a,b,c in [('leg','shin','foot'),('arm','fore','hand')]:
        for k in sides:
            l,m,e=a+k,b+k,c+k
            norm0=unit(np.cross(rest(m)-rest(l),rest(e)-rest(m)))
            u=unit(p.p[m]-p.p[l]);v=unit(p.p[e]-p.p[m])
            out.append(np.degrees(np.arctan2((p.r[l]@norm0)@np.cross(u,v),u@v)))
    return out
def ground(n,t):
    if n in ('pinned','hurt-lies','tremble'):return False
    if n=='heave':return t>=7
    if n=='die':return t<=24
    if n=='shell':return t<=10
    return True
def windows(n):
    T=duration[n]
    if n=='heave':return [[(7,T)]]*2
    if n=='slab':return [[(0,28.5),(35.5,81),(87.5,90)],[(0,74),(81,90)]]
    if n=='edge':return [[(0,4.5),(9.5,25),(30,34),(40.5,T)],[(5,21),(26,36),(45,T)]]
    if n=='open':return [[(0,6),(20,66)],[(0,15),(28,66)]]
    if n=='rise':return [[(0,18),(29,33)],[(0,14),(23,33)]]
    if n=='shell':return [[(0,4.65)],[(0,4)]]
    if n=='die':return [[(0,11)],[(0,10)]]
    if n in ('pinned','tremble','hurt-lies'):return [[],[]]
    return [[(0,T)]]*2
def player(g,n):
    # reconstruct source joint palette, including inverse bind matrices
    ts=np.unique(np.r_[frames(n),np.arange(0,duration[n]+.001,.25),[t for w in windows(n) for pair in w for t in pair]])
    P=[g.pose(n,t) for t in ts]
    idx={t:i for i,t in enumerate(ts)}
    floor=min([min(p.skin(B)[:,2].min(),p.skin(S)[:,2].min()) for t,p in zip(ts,P) if ground(n,t)],default=None)
    slip=0;details=[]
    for (k,s),plant in zip(sides.items(),windows(n)):
        sole=B.v[np.unique(B.f[B.zone=='foot'+k])]
        toe=sole[sole[:,2]<.01]
        anchor=toe[toe[:,1].argmax()]
        for t0,t1 in plant:
            points=[]
            for t in ts[(ts>=t0)&(ts<=t1)]:
                p=P[idx[t]]
                v=p.point('foot'+k,anchor)
                if n=='slab':v=v+D*step(t)
                points.append(v)
            # Horizontal excursion of the same sole vertex, including through toe pivots
            excursion=norm(np.ptp(points,0)[:2])
            details.append((k,t0,t1,round(float(excursion),2)))
            slip=max(slip,excursion)
    bend=np.array([bends(p) for p in P])
    joins=[]
    if n in ('notice','hurt','hurt-lies','edge','slab'):
        for pose in [P[0],P[-1],P[idx[.12]],P[idx[duration[n]-.12]]]:
            joins.append(np.vstack([pose.skin(B),pose.skin(S)]))
    seam=np.max(np.abs(np.array(joins)-joins[0])) if joins else 0.
    return ts,P,slip,details,floor,bend,seam
def speeds(n,ts,P):
    pts=np.array([p.skin(S)[43] if n=='edge' else p.p['slab'] for p in P])
    if n=='slab':pts+=np.array([step(t) for t in ts])[:,None]*D
    speed=np.linalg.norm(np.diff(pts,axis=0),axis=1)/np.diff(ts)*.03
    j=speed.argmax()
    return ts[j]/30,ts[j+1]/30,speed[j]
def report(g):
    assert set(g.tracks)==set(duration)
    for k in ['nodes','skins','materials','meshes','textures','images','scenes']:assert src.g[k]==g.g[k]
    for k,x in [('bufferViews',14),('accessors',13)]:assert src.g[k][:x]==g.g[k][:x]
    count=src.g['bufferViews'][14]['byteOffset']
    assert g.buf[:count]==src.buf[:count]
    bvh=json.load(open('tmp/bvh.json'))
    rows=[];angles=[];seams=[];total=0;impacts={};skin_folds=0
    for n,T in duration.items():
        assert {i for i,k in g.tracks[n]}==set(src.j)
        for (i,k),(times,data) in g.tracks[n].items():
            assert abs(times[-1]-T)<.0001 and times[0]==0
            if i==src.ids['root']:assert np.max(np.ptp(data,0))<1e-8
        ts,P,slip,detail,low,bend,seam=player(g,n)
        total+=len(ts)
        seams.append(seam);angles.extend(bend)
        print(n,len(ts),'slip',detail,'min',low,'bend',bend.min(0).round(1),bend.max(0).round(1),'seam',seam)
        if n in ('heave','edge','slab'):
            impacts[n]=speeds(n,ts,P)
            print('strike',n,impacts[n])
        keyed={r[0]:r[1] for r in bvh[n]}
        body=[];stone=[]
        for t,p in zip(ts,P):
            d=keyed.get(t,{}) if t in frames(n) else contacts(p)
            if any('torso' in k and k.startswith(('arm','leg','hand','foot')) for k in d):body.append(t)
            if any(k.endswith('/stone') and k!='stone/stone' for k in d):stone.append(t)
            if any(k.split('/')[0]==k.split('/')[1] and k!='stone/stone' for k in d):skin_folds+=1
        print('surface check',n,body,stone)
        rows.append('| %s | %.2f | %s | %s | %d | %d |'%(n,T/30,'%.2f'%slip if detail else 'pit','%.1f'%low if low is not None else 'pit',len(body),len(stone)))
    angles=np.array(angles);a=angles[:,:2];b=angles[:,2:]
    corner=g.pose('edge',23.4).skin(S)[43];sl=g.pose('slab',36)
    join=[]
    for n,start,end in [('tremble',flat,None),('heave',g.pose('tremble',36),idle),('pinned',g.pose('tremble',36),flat),
        ('slab',idle,idle),('edge',idle,idle),('shell',idle,flat),('notice',idle,idle),('hurt',idle,idle),
        ('hurt-lies',flat,flat),('open',idle,None),('killed',g.pose('open',66),None),('rise',g.pose('killed',48),idle),('die',idle,flat)]:
        for ref,t in [(start,0),(end,duration[n])]:
            if ref is None:continue
            p=g.pose(n,t)
            join.append(max(abs(p.skin(m)-ref.skin(m)).max() for m in (B,S)))
    print('joins',max(join))
    def interval(n):
        t0,t1,v=impacts[n]
        return '%.3f–%.3f s at %.2f m/s'%(t0,t1,v)
    folds=(f'Local skin folds crossed in {skin_folds} samples.' if skin_folds else 'No local skin folds crossed in the sampled poses.')
    md=f"""# The Paving

2,784 triangles in two separate shells. The man is one continuous surface and the slab is the other. One embedded 1024 × 1024 JPEG. The first {count:,} binary bytes, all mesh data, inverse binds, node transforms, materials and texture are identical to the reference. Only the thirteen new actions are included.

## Playback

30 fps, linear interpolation, 21 keyed bones per clip. Root travel is zero. The audit sampled {total:,} poses including every frame, all extra keys and quarter frames. Slip is the upper bound on horizontal travel of a planted toe, including the heel roll and the game's 600 mm advance from 0.95 to 1.20 s. Floor values exclude the pit during burial and emergence. The last two columns count sampled poses with triangle crossings against the torso by a limb or against the stone by the body.

| Clip | Seconds | Slip mm | Floor min mm | Limb / torso | Body / stone |
|---|---:|---:|---:|---:|---:|
{chr(10).join(rows)}

Signed bend ranged from {a.min():.1f}° to {a.max():.1f}° at the knees and {b.min():.1f}° to {b.max():.1f}° at the elbows. Zero is straight. The largest pose join difference was {max(join):.4f} mm per coordinate. The five returning actions have stationary first and last subkeys, with a maximum difference of {max(seams):.4f} mm.

## Strikes

- **Heave** peaks at the stone centre during {interval('heave')}.
- **Slab** peaks at the stone centre during {interval('slab')}. Contact is at 1.200 s, {sl.p['slab'][1]/1000:.3f} m forward with the underside at {sl.skin(S)[:,2].min():.2f} mm. It stays down through 2.400 s.
- **Edge** peaks at the leading corner during {interval('edge')}. At 0.780 s the corner is {corner[1]/1000:.3f} m forward and {corner[2]/1000:.3f} m high.

## Staging

The overhead warning reaches {g.pose("slab",16.5).p["slab"][2]/1000:.2f} m at 0.55 s, measured to the slab centre. The perspective check uses a camera 6 m away and 3.425 m high, looking over a 1.8 m hero 2.5 m in front of the actor. The prone clips and the burials retain the depth of the original pit. The sword gesture assumes an external blade.

{folds}

## Limits

The high lift still stretches the shoulder texture. The rig has no lids or finger bones, so the blink and squeeze are head and wrist accents.

Rebuild with `node blender.mjs make.py`, then run `python3 review.py` to read the GLB and regenerate this report and the sheet. The 12-sample front, profile and elevated strips are in `tmp/strip-*.png`. Perspective checks are in `tmp/hero*.png`.
"""
    open('out/notes.md','w').write(md)
if __name__=='__main__':report(File('out/sw-moves-paving.glb'))
