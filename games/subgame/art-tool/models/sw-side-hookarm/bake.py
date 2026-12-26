"""Bake on the accepted Blender skeleton. Replace only the GLB's animation tail."""
from pathlib import Path
import bpy
import numpy as np
from mathutils import Matrix
from rig import *
from asset import File, SOURCE, OUT, shells, quat
from publish import skeleton, write
from strides import clips, pose, swing
from proofs import Check

def export():
    src=File(SOURCE)
    g,buf=src.g,src.buf
    first=min(s[k] for a in g['animations'] for s in a['samplers'] for k in ('input','output'))
    end=g['accessors'][first]['bufferView']
    del buf[g['bufferViews'][end]['byteOffset']:]
    del g['accessors'][first:]
    del g['bufferViews'][end:]
    g['animations']=[]
    def accessor(array):
        a=np.array(array,dtype='<f4')
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes))
        buf.extend(a.tobytes())
        acc=dict(bufferView=len(g['bufferViews'])-1,componentType=5126,count=len(a))
        if a.ndim==1:acc.update(type='SCALAR',min=[float(a.min())],max=[float(a.max())])
        else:acc.update(type='VEC%d'%a.shape[1])
        g['accessors'].append(acc)
        return len(g['accessors'])-1
    arm=skeleton([])
    arm.animation_data_create()
    bind={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    # A dyadic interval in seconds is represented exactly on both sides of the cut.
    times=np.unique(np.r_[np.arange(0,30.01,.25),30/512,30-30/512,
                          [t+u for t in (0,8,16,23,30) for u in (-.375,-.125,.125,.375) if 0<t+u<30]])
    for name in clips:
        poses=[pose(name,t) for t in times]
        assert max(max(p.errors.values()) for p in poses)<.001
        action=bpy.data.actions.new(name)
        action.use_fake_user=True
        arm.animation_data.action=action
        anim=dict(name=name,channels=[],samplers=[])
        g['animations'].append(anim)
        index=accessor(times/30)
        def channel(n,path,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=src.ids[n],path=path)))
            anim['samplers'].append(dict(interpolation='LINEAR',input=index,output=accessor(values)))
        for n,(parent,a,_) in bones.items():
            pb=arm.pose.bones[n]
            pb.rotation_mode='QUATERNION'
            nd=g['nodes'][src.ids[n]]
            rest=quat(nd.get('rotation',(0,0,0,1)))
            def rotation(p):
                return Matrix(bind[n].T@p.r[parent].T@p.r[n]@bind[n]).to_quaternion() if parent else Matrix.Identity(3).to_quaternion()
            local=[rotation(p) for p in poses]
            for j in range(1,len(local)):
                if local[j].dot(local[j-1])<0:local[j].negate()
            tangent=local[0].rotation_difference(local[1]).slerp(local[-2].rotation_difference(local[0]),.5)
            local[1]=local[0]@tangent
            local[-2]=local[0]@tangent.inverted()
            local[-1]=local[0]
            if n=='hips':
                loc=np.array([bind[n].T@(p.p[n]-a)*.001 for p in poses])
                delta=(loc[1]-loc[-2])*.5
                loc[1]=loc[0]+delta
                loc[-2]=loc[0]-delta
            rotations=[];positions=[]
            for j,t in enumerate(times):
                pb.rotation_quaternion=local[j]
                pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
                q=(rest@pb.rotation_quaternion).normalized()
                rotations.append([q.x,q.y,q.z,q.w] if parent else nd['rotation'])
                if n=='hips':
                    pb.location=loc[j]
                    pb.keyframe_insert('location',frame=float(t),group=n)
                    positions.append(np.array(nd['translation'])+np.array(rest@pb.location))
            channel(n,'rotation',rotations)
            if n=='hips':
                positions=np.array(positions,dtype='f')
                delta=((positions[1]-positions[-2])*.5+positions[0])-positions[0]
                positions[1]=positions[0]+delta
                positions[-2]=positions[0]-delta
                channel(n,'translation',positions)
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for key in fc.keyframe_points:key.interpolation='LINEAR'
        print('Baked',action.name,action.frame_range[:],len(times),'keys per track')
        arm.animation_data.action=None
    write(OUT,g,buf)

def seam(tracks):
    linear=angular=0
    for (_,path),(times,q) in tracks.items():
        assert times[0]==0 and times[-1]==1 and np.all(np.diff(times)>0)
        assert np.array_equal(q[0],q[-1])
        if path=='translation':
            linear=max(linear,1000*length((q[1]-q[0])/times[1]-(q[-1]-q[-2])/(1-times[-2])))
        else:
            assert np.max(abs(np.linalg.norm(q,axis=1)-1))<1.e-6
            assert np.min((q[1:]*q[:-1]).sum(1))>0
            def rate(v,dt):
                base=unit(q[0])
                diff=unit(v)-base*(base@unit(v))
                return np.degrees(2*np.arcsin(np.clip(length(diff),0,1)))*unit(diff)/dt
            angular=max(angular,length(rate(q[1],times[1])-rate(q[-2],times[-2]-1)))
    return linear,angular

def flex(p,a,b,c,pole):
    first=p[b]-p[a]
    second=p[c]-p[b]
    line=unit(p[c]-p[a])
    bend=(first-line*(first@line))@pole
    return np.degrees(np.arccos(np.clip(unit(first)@unit(second),-1,1)))*np.sign(bend)

def measure(file,name,ref):
    tr=file.tracks[name]
    d=clips[name]
    assert set(tr)=={(n,'rotation') for n in bones}|{('hips','translation')}
    assert np.all(tr['root','rotation'][1]==tr['root','rotation'][1][0])
    linear,angular=seam(tr)
    print('seam velocities mm/s and deg/s',linear,angular)
    check=Check(file)
    ms=file.meshes
    rest=np.vstack([m.V for m in ms])
    weights=np.vstack([m.weights for m in ms])
    hook=weights[:,list(bones).index('hook')]>.999
    boots={k:(rest[:,0]*k>0)&(rest[:,2]<115)&(weights[:,list(bones).index('hook')]<.1) for k in (-1,1)}
    sole={k:np.flatnonzero(test&(abs(rest[:,2])<.001)) for k,test in boots.items()}
    assert min(map(len,sole.values()))>=10
    idle=ref.sample('idle',0)
    points=[];planted=[];pairs={};collisions=0
    knees=[];elbows=[];direction=[]
    error=0
    for j in range(961):
        t=j/32
        f=file.sample(name,t/30)
        p=f.p
        assert length(p['root'])<.0001
        pts=np.vstack([f.deform(m) for m in ms])
        if j==0:
            dist=np.array([length(p[n]-idle.p[n]) for n in bones])
            print('idle joint offsets in mm, mean and peak',dist.mean(),dist.max())
            first=pts
        if j==960:assert np.all(pts==first)
        if j%4==0:
            c=check.check(pts)
            if c:print('overlap at',t,dict(c))
            collisions+=sum(c.values())
        if j%32==0:
            expected=pose(name,t)
            error=max(error,max(length(p[n]-expected.p[n]) for n in bones))
        direction.append([np.degrees(np.arctan2(*(f.r[n]@F)[:2]*[1,-1])) for n in ('hips','chest','head')])
        points.append([pts[:,2].min(),pts[hook,2].min(),pts[boots[1],0].min()-pts[boots[-1],0].max(),p['hips'][2]])
        feet=0
        for s,k in sides.items():
            knees.append(flex(p,'leg'+s,'shin'+s,'foot'+s,F))
            elbows.append(flex(p,'arm'+s,'fore'+s,'hook' if k==-1 else 'handL',Y))
            u,span,off,travel=swing(t,d,k)
            if u<span:continue
            feet+=1
            world=pts[sole[k]]+d*60*t*X
            anchor=int(round(t-u-off+travel/60))
            key=(k,anchor%30)
            world-=d*1800*(anchor//30)*X
            pairs.setdefault(key,[]).append(world)
            planted.append(abs(world[:,2]).max())
        assert feet>=1
    # Measure maximum distance between any two positions of each planted sole point.
    slip=0
    for group in pairs.values():
        p=np.stack(group)
        for sole_path in p.transpose(1,0,2):
            slip=max(slip,np.linalg.norm(sole_path[:,None]-sole_path,axis=2).max())
    floor,iron,space,low=np.min(points,axis=0)
    turn=np.max(np.abs(direction),axis=0)
    print(name,'joint error',error,'collision pairs',collisions,'plant gap',max(planted),'slip',slip,'floor',floor,'hook',iron,'boot gap',space)
    print('flexion knees/elbows',min(knees),max(knees),min(elbows),max(elbows),'yaw',turn)
    assert error<.05 and max(planted)<2 and slip<2 and floor>-2 and iron>50 and space>20 and min(elbows)>0 and min(knees)>0 and collisions==0
    assert linear<.5 and angular<.1
    return (f'| `{name}` | {"+" if d==1 else "−"}1.80 m | {slip:.3f} | {max(planted):.3f} | {max(0,-floor):.3f} | {iron:.0f} | {space:.0f} | {min(knees):.0f}–{max(knees):.0f}° | {min(elbows):.0f}–{max(elbows):.0f}° |',
            f'- `{name}` reached {turn[0]:.2f}°, {turn[1]:.2f}° and {turn[2]:.2f}° of yaw at the hips, chest and head. Seam velocity mismatch was {linear:.3f} mm/s in translation and {angular:.3f}°/s in local rotation.')

def verify():
    file=File(OUT)
    src=File(SOURCE)
    for k in src.g:
        if k not in ('animations','buffers','accessors','bufferViews'):assert src.g[k]==file.g[k]
    assert set(file.tracks)==set(clips)
    n=min(s[k] for a in src.g['animations'] for s in a['samplers'] for k in ['input','output'])
    end=src.g['accessors'][n]['bufferView']
    assert src.g['accessors'][:n]==file.g['accessors'][:n]
    assert src.g['bufferViews'][:end]==file.g['bufferViews'][:end]
    assert all(src.view(i)==file.view(i) for i in range(end))
    assert file.jpeg==src.jpeg
    i=file.jpeg.index(b'\xff\xc0')
    assert file.jpeg[i+5:i+9]==b'\x04\x00\x04\x00'
    print('Original binary views match.',[(m.name,shells(m),len(m.faces)) for m in file.meshes])
    report=[measure(file,name,src) for name in clips]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(Path(OUT).resolve()),disable_bone_shape=True)
    arm=bpy.data.objects['sw-weigher']
    assert set(arm.data.bones.keys())==set(bones)
    assert {a.name:tuple(a.frame_range) for a in bpy.data.actions}=={n:(0,30) for n in clips}
    print('Imported',[(a.name,a.frame_range[:]) for a in bpy.data.actions])
    notes(file,report,blend_test(file,src))

def notes(file,report,depth):
    n=sum(len(m.faces) for m in file.meshes)
    pieces=sum(shells(m) for m in file.meshes)
    table="\n".join(row for row,_ in report)
    yaw="\n".join(detail for _,detail in report)
    Path("out/notes.md").write_text(f"""# Hook Arm · Side steps

{n:,} triangles, {pieces} connected shells after welding UV seams per mesh, one embedded 1024 × 1024 JPEG. Mesh buffers, texture, skin weights and inverse binds match the reference byte for byte. The materials, nodes, bone hierarchy and rest transforms also match.

Only `walk-left` and `walk-right` are present. Both reimported in Blender at frames 0–30, 1.00 s at 30 fps. All 28 bones have linear keys. The root stays at the origin. The game supplies travel along exported X at 1.80 m/s.

Each foot covers 0.96 m then 0.84 m. I treated the right leg as the stiff one since the reference doesn't specify a side. It lifts less and stays on the ground longer in both loops.

## Playback checks

I sampled the exported skin 32 times per frame, including both ends. Distances below are in mm except for game travel. Slip is the largest 3D displacement of any sole vertex within a plant, including across the loop boundary, after adding game travel.

| Clip | Game X | Slip | Plant height error | Below floor | Hook clearance | Boot gap on X | Knee bend | Elbow bend |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
{table}

At least one sole stayed planted throughout. No knee or elbow reversed. The mesh check found zero nonadjacent triangle intersections at 241 poses per clip, including every frame and seven samples between frames. First and last channel values and skinned positions match exactly.

{yaw}

In a separate 0.16 s linear crossfade test with the start of `idle`, the deepest floor dip was {depth:.1f} mm. All 81 samples in each direction passed the mesh intersection check.

## Visual review

I reviewed 12 evenly spaced poses per clip from the front, in profile and above and behind the 1.8 m hero at 2.5 m. The silhouette row shows movement phases. There are no held warnings, blows, HIT times or strike speeds.

The apron still reads as stiff in profile, particularly when the high knee lifts its outer corner.

Rebuild from this folder with `node blender.mjs make.py`. Use `node blender.mjs make.py proof` for the larger three-view strips in `tmp/glb.png`.
""", encoding='utf-8')

def blend_test(file,ref):
    check=Check(file)
    deepest=0
    for name in clips:
        for kind in ['in','out']:
            lowest=0
            touched=[]
            for j in range(81):
                u=j/80
                if kind=='in':
                    t=.16*u
                    w=u
                else:
                    t=.84+.16*u
                    w=1-u
                f=file.sample(name,t,(ref.tracks['idle'],u*.16,w))
                pts=np.vstack([f.deform(m) for m in file.meshes])
                lowest=min(lowest,pts[:,2].min())
                c=check.check(pts)
                if c:touched.append((round(t*30,2),dict(c)))
            print(name,kind,'low',round(lowest,2),'overlaps',len(touched),touched[::5])
            assert not touched and lowest>-15
            deepest=max(deepest,-lowest)
    return deepest
