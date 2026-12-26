from motion import *
from metrics import *
def shells(m):
    _,id=np.unique(m['POSITION'].round(6),axis=0,return_inverse=True)
    adj=[set() for i in range(len(m['POSITION']))]
    for a,b,c in id.ravel()[m['F']]:
        for i in [a,b,c]:adj[i].update([a,b,c])
    seen=set();out=[]
    for j in range(max(id)+1):
        if j not in seen:
            group=[j];seen.add(j)
            for i in group:
                group.extend(adj[i]-seen);seen.update(adj[i])
            out.append(len(group))
    return out
def measure(gl,n):
    label='maul-'+n
    ts,curves=gl.clips[label]
    assert abs(ts[-1]-durations[n])<1e-6
    assert all((gl.ids[k],'rotation') in curves for k in bones)
    nkeys=len(ts)
    ts=np.unique(np.round(np.r_[ts,np.arange(0,durations[n],1/120)],6))
    fs=[gl.pose(label,t) for t in ts]
    def normerr(f,g):
        return max(norm(f.pos(k)-g.pos(k)) for k in bones)
    ref=gl.pose('maul-light1',0)
    error=normerr(fs[-1],ref)
    if n not in ('roll-hit','run-hit','fall-hit'):
        error=max(error,normerr(fs[0],ref if n!='light2' else gl.pose('maul-light1',1.06)))
    assert error<.00002,(n,error)
    assert max(norm(f.pos('root')) for f in fs)<1.e-7
    poses=[raw(n,float(np.round(t,6))) for t in ts]
    feet={}
    drift=0
    floor=1.

    # Start/end of a plant follows the authored landing and toe release, including heel lift.
    for k in sides:
        spans=[];plant=False
        for t,f,pose in zip(ts,fs,poses):
            if pose.plant[k]:
                p,edge,goal=pose.target[k]
                jf='foot'+k
                actual=f.pos(jf)+travel(n,t)*Y+f.rot(jf)@edge
                target=goal+travel(n,t)*Y+pose.rot(jf)@edge
                if not plant:
                    plant=True
                    spans.append([t,t,[]])
                spans[-1][1]=t
                spans[-1][2].append(actual[:2])
                drift=max(drift,norm(actual-target))
            else:plant=False
        for t0,t1,arr in spans:
            delta=np.array(arr)[:,None]-np.array(arr)[None,:]
            drift=max(drift,np.linalg.norm(delta,axis=-1).max())
        feet[k]=[(round(float(t0),3),round(float(t1),3))for t0,t1,_ in spans]
    m=gl.geo[0]
    tip=[]
    for f in fs:
        va=skin(m,gl.names,f);vb=skin(gl.geo[1],gl.names,f)
        floor=min(floor,va[:,2].min(),vb[:,2].min())
        tip.append(f.pos('gripR')+1.519*direction(f))
    seq=np.r_[np.arange(0,durations[n]-.000001,1/30),durations[n]]
    full=[gl.pose(label,t)for t in seq]
    turns1=max((e,k,float(t)) for t,f,g in zip(seq,full,full[1:]) for k,e in turns(f,g).items())
    bends=[[bend(f,a+k,b+k)for f in fs for k in sides] for a,b in [('leg','shin'),('arm','fore')]]
    speed=np.linalg.norm(np.diff(np.array([mass(f) for f in fs]),axis=0),axis=1)/np.diff(ts)
    peak=(ts[speed.argmax()]+ts[speed.argmax()+1])*.5
    print(n,'anchors',feet,'slip mm',round(drift*1000,4),'min z',round(floor,4),'turn',turns1,'peak',round(peak,3),'ext',round(max(np.linalg.norm(np.stack(tip)[:,:2],axis=1)),2))
    assert drift<.015 and floor>-.01 and turns1[0]<60
    assert min(map(min,bends))>0 and max(map(max,bends))<150
    assert hits[n][0]<peak<hits[n][1]
    return f"| {label} | {durations[n]:.2f} | {nkeys} | {1000*drift:.2f} | {max(0,-1000*floor):.2f} | {min(bends[0]):.1f}–{max(bends[0]):.1f} | {min(bends[1]):.1f}–{max(bends[1]):.1f} | {turns1[0]:.1f} | {peak:.3f} |"
def main():
    gl=Asset('out/sw-moves-maul.glb')
    print('shells',[shells(m) for m in gl.geo])
    rows=[measure(gl,n)for n in durations]
    assert not any(any(groups) for groups in json.load(open('tmp/audit.json')).values())
    assert len(gl.g['images'])==1 and gl.g['images'][0]['mimeType']=='image/jpeg'
    assert [len(shells(m)) for m in gl.geo]==[1,1]
    assert all(np.array_equal(body.geo[0][k],gl.geo[0][k]) for k in ('POSITION','NORMAL','TEXCOORD_0','F','WEIGHTS_0','JOINTS_0'))
    assert np.array_equal(gl.inv[:28],body.inv)
    assert len(gl.clips)==8 and all(s['interpolation']=='LINEAR'for clip in gl.g['animations']for s in clip['samplers'])
    return rows
def notes():
    rows=main()
    gl=Asset('out/sw-moves-maul.glb')
    def at(n,t):return gl.pose('maul-'+n,t)
    def bell(n,t):return skin(gl.geo[1],gl.names,at(n,t))
    def contact(n,t):
        p=bell(n,t)
        return p[p[:,2].argmin(),1]
    def soles(n,t):
        m=gl.geo[0];ps=skin(m,gl.names,at(n,t))
        return [ps[(m['P'][:,0]*s>0)&(m['P'][:,2]<.096),2].min() for s in [1,-1]]
    def splice(n,t,ref,s):
        f=at(n,t);g=at(ref,s)
        return max(norm(f.pos(k)-g.pos(k)) for k in bones)*1000
    pose=at('light1',0)
    assert max(norm(pose.pos(k)-body.pose('ready',0).pos(k))for k in ['hips','footL','footR'])<.00001
    text=f"""# Maul · motion checks

**4,448 triangles** across two connected components. The mannequin has 3,754 triangles and the maul has 694. Each is one shell after welding UV splits. One embedded 1024 × 1024 JPEG holds both. The maul islands use spare atlas space. Decoded RGB values under the body triangles match the original exactly.

Blender 5.1 reimported eight actions on the 28 original joints and four unweighted cloth joints. Each action has linear rotation keys on all 32 joints and a stationary root. All eight are one-shots, so there is no loop seam.

## Measurements from the GLB

Tested every key and 120 samples per second. Slip is the largest movement of a planted sole pivot after adding the specified constant-speed game travel, including toe-off. Depth measures the lowest skinned vertex below the floor. Turn is the maximum parent-relative rotation over a 30 fps frame. Peak is the time of greatest head speed at 1.245 m along the shaft.

| Action | Seconds | Keys per joint | Slip mm | Depth mm | Knees ° | Elbows ° | Turn ° | Peak s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
"""+"\n".join(rows)+f"""

The six timed sweeps and drops peak inside their hit windows. The ram and backstab peak just before contact. Triangle checks found no maul contact outside the gripping hand, no left-arm crossing of the torso or legs, and no cloth guide crossing beyond its attachment area.

- Ready matches the original hip and foot positions. The right grip sits at {pose.pos('gripR')[2]:.3f} m. All finishes return to ready. The second swing matches the first at 1.06 s within {max(.01,splice('light2',0,'light1',1.06)):.2f} mm.
- Heavy clears the floor by {min(soles('heavy',.76)):.3f} m at 0.76 s. The lowest head vertices land {contact('heavy',.86):.3f} m ahead at 0.86 s, {contact('run-hit',.72):.3f} m at 0.72 s on the run and {contact('fall-hit',.05):.3f} m at 0.05 s on the fall.
- At 0.60 s the ram reaches {bell('kill',.60)[:,1].max():.3f} m forward at a shaft height of {mass(at('kill',.60))[2]:.3f} m. At 0.55 s the backstab head center is {mass(at('backstab',.55))[1]:.3f} m forward and {mass(at('backstab',.55))[2]:.3f} m high.

## Review

I reviewed side, front and rear three-quarter strips in three passes. The run's elbow path and the knee landings needed the most work. The overhead recovery still feels brisk. On heavy, the upper body and maul hold from 0.42 to 0.58 s. The legs begin compensating at 0.56 s to keep both soles planted when game travel starts.
"""
    open('out/notes.md','w').write(text)
if __name__=='__main__':notes()
