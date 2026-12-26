"""Verification on re-decoded GLB arrays, after float quantisation."""
from motion import *
from mathutils.bvhtree import BVHTree
from collections import Counter
import bpy
def bend(f,joint,distal):
    a=f.rot(joint)@rest[joint][1]
    b=f.rot(distal)@rest[distal][1][:,0]
    return degrees(atan2(-a[:,1]@b,a[:,0]@b))
def slip(P,T,sp,maxz):
    out=(0,0,0,0)
    for i in np.where(P[:,:,2].min(0)<maxz)[0]:
        ground=P[:,i,2]<maxz
        starts=np.where(ground & ~np.r_[False,ground[:-1]])[0]
        ends=np.where(ground & ~np.r_[ground[1:],False])[0]
        for a,b in zip(starts,ends):
            if b<=a:continue
            world=P[a:b+1,i,:2]+T[a:b+1,None]*sp[:2]/30
            dt=np.linalg.norm(np.ptp(world,axis=0))
            out=max(out,(dt*1e3,i,T[a],T[b]))
    return out
def shells(mesh):
    ids=np.unique(mesh['P'],axis=0,return_inverse=True)[1].reshape(-1)
    edges={}
    for f in ids[mesh['F']]:
        for i in f:edges.setdefault(i,set()).update(f)
    n=0
    while edges:
        n+=1; group=[next(iter(edges))]
        for j in group:group.extend(edges.pop(j,set()))
    return n
def maxturn(f,g):
    return max((angle((f.rot(p).T@f.rot(n)).T@g.rot(p).T@g.rot(n)),n) for n,(p,*_) in bones.items() if p)
def range_str(a):return f'{min(a):.1f}–{max(a):.1f}'
def audit(path):
    gl=Scene(path)
    m,tool=gl.meshes
    F=m['F'].tolist();G=tool['F'].tolist()
    tags=np.array(list(bones))[m['W'][m['F']].mean(1).argmax(1)].tolist()
    print('shells',shells(m),shells(tool))
    raw=Scene('refs/sw-maul.glb').arr(0)
    z=raw[tool['F'],1].mean(1)
    print(gl.g['images'])
    assert list(gl.clips)==['maul-'+n for n in dur]
    assert set(gl.joints)==set(bones) and len(gl.joints)==32
    assert gl.g['nodes']==maul.g['nodes'] and gl.g['meshes']==maul.g['meshes']
    assert gl.image==maul.image and len(gl.g['images'])==1 and gl.g['images'][0]['mimeType']=='image/jpeg'
    for i in range(14):assert gl.view(i)==maul.view(i)
    assert all(s['interpolation']=='LINEAR' for a in gl.g['animations'] for s in a['samplers'])
    assert not any(key in gl.g for key in ['cameras','extensionsRequired'])
    anchor=maul.clips['maul-light1'][1]
    rows=[];closest=2.;total=0
    checks=0
    contact_count=0
    for n in ['maul-ready','maul-toss']:
        for key,y in gl.clips[n][1].items():
            assert np.array_equal(y[0],anchor[key][0]) and np.array_equal(y[-1],anchor[key][0])
    def gap(f):
        shaft=direction(f,'gripR')
        x=f.pos('gripL')-f.pos('gripR')
        return norm(x-np.clip(x@shaft,-.25,1.52)*shaft)
    for name,(ts,chan) in gl.clips.items():
        n=name[5:]
        assert len(chan)==33 and all((k,'rotation') in chan for k in bones)
        assert abs(ts[-1]-dur[n])<1.e-4 and np.all(np.diff(ts)>0)
        assert max(np.max(abs(np.linalg.norm(y,axis=1)-1)) for (bone,prop),y in chan.items() if prop=='rotation')<1e-5
        total+=len(ts)
        # Probe all keys plus midpoints and any missing whole-frame times.
        keycount=len(ts)
        ts=np.unique(np.round(np.r_[ts,(ts[1:]+ts[:-1])/2,np.arange(0,ts[-1])],6))
        checks+=len(ts)
        fs=[gl.pose(name,t) for t in ts]
        assert all(norm(f.pos('root'))<1e-7 and angle(f.rot('root'))<.03 for f in fs)
        closest=min(closest,min(gap(f) for f in fs))
        if n=='run':
            headz=[(f.pos('gripR')+1.32*direction(f,'gripR'))[2] for f in fs]
        if n=='toss':
            release=gl.pose(name,9).pos('gripL')
            forward=(gl.pose(name,9.05).pos('gripL')-gl.pose(name,8.95).pos('gripL'))[1]*300
        B=np.array([points(m,f) for f in fs])
        M=np.array([points(tool,f) for f in fs])
        low=min(B[:,:,2].min(),M[:,:,2].min())
        if n=='idle':
            idleFloor=M[:,:,2].min(1)*1000
            idleShift=1000*np.linalg.norm(np.ptp(M,axis=0),axis=1).max()
        risks=Counter();clothhits=Counter(); hitTimes={};selfHits=Counter()
        for f,p,q,t in zip(fs,B,M,ts):
            a=BVHTree.FromPolygons(p.tolist(),F,all_triangles=True)
            b=BVHTree.FromPolygons(q.tolist(),G,all_triangles=True)
            for i,j in a.overlap(b):
                if tags[i] in ('handR','fingersR') and abs(z[j])<.16:continue
                risks[tags[i]]+=1;hitTimes.setdefault(tags[i],t)
            for k in cloth:
                d=direction(f,k)
                startp=f.pos(k)
                length=norm(bones[k][2]-bones[k][1])
                hit,normal,idx,dist=a.ray_cast(startp,d,length)
                if hit is not None:
                    clothhits[k,tags[idx],int(dist<.01)]+=1;hitTimes.setdefault(k,(t,dist))
            for i,j in a.overlap(a):
                if i>=j:continue
                x,y=sorted([tags[i],tags[j]])
                if x==y or x==bones[y][0] or y==bones[x][0]:continue
                if not set([x,y])&{'armL','foreL','handL','fingersL','foreR','handR','fingersR'}:continue
                if np.isin(m['F'][i],m['F'][j]).any():continue
                if np.min(np.linalg.norm(m['P'][m['F'][i]][:,None,:]-m['P'][m['F'][j]],axis=-1))<.05:continue
                selfHits[x,y]+=1;hitTimes.setdefault((x,y),t)
        print(name,'tool',risks,'cloth',clothhits,'self',selfHits,'first',hitTimes)
        assert not risks and not selfHits and not clothhits,(risks,clothhits,selfHits)
        knees=[bend(f,'leg'+s,'shin'+s) for f in fs for s in sides]
        elbows=[bend(f,'arm'+s,'fore'+s) for f in fs for s in sides]
        turns=[(*maxturn(f,gl.pose(name,min(t+1,ts[-1]) if n=='toss' else (t+1)%ts[-1])),t) for f,t in zip(fs,ts)]
        assert min(knees+elbows)>0 and max(knees+elbows)<150
        assert max(turns)[0]<60 and low>-.010
        print('max turn',max(turns))
        # Resolve the rapid toe departures to 1/50 frame. Repeat the cycle
        # to include any contact that straddles the seam.
        T=ts;P=B
        if n in speed:
            fine=np.unique(np.r_[ts,np.arange(0,ts[-1],.02).round(5)])
            subset=m['P'][:,2]<.18
            sole=dict(P=m['P'][subset],W=m['W'][subset])
            checkfeet=np.array([points(sole,gl.pose(name,t)) for t in fine])
            contact_count+=len(checkfeet)
            T=np.r_[fine[:-1],fine+ts[-1]]
            P=np.concatenate([checkfeet[:-1],checkfeet])
        slipmm=slip(P,T,speed.get(n,O),.005)[0]
        assert slipmm<15
        vel=0
        if n!='toss':
            assert all(np.array_equal(y[0],y[-1]) for y in chan.values())
            eps=.00005
            before=gl.pose(name,ts[-1]-eps);after=gl.pose(name,eps)
            vel=max(norm((after.pos(k)-fs[0].pos(k))-(fs[-1].pos(k)-before.pos(k)))*30/eps for k in bones)
            assert vel<.002
        seam=f'{vel:.5f}' if n!='toss' else '—'
        rows.append(f'| {name} | {ts[-1]/30:.2f} | {keycount} | {slipmm:.2f} | {max(0,-low*1000):.2f} | {range_str(knees)} | {range_str(elbows)} | {max(turns)[0]:.1f} | {seam} |')
        print(rows[-1],flush=True)
    # Fresh import with Blender's glTF reader. Retain the editable rig separately.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    arm=bpy.data.objects['sw-human']
    assert set(arm.data.bones.keys())==set(bones)
    print('Reimported',[(a.name,a.frame_range[:]) for a in bpy.data.actions])
    assert len(bpy.data.actions)==11
    for n,l in dur.items():
        a=bpy.data.actions['maul-'+n]
        assert abs(a.frame_range[1]-l)<.001
    assert not any(obj.type in ('CAMERA','LIGHT') for obj in bpy.context.scene.objects)
    atlas=bpy.data.images['field'] if bpy.data.images.get('field') else next(i for i in bpy.data.images if i.size[0]>0)
    assert tuple(atlas.size)==(1024,1024)
    note=f"""# Maul movement

**{len(F)+len(G):,} triangles** · {len(F):,} body and {len(G):,} maul · **{shells(m)+shells(tool)} connected shells**, one per mesh · **1024 × 1024 JPEG**, one embedded base colour.

The meshes, atlas and 32-joint bind are byte-for-byte matches to the static data in `sw-moves-maul.glb`. I checked the body against `model.py` and the 25 kg tool against `sw-maul.glb` in gripR space. Only the eleven new clips are present. Blender reimport confirmed their lengths at 30 fps.

## Export checks

All 32 bones have linear rotation keys in every clip. Only the hips translate. The root stays fixed. I sampled {total:,} keyed poses and checked {checks:,} poses including the in-between samples. The ten loops have identical first and last transforms. The final column gives the largest difference in joint velocities across each loop boundary.

| Clip | s | Keys per track | Slip mm | Below floor mm | Knee ° | Elbow ° | Max turn °/frame | Seam m/s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
"""+'\n'.join(rows)+f"""

Slip bounds each sole vertex’s horizontal drift during continuous contact within 5 mm of the floor. The check adds game travel over two cycles, including the wrap, with moving feet sampled every 1/50 frame. Knee and elbow angles are signed flexion. Turn is measured in parent space over 1/30 s.

- The foot targets and timing come from `sw-moves-walk.glb`. I added up to 12 mm of clearance to the strafe toes after push-off and solved the knees again under the loaded hips.
- Every ready and toss endpoint matches the first pose of `maul-light1` exactly. At 0.30 s the left fist is {release[2]:.2f} m high and moving forward at {forward:.1f} m/s.
- The idle maul stays within {idleShift:.2f} mm of its planted position with {idleFloor.min():.2f}–{idleFloor.max():.2f} mm ground clearance. In the run, the head centre at 1.32 m along the haft sweeps {min(headz):.2f}–{max(headz):.2f} m above ground.
- No body–maul triangle intersections outside the gripping hand. The left fist centre stays at least {closest:.2f} m from the haft axis. The four unskinned cloth bones follow delayed drivers and their segments clear the body at every sample.

## Art review

I reviewed twelve poses per action from the side, front and rear three-quarter views over four passes. I reworked the free arm’s backswing, raised the guard to chin height and softened the jog’s rebound. The idle grip is the main compromise. The fixed 25 cm butt projects above the closed fist, so the hand braces the upper grip just below the cap.

Rebuild with `node blender.mjs make.py`. The editable actions are in `tmp/motion.blend`.
"""
    open('out/notes.md','w',encoding='utf8').write(note)
