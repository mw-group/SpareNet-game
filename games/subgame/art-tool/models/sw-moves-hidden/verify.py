"""Checks on decoded GLB transforms and on the skinned triangles."""
from controls import *
from render import weapon,F,V
from mathutils.bvhtree import BVHTree
from mathutils import Vector
def islands(mesh):
    # connect UV splits at shared rest positions
    _,ids=np.unique(mesh['P'].round(6),axis=0,return_inverse=True)
    faces=ids[mesh['F']]
    adj=[set() for _ in range(ids.max()+1)]
    for a,b,c in faces:adj[a].update([b,c]);adj[b].update([a,c]);adj[c].update([a,b])
    rest=set(range(len(adj)));shells=[]
    while rest:
        q=[rest.pop()]
        for j in q:
            new=rest & adj[j];rest-=new;q+=sorted(new)
        shells.append(len(q))
    return shells
def check(path):
    gl=File(path);mesh=gl.meshes[0];tri=mesh['F'].tolist()
    assert gl.tex==src.tex and gl.g['nodes']==src.g['nodes']
    assert list(gl.clips)==actions
    for attr in mesh:assert np.array_equal(src.meshes[0][attr],mesh[attr])
    shell=islands(mesh)
    print('welded shells',shell)
    tags=np.array(gl.names)[mesh['W'][mesh['F']].mean(1).argmax(1)]
    forearms=[mesh['F'][np.isin(tags,['fore'+k,'hand'+k,'fingers'+k])].tolist() for k in sides]
    core=mesh['F'][np.isin(tags,['hips','spine','chest','neck','head','legL','legR'])].tolist()
    lines=['# Unweigher   /   Great sword','',f'{len(tri):,} triangles · {len(shell)} connected shell · 1024 × 1024 JPEG · 32 bones. The skin, bind, UVs and atlas are unchanged. The sword is a review prop only.','',
    '| Action | Seconds | Keys per track | Plant drift mm | Grip error mm | Body min mm | Blade min mm | Knee ° | Elbow ° | Peak turn °/frame |',
    '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    details=[];tests=[];hitnotes=[]
    for i,n in enumerate(actions):
        times=gl.clips[n][0]*100
        assert len(gl.clips[n][1])==34 and (np.diff(times)>0).all() and abs(times[-1]-duration[i])<1e-4
        fs=[gl.pose(n,t/100) for t in times]
        body_hits=[];apron=[]
        slip=[];ground=[];blade=[];grip=[];cross=[];cloth=[];hilts=[];guard=[];fit=[];above=[]
        spans={k:[] for k in sides}
        # Sample the linear glTF playback between keys too. Track cumulative
        # displacement of the same ground contact over each stance interval.
        for t,f in zip(times,fs):
            assert norm(f.pos('root'))<1e-6
            p=gl.skin(f);w=weapon(f);ground.append(p[:,2].min());blade.append(w[:,2].min())
            grip.append(norm(f.pos('gripL')+.24*basis(f)[:,0]-f.pos('gripR')))
            contacts=[]
            for k in sides:
                x,y,turn,tilt,z,knee=control(i,t,k)
                ankle=f.pos('foot'+k)+Y*travel(i,t)
                point=ankle+f.rot('foot'+k)@v(0,.188,-.08)
                if z<1.e-7:
                    slip.append(norm(point-v(x,y,0)));contacts.append(k)
            if not contacts:above.append(round(float(t),3))
            body_points=p.tolist()
            ta=BVHTree.FromPolygons(body_points,tri,all_triangles=True)
            arms=[BVHTree.FromPolygons(body_points,tr,all_triangles=True) for tr in forearms]
            torso=BVHTree.FromPolygons(body_points,core,all_triangles=True)
            if arms[0].overlap(arms[1]) or any(r.overlap(torso) for r in arms):body_hits.append(round(float(t),3))
            tb=BVHTree.FromPolygons(w.tolist(),F.tolist(),all_triangles=True)
            pairs=ta.overlap(tb)
            for a,b in pairs:
                if b<68:cross.append((round(float(t),2),str(tags[a])))
                elif b>=88 and b<120:guard.append((round(float(t),2),str(tags[a])))
                elif not tags[a].startswith(('hand','fingers')):hilts.append((round(float(t),2),str(tags[a])))
            for j in ['cape1','cape2','skirtF','skirtB']:
                a=f.pos(j);u=f.rot(j)@(bones[j][2]-bones[j][1])
                _,_,idx,dd=ta.ray_cast(Vector(a),Vector(unit(u)),norm(u))
                if idx!=None:apron.append((round(float(t),2),j,str(tags[idx]),round(dd,3)))
                # Ignore the seam inside the garment attachment itself.
                _,_,idx,dd=ta.ray_cast(Vector(a+.035*unit(u)),Vector(unit(u)),norm(u)-.035)
                if idx!=None:cloth.append((round(float(t),2),j,str(tags[idx]),round(dd,3)))
        mid=(times[1:]+times[:-1])/2
        playback=sorted(list(zip(times,fs))+[(t,gl.pose(n,t/100)) for t in mid],key=lambda tf:tf[0])
        starts={}
        for t,f in playback:
            grip.append(norm(f.pos('gripL')+.24*basis(f)[:,0]-f.pos('gripR')))
            for k in sides:
                ball=f.pos('foot'+k)+Y*travel(i,t)+f.rot('foot'+k)@v(0,.188,-.08)
                if control(i,t,k)[4]>1.e-7:
                    starts.pop(k,None)
                else:
                    if k not in starts:
                        starts[k]=ball
                        spans[k].append([])
                    spans[k][-1].append(ball)
        for k in sides:
            for stance in spans[k]:
                slip.append(norm(np.ptp(stance,axis=0)))
        for desc,lst in [('limbs',body_hits),('full cloth',apron),('blade',cross),('guard',guard),('hilt',hilts),('cloth',cloth),('air',above)]:
            if lst:print(n,desc,len(lst),lst[::max(1,len(lst)//9)][:10])
        bends=[[bend(f,a+k,b+k) for f in fs for k in sides] for a,b in [('leg','shin'),('arm','fore')]]
        full=np.unique(np.r_[np.arange(0,duration[i]-.001,100/30),duration[i]])
        regular=[gl.pose(n,t/100) for t in full]
        turns=sorted([(angle(rel(a,k).T@rel(b,k)),k,j) for j,(a,b) in enumerate(zip(regular,regular[1:])) for k in bones],reverse=True)
        print('turns',turns[:3])
        row=f'| {n} | {duration[i]/100:.2f} | {len(times)} | {max(slip)*1000:.3f} | {max(grip)*1000:.3f} | {min(ground)*1000:.2f} | {min(blade)*1000:.1f} | {min(bends[0]):.1f}–{max(bends[0]):.1f} | {min(bends[1]):.1f}–{max(bends[1]):.1f} | {turns[0][0]:.1f} |'
        print(row);lines.append(row)
        tests.append([len(cross),len(cloth),len(above),len(guard),len(hilts),len(body_hits),len(apron)])
        if i<3:
            u,vv=hits[i];ts=np.linspace(.0,duration[i],duration[i]*4+1)
            tips=np.array([tip(gl.pose(n,t/100)) for t in ts])
            speeds=np.linalg.norm(np.diff(tips,axis=0),axis=1)*400
            a,m,b=tips[[u*4,(u+vv)*2,vv*4]]
            peak=ts[speeds.argmax()]+.125
            print('hit',a.round(3),m.round(3),b.round(3), 'speed peak',peak,round(max(speeds),1))
            hitnotes.append(f'| {i+1} | {u/100:.2f}–{vv/100:.2f} | {(u+vv)/200:.2f} | {m[1]:.3f} | {a[2]:.2f} / {m[2]:.2f} / {b[2]:.2f} | {peak/100:.3f} |')
        err=max(norm(f.pos(k)-ready.pos(k)) for k in bones for f in ([fs[0],fs[-1]] if i in [0,3] else [fs[-1]]))
        # Full local TRS comparison including the unskinned controls.
        for dest,keys in gl.clips[n][1].items():
            ref=src.clips['great-ready'][1][dest][0]
            for idx in ((0,-1) if i in (0,3) else (-1,)):
                if dest[1]=='rotation':
                    assert min(norm(ref-keys[idx]),norm(ref+keys[idx]))<2e-6
                else:assert norm(ref-keys[idx])<2e-6
        print('ready err',err)
        assert err<1e-5
    for i,cut in enumerate([.86,.84]):
        a,b=actions[i:i+2]
        f,g=gl.pose(a,cut),gl.pose(b,0)
        e=max(norm(f.pos(k)-g.pos(k)) for k in bones)
        h=.0005
        vel=max(norm((f.pos(k)-gl.pose(a,cut-h).pos(k))-(gl.pose(b,h).pos(k)-g.pos(k)))/h for k in ['gripR','gripL'])
        details.append(f'- {i+1} → {i+2} at {cut:.2f} s · {e*1000:.3f} mm maximum joint gap · {vel:.3f} m/s maximum difference in fist velocity.')
        print(details[-1])
    lines+=['','30 fps, linear keys and extra subframes. Drift bounds the full travel of the planted toe contact in game space. Foot and grip checks include midpoints between keys. Floor and intersection checks use the skinned body and the curved prop at every key. Reach uses the 1.54 m grip axis.','',
        '| Cut | Hit window s | Front s | Forward m | Entry / front / exit height m | Peak speed at s |',
        '|---|---:|---:|---:|---:|---:|',*hitnotes,'','All four are single plays. Root stays fixed. All finish in great-ready and the first cut and draw also begin there. The first hold is fixed in game space through the start of travel. The sweep’s blade heading runs from 130° left to 150° right.','',*details,'']
    if not sum(r[0] for r in tests):lines.append('No blade intersections with the skinned body at any baked sample.')
    if not sum(r[3]+r[4] for r in tests):lines.append('The guard clears the arms and only the fists touch the handle.')
    if not sum(r[5] for r in tests):lines.append('The forearms and fists clear one another, the torso, head and thighs.')
    if not sum(r[6] for r in tests):lines.append('The four cloth bone segments clear the body.')
    elif not sum(r[1] for r in tests):lines.append('The four cloth spans clear the body beyond their attachment seams.')
    if not sum(r[2] for r in tests):lines.append('At least one supporting foot throughout.')
    holds=[]
    for i,start,end in [(0,30,44),(2,100,145)]:
        anchor=gl.pose(actions[i],start/100)
        poses=[]
        for t in np.arange(start,end+.0001,.25):
            f=gl.pose(actions[i],t/100)
            f.shift(Y*(travel(i,t)-travel(i,start)))
            poses.append(f)
        holds.append(max(norm(f.pos(n)-anchor.pos(n)) for f in poses for n in bones if n!='root'))
    lines+=['',f'The two holds drift less than {max(.001,round(1000*max(holds)+.001,3)):.3f} mm in game space. There are no looping actions.']
    lines+=['','## Artist’s note','','The first step still reads briskly in profile. The right foot has only five frames to pass the left and take the weight before contact.']
    lines+=['','Rebuild from the workspace with `node blender.mjs make.py`. The unlit strips use a depth buffer and the embedded color atlas.']
    open('out/notes.md','w').write('\n'.join(lines)+'\n')
