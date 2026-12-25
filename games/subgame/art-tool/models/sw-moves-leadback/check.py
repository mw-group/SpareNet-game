from bake import *
from collision import crossings
def meshstats():
    parent=np.arange(N)
    def find(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]
            x=parent[x]
        return x
    seen={}
    for i,p in enumerate(verts):
        j=seen.setdefault(tuple(p),i)
        parent[find(i)]=find(j)
    for a,b,c in tris:
        parent[find(b)]=find(a)
        parent[find(c)]=find(a)
    shells=len({find(i) for i in range(N)})
    return shells
soles={k:np.where((np.abs(verts[:,2])<.002)&np.isin(group,['toe'+k,'foot'+k]))[0] for k in sides}
def checkslip(n,tt,pts):
    worst=0
    for k,s in sides.items():
        segments={'L':[(0,D[n])],'R':[(0,D[n])]}
        if n in ['haul','heave']:
            a,b,d=steps[n]
            segments={'L':[(0,a+5.5),(b,D[n])],'R':[(0,a-6),(a+5,a+16),(a+28,D[n])]}
        elif n=='topple':segments={'L':[(0,4),(78,90)],'R':[(0,3),(83,90)]}
        elif n=='backfall':segments={'L':[(0,21),(63,75)],'R':[(0,21),(63,75)]}
        elif n=='open':segments['R']=[(0,7)]
        elif n=='killed':segments={'L':[(0,34)],'R':[]}
        elif n=='rise':segments={'L':[(15,30)],'R':[(22,30)]}
        elif n=='die':segments={'L':[(0,20)],'R':[(0,7)]}
        elif n=='shove':segments['L']=[(0,13),(20.5,29),(35,40.5)]
        for a,b in segments[k]:
            idx=(tt>=a)&(tt<=b)
            sole=pts[idx][:,soles[k]]-np.array([travel(n,t) for t in tt[idx]])[:,None,None]*Y
            drift=np.linalg.norm(sole-sole[0],axis=2).max()
            if drift>.01:print('slip',n,k,a,b,drift)
            worst=max(worst,drift)
    return worst*1000

def examine(fs):
    def pos(n):return np.array([f.pos(n) for f in fs])
    bend=[]
    clearance=[]
    for k in sides:
        for a,b,c in [('leg','shin','foot'),('arm','fore','hand')]:
            a+=k;b+=k;c+=k
            u=pos(b)-pos(a);v=pos(c)-pos(b)
            axis=unit(np.cross(rest(b)-rest(a),rest(c)-rest(b)))
            normal=np.array([f.rot(a)@axis for f in fs])
            sine=np.sum(np.cross(u,v)*normal,axis=1)
            angle=np.degrees(np.arctan2(sine,(u*v).sum(1)))
            bend.append(angle)
        # test distal limb axes against the main line of the trunk
        for a,b,start in [('arm','fore',.45),('fore','hand',0),('shin','foot',0),('leg','shin',.78)]:
            u=pos(a+k);v=pos(b+k)
            x=mix(u[:,None],v[:,None],np.linspace(start,1,7)[None,:,None])
            for n,m in [('hips','spine'),('spine','chest'),('chest','neck')]:
                d=(pos(m)-pos(n))[:,None,:]
                diff=x-pos(n)[:,None,:]
                proj=np.clip((d*diff).sum(2)/(d*d).sum(2),0,1)
                distance=np.linalg.norm(diff-proj[:,:,None]*d,axis=2)
                clearance.append(distance.min())
    return np.min(bend),np.max(bend),np.min(clearance)
def check(r):
    results={}
    strikes=[]
    n_pass=0
    seams=[]
    loopgap=[];loopvel=[]
    for clip,t,nextclip in [('haul',39,'topple'),('open',66,'killed'),('killed',48,'rise')]:
        seam=np.linalg.norm(skin(r.eval(clip,t))-skin(r.eval(nextclip,0)),axis=1).max()
        seams.append(seam)
        assert seam<.0001
    print('shells',meshstats(),'sole count',list(map(len,soles.values())))
    for n,d in D.items():
        tt=np.arange(0,d+.01,.25)
        fs=[r.eval(n,t) for t in tt]
        pts=np.stack([skin(f) for f in fs])
        slip=checkslip(n,tt,pts)
        depth=max(0,-pts[:,:,2].min())*1000
        low,high,dist=examine(fs)
        pass_count=0
        for i in range(len(fs)):
            cross=crossings(pts[i],fs[i])
            pass_count+=len(cross)
            if cross:print('axis',n,tt[i],cross)
        n_pass+=pass_count
        peak=''
        assert slip<20 and depth<15 and low>0 and high<180
        if n not in ('open','killed','die','rise','topple'):
            assert np.max(abs(pts[0]-skin(base)))<1.e-5
            loopgap.append(np.linalg.norm(pts[-1]-pts[0],axis=1).max()*1000)
            loopvel.append(np.linalg.norm((pts[-1]-pts[-2])-(pts[1]-pts[0]),axis=1).max()*120000)
        if n in ('haul','heave'):
            t=35 if n=='haul' else 51
            for k in sides:
                assert abs(fs[t*4].pos('hand'+k)[1]+1.6)<.001
                assert abs(pts[t*4,group=='hand'+k,2].min())<.001
        if n in hits:
            for k in ['handL','handR'] if n in steps else (['lead'] if n=='backfall' else ['shoulderL']):
                centre=pts[:,group==k].mean(1)-np.array([travel(n,t) for t in tt])[:,None]*Y
                speed=np.linalg.norm(np.diff(centre,axis=0),axis=1)*120
                time=(tt[speed.argmax()]+.125)/30
                assert hits[n][0]<=time*30<=hits[n][1]
                strikes.append((n,k,time,float(speed.max())))
                peak+=f'{time:.3f} s ({speed.max():.1f} m/s) '
        err=np.max(np.abs(pts[0]-pts[-1]))
        vel=np.max(np.abs(pts[1]-pts[0]-(pts[-1]-pts[-2])))*120
        at=np.unravel_index(pts[:,:,2].argmin(),pts[:,:,2].shape)
        print(n, 'slip,depth',round(slip,4),round(depth,4),group[at[1]],tt[at[0]],'hinge',round(low,2),round(high,2),'trunk',round(dist,3),peak,'loop',round(err,6),round(vel,6))
        results[n]=(slip,depth,low,high,dist,peak,err,vel)
    assert max(loopgap)<.01 and max(loopvel)<.1 and n_pass==0
    report(results,strikes,seams,loopgap,loopvel,n_pass)
    return results
def report(results,strikes,seams,gap,vel,cross):
    image=G['bufferViews'][6]
    i=image['byteOffset'];jpg=B[i:i+image['byteLength']]
    i=jpg.index(b'\xff\xc0') if b'\xff\xc0' in jpg else jpg.index(b'\xff\xc2')
    w,h=int.from_bytes(jpg[i+7:i+9],'big'),int.from_bytes(jpg[i+5:i+7],'big')
    text=[f"""# Lead carrier · motion set

{len(tris):,} triangles in two meshes, {meshstats()} connected shells after joining coincident UV splits. One {w} × {h} embedded JPEG, unlit Ash material. The geometry, image, weights, inverse binds, rest transforms and hierarchy match the reference. Only the eleven new actions are included.

All clips use linear keys at 30 fps with extra samples for fast motion and half-frame boundaries. The fixed root has no channel, as in the supplied publisher. Every other joint is keyed. Add forward travel in the game along Blender −Y or glTF +Z.

## Playback checks

I decoded the GLB at 120 Hz. Slip measures the largest 3D displacement of a planted sole vertex from first contact, with game travel added. Depth includes all vertices, even hair and cloth. Flexion is signed at both elbows and knees. Axis distance measures the closest sampled limb axis to the pelvis–spine–chest–neck line, excluding the joint attachments.

| Clip | Seconds | Slip mm | Depth mm | Flexion ° | Axis distance mm |
|---|---:|---:|---:|---:|---:|"""]
    for n,(slip,depth,low,high,dist,peak,err,vel0) in results.items():
        text.append(f'| {n} | {D[n]/30:.2f} | {slip:.2f} | {depth:.2f} | {low:.1f}–{high:.1f} | {dist*1000:.0f} |')
    text.append(f"""
At 120 Hz the limb axes crossed the skinned torso triangles {cross} times. The six idle-to-idle clips close within {max(gap):.4f} mm in position and {max(vel):.3f} mm/s in velocity. The largest seam between haul at 1.30 s and topple, open and killed, or killed and rise is {max(seams)*1000:.4f} mm.

## Impact timing

Speed uses the centre of the vertices most heavily weighted to the named striking part. Times are the midpoints of the fastest 1/120 s intervals, including travel. Both slams land at floor level 1.60 m forward.

| Clip | Part | HIT s | Peak s | m/s |
|---|---|---:|---:|---:|""")
    for n,k,t,s in strikes:
        a,b=hits[n];part={'handL':'Left fist','handR':'Right fist','shoulderL':'Left shoulder','lead':'Slabs'}[k]
        text.append(f'| {n} | {part} | {a/30:.2f}–{b/30:.2f} | {t:.3f} | {s:.1f} |')
    text.append("""
## Review

The heave lift is still very quick after the low hold. Its fists stagger around the hip to clear the stepping leg. Close up, the upper arms overlap the rope and slab edges during the lift. The deepest knee folds also pinch the skin. The axis checks measure pass-throughs and allow surface contacts.

The unlit strips in `tmp/film-*.png` show the front, side, view above the hero and sheet angle. Rebuild with `node blender.mjs make.py`.""")
    with open('out/notes.md','w') as fp:fp.write('\n'.join(text)+'\n')
