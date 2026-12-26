"""Read-back tests on the packed file. Distance units in the report are mm."""
from actions import *
from plant import drift
from speeds import marker
from inspect_pose import collisions,trunk_rays
import collections
def shells(m):
    # Weld the UV and hard-normal splits only for connected component counting.
    links=collections.defaultdict(set)
    ids=np.unique(m.V,axis=0,return_inverse=True)[1].ravel()
    for f in ids[m.F]:
        for i in f:links[i].update(f)
    result=0
    while links:
        q=[next(iter(links))]
        while q:q.extend(links.pop(q.pop(),()))
        result+=1
    return result
def mm(d):return float(d)*1000
def check(movie):
    g=movie.g
    tri=sum(len(m.F) for m in meshes)
    parts=[shells(m) for m in meshes]
    assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    im=g['bufferViews'][g['images'][0]['bufferView']]
    blob=movie.b[im['byteOffset']:im['byteOffset']+im['byteLength']]
    offset=next(i for i in range(len(blob)) if blob[i:i+2] in (b'\xff\xc0',b'\xff\xc2'))
    H,W=struct.unpack_from('>HH',blob,offset+5)
    report=['# The Shut-in · motion check','',
    f'{tri:,} triangles · one {W} × {H} JPEG · {sum(parts)} connected shells ({parts[0]} body, {parts[1]} cabinet and fittings).',
    '',f'All {len(names)} joints keyed in every clip. The mesh, weights, UVs, texture and inverse bind bytes match the source. Nodes, material and rest transforms are unchanged. Only the twelve new actions are in the GLB.',
    '', '## Playback at 30 fps','',
    'The tests read the finished GLB with linear translation and scale and shortest-arc quaternion interpolation. Floor and bend checks sample quarter frames. Slip is the maximum displacement from planting of any supporting sole vertex, or the supporting toe or heel on a pivot. It includes the game’s two forward moves. Negative floor values are below ground.',
    '', '| Clip | Frames | Slip (mm) | Lowest (mm) | Elbow flexion | Knee flexion |',
    '|---|---:|---:|---:|---:|---:|']
    slips=drift(movie,True)
    root=0;wrong=0;rays=collections.Counter();mins=[];hard=collections.Counter();joints=collections.Counter()
    speedrows=[]
    for n,L in DUR.items():
        anim=movie.clips[n]
        assert {ch['target']['node'] for ch in anim['channels']}==set(ids.values())
        for sampler in anim['samplers']:
            assert sampler['interpolation']=='LINEAR'
            times=access(sampler['input'],g,movie.b).ravel()
            assert times[0]==0 and abs(float(times[-1])*30-L)<.0001
            assert min(np.diff(times))>0
        floor=[];angles=[[],[]];spikes=[]
        for t in np.arange(0,L+.001,.25):
            f=movie(n,t)
            root=max(root,np.linalg.norm(f.d['root'][0]))
            floor.append(min(m.skin(f)[:,2].min() for m in meshes))
            for i,chain in enumerate([('arm','fore','hand'),('leg','shin','foot')]):
                frame=f.d['hips' if i else 'case'][1]
                for k,s in S.items():
                    a,e,b=[f.d[h+k][0] for h in chain]
                    axis=unit(b-a)
                    pole=frame.T@unit((e-a)-axis*((e-a)@axis))
                    valid=pole[1]<0 if i else pole[2]<0 or pole[0]*s>0
                    angles[i].append(np.degrees(np.arccos(np.clip(unit(e-a)@unit(b-e),-1,1))))
                    if not valid:
                        spikes.append((t,chain[0]+k))
                        wrong+=1
            if t==int(t):
                for name in trunk_rays(f):rays[n,name]+=1
                for pair in collisions(f):
                    torso={'spine','chest','neck','head'}
                    distal={'foreL','foreR','handL','handR','shinL','shinR','footL','footR'}
                    if set(pair)&torso and set(pair)&distal:hard[n,pair]+=1
                    if set(pair)&{'chest','hips'} and set(pair)&{'armL','armR','legL','legR'}:joints[n,pair]+=1
        if spikes:print(n,'pole',spikes[:12])
        def span(a):return '%.1f–%.1f°'%(min(a),max(a))
        mins.append(mm(min(floor)))
        print(n,'lowest',mins[-1],'slip',round(slips[n],3))
        report.append(f'| {n} | {L} | {slips[n]:.2f} | {mins[-1]:.2f} | {span(angles[0])} | {span(angles[1])} |')
        if n in HITS:
            a,b=HITS[n]
            ts=np.arange(0,L+.01,.125)
            poses=[movie(n,t) for t in ts]
            for k in ('LR' if n in ('gulp','whirl') else 'R'):
                pts=np.stack([marker(n,k,f,t) for f,t in zip(poses,ts)])
                speed=np.linalg.norm(np.diff(pts,axis=0),axis=1)*240
                i=speed.argmax();when=ts[i]+.0625
                j=np.linalg.norm(np.diff(pts[::8],axis=0),axis=1).argmax()+.5
                print(n,k,'peak',when,'one frame',j,'speed',round(speed[i],2))
                assert a<=when<=b and a<=j<=b
                name={'gulp':'middle finger '+k,'slam':'right free corner','tip':'top front edge','fall':'top front edge','whirl':'upper door corner '+k}[n]
                speedrows.append('| %s | %s | %.2f–%.2f | %.3f | %.1f |'%(n,name,a/30,b/30,when/30,speed[i]))
    print('rays',rays)
    print('root',root,'wrong',wrong,'torso intersections',hard,'socket creases',joints)
    assert max(slips.values())<20 and min(mins)>-15 and root<.00001
    # Check seams on the actual deformed vertices. Whirl ends on the other
    # quaternion hemisphere but exactly the same orientation.
    def diff(a,b):
        return max(np.linalg.norm(m.skin(a)-m.skin(b),axis=1).max() for m in meshes)
    idle=decode(original('idle'));wait=decode(original('wait'))
    start={'notice':wait,'gulp-hold':movie('gulp',39.6),'killed':movie('open',66),'rise':movie('killed',48)}
    seams=[];tangent=[]
    for n,L in DUR.items():
        seams.append(diff(movie(n,0),start.get(n,idle)))
        if n not in ('open','killed','die'):
            seams.append(diff(movie(n,L),movie('gulp',69) if n=='gulp-hold' else idle))
        if n not in start and n not in ('open','die'):
            tangent.extend([diff(movie(n,0),movie(n,.04)),diff(movie(n,L),movie(n,L-.04))])
    print('joins',mm(max(seams)),'loop boundary',mm(max(tangent))*750)
    assert max(seams)<.00001 and max(tangent)<.00001
    grasp=[marker('gulp',k,movie('gulp',37),37)+Y*.60 for k in S]
    slap=marker('slam','R',movie('slam',20.125),20.125)
    reach=-min(marker('tip','L',movie('tip',t),t)[1]+game('tip',t) for t in np.arange(37,45,.125))
    report+=['',f'Root translation stayed at zero. Maximum mesh error at graph joins was {mm(max(seams)):.4f} mm. Both ends of each idle-to-idle action have flat tangents ({mm(max(tangent))*750:.3f} mm/s at the seam). No cyclic locomotion was added.',
    '',f'Knees use a forward pole in the hip frame. Elbows bend down or out in the case frame. The checks found {wrong} reversed bends and {sum(rays.values())} limb segments crossing the torso away from the sockets. Blender triangle tests on all integer frames found {sum(hard.values())} forearm, hand, shin or foot intersections with the spine, chest, neck or head. The test excludes folds where the sleeve or stocking joins the body.',
    '','## Strike timing','',
    'Peak speed uses an eighth-frame interval in world space with game travel applied. The full-frame peaks also fall inside the specified windows.',
    '','| Clip | Tracked point | Hit (s) | Peak (s) | m/s |','|---|---|---:|---:|---:|',*speedrows,'',
    f'At closure the fingertips average {-np.mean(grasp,0)[1]:.2f} m forward and {np.mean(grasp,0)[2]:.2f} m high. The slap reaches {-slap[1]:.2f} m. The tipping crown reaches {reach:.2f} m. These distances are relative to the moving root.',
    '', '## Art review','',
    'I reviewed three rounds of front, profile and overhead strips plus black warning silhouettes. The high camera looks over the position of a 1.8 m player at 2.5 m. Revisions focused on the reach, planted pivots, the two palm pushes and the seated collapse.',
    '', 'The tightest bends still crease at the shoulders, elbows and ankles. Brief clipping remains at the door lip and between clothing and wood. The slipper tuck uses the original leg scaling control.',
    '', 'Rebuild with `node blender.mjs make.py`. The local curve helper fills in the missing import in the reference controller. I took the wait and idle boundary keys from the source file.']
    with open('out/notes.md','w') as stream:stream.write('\n'.join(report)+'\n')
