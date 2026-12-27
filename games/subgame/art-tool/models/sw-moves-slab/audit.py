"""Numeric playback of the binary, including samples between linear keys."""
from motions import *
from pathlib import Path

def shell_count(mesh):
    _,ids=np.unique(mesh['P'],axis=0,return_inverse=True)
    conn=[set() for i in range(ids.max()+1)]
    for a,b,c in ids[mesh['F']]:
        conn[a].update((b,c));conn[b].update((a,c));conn[c].update((a,b))
    todo=set(range(len(conn)));sizes=[]
    while todo:
        queue=[todo.pop()]
        for i in queue:
            queue.extend(todo & conn[i]);todo-=conn[i]
        sizes.append(len(queue))
    return sizes

def turn(f,h,local):
    # Inverse bind matrices have small scale errors. Cancel the common bind
    # using the relative rotations, then recover the angle from sine and cosine.
    a=np.array([f.rot(k) for k in bones])
    b=np.array([h.rot(k) for k in bones])
    if local:
        idx=[list(bones).index(p or 'root') for p,_,_ in bones.values()]
        a=a[idx].transpose(0,2,1)@a;b=b[idx].transpose(0,2,1)@b
    m=a.transpose(0,2,1)@b
    sine=np.linalg.norm(m-m.transpose(0,2,1),axis=(1,2))/sqrt(2)
    return np.degrees(np.arctan2(sine,m.trace(axis1=1,axis2=2)-1)).max()

def drift(fs,ts,n):
    # Contact in horizontal world coordinates. After heel lift only the ball
    # of the foot remains a contact. Neither falling nor rising carries a STEP.
    ranges={
       'slab-down':[(0,1.25,'L',False),(0,1.625,'R',False),(1.625,3,'R',True),(8.5,9,'LR',False)],
       'slab-up':[(0,.375,'LR',False),(5.5,7,'R',True),(7,9,'R',False),(7,8,'L',True),(8,9,'L',False)],
       'slab-lie':[(0,90,'LR',False)],
       'slab-hit':[(0,1,'LR',False),(9.75,10.5,'LR',False)]}
    slip=0.
    for a,b,keys,rolling in ranges[n]:
        for k in keys:
            foot='foot'+k
            for p in ([v(0,.188,-.08)] if rolling else [v(0,.188,-.08),v(0,-.058,-.08),O]):
                pos=np.array([(f.pos(foot)+f.rot(foot)@p)[:2] for t,f in zip(ts,fs) if a<=t<=b])
                slip=max(slip,np.linalg.norm(pos-pos[0],axis=1).max())
    return slip*1000

def check(gl,collisions=None):
    assert gl.jpg==body.jpg and len(gl.meshes)==1
    for k in man:
        if k!='homo':assert np.array_equal(man[k],gl.meshes[0][k])
    assert all(np.array_equal(gl.bind[gl.ids[k]],body.bind[body.ids[k]]) for k in bones)
    assert list(gl.clips)==list(clips)
    assert all(s['interpolation']=='LINEAR' for a in gl.g['animations'] for s in a['samplers'])
    assert all(np.array_equal(gl.arr(i),body.arr(i)) for i in range(7))
    rows=[];heights={};traces={}
    a=gl.pose('slab-lie',0)
    for n,(ts,data) in gl.clips.items():
        dt=.0625 if n!='slab-lie' else .25
        assert ts[-1]==clips[n]
        time=np.arange(0,ts[-1]+.001,dt)
        fs=[gl.pose(n,t) for t in time]
        assert set(bones)=={gl.nodes[i]['name'] for i,p in data}
        assert max(norm(f.pos('root')) for f in fs)<1e-6
        assert max(norm(f.rot('root')-I) for f in fs)<1e-5
        low=np.min([[points(m,f)[:,2].min() for m in [man,sword,stone]] for f in fs],0)
        bendvals=[np.array([bend(f,u+k,b+k) for f in fs for k in sides]) for u,b in [('leg','shin'),('arm','fore')]]
        step=int(1/dt)
        peak,world=[max(turn(f,h,mode) for f,h in zip(fs,fs[step:])) for mode in [True,False]]
        targets={'slab-down':(guard,a),'slab-up':(a,guard)}.get(n,[a,a])
        ends=list(zip([fs[0],fs[-1]],targets))
        err=max(positionerr(f,g) for f,g in ends)
        ang=max(turn(f,g,True) for f,g in ends)
        slip=drift(fs,time,n)
        levels=np.array([points(stone,f)[:,2].max() for f in fs])
        heights[n]=levels.min()*1000,levels.max()*1000,time[levels.argmin()]/30
        traces[n]=dict(tip=[f.tip().tolist() for f in fs],top=levels.tolist())
        print(n,'floor',low,'angle',peak,world,'slip',slip,'ends',err,ang,'stone',heights[n])
        rows.append(f'| {n} | {ts[-1]/30:.2f} | {len(ts)} | {slip:.2f} | {low[0]*1000:.1f} | {low[1]*1000:.1f} | '+''.join(f'{x.min():.1f}–{x.max():.1f} | ' for x in bendvals)+f'{peak:.1f} / {world:.1f} | {err*1000:.3f} |')
        assert ang<.002 and err<1e-6
        if n=='slab-lie':
            assert all(np.array_equal(d[0],d[-1]) and np.array_equal(d[0],d[1]) and np.array_equal(d[-2],d[-1]) for d in data.values())
            tilt=max(degrees(acos(np.clip(unit(socket(f)[:,2])@Z,-1,1))) for f in fs)
    Path('tmp/traces.json').write_text(json.dumps(traces))
    if collisions is None:return
    contacts=sum(sum(hits.values()) for _,hits,_,_ in collisions)
    cloth=sum(sum(hits.values()) for _,_,hits,_ in collisions)
    pinch=any(hits for _,_,_,hits in collisions)
    lo,hi,_=heights['slab-lie'];bottom,_,when=heights['slab-hit']
    sizes=shell_count(man)
    summary=f"""# Slab motions

One continuous mannequin, {len(man['F']):,} triangles, {len(sizes)} shell after welding UV splits, {sum(sizes):,} unique positions. The 1024 × 1024 base colour JPEG, mesh attributes, weights and inverse binds match the supplied walk file. All 32 joints have linear keys. Root stays at the origin. The stone and sword appear only in the previews. The stone is attached directly to gripL.

## Playback checks at 30 fps

| Clip | Seconds | Keys per track | Slip mm | Body min z mm | Sword min z mm | Knees ° | Elbows ° | Peak °/frame local / world | End error mm |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
"""+'\n'.join(rows)+f"""

Measured from the exported GLB every 1/16 frame and every 1/4 frame for breathing. Slip tracks planted heels and toes, then the toe during foot roll. No game travel. Negative heights are below the floor. Both ends of each transition match guard frame zero or slab-lie frame zero as specified, within 0.002° per joint.

The level slab ranges from {lo:.1f} to {hi:.1f} mm high over one breath, with under {max(tilt,.001):.3f}° tilt. The loop closes with identical poses and zero velocity on both sides. The blow lowers the top by {lo-bottom:.1f} mm at {when:.3f} s. The checks found {contacts} unexpected contacts between the props and mannequin and {cloth} cloth bone crossings.

## Art review

The paving stone covers the head, neck and upper back. The 0.78 m stone leaves more of the legs visible from above than I wanted. Only the supplied sword was tested for clearance."""
    if pinch:summary+=' The skin pinches at the right armpit when the arm closes against the ribs.'
    Path('out/notes.md').write_text(summary+'\n')
if __name__=='__main__':check(File('out/sw-moves-slab.glb'))
