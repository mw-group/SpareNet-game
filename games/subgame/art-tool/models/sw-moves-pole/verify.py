"""Round-trip the published data and test animated triangles, in game space."""
from audit import *
from drape import cloth
from mathutils import Vector
from mathutils.bvhtree import BVHTree as BV
import bpy
def shells(mesh):
    P,J=np.unique(np.round(mesh['P'],6),axis=0,return_inverse=True)
    parent=np.arange(len(P))
    def root(i):
        while i!=parent[i]:i=parent[i]
        return i
    for a,b,c in J.flatten()[mesh['F']]:
        for i in [b,c]:parent[root(i)]=root(a)
    return len({root(i) for i in range(len(P))})
def peak(f,g):
    return max((a,n) for n,a in turns(f,g).items())
def match(f,g):
    return max(norm(f.pos(k)-g.pos(k)) for k in bones),peak(f,g)
def inspect(path):
    gl=GL(path);a,b=gl.meshes
    stockgl=stock()
    assert gl.img(0)==stockgl.textures[0] and gl.img(1)==stockgl.textures[1]
    for o,src in zip(gl.meshes,stockgl.meshes):
        for k in ['P','W','F','U']:assert np.allclose(o[k],src[k],atol=.000001)
    assert all(np.array_equal(gl.bind[i],stockgl.bind[i]) for i in gl.joints)
    assert list(gl.clips)==['pole-'+n for n in duration]
    assert 'cameras' not in gl.g and len(gl.joints)==len(bones)
    assert not any('sword' in ob['name'] for ob in gl.nodes)
    for anim in gl.g['animations']:
        assert len(anim['channels'])==len(bones)+2
        assert all(s['interpolation']=='LINEAR' for s in anim['samplers'])
    fa=a['F'].tolist();fb=b['F'].tolist()
    tags=np.array(list(bones))[a['W'][a['F']].mean(1).argmax(1)]
    by=gl.pose
    reference=by('pole-light1',0)
    rows=[];details=[];count=0;allhits=0;seams=[];maxroot=0;maxdrift=0;maxrot=0
    max_metal_error=0;max_slip=0;peaktimes=[]
    metal=b['P'][np.argmax((b['P']-rest['gripR'][0])@rest['gripR'][1][:,0])]-rest['gripR'][0]
    for key,(ts0,channels) in gl.clips.items():
        n=key[5:];T=duration[n];t0,t1=hits[n]
        assert ts0[-1]==T and np.all(np.diff(ts0)>0) and ts0[0]==0
        ts=np.unique(np.round(np.r_[ts0,(ts0[:-1]+ts0[1:])*.5,np.arange(0,T,1/30)],6));count+=len(ts)
        fs=[by(key,t) for t in ts]
        start=by('pole-light1',.58) if n=='light2' else fs[0] if n in ['run-hit','roll-hit','fall-hit','poke'] else reference
        end=fs[0] if n=='poke' else reference
        seams.extend([match(fs[0],start),match(fs[-1],end)])
        collision={};clothhits={};selfhits={};slip=0;floor=100;weapon=100
        knees=[];elbows=[];reference_error=0
        anchors={}
        for t,f in zip(ts,fs):
            maxroot=max(maxroot,norm(f.pos('root')),norm(f.rot('root')-I))
            va,vb=points(a,f),points(b,f)
            floor=min(floor,va[:,2].min());weapon=min(weapon,vb[:,2].min())
            ta=BV.FromPolygons(va.tolist(),fa,all_triangles=True)
            tb=BV.FromPolygons(vb.tolist(),fb,all_triangles=True)
            col=set(str(tags[i]) for i,j in ta.overlap(tb))-{'handR','fingersR'}
            for tag in col:collision.setdefault(tag,[]).append(t)
            for bone in cloth:
                _,hd,tail=bones[bone]
                origin=f.pos(bone)
                vec=f.rot(bone)@(tail-hd)
                offset=0
                while offset<norm(vec)-.0001:
                    pos,no,j,d=ta.ray_cast(Vector(origin+offset*unit(vec)),Vector(unit(vec)),norm(vec)-offset)
                    if pos is None:break
                    offset+=d+.0005
                    name=str(tags[j])
                    if offset>.005 and name.startswith(('chest','spine','hips','leg','shin')):
                        clothhits.setdefault((bone,name),[]).append(t)
            goal=sample(n,t)
            if t in ts0:
                reference_error=max(reference_error,max(norm(goal.pos(j)-f.pos(j)) for j in goal.d))
            for k,s in sides.items():
                knees.append(bend(f,'leg'+k,'shin'+k));elbows.append(bend(f,'arm'+k,'fore'+k))
                if k not in goal.feet or goal.feet[k][3]>1e-7:
                    anchors.pop(k,None)
                else:
                    base,turn,tilt,z,contact=goal.feet[k]
                    u=v(-s*.005,.188,-.08)
                    tracked=f.pos('foot'+k)+f.rot('foot'+k)@u+Y*travel(n,t)
                    ideal=anchors.setdefault(k,base+Y*travel(n,t)+yaw(turn)@u)
                    slip=max(slip,1000*norm((tracked-ideal)[:2]))
        frames=[by(key,min(i/30,T)) for i in range(int(np.ceil(T*30))+1)]
        peaks=[(*peak(i,j),m/30) for m,(i,j) in enumerate(zip(frames,frames[1:]))]
        outside=max(p for p in peaks if p[2]>=t1 or p[2]+1/30<=t0)
        print(key,len(ts), 'mesh hits', {k:ranges(t) for k,t in collision.items()},'cloth',{k:ranges(t) for k,t in clothhits.items()})
        print('turn',max(peaks),outside,'ref error',reference_error,'slip',slip)
        allhits+=sum(map(len,collision.values()))
        max_slip=max(max_slip,slip)
        assert slip<15 and floor>=-.01 and weapon>0 and reference_error<.0001
        assert min(knees+elbows)>0 and max(knees+elbows)<=150
        assert not clothhits,(n,clothhits)
        maxrot=max(maxrot,outside[0])
        ps=np.stack([tip(f)+Y*travel(n,t) for f,t in zip(fs,ts)])
        contact=ps[(ts>=t0)&(ts<=t1)]
        dt=.002
        speedtimes=np.arange(0,T-.0001,dt)
        vel=np.linalg.norm(np.diff(np.array([np.interp(speedtimes,ts,p) for p in ps.T]),axis=1),axis=0)/dt
        print('peak speed',speedtimes[vel.argmax()],vel.max(),'range',ps[:,1].max(),'height',contact[:,2].min(),contact[:,2].max())
        if n not in ('kill','backstab'):
            peaktimes.append('%.3f'%speedtimes[vel.argmax()])
            assert t0<=speedtimes[vel.argmax()]<=t1
        if n in ['light1','light2','poke','run-hit']:
            drift=1000*np.max(np.linalg.norm(contact[:,[0,2]]-np.column_stack((np.zeros(len(contact)),.995+.241*(contact[:,1]-1.413) if n=='light2' else np.full(len(contact),1.25))),axis=1))
            maxdrift=max(maxdrift,drift)
            actual=np.stack([f.pos('gripR')+f.rot('gripR')@metal+Y*travel(n,t) for t,f in zip(ts,fs) if t0<=t<=t1])
            goalz=.995+.241*(actual[:,1]-1.413) if n=='light2' else 1.25
            max_metal_error=max(max_metal_error,1000*max(np.hypot(actual[:,0],actual[:,2]-goalz)))
            if n=='light1':
                locked=ps[(ts>=.12)&(ts<=.26)]
                preload=1000*np.max(np.linalg.norm(locked-locked[0],axis=1))
            if n!='run-hit':
                start={'light1':.38,'light2':.32,'poke':.424}[n]
                e=tip(by(key,start))+Y*travel(n,start)
                ext=ps[(ts>=start)&(ts<=start+2/30)]
                print('hold',e,1000*np.max(np.linalg.norm(ext-e,axis=1)))
                details.append(f'**{key}** reaches {e[1]:.3f} m at {start:g} s. The two-frame hold drifts {1000*np.max(np.linalg.norm(ext-e,axis=1)):.3f} mm. HIT line error is {drift:.2f} mm.')
            else:details.append(f'**{key}** stays within {drift:.2f} mm of the 1.25 m line through HIT with 3.20 m of travel.')
        elif n=='heavy':
            ring=contact+.5*Y
            err=np.abs(np.linalg.norm(ring[:,:2],axis=1)-1.45)
            details.append(f'**{key}** traces a 2.90 m diameter at 0.91 m. Maximum HIT radius error is {1000*err.max():.2f} mm and vertical error is {1000*np.max(abs(ring[:,2]-.91)):.2f} mm.')
        elif n=='roll-hit':
            details.append(f'**{key}** keeps the point at {contact[:,2].min():.3f}–{contact[:,2].max():.3f} m during HIT.')
        elif n=='fall-hit':
            details.append(f'**{key}** starts with {points(a,fs[0])[:,2].min():.3f} m under the feet. The lowest point of the weapon is {weapon:.3f} m above the ground.')
        else:
            h=.745 if n=='kill' else .695
            locked=ps[(ts>=h)&(ts<=t1)]
            details.append(f'**{key}** first crosses the target at {t0:.2f} s, {contact[0,1]:.3f} m forward and {contact[0,2]:.3f} m high. After penetration the point moves at most {1000*np.max(np.linalg.norm(locked-locked[0],axis=1)):.2f} mm through {t1:.2f} s.')
        rows.append(f'| {key} | {T:.2f} | {len(ts0)} | {slip:.2f} | {max(0,-floor*1000):.2f} | {weapon*1000:.1f} | {min(knees):.1f}–{max(knees):.1f} | {min(elbows):.1f}–{max(elbows):.1f} | {max(peaks)[0]:.1f} | {outside[0]:.1f} |')
        print(rows[-1])
    print('seams',max(seams),max(s[1] for s in seams),'root',maxroot)
    print('shells',shells(a),shells(b))
    print(*details,sep='\n')
    assert max(x[0] for x in seams)<1e-6 and max_metal_error<30
    return locals()

def report(path):
    r=inspect(path)
    print('reimport')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    arms=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
    assert len(arms)==1 and set(arms[0].data.bones.keys())==set(bones)
    assert len(bpy.data.actions)==9
    print('Read back',[(a.name,tuple(a.frame_range)) for a in bpy.data.actions])
    a,b=r['gl'].meshes
    assert not r['allhits'] and r['maxrot']<60 and r['maxdrift']<30 and r['maxroot']<1e-5
    note=f"""# Scale beam · motion checks

{len(a['F'])+len(b['F']):,} triangles. Body {len(a['F']):,} in {shells(a)} continuous shell, beam {len(b['F'])} in {shells(b)} shells after welding UV splits. The two supplied JPEGs are embedded unchanged, body 1024 × 1024 and beam 512 × 512. Preserving both original maps takes precedence over the generic single-atlas limit.

The accepted bind matrices, body vertices, UVs and weights match the source. The beam uses gripR alone. Its crosspiece is turned broadside for readability. The four unweighted cloth controls follow the trunk with a 2–4 frame delay. The front attachment lifts over the thigh in the deeper lunge and the kneeling cut.

## Playback

Blender reimported nine actions and 32 bones. Every joint has linear quaternion keys at 30 fps with extra samples through fast poses. The root is stationary. These are one-shot actions, so no loop seams apply. Ready and guard are shared poses. All standard exits and the light1 0.58 s to light2 cut match to better than 0.001 mm. Poke returns to guard. Run, roll and fall use their special entries.

The checks cover {r['count']:,} exported poses including every key and every midpoint. Slip is maximum horizontal error at the loaded sole or toe against its world anchor, after adding uniform game travel. Body depth is penetration below the floor. Pole gap is minimum clearance. Joint ranges are signed flexion in degrees. Turn is peak local rotation per 30 fps frame, with the last column excluding intervals that overlap the blow.

| Action | s | Keys per joint | Slip mm | Body depth mm | Pole gap mm | Knee ° | Elbow ° | Turn ° | Outside HIT ° |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
"""+'\n'.join(r['rows'])+f"""

Triangle checks found no beam intersections outside the closed right hand. The cloth bone segments cleared the legs and back beyond their 5 mm attachment zones. Joint bends stayed positive and below 150°. The seven blows reached peak point speed inside HIT at {', '.join(r['peaktimes'])} s respectively.

The measured point is 1.70 m along gripR with game travel included. The supplied weapon’s tip vertex is 3 mm off that axis. Its worst distance from the specified thrust line in HIT was {r['max_metal_error']:.2f} mm. During the first thrust's 0.12–0.26 s preparation, the axial point moved {r['preload']:.2f} mm in world space.

## Point paths

"""+'\n\n'.join(r['details'])+"""

## Review

I reviewed 12 evenly spaced poses per action from the side, front and rear three-quarter view over three passes. The main revisions were the landing wrist, the sweep recovery, rear-foot support and the free elbow. The sheet fits the complete beam into each frame, so the crop changes with reach. Gold marks the active interval.

The overhead grip still bends the wrist noticeably on the kneeling landing. At 5 m directly behind the player, the point is foreshortened, so the lunges rely on the shoulders and rear leg to read. The cloth checks cover bone paths only until cloth is skinned.
"""
    assert '{' not in note and '}' not in note
    open('out/notes.md','w').write(note)
