"""Decode the finished Blender bake. Run with python3 publish.py after make.py."""
from folio import *

def joins(w):
    at=lambda name,seconds:w.points(name,seconds*30.)
    open_at=at('open-low',1)
    shared=at('open-low',2.3)
    down=at('killed',1.6)
    rests=[book.points(n) for n in ['crouches','towers','spreads']]
    error=[];vel=[]
    def compare(a,b):error.append(np.linalg.norm(a-b,axis=1).max())
    for n,duration in TIMES.items():
        a=at(n,0);b=at(n,duration);idle=rests[formid(n)]
        if n.startswith('open'):
            compare(a,idle);compare(at(n,1),open_at);compare(b,shared)
        elif n.startswith('form'):
            compare(a,shared);compare(b,idle)
        elif n=='killed':compare(a,open_at)
        elif n=='rise':compare(a,down);compare(b,shared)
        elif n=='die':compare(a,shared);compare(b,at(n,2.69))
        else:
            compare(a,idle);compare(b,idle)
            v0=(at(n,.002)-a)/.002
            v1=(b-at(n,duration-.002))/.002
            vel.append(np.linalg.norm(v0-v1,axis=1).max())
    return max(error),max(vel)
def between(w):
    floor=0;gap=0;bend=0;hits=0
    for n,(ts,_) in w.clips.items():
        for t in (ts[:-1]+ts[1:])*.5:
            f=w.pose(n,t);P=skin(data,f)
            floor=min(floor,P[:,2].min())
            for k in SIDES:
                for a,b in [('arm','fore'),('fore','tip'),('leg','shin')]:
                    gap=max(gap,np.linalg.norm(tail(f,a+k)-f[b+k][0]))
                    bend=max(bend,np.degrees(np.arccos(np.clip(unit(f[a+k][1][:,1])@unit(f[b+k][1][:,1]),-1,1))))
            hits+=len(collisions(P))
    return floor,gap,bend,hits

def report(w,results):
    shells=geometry()
    stats,strikes,hits,slides=results
    seam,velocity=joins(w)
    midfloor,midgap,midbend,midhits=between(w)
    keys=sum(len(ts) for ts,c in w.clips.values())
    height,bend,gap,root,radius=np.array(list(stats.values())).T
    assert not sum(hits.values()) and not midhits
    assert root.max()<1e-6 and min(min(height),midfloor)>-.015
    assert seam<.00001 and velocity<.0001 and max(bend)<145
    slip=lambda n:max([a[3] for a in slides[n]]+[0])*1000
    assert max(map(slip,TIMES))<20
    assert radius.max()<=.90
    notice=w.points('notice',0);fold=w.points('pounce',12)
    apex=w.pose('pounce',.961*30)['core'][0][2]
    seed=w.points('open-low',30)[-62:,2].mean()
    strike_rows=[]
    for n,(fast,fps) in strikes.items():
        start,hold,lo,hi=WINDOWS[n]
        assert lo-.0001<=fast[1]<=hi and lo-.0001<=fps[1]<=hi
        part={'stamp':'R sole','sweep':'R tip','lash':'L tip'}.get(n,'L tip')
        strike_rows.append(f'| {n} | {part} | {lo:.2f}–{hi:.2f} | {fast[1]:.4f} | {fps[1]:.4f} | {fps[0]:.2f} |')
    attack_table='\n'.join(strike_rows)
    checkpts=[]
    for n,ts in [('sweep',[.95,1.1,1.25]),('lash',[.848]),('snap',[.563]),('snap-long',[.563]),('topple',[1.251])]:
        for t in ts:
            f=w.pose(n,t*30);q=tail(f,STRIKERS.get(n,'tipL'))
            checkpts.append(q)
    sweep,l,r=checkpts[:3]
    assert all(abs(np.linalg.norm(q[:2])-3.9)<.001 and abs(q[2]-.90)<.001 for q in [sweep,l,r])
    assert abs(checkpts[3][1]+4.30)<.001
    assert all(abs(q[1]+1.5)<.001 and abs(q[2]-.51)<.001 for q in checkpts[4:6])
    assert abs(checkpts[6][1]+3.3)<.005
    md=f"""# The Miscast · Motion delivery

20 new clips, {sum(TIMES.values()):.2f} s total. 30 fps with linear subframe keys. All 19 joints have translation, rotation and scale in every clip. The three 0.45 s recoils end at frame 13.5.

**Source preserved** — {len(data[2]):,} triangles, {shells} connected shells after welding UV splits, one embedded 1024 × 1024 JPEG. The original geometry, weights, UVs, normals, inverse binds and image payload match byte for byte. Node transforms, material names and unlit settings also match.

## Playback checks

Decoded the delivery at all {keys:,} keyed poses, including every full frame, plus {keys-len(TIMES):,} midpoints. All distances use metres unless marked otherwise.

- Root displacement {1000*root.max():.3f} mm. Deepest floor penetration {-1000*min(height.min(),midfloor):.2f} mm.
- Added the specified uniform forward travel before measuring each planted sole and arm tip. Worst movement was {slip('pounce'):.2f} mm for pounce, {slip('snap'):.2f} mm for snap and {slip('snap-long'):.2f} mm for snap-long. The test follows each cap vertex while the mean cap height is within 2 mm of the floor for at least half a frame.
- Zero limb-to-trunk triangle crossings at sampled poses. Maximum bend {max(max(bend),midbend):.1f}° from straight. The largest link-end mismatch was {max(gap)*1000:.4f} mm on keys and {midgap*1000:.2f} mm between keys, inside the continuous joint skin.
- Maximum skinned vertex difference across the form, heap, kill and return joins was {seam*1000:.5f} mm. The 11 return motions close with a speed difference of {velocity*1000:.4f} mm/s. The remaining nine are transitions or terminal actions.
- Pounce folds from {np.ptp(notice[:,2]):.2f} × {np.ptp(notice[:,1]):.2f} to {np.ptp(fold[:,2]):.2f} × {np.ptp(fold[:,1]):.2f} in height × depth. The 1.2 m flight target uses the frame centre, which reaches {apex:.2f} m.
- All open poses hold inside radius {radius.max():.3f} m from 0.35 to 1.55 s. Mean seed vertex height is {seed:.3f} m. The sword and attacker stay external to the creature.

## Peak striking speed

Times are midpoints of the fastest interval, measured with game travel. The two time columns use every baked key and the 30 fps game samples respectively. Paired strikes use the left tip.

| Action | Point | Hit window (s) | Keys (s) | Game (s) | Game (m/s) |
|---|---|---:|---:|---:|---:|
{attack_table}

The two claps close 1.50 m ahead at 0.51 m high. Topple reaches {abs(checkpts[6][1]):.2f} m. Sweep traces a 3.90 m radius at 0.90 m high. Lash reaches {abs(checkpts[3][1]):.2f} m ahead.

## Art review

Reviewed 12 evenly spaced views per action from the front, side and above the traveller, plus the seven black warnings. The camera sits 6 m out, behind the 1.8 m traveller at 2.5 m. The sheet refits the longest reaches for readability.

The thinnest edge of sweep is hard to see head-on. The wound pose carries the warning. Some loose bars touch or overlap briefly as they knock back into place.

Rebuild with `node blender.mjs make.py` followed by `python3 publish.py`. The three-angle strips are in `tmp/review-*.png`.
"""
    Path('out/notes.md').write_text(md)
    print(md)
if __name__=='__main__':
    w=playback()
    report(w,audit(w))
    gallery(w,TIMES,'review')
    Sheet(w).save()
