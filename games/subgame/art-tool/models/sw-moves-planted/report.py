"""Verification and inspection plates, using the decoded, reskinned GLB."""
from reader import *
from stats import groups
import json
from preview import proof
from verify import File
def component_count(f):
    g={}
    for i,j,k in f:
        for u,v in [(i,j),(j,k),(k,i)]:
            g.setdefault(u,set()).add(v);g.setdefault(v,set()).add(u)
    counts=[]
    while g:
        nodes=[next(iter(g))]
        for i in nodes:nodes.extend(g.pop(i,set()))
        counts.append(len(nodes))
    return len(counts)
def validate(gl):
    g,b=basefile()
    ref=File('refs/sw-planted.glb')
    new,bb=pack.read('out/sw-moves-planted.glb')
    stop=g['bufferViews'][8]['byteOffset']
    assert b[:stop]==bb[:stop]
    for k in g:
        if k not in ['animations','buffers','accessors','bufferViews']:assert g[k]==new[k],k
    assert g['accessors'][:7]==new['accessors'][:7] and g['bufferViews'][:8]==new['bufferViews'][:8]
    m=build();ids=unique_ids(m,g,b)
    shells=component_count(ids[gl.f])
    print('shells',shells,len(gl.f))
    vals=json.loads(Path('tmp/check.json').read_text())
    assert list(gl.clips)==list(T)
    G=groups(m)
    masks={k:np.isin(ids,a) for k,a in G.items()}
    free=masks['digitL']|masks['digitR']|masks['boughL']|masks['boughR']|masks['hair']|masks['crown']
    sod=np.array([m.w[j]=={'root':1} for j in ids])
    home=ref.pose('stands',0)
    line=[];speed=[];bake=[];slip=[];seams=[];roots=[];angle=[];dips=[];winding=[]
    for n,L in T.items():
        ts,values=gl.clips[n]
        assert set(j for j,path in values)==set(gl.js)
        assert abs(ts[-1]-L)<.001 and np.max(np.diff(ts))<1.0001
        assert all(np.min(abs(t-ts))<.0001 for t in range(L+1))
        assert all(np.max(abs(v[0]-v[1]))==np.max(abs(v[-1]-v[-2]))==0 for v in values.values())
        for (j,path),v in values.items():
            if path=='rotation':
                assert np.max(abs(np.linalg.norm(v,axis=1)-1))<1e-5
                assert np.min((v[:-1]*v[1:]).sum(1))>0
        xyz,pts,sk=zip(*(gl.read(n,t) for t in ts))
        pts={k:np.array([sample[k] for sample in pts]) for k in bones}
        xyz=np.array(xyz);sk=np.array(sk)
        bake.append(abs(xyz-np.load('tmp/'+n+'.npy')).max()*1000)
        roots.append(np.linalg.norm(pts['root'],axis=1).max())
        assert np.max(abs(pts['trunk'][:,:2]))<1.e-5
        if n not in ['settles','die']:assert np.ptp(pts['trunk'][:,2])<.000001
        else:dips.append(pts['trunk'][0,2]-pts['trunk'][-1,2])
        seams.append(abs(xyz[0]-(prev if n in ['killed','rise'] else home)).max())
        if n in ['notice','mows','mows2','beats','hurt','rise']:seams.append(abs(xyz[-1]-home).max())
        prev=xyz[-1]
        drift=np.linalg.norm(xyz[:,sod]-home[sod],axis=2).max()*1000
        slip.append(drift)
        low=xyz[:,:,2].min()*1000;handlow=xyz[:,free,2].min()*1000
        # Angle between successive forward directions. 0 = straight, 180 = folded back on itself.
        bends=[]
        for k in sides:
            v=np.diff(np.stack([pts[j+k] for j in ['arm','mid','fore','hand','fingers']],axis=1),axis=1)
            lengths=np.linalg.norm(v,axis=2)
            assert abs(lengths-np.array(links[:4])).max()<.00004
            v/=lengths[:,:,None]
            bend=np.degrees(np.arccos(np.clip((v[:,1:]*v[:,:-1]).sum(2),-1,1)))
            bends.append(bend)
        angle.append(np.max(bends))
        winding.append(np.linalg.det(sk[:,:,:3,:3]).min())
        contacts=vals[n]['cross']
        collisions=sum(v for k,v in contacts.items() if k.endswith('-body'))
        assert collisions==0 and 'self' not in contacts and 'L-R' not in contacts
        line.append(f'| {n} | {L/30:.2f} | {len(ts)} | {low:.1f} | {handlow:.1f} | {np.max(bends):.1f}° | {collisions} |')
        if n in ['mows','mows2','beats']:
            for k in ('RL' if n=='beats' else 'L' if n=='mows2' else 'R'):
                d=xyz[:,masks['digit'+k]]
                # Average vertex position of all five digits. Midpoint of fastest baked interval.
                def top(pos):
                    v=np.linalg.norm(np.diff(pos,axis=0),axis=1)*30/np.diff(ts)
                    i=v.argmax()
                    return (ts[i]+ts[i+1])/60,v[i]
                t,peak=top(d.mean(1));w,v=top(pts['hand'+k]);ft,fs=top(pts['fingers'+k])
                print(n,k,'peaks',t,peak,w,v,ft,fs)
                if n!='beats':
                    hit=(ts>=38.39)&(ts<=57.01)
                    dist=np.linalg.norm(d[hit,:,:2],axis=2).max()
                    elbows=max(pts[j+k][hit,2].max() for j in ['mid','fore'])
                    highest=d[:,:,2].max()
                    ang=[bearing(pts['fingers'+k][np.argmin(abs(ts-q))],sides[k]) for q in [38.4,57]]
                    pp=pts['fingers'+k][hit]
                    j=np.where(pp[:-1,0]*pp[1:,0]<=0)[0][0]
                    cross=ts[hit][j]+(ts[hit][j+1]-ts[hit][j])*pp[j,0]/(pp[j,0]-pp[j+1,0])
                    geo=f'{ang[0]:.1f}° to {ang[1]:.1f}°, front at {cross/30:.3f} s, reach {dist:.3f} m, fingers ≤ {highest:.3f} m, elbows ≤ {elbows:.3f} m'
                else:
                    apex=(ts>=19.79)&(ts<=28.21)
                    ht=d[apex,:,2].max()
                    touch=np.argmin(abs(ts-36))
                    palm=-(pts['hand'+k][touch,1]+pts['fingers'+k][touch,1])/2
                    geo=f'{ht:.3f} m high in hold, palm centre {palm:.3f} m forward on landing'
                speed.append(f'| {n} {k} | {t:.3f} s | {peak:.2f} m/s | {w:.3f} s | {geo} |')
    maxbl=max(v['Blender_error'] for v in vals.values())*1000
    print('bake mm',max(bake),'seams mm',max(seams)*1000,'drift',max(slip),'max bend',max(angle))
    assert max(bake)<.04 and max(seams)<.000004 and max(slip)<.005 and max(roots)<1e-7
    assert np.allclose(dips,[.45,.30],atol=.00001)
    report=f"""# The Planted · motion checks

The new GLB contains only the ten requested actions. One mesh, **{len(gl.f):,} triangles**, {shells} connected shells before UV splits (one continuous body and {shells-1} loose pieces), one 1024 × 1024 JPEG, one unlit material, 21 joints. The first {stop:,} bytes of the BIN chunk match the source, including geometry, normals, UVs, weights, image and inverse binds. All node definitions and the rest hierarchy match.

## Playback

30 fps, linear channels on every joint. Checked all {sum(i+1 for i in T.values())} integer poses and all additional samples, {sum(len(t) for t,_ in gl.clips.values())} in total. Positions use metres in Blender axes. Floor columns give the lowest vertex in mm. The second excludes the earth and its attached load. Bend is the maximum change of direction at either elbow or wrist, with 0° straight.

| Motion | Seconds | Samples | Whole skin | Arms, head, grass | Bend | Arm through trunk |
|---|---:|---:|---:|---:|---:|---:|
{chr(10).join(line)}

- No steps or feet. Maximum root travel {max(roots)*1000:.4f} mm. The {sod.sum()} split vertices weighted fully to root slip {max(slip):.4f} mm, with zero game travel.
- Stands joins and open → killed → rise agree within {max(seams)*1000:.4f} mm per axis. The first and last half-frame of every clip are stationary, giving zero speed difference. The ending poses of settles, open, killed and die are held.
- All arm segments from shoulder socket to knuckle retain their lengths within 0.04 mm. Minimum joint rotation determinant {min(winding):.5f}, no quaternion sign jumps. Blender triangle tests found no arm crossing the trunk or head, the opposite arm or itself. Tests omit adjacent triangles sharing a vertex. Local contacts with slings, the shoulder stone and hanging leaves remain in folded poses.
- Maximum per-axis difference from the IK skin was {maxbl:.3f} mm in Blender and {max(bake):.3f} mm in the decoded GLB.

## Strikes

Peak uses the mean position of the skinned finger vertices over consecutive samples, timed at the interval midpoint. Wrist uses the hand bone origin. Reach uses the furthest finger vertex in the horizontal plane. Sweep angles run from the working side towards the opposite side.

| Blow | Peak | Speed | Wrist peak | Path |
|---|---:|---:|---:|---|
{chr(10).join(speed)}

## Limits

- The specific ending of die takes precedence over the general trunk lock. Drops from stands measure {dips[0]:.3f} m in settles and {dips[1]:.3f} m in die. The lower earth, wraps and stones sink below the 15 mm limit in those two clips. Some are bound directly to trunk. The edge of the soil and grass stays anchored. Proofs cut at ground level.
- The two back stones and bands share their weights with the body. The back twists and the load slumps together. Independent rolling and strap release would require a rig change. The prop stone and sword stay outside the GLB. Loose soil falling from the hands would need an in-game effect.
- At close range the bent shoulder and some long grass blades still compress sharply. I would give those blades another joint if the rig changed.

Rebuild with `node blender.mjs make.py`. The full front, profile and over-the-shoulder strips are in `tmp/final-<motion>.jpg`.
"""
    Path('out/notes.md').write_text(report)
if __name__=='__main__':
    gl=Playback()
    validate(gl)
    if 'validate' not in sys.argv:
        from sheet import plate
        plate(gl)
        proof(gl.mesh,'final',T)
