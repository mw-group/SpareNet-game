from animate import *
def bend(f,joint,distal):
    a=f.rot(joint)@rest[joint][1]
    b=f.rot(distal)@rest[distal][1][:,0]
    return degrees(atan2(-a[:,1]@b,a[:,0]@b))
def turn(f,g,n):
    p=bones[n][0]
    return angle((f.rot(p).T@f.rot(n)).T@g.rot(p).T@g.rot(n))

import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import Counter
def bvh(obj,pts):
    return BVHTree.FromPolygons(pts.tolist(),obj.F.tolist(),all_triangles=True)
def survey(fn,step=.5):
    G,Q=rest['gripR']
    extent=(sword.P[sword.F].mean(1)-G)@Q[:,0]
    for w in weapons:
        for d in dirs:
            hits=Counter();cross=Counter();clothhit=Counter()
            for t in np.arange(0,18,step):
                f=fn(w,d,t)
                a,b=body.points(f),sword.points(f)
                ta,tb=bvh(body,a),bvh(sword,b)
                hits.update(set(('blade' if extent[j]>.072 else 'guard' if extent[j]>.05 else 'hilt',str(body.faces[i])) for i,j in ta.overlap(tb)))
                if step>=.1:
                    pairs=set()
                    for i,j in ta.overlap(ta):
                        if i>=j or set(body.F[i])&set(body.F[j]):continue
                        l,r=str(body.faces[i]),str(body.faces[j])
                        if l!=r:pairs.add(tuple(sorted((l,r))))
                    cross.update(pairs)
                for n in list(bones)[-4:]:
                    a=f.pos(n);vct=f.rot(n)@(bones[n][2]-bones[n][1])
                    hit=ta.ray_cast(Vector(a),Vector(vct),norm(vct))
                    if hit[0] is not None:clothhit.update([(n,str(body.faces[hit[2]]))])
            print(w+d,'steel',dict(hits),'cloth',dict(clothhit),'body',dict(cross),flush=True)

def shell_count(obj):
    # Count islands after welding only duplicated UV border positions.
    _,index=np.unique(obj.P,axis=0,return_inverse=True)
    graph=[set() for _ in range(index.max()+1)]
    for i,j,k in index.reshape(-1)[obj.F]:
        graph[i].update((j,k));graph[j].update((i,k));graph[k].update((i,j))
    seen=set();count=0
    for i in range(len(graph)):
        if i in seen:continue
        stack=[i];count+=1
        while stack:
            j=stack.pop()
            if j in seen:continue
            seen.add(j);stack.extend(graph[j]-seen)
    return count
def locked(gl,d):
    # Same accessors on all five versions. Test the whole contact patch, plus
    # ankle and toe origins. Use the actual interpolated skin at 1/100 frame.
    slip=0.;lo=1e9;hi=0
    for k,first in [('L',0),('R',9)]:
        def path(t):
            f=gl.pose(d,t)
            return np.vstack((body.points(f)[patch],f.pos('foot'+k),f.pos('toe'+k)))
        verts=body.points(gl.pose(d,first))
        patch=np.flatnonzero((verts[:,2]<.003)&np.isin(body.labels, ['foot'+k,'toe'+k]))
        assert len(patch)>=3
        ts=np.linspace(0,5,501)
        p=np.array([path(first+t) for t in ts])
        forward=-np.diff(p@dirs[d],axis=0)*3000
        lo=min(lo,forward.min());hi=max(hi,forward.max())
        world=p+ts[:,None,None]*speed*dirs[d]
        # Bounding box diagonal is a conservative upper bound on any slip.
        slip=max(slip,np.linalg.norm(np.ptp(world,axis=0)[:,:2],axis=1).max()*1000)
    return slip,lo,hi
def seam(gl,n):
    T=max(ts[-1] for ts,values in gl.clip(n).values())
    h=.00005
    f,g,u,vv=(gl.pose(n,t) for t in (0,h,T-h,T))
    e=max(norm(f.pos(k)-vv.pos(k)) for k in bones)
    vel=max(norm((g.pos(k)-f.pos(k))-(vv.pos(k)-u.pos(k)))*30/h for k in bones)
    return e,vel
def report(gl):
    g=gl.g
    assert list(gl.anims)==names and len(gl.joints)==32
    assert len(g['meshes'])==2 and len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    assert g['meshes']==base.g['meshes'] and g['materials']==base.g['materials']
    assert gl.texture()==base.texture()
    assert all(np.array_equal(gl.arr(i),base.arr(i)) for i in range(13) if i!=6)
    assert all(np.array_equal(gl.bind[j],hero.bind[j]) for j in gl.joints)
    assert all(np.max(gl.arr(m['primitives'][0]['attributes']['JOINTS_0']))<28 for m in g['meshes'])
    assert gl.nodes[:28]==hero.nodes[:28] and gl.nodes[31:]==hero.nodes[31:35]
    assert not ('cameras' in g or 'extensionsRequired' in g)
    tex=bpy.data.images.load(os.path.abspath('tmp/field.jpg'))
    width,height=tex.size[:]
    num=[shell_count(o) for o in (body,sword)]
    assert num==[1,1]
    lower=['hips','belt']+[a+k for k in sides for a in ['leg','shin','foot','toe']]
    def streams(n):
        a=gl.anims[n]
        return [(ch['target'],a['samplers'][ch['sampler']]) for ch in a['channels'] if gl.nodes[ch['target']['node']]['name'] in lower]
    for w in weapons:
        for d in dirs:
            n=w+d
            assert streams(d)==streams(n)
            assert all(s['interpolation']=='LINEAR' for s in gl.anims[n]['samplers'])
            assert all((gl.ids[b],'rotation') in gl.clip(n) for b in bones)
            for (i,path),(ts,values) in gl.clip(n).items():
                assert np.all(np.diff(ts)>0) and ts[0]==0 and abs(ts[-1]-18)<1e-5
                assert np.array_equal(values[0],values[-1])
                if path=='rotation':
                    assert np.max(abs(np.linalg.norm(values,axis=1)-1))<1e-6
                    assert np.min(np.sum(values[1:]*values[:-1],axis=1))>.9
    plant={d:locked(gl,d) for d in dirs}
    print('Ground contact',plant,flush=True)
    for slip,lo,hi in plant.values():assert slip<15 and lo>=4.5 and hi<=4.9
    rows=[]
    length=0;vel=0;peak=0;absolute=0;lead=[];turns=[];skel=0
    snags=Counter();steel=Counter()
    G,Q=rest['gripR']
    extent=(sword.P[sword.F].mean(1)-G)@Q[:,0]
    for w in weapons:
        for d in dirs:
            n=w+d
            # Sample every key and the midpoint of each LINEAR segment.
            ts=np.round(gl.clip(n)[gl.ids['hips'],'translation'][0],5)
            pts=np.sort(np.r_[ts,(ts[1:]+ts[:-1])/2])
            fs=[gl.pose(n,t) for t in pts]
            full=[fs[int(np.argmin(abs(pts-t)))] for t in range(19)]
            lead.append(pts[np.argmax([f.pos('footL')@dirs[d] for f in fs])])
            assert abs(lead[-1]-16.2)<.001
            if dirs[d][0]:turns.append(max(abs(angles(f.rot('hips'))[0]) for f in fs))
            for f in fs:
                assert norm(f.pos('root'))<1e-7 and norm(f.rot('root')-I)<.00001
            bends=[[bend(f,a+k,b+k) for f in fs for k in sides] for a,b in [('leg','shin'),('arm','fore')]]
            assert min(map(min,bends))>0 and max(map(max,bends))<150
            delta=max(turn(f,h,k) for f,h in zip(full,full[1:]) for k in bones if k!='root')
            absolute=max(absolute,max(angle(f.rot(k).T@h.rot(k)) for f,h in zip(full,full[1:]) for k in bones))
            assert max(absolute,delta)<60
            peak=max(peak,delta)
            e,vv=seam(gl,n);length=max(length,e);vel=max(vel,vv)
            floor=1e6;swordlow=1e6
            for i,(t,f) in enumerate(zip(pts,fs)):
                a,b=body.points(f),sword.points(f)
                floor=min(floor,a[:,2].min())
                swordlow=min(swordlow,b[:,2].min())
                skel+=1
                ta=bvh(body,a);tb=bvh(sword,b)
                for ii,jj in ta.overlap(tb):
                    if str(body.faces[ii]) not in ['handR','handL','fingersR','fingersL'] or extent[jj]>.05:
                        steel[n,str(body.faces[ii]),'blade' if extent[jj]>.072 else 'guard/hilt']+=1
                for link in ['cape1','cape2','skirtF','skirtB']:
                    a0=f.pos(link)
                    direction=f.rot(link)@(bones[link][2]-bones[link][1])
                    hit=ta.ray_cast(Vector(a0),Vector(direction),norm(direction))
                    if hit[0] is not None:snags[n,link,str(body.faces[hit[2]])]+=1
            assert floor>=0 and swordlow>=0
            slip,low,high=plant[d]
            rows.append(f'| {n} | {slip:.2f} | {low:.2f}–{high:.2f} | {floor*1000:.2f} | {swordlow:.3f} | {min(bends[0]):.1f}–{max(bends[0]):.1f} | {min(bends[1]):.1f}–{max(bends[1]):.1f} | {delta:.1f} |')
            print(rows[-1], 'seam', e,vv,'weapon',steel,'cloth',snags,flush=True)
    assert not steel and not snags and vel<.005 and length<1e-6
    # Confirm that the running engine's interchange file reopens in Blender.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(output))
    arm=bpy.data.objects['sw-human']
    assert len(arm.data.bones)==32
    print('Reimported',[(a.name,a.frame_range[:]) for a in bpy.data.actions])
    assert len(bpy.data.actions)==15 and all(abs(a.frame_range[1]-18)<.001 for a in bpy.data.actions)
    notes=f"""# Armed jogs

15 in-place loops at 30 fps. Each lasts 0.60 s and covers 2.82 m when the game adds 4.7 m/s. All 32 bones have linear rotation tracks. Only the hips have a translation track. The root stays at rest.

The accepted mesh has **{len(body.F)+len(sword.F):,} triangles** ({len(body.F):,} body, {len(sword.F)} sword), **{sum(num)} connected shells** (one each) and **one {width} × {height} JPEG**. The original geometry, UVs, normals, weights, material, JPEG and 28 inverse binds match the reference. All four unweighted cloth joints match the game skeleton.

## Playback checks

I sampled the exported skin at {len(ts)} keyed times and {len(ts)-1} midpoints per loop. The feet support the body on frames 0–5 (left) and 9–14 (right). I added game travel and checked the ball of each foot, ankle and toe every 0.01 frame. Slip is an upper bound from the horizontal span of each point. Speed is measured against travel before adding game movement.

| Action | Slip mm | Speed m/s | Sole min mm | Sword min m | Knee ° | Elbow ° | Max °/frame |
|---|---:|---:|---:|---:|---:|---:|---:|
"""+"\n".join(rows)+f"""

- Every left ankle reaches its lead at 0.540 s. The side turns peak at {max(turns):.1f}°. Each direction shares the same hip and leg data across all five guards.
- Every channel closes exactly. The largest joint closure error was {length*1000:.4f} mm and the largest difference in seam velocity was {vel:.5f} m/s. I compared one-sided velocities over 0.00005 frame.
- All signed bends stayed positive. The largest single-frame turns were {peak:.1f}° relative to the parent and {absolute:.1f}° in world space. All {skel:,} samples passed blade, guard, hilt and cloth segment checks against the skinned body, allowing hilt contact with the hands. Blender reopened all 15 actions at 18 frames each.
- All clips are loops, so there are no one-shot ready endpoints. The original ready poses supply the guard references. No reference actions are included.

## Art review

I reviewed three rounds of 12 poses per loop from the side, front and rear three-quarter view, with tip paths. I lowered the backward recovery, separated the passing thighs, cleared the maul wrist and adjusted the sword angle for a rear camera at 3.5 m.

The greatsword guard uses 13.3 cm between fists to hold the supplied sword’s short hilt. Its reference uses 24 cm. The fit on other equipped weapons and the final cloth drape remain unverified because only the mannequin and sword have meshes here.
"""
    open('out/notes.md','w').write(notes)

