"""Check the file on disk, separate from the world-space pose builder."""
from playback import *
from mathutils.bvhtree import BVHTree
from collections import Counter,defaultdict

def invariant(acts):
    g,b=read(dest)
    for key in set(g0)-{'animations','accessors','bufferViews','buffers'}:assert g0[key]==g[key],key
    assert g0['accessors'][:13]==g['accessors'][:13] and g0['bufferViews'][:14]==g['bufferViews'][:14]
    start=g['bufferViews'][14]['byteOffset']
    assert b[:start]==b0[:start]
    assert [a['name'] for a in g['animations']]==['bellyfall','light-drop']
    for a,o in zip(acts,originals):
        assert a.last==o.last
        assert set(o.val)==set(a.val)
        assert set(bones)=={n for n,k in a.val if k=='rotation'}
        assert not a.val.get(('root','translation'),O).any()
        i=np.searchsorted(a.ts,o.ts);keep=(o.frames<=a.span[0])|(o.frames>=(40 if a.big else 52))
        assert np.array_equal(a.ts[i],o.ts)
        for k,vs in a.val.items():
            assert np.array_equal(vs[i[keep]],o.val[k][keep]),k
            if k[1]=='rotation':
                assert np.max(np.abs(np.linalg.norm(vs,axis=1)-1))<.00001
                assert np.all((vs[:-1]*vs[1:]).sum(1)>0)
        print(a.name,len(i),'source keys,',sum(keep),'locked,',len(a.ts),'baked')
    j=imgbytes()
    return struct.unpack_from('>HH',j,j.index(b'\xff\xc0')+5)

def shells(m):
    P,W=np.unique(m.P,axis=0,return_inverse=True)
    W=W.reshape(-1)
    ids=list(range(len(P)))
    def source(i):
        while ids[i]!=i:i=ids[i]
        return i
    pairs=Counter()
    for a,b,c in W[m.F]:
        for i,j in [(a,b),(b,c),(c,a)]:
            ids[source(i)]=source(j)
            pairs[min(i,j),max(i,j)]+=1
    assert set(pairs.values())=={2}
    S=[source(i) for i in range(len(P))]
    groups=Counter(S)
    print('connected',m.name,len(m.F),len(groups),sorted(groups.values()))
    return len(groups)

def masks(m):
    # Exclude the seam of the limb with its own socket.
    def alltri(*roots):return m.F[np.char.startswith(m.dom[:,None],roots).any(1)[m.F].all(1)]
    core=alltri('hips','belly','spine','chest','head','neck','jaw')
    outer=alltri('fore','hand','thumb','fingers','shin','foot')
    proximal=alltri('arm','leg')
    return core,np.concatenate([outer,proximal])
def overlaps(V,sets):
    def tree(f):return BVHTree.FromPolygons(V,f,all_triangles=True)
    return tree(sets[0]).overlap(tree(sets[1]))

def hinges(p):
    row=[]
    for x,y in [('arm','fore'),('leg','shin')]:
        for k in sides:
            a,b=x+k,y+k
            normal=unit(np.cross(axis(a),axis(b)))
            u=unit(axis(a))
            w=p.r[a].T@p.r[b]@unit(axis(b))
            row.append(degrees(atan2(normal@np.cross(u,w),u@w)))
    return row

def measure(a):
    m=a.m;prep=masks(m)
    release=31.5 if a in originals else 31.8
    sole=(m.P[:,2]<.001)
    toe=sole&(m.P[:,1]<-.8249)
    pad=m.group('belly2','belly3') if a.big else m.group('chest','spine')
    patch=pad&(m.P[:,1]<np.quantile(m.P[pad,1],.25))
    lo=[];slip=[];angles=[];contacts=defaultdict(list)
    edited=[];pts=[];times=np.unique(np.concatenate((np.arange(0,a.last+.125,.25),a.frames)))
    vmin=[]
    for t in times:
        V=a.pts(t)
        p=a.pose(t)
        lo.append((V[:,2].min(),t,m.dom[V[:,2].argmin()]))
        angles.append(hinges(p))
        if a.span[0]<=t<=a.span[1]:edited.append(lo[-1])
        if a.big and (t<=release or t>=91):
            for k,s in sides.items():
                mask=(sole if t<=8 or t>=91 else toe)&(m.P[:,0]*s>0)
                goal=m.P[mask]-Y*(0 if t<=release else 2.4)
                err=V[mask]-Y*a.travel(t)-goal
                slip.append((np.linalg.norm(err,axis=1).max()*1000,t,k))
        for c,l in overlaps(V.tolist(),prep):
            name=tuple(m.dom[x] for x in (prep[0][c,0],prep[1][l,0]))
            contacts[name].append(t)
        pts.append(V[patch].mean(0)-Y*a.travel(t))
        feet=m.group('footL','footR')
        vmin.append((V[feet,2].min(),t))
    H=np.array(angles)
    vel=np.diff(pts,axis=0)/np.diff(times)[:,None]*30
    speed=np.linalg.norm(vel,axis=1)
    downward=-vel[:,2]
    def peak(data):
        i=np.argmax(data)
        return data[i],times[i],times[i+1]
    def norm(a):return np.linalg.norm(a,axis=1).max()
    loop=norm(a.pts(0)-a.pts(a.last))
    seam=norm(a.pts(1)-a.pts(0)+a.pts(a.last-1)-a.pts(a.last))*30
    print(a.name,'min Z',min(lo),'feet',min(vmin),'slip',max(slip,default=0),'loop, seam',loop,seam)
    print('elbows/knees',H.min(0),H.max(0),'peak',peak(speed),'peak downward',peak(downward))
    for bodies,hits in contacts.items():
        print('overlap',bodies,len(hits),len(set(hits)),min(hits),max(hits),sorted(set(round(x,2) for x in hits if a.span[0]<x<a.span[1]))[:10])
    assert H.min()>0 and H.max()<150
    assert not any(a.span[0] <= t <= a.span[1] for ts in contacts.values() for t in ts)
    assert min(edited)[0]>-.015 and max(slip,default=(0,))[0]<20
    return dict(times=len(times),editZ=min(edited)[0],lowest=min(lo),foot=min(vmin),slip=max(slip,default=(0,))[0],loop=loop,seam=seam,
                elbows=H[:,:2],knees=H[:,2:],contacts=contacts,peak=peak(speed),down=peak(downward))

def report(acts):
    from boards import view
    tex=invariant(acts)
    a,b=acts
    count=[shells(x.m) for x in acts]
    r,s=map(measure,acts)
    for stats,old in zip((r,s),originals):
        # Independently run the peak calculation on the source. None of the
        # old collisions, floor excursions or endpoint velocities are edited.
        ref=measure(old)
        assert np.allclose(stats['peak'],ref['peak'])
        assert stats['lowest']==ref['lowest'] and stats['seam']==ref['seam']
        assert stats['contacts']==ref['contacts']
    def span(x):return f'{x.min():.1f}–{x.max():.1f}°'
    def speed(row):
        sp,t,u=row['peak']
        return f'{sp:.2f} m/s at {t/30:.3f}–{u/30:.3f} s'
    start=a.span[0];h=a.peak
    hip=a.pose(h).pos['hips'][2]-a.pose(start).pos['hips'][2]
    height=np.ptp(a.pts(h)[:,2])-np.ptp(a.pts(start)[:,2])
    heel=a.pts(h)[(heavy.P[:,1]>.28)&(heavy.P[:,2]<.001),2].min()
    head=[radslope(a.pose(t).r['head']) for t in [start,h]]
    widths=[np.ptp(view(b,t,'hero')[:,0]) for t in [42,46.2]]
    ortho=[np.ptp(b.pts(t)[:,0]) for t in [42,46.2]]
    scales=[a.data(h)[f'belly{i}','scale'] for i in [1,2,3]]
    assert np.allclose(scales,.88) and abs(height-.2)<.005 and abs(hip-.2)<.005
    assert widths[1]/widths[0]>2.98
    note=f"""# Swallower of Weights

The two 30 fps clips use all {len(bones)} bones and linear keys. Root travel is zero. The static data matches `refs/sw-swallower.glb` byte for byte, including its {tex[0]} × {tex[1]} JPEG. The heavy mesh has {len(heavy.F):,} triangles and {count[0]} closed shells. The light mesh has {len(light.F):,} triangles and {count[1]} closed shells. Total {len(heavy.F)+len(light.F):,} triangles.

| Clip | Length | STEP | HIT | Peak strike speed |
|---|---|---|---|---|
| bellyfall | 3.50 s | 2.4 m at 1.05–1.40 s | 1.35–1.50 s | {speed(r)} |
| light-drop | 3.90 s | 5 m at 0.50–1.45 s | 1.75–1.88 s | {speed(s)} |

All original timestamps remain. Keys through 0.92 / 1.40 s and from frames 40 / 52 onward match the source clips exactly, including HIT and recovery. The gulp raises the hips {hip:.3f} m and increases total height {height:.3f} m. Heels clear {heel:.2f} m, head pitch goes from {head[0]:.0f}° to +{head[1]:.0f}°, and all three local belly scales reach 0.88.

The drop opens to **{widths[1]/widths[0]:.2f}×** its tucked width in the sheet view. The camera is 2 m behind the 1.8 m hero at 2.25 m eye level. The hero stands 2.5 m ahead of the boss. Preview lift places the hips {b.pose(46.2).pos['hips'][2]+4.04-1.8:.2f} m above his head. The effect depends on perspective. Actual span goes from {ortho[0]:.2f} to {ortho[1]:.2f} m.

## Playback checks

I sampled the exported skin at quarter frames and every key, adding linear STEP travel. Speeds track the front quarter of the lower belly and chest respectively, without preview lift. Both peaks match the originals. The light chest brakes at HIT, with peak speed in the incoming half-frame.

| Test | bellyfall | light-drop |
|---|---|---|
| Planted sole or toe drift | {r['slip']:.2f} mm maximum | No planted interval |
| Lowest vertex, whole clip | {r['lowest'][0]*1000:.1f} mm | {s['lowest'][0]*1000:.1f} mm |
| Lowest vertex, cue through first HIT key | {r['editZ']*1000:.3f} mm | {s['editZ']*1000:.3f} mm |
| Signed elbow bend | {span(r['elbows'])} | {span(s['elbows'])} |
| Signed knee bend | {span(r['knees'])} | {span(s['knees'])} |
| Endpoint position gap | {r['loop']*1000:.2f} mm | {s['loop']*1000:.2f} mm |
| Max endpoint velocity difference | {r['seam']:.2f} m/s | {s['seam']:.2f} m/s |

**Remaining issues.** Both attacks are one-shots. Their endpoint speeds differ if looped. The original light takeoff puts the left foot {abs(s['lowest'][0])*1000:.1f} mm below local floor at {s['lowest'][1]/30:.2f} s, exceeding the 15 mm limit. Triangle tests by dominant bone also find a left thigh fold against the torso at frames 6.75–7.25. I kept those early keys intact. Neither edited section has a limb–trunk intersection or a reversed hinge.

Rebuild with `node blender.mjs make.py`. Full-size front, side and player-view strips are in `tmp/strips-*.png`.
"""
    with open('out/notes.md','w',encoding='utf-8') as f:f.write(note)
