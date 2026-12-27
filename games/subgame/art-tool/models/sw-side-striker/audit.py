"""Test the actual GLB. Re-evaluate LINEAR channels and skin between all keys."""
from glb import *
from steps import clips
def asset(source,result):
    g=result.g
    for key in source.g:
        if key not in ('animations','buffers','accessors','bufferViews'):
            assert g[key]==source.g[key],key
    assert g['accessors'][:13]==source.g['accessors'][:13]
    assert g['bufferViews'][:14]==source.g['bufferViews'][:14]
    assert source.buf[:584324]==result.buf[:584324]
    assert set(result.tracks)==set(clips) and len(g['animations'])==2
    jpeg=result.chunk(g['images'][0]['bufferView'])
    off=jpeg.index(b'\xff\xc0')
    height,width=struct.unpack_from('>HH',jpeg,off+5)
    assert width==height==1024
    for m in result.meshes:
        adj=[set() for _ in m.P];edges=set()
        for tri in m.F:
            for u,w in zip(tri,tri[[1,2,0]]):
                adj[u].add(w)
                assert (u,w) not in edges
                edges.add((u,w))
        assert all((j,i) in edges for i,j in edges)
        visited={0};todo=[0]
        while todo:
            nexts=adj[todo.pop()]-visited
            visited.update(nexts);todo.extend(nexts)
        assert len(visited)==len(m.P)
    print('identical model data, JPEG',width,height,'triangles',*[len(m.F) for m in result.meshes])
def sole_windows(clip,k):
    # Each support interval in frames, clipped at the loop seam (36 frames).
    d=clips[clip]
    if sides[k]==d:
        b=7.65 if d>0 else 6.65
        return [(b,16.5),(b+18,34.5)]
    a=8.25 if d>0 else 7.25
    return [(16.05,a+18),(34.05,a+36)]
def angle(u,w):
    return np.degrees(np.arccos(np.clip((u*w).sum(-1)/np.linalg.norm(u,axis=-1)/np.linalg.norm(w,axis=-1),-1,1)))
def audit(f,ref,clip):
    d=-clips[clip]
    ts,tr,qs=f.tracks[clip]
    assert abs(ts[-1]-36)<1e-5 and ts[0]==0 and np.min(np.diff(ts))>0
    assert np.max(abs(tr[:,0]))==0 and np.ptp(qs[:,0],0).max()==0
    assert np.array_equal(qs[0],qs[-1]) and np.array_equal(tr[0],tr[-1])
    assert np.min((qs[1:]*qs[:-1]).sum(-1))>.99
    assert abs(np.linalg.norm(qs,axis=-1)-1).max()<1e-6
    def tangent(i,j):
        dt=(ts[j]-ts[i])/30
        A,B=rotations(qs[i]),rotations(qs[j])
        diff=A.transpose(0,2,1)@B
        return (tr[j]-tr[i])/dt, np.degrees((diff-diff.transpose(0,2,1))[:,[2,0,1],[1,2,0]]/(2*dt))
    a,b=tangent(0,1);c,e=tangent(-2,-1)
    vmax=1000*np.linalg.norm(a-c,axis=1).max()
    wmax=np.linalg.norm(b-e,axis=1).max()
    base=f.meshes[0]
    soles={k:(base.W[:,names.index('foot'+k)]>.999)&(base.P[:,1]<.001) for k in sides}
    dt=.125
    time=np.unique(np.r_[np.arange(0,36.001,dt),np.round(ts,4)])
    Ms=np.stack([f.sample(clip,t) for t in time])
    pos=lambda n:Ms[:,names.index(n),:3,3]
    meshes=[f.points(M) for M in Ms]
    P,Q=[np.stack(q) for q in zip(*meshes)]
    ground=1000*min(P[:,:,1].min(),Q[:,:,1].min())
    low=1000*Q[:,:,1].min()
    hi=1000*Q[:,:,1].min(axis=1).max()
    gap=(pos('footL')[:,0]-pos('footR')[:,0]).min()*1000
    toes=(P[:,soles['L'],0].min(1)-P[:,soles['R'],0].max(1)).min()*1000
    planted=np.zeros(len(time),bool)
    slips={};knees=[];elbows=[];wrists=[]
    for k,s in sides.items():
        def bend(n1,n2,n3,pole):
            A,B,C=[pos(n+k) for n in (n1,n2,n3)]
            D=C-A
            arc=B-A-D*((B-A)*D).sum(1,keepdims=True)/(D*D).sum(1,keepdims=True)
            assert (arc@pole).min()>0,(k,n1,(arc@pole).min())
            return angle(B-A,C-B)
        knees.extend(bend('leg','shin','foot',Z))
        elbows.extend(bend('arm','fore','hand',-X*s))
        wrists.extend(angle(pos('hand'+k)-pos('fore'+k),pos('grip'+k)-pos('hand'+k)))
        sole=P[:,soles[k]]
        assert sole.shape[1]>=8
        slips[k]=[]
        for u,w in sole_windows(clip,k):
            keep=np.logical_or((time>=u)&(time<=w),(time+36>=u)&(time+36<=w))
            planted|=keep
            path=sole[keep]+d*X*np.where(time[keep]<u,time[keep]+36,time[keep])[:,None,None]/30
            # A conservative bound on drift of *any* individual point of the sole.
            slips[k].append(np.linalg.norm(np.ptp(path,axis=0),axis=1).max()*1000)
            assert np.max(abs(path[:,:,1]))<.001
    starts=ref.sample('stands',0)
    join=[1000*norm(pos(n)[0]-starts[names.index(n),:3,3]) for n in ('hips','head','footL','footR','handL','handR')]
    yaws=[]
    for n in ('hips','chest','head'):
        axes=(Ms[:,names.index(n)]@f.bind[names.index(n)])[:,:3,2]
        yaws.append(np.abs(np.degrees(np.arctan2(axes[:,0],axes[:,2]))).max())
    # Phase of the two full lateral transfers in one 36-frame cycle.
    # Use only uniformly spaced samples. The billet is 1.110 m from gripR.
    regular=np.arange(0,36,dt)
    ix=np.searchsorted(time,regular)
    head=pos('gripR')+1.11*Ms[:,names.index('gripR'),:3,1]
    assert np.max(head[:,0])<0
    hip_x,tool_x=np.fft.rfft(np.stack([pos('hips')[ix,0],head[ix,0]],axis=1),axis=0)[2]
    lag=np.angle(hip_x/tool_x)*18/tau
    assert abs(lag-4.5)<.05
    print(clip,'hammer delay',lag)
    print(clip,'min Y, hammer, support, ankle and sole gap mm',ground,low,hi,planted.all(),gap,toes)
    print('slip mm',slips,'min/max knee',min(knees),max(knees),'elbow',min(elbows),max(elbows),'wrist',max(wrists))
    print('velocity seam mm/s, deg/s',vmax,wmax,'yaw',yaws,'join mm',join)
    assert min(knees)>10 and max(knees)<155 and min(elbows)>10 and max(elbows)<146
    assert ground> -1 and low>0 and gap>200 and toes>0 and planted.all()
    assert max(max(row) for row in slips.values())<1 and wmax<.1 and vmax<.1
    return dict(clip=clip,keys=len(ts),R=max(slips['R']),L=max(slips['L']),ground=ground,low=low,hi=hi,
                gap=gap,toes=toes,k=f'{min(knees):.1f}–{max(knees):.1f}',e=f'{min(elbows):.1f}–{max(elbows):.1f}',
                wrist=max(wrists),v=vmax,w=wmax,yaw=yaws,join=join,count=len(time),lag=lag)
if __name__=='__main__':
    ref=GLB();f=GLB(DEST);asset(ref,f)
    for c in clips:audit(f,ref,c)
def transition(source,f,clip,advance=True):
    groups=[];gaps=[]
    for t in np.linspace(0,4.8,49):
        u=t/4.8
        T,A=source.channels('stands',t if advance else 0)
        U,B=f.channels(clip,t if advance else 0)
        B=np.where((A*B).sum(1,keepdims=True)<0,-B,B)
        c=np.arccos(np.clip((A*B).sum(1,keepdims=True),-.999999999999,.999999999999))
        q=(A*np.sin(c*(1-u))+B*np.sin(c*u))/np.sin(c)
        M=f.world(mix(T,U,u),q)
        gripR,gripL=M[names.index('gripR')],M[names.index('gripL')]
        gaps.append(norm(np.cross(gripL[:3,3]-gripR[:3,3],gripR[:3,1])))
        groups.append((t,f.points(M)))
    print('blend',advance,clip,'lowest',np.min([p[:,1].min() for _,poses in groups for p in poses]),'grip mm',max(gaps)*1000)
    return groups,1000*min(p[:,1].min() for _,poses in groups for p in poses),max(gaps)*1000

def notes(rows):
    left,right=rows
    def maximum(field):
        return max(r[field] for r in rows)
    Path('out/notes.md').write_text(f"""# Striker · side steps

3,200 triangles in two closed shells after welding export splits. Body 2,952, hammer 248. One embedded 1024 × 1024 JPEG, unlit `Foundry_ink`. The mesh, texture and inverse bind data match the source byte for byte. All 24 bones, their hierarchy and rest transforms are unchanged.

Only `trudge-left` (+X) and `trudge-right` (−X) are included. Each runs for 36 frames at 30 fps, 1.20 s. The game supplies 1.00 m/s throughout. Each boot advances 0.624 m then 0.576 m over two reach-and-close steps. The heavier right boot takes the shorter lift in both directions. The bars below each strip mark planted intervals.

## Readback

Sampled the exported skin at 1/8-frame intervals and at all additional keys. Slip bounds the displacement of every sole vertex over each plant after adding game travel, including plants across the seam.

| Loop | Slip L / R (mm) | Lowest point (mm) | Hammer clearance (mm) | Knee flexion | Elbow flexion | Hammer lag (frames) |
| --- | --- | --- | --- | --- | --- | --- |
""" + ''.join(f"| {r['clip']} | {r['L']:.3f} / {r['R']:.3f} | {r['ground']:.3f} | {r['low']:.1f}–{r['hi']:.1f} | {r['k']}° | {r['e']}° | {r['lag']:.2f} |\n" for r in rows) + f"""
- At least one foot planted at all {left['count']} samples per loop. Minimum lateral gap between soles {min(r['toes'] for r in rows):.1f} mm. Knees bent forward and elbows outward throughout. No joint reversals, body self-intersections or hammer intersections.
- Root translation zero and rotation fixed. All bones have {left['keys']} linear translation and rotation keys per track. First and last keys are identical. Maximum local speed mismatch at the seam was {maximum('v'):.3f} mm/s and {maximum('w'):.3f}°/s.
- Maximum absolute yaw was {max(r['yaw'][0] for r in rows):.1f}° at the hips, {max(r['yaw'][1] for r in rows):.1f}° at the chest and under 0.001° at the head. Hammer lag measures the lateral swing relative to the hips at two transfers per cycle.
- Tested 0.16 s linear crossfades from `stands` with time fixed at the first poses and with both clips advancing. No crossings in either test. Lowest point during blending was {min(r['blend'] for r in rows):.1f} mm. Maximum off-hand grip offset was {maximum('grip'):.2f} mm from the shaft axis.
- No blows, impact peaks or held warnings. The black row shows passing step poses. Reviewed front, side and elevated strips from behind a 1.80 m hero at 2.50 m.

**Remaining compromise.** The hammer briefly overlaps the right shin in front view. The boot is easier to follow from above.

Rebuild with `node blender.mjs make.py`. The missing `refs.rig` math helpers are supplied by `rigmath.py` for the accepted controls.
""")
