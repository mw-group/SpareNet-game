"""Audit the bytes a player receives, including glTF interpolation between keys."""
from library import *
from animate import speed,clips
from math import degrees
def check_assets(src,new):
    for k in src.g.keys()-{'animations','accessors','bufferViews','buffers'}:
        assert src.g[k]==new.g[k],k
    for name,count in [('accessors',13),('bufferViews',14)]:
        assert new.g[name][:count]==src.g[name][:count]
    assert all(src.view(i)==new.view(i) for i in range(14))
    assert list(new.anim)==list(clips) and new.tex==src.tex
    assert len(new.g['accessors'])==13+sum(1+len(a['channels']) for a in new.anim.values())
    assert new.size==(1024,1024)

def unitq(q):return q/np.linalg.norm(q)
def norm(q):return np.linalg.norm(q,axis=-1)
def angle(a,b):return degrees(acos(np.clip(unit(a)@unit(b),-1,1)))
def seam(tr):
    # Compare SLERP tangent vectors, not chord lengths.
    first=0;av=0;tv=0;sv=0
    for (name,path),arr in tr.items():
        first=max(first,abs(arr[0]-arr[-1]).max())
        if path=='rotation':
            q=unitq(arr[0])
            def tangent(a):
                a=unitq(a)
                c=q@a
                return 2*unit(a-q*c)*acos(min(1.,c))
            av=max(av,30*degrees(norm(tangent(arr[1])+tangent(arr[-2]))))
        elif path=='translation':tv=max(tv,30000*norm(arr[1]+arr[-2]-2*arr[0]))
        else:sv=max(sv,30*abs(arr[1]+arr[-2]-2*arr[0]).max())
    return first,av,tv,sv

def audit(file,me,poses,quick=False):
    src=File()
    check_assets(src,file)
    old=src.play(src.tracks('idle'),0)
    print('Idle difference',abs(file.play(file.tracks('gulp-set'),27).skin-old.skin).max())
    assert abs(file.play(file.tracks('gulp-set'),27).skin-old.skin).max()<.00002
    assert all(np.array_equal(arr[0],file.tracks('gulp-set')[key][0]) for key,arr in file.tracks('gulp-carry').items())
    # Touchdown frame (may be in previous loop), duration of stance.
    contacts={'walk-left': {'L':(15,30),'R':(-15,30)},
              'walk-right':{'L':(-15,30),'R':(15,30)},
              'walk':{'L':(-16,33),'R':(17,33)},
              'gulp-carry':{'L':(-7,14),'R':(7,13)},
              'gulp-set':{'L':(0,27),'R':(3,24)}}
    stats={}
    for n,N in clips.items():
        tr=file.tracks(n)
        assert all(len(arr)==N+1 for arr in tr.values())
        for joint in bones:
            a=tr[joint,'rotation']
            assert abs(norm(a)-1).max()<1e-6 and ((a[1:]*a[:-1]).sum(1)>0).all()
        assert not tr['root','translation'].any() and (tr['root','rotation']==tr['root','rotation'][0]).all()
        diff=0;lock=0;below=0;sidegap=99;hits=Counter();worst=0;bad=0
        angles={'knee':[],'elbow':[]}
        samples=1 if quick else 4

        for i in range(N*samples+1):
            t=i/samples
            f=file.play(tr,t)
            P=me.skin(f)
            below=min(below,P[:,2].min())
            if i%samples==0:
                diff=max(diff,abs(f.skin-poses[n][int(t)].matrices()).max())
            pairs=me.hits(P);h=me.stats(pairs)
            if pairs:
                hits+=h
                print(n,t,h)
            grounded=0
            for k,s in sides.items():
                mask=me.masks[k]
                contact,duration=contacts[n][k]
                if n!='gulp-set' and t>=contact+N:contact+=N
                if contact<=t<=contact+duration:
                    grounded+=1
                    actual=P[mask]+speed[n]*t/30
                    stance=me.p[mask]+(.07*s*X if n.startswith('walk-') else O)
                    anchor=stance+speed[n]*(contact+duration/2)/30
                    err=norm(actual-anchor).max()
                    if err>lock:lock,worst=err,t
                for l,a,b,c in [('knee','leg','shin','foot'),('elbow','arm','fore','hand')]:
                    u=f.pos[b+k]-f.pos[a+k]
                    v1=f.pos[c+k]-f.pos[b+k]
                    angles[l].append(angle(u,v1))
                    # A signed normal in the proximal link's own bend plane.
                    normal=f.r[a+k]@unit(np.cross(axis(a+k),axis(b+k)))
                    if np.cross(u,v1)@normal<=0:bad+=1
            assert grounded>0
            sidegap=min(sidegap,P[me.masks['L'],0].min()-P[me.masks['R'],0].max())
        loop=seam(tr) if n!='gulp-set' else None
        def ranges(n):return min(angles[n]),max(angles[n])
        print(n,'slip %.3f mm at %.2f, floor %.3f mm, gap %.3f, matrix %.7f, joint reversals %d'%(lock*1000,worst,below*1000,sidegap,diff,bad),ranges('knee'),ranges('elbow'),'seam',loop,'hits',hits)
        stats[n]=dict(slip=lock*1000,floor=below*1000,gap=sidegap,loop=loop,knee=ranges('knee'),elbow=ranges('elbow'),bad=bad,hits=hits,diff=diff)
    hand=file.play(file.tracks('gulp-set'),12)
    release=C@(hand.pos['fingers2L']+hand.pos['fingers2R'])*.5
    print('release',release)
    return stats,release

def report(file,me,stats,release):
    light=Mesh(file,1)
    assert len(me.f)+len(light.f)<=14000
    assert norm(release-[0,.2,1.2])<.00001
    for data in stats.values():
        assert data['slip']<20 and data['floor']>=-15 and data['gap']>0
        assert data['diff']<.00002 and not data['hits'] and not data['bad']
        loop=data['loop']
        if loop:assert loop[0]==0 and loop[1]<.01 and loop[2]<.01 and loop[3]<.00001
    def range_text(v):return f'{v[0]:.1f}–{v[1]:.1f}°'
    rows=[]
    routes=['+X','−X','+Z','Still','+Z']
    for (name,d),route in zip(stats.items(),routes):
        t=clips[name]/30
        rows.append(f"| {name} | {t:.2f} s | {route} {t*norm(speed[name]):.2f} m | {d['slip']:.2f} | {d['floor']:.2f} | {range_text(d['knee'])} | {range_text(d['elbow'])} |")
    loops=np.array([v['loop'] for v in stats.values() if v['loop']])
    with open('out/notes.md','w',encoding='utf-8') as f:
        f.write(f"""# Swallower of Weights · Heavy

Use **heavy** for all five actions. The accepted file contains two alternate meshes. Heavy has {len(me.f):,} triangles and light has {len(light.f):,}, for {len(me.f)+len(light.f):,} total. Each has {len(me.shells)} closed shells after welding UV splits, one body and {len(me.shells)-1} loose accessories. Both share one embedded {file.size[0]} × {file.size[1]} JPEG. All 14 static buffer views match the source byte for byte, including the texture, weights and inverse binds. The nodes and rest transforms are unchanged.

## Playback checks

30 fps, linear keys on all {len(bones)} joints, fixed root. Only gulp-set plays once. Measurements use the exported heavy skin every quarter frame, including both endpoints. Slip is the largest 3D error of any planted sole vertex from its fixed world contact after adding game travel. The floor column gives the lowest vertex relative to ground. Joint angles measure flexion from straight.

| Action | Time | Game travel | Slip mm | Floor mm | Knees | Elbows |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(rows)}

- All four loops close exactly. Maximum incoming versus outgoing speed differences across local tracks were {max(loops[:,1]):.4f}°/s in rotation, {max(loops[:,2]):.4f} mm/s in translation and {max(loops[:,3]):.6f}/s in scale.
- At least one foot stayed planted throughout. The smallest lateral gap between the soles in the side walks was {min(stats[n]['gap'] for n in ['walk-left','walk-right']):.3f} m. The left leg carries the keys' extra weight and lifts less.
- No reversed knee or elbow bends and no intersecting nonadjacent triangles on heavy. These actions have no blows, HIT frames or held warnings. The black row compares movement silhouettes.
- Gulp-set starts exactly on gulp-carry frame 0. The raised foot comes straight down by frame 3. At frame 12 (0.40 s), the midpoint between the two distal finger joints is {release[2]:.3f} m forward and {release[1]:.3f} m high. Frame 27 exactly matches the supplied idle start.

## Remaining limits

The supplied animations were idle, walk and float. I posed the carry from the description, so the transition from gulp at 1.70 s is unverified. The belly hides part of the trailing foot from the player camera. The gold figure marks the 1.8 m viewer at 2.5 m.

Rebuild with `node blender.mjs make.py`. Add `proof` to render larger three-view strips in `tmp/`.
""")
