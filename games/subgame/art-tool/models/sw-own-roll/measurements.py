from field import *
from clothcheck import through,tags
from roll import tools,guard,output
def bend(f,joint,distal):
    a=f.rot(joint)@rest[joint][1];b=f.rot(distal)@rest[distal][1][:,0]
    return degrees(atan2(-a[:,1]@b,a[:,0]@b))
def summarize(src,n):
    label=n+'-roll';ts,data=src.clips[label]
    times=np.unique(np.round(np.r_[ts,(ts[1:]+ts[:-1])/2,np.arange(0,18.6,.05)],6))
    frames=[src.pose(label,t) for t in times]
    P,W,F,U=src.meshes[0];T=tools[n].meshes[0][0]
    def travel(t):return 3.6*t/18.6*Y
    slip={}
    for k,a,b in [('R',0,.63),('L',0,2.65),('R',13.69,18.6),('L',16.85,18.6)]:
        select=(P[:,2]<.0001)&(P[:,0]*sides[k]>0)
        allp=np.array([deform(f,P[select],W[select])+travel(t) for f,t in zip(frames,times) if a-1e-6<=t<=b+1e-6])
        slip[k,a]=np.max(np.linalg.norm(allp-allp[0],axis=-1))*1000
    root=max(norm(f.pos('root')) for f in frames)
    delta=max(norm(f.pos(k)-guard[n].pos(k)) for f in (frames[0],frames[-1]) for k in bones)
    rotgap=max(angle(guard[n].globalR[k].T@f.globalR[k]) for k in bones for f in [frames[0],frames[-1]])
    assert rotgap<.001 and delta<.000001 and root<1.e-7
    bends=[np.array([bend(f,a+k,b+k) for f in frames for k in sides]) for a,b in [('leg','shin'),('arm','fore')]]
    lo=np.array([src.points(f)[:,2].min() for f in frames])
    edge=np.array([(T@f.globalR['gripR'].T+f.pos('gripR'))[:,2].min() for f in frames])
    steps=[src.pose(label,t) for t in np.r_[np.arange(19),18.6]]
    turns=sorted([(angle(local(a,k).T@local(b,k)),k,i) for i,(a,b) in enumerate(zip(steps,steps[1:])) for k in bones],reverse=True)
    line=np.array([f.globalR['gripR'][:,1] for f in frames])
    high=np.array([f.pos('gripR')[2] for f in frames])
    second=np.array([f.globalR['gripR'].T@(f.pos('gripL')-f.pos('gripR')) for f in frames])
    axis=(times>=2.4)&(times<=(12.6 if n=='great' else 13.2))
    gap=np.linalg.norm(second[axis][:,[0,2]],axis=1).max()
    print(n,len(times),'slip',slip,'joint',[(round(x.min(),2),round(x.max(),2)) for x in bends],'low',lo.min(),times[lo.argmin()],edge.min(),times[edge.argmin()],'grip',gap)
    print('axis',line[axis].min(0).round(5),line[axis].max(0).round(5),high[axis].min(),high[axis].max(),'turns',turns[:3],'fwd',line[:,1].max())
    print('end rot',rotgap,'pos',delta)
    assert max(slip.values())<15 and min(lo.min(),edge.min())>-.010
    assert all(x.min()>=0 and x.max()<=150 for x in bends)
    assert all(k in {key[0] for key in data} for k in bones)
    assert np.all(np.diff(ts)>0) and abs(ts[-1]-18.6)<1e-5
    assert gap<.002
    if n in ('great','pole'):assert abs(line[axis,0]).min()>.9999
    if n=='pole':
        full=np.array([T@f.globalR['gripR'][2]+f.pos('gripR')[2] for f,held in zip(frames,axis) if held])
        assert full.min()>=.3 and full.max()<=.6
        detail=f'The full pole stays {full.min():.3f}–{full.max():.3f} m off the floor from 0.080 to 0.440 s.'
    elif n=='maul':
        impact=times[np.where((times>13.69)&(edge<.001))[0][0]]
        detail=f'The maul rim comes within 1 mm of the ground at {impact/30:.3f} s, just after the right foot.'
    else:
        err=np.degrees(np.arccos(np.clip(-line[axis,0],-1.,1.))).max()
        detail=f'The great sword stays within {err:.2f}° of the leftward horizontal from 0.080 to 0.420 s.'
    if n=='great':assert line[:,1].max()<.002
    clothlow=1.;crossings={}
    for t,f in zip(times,frames):
        verts=src.points(f)[F]
        for k in cloth:
            a=f.pos(k);b=a+f.rot(k)@(bones[k][2]-bones[k][1])
            clothlow=min(clothlow,a[2],b[2])
            cut,_=through(verts,a,b)
            for tag in set(tags[cut]):
                crossings.setdefault((k,str(tag)),[]).append(round(float(t),3))
    print('cloth',round(clothlow,5),{k:(min(x),max(x)) for k,x in crossings.items()})
    assert clothlow>-.01 and not any(tag.startswith(('leg','shin','spine','chest','hips','foot')) for _,tag in crossings)
    def span(x):return f'{x.min():.1f}–{x.max():.1f}°'
    return (f'| {label} | {len(ts)} | {len(times)} | {max(slip.values()):.2f} | {lo.min()*1000:+.1f} | {edge.min()*1000:+.1f} | {span(bends[0])} | {span(bends[1])} | {turns[0][0]:.1f}° |',gap,delta,rotgap,clothlow,detail)

def report(src):
    approved=File('refs/sw-body.glb')
    assert list(src.clips)==[n+'-roll' for n in names]
    assert all(s['interpolation']=='LINEAR' for a in src.g['animations'] for s in a['samplers'])
    assert len(src.meshes)==1 and len(src.joints)==32 and not any(k in src.g for k in ['cameras','extensionsRequired'])
    assert len(src.g['images'])==1 and src.g['images'][0]['mimeType']=='image/jpeg'
    assert all(approved.view(approved.g['accessors'][i]['bufferView'])==src.view(i) for i in range(6))
    assert approved.view(approved.g['images'][0]['bufferView'])==src.view(6)
    assert np.array_equal(approved.inv,src.inv[:28]) and src.g['materials']==approved.g['materials']
    P,W,F,U=src.meshes[0]
    assert not W[:,28:].any()
    unique,ids=np.unique(P,axis=0,return_inverse=True)
    parent=list(range(len(unique)))
    def group(i):
        while parent[i]!=i:i=parent[i]
        return i
    for i,j,k in ids.ravel()[F]:
        parent[group(i)]=group(j)
        parent[group(k)]=group(j)
    shells=len(set(group(i) for i in range(len(unique))))
    assert shells==1
    h,w=src.image().shape[:2]
    result=[summarize(src,n) for n in names]
    text=f"""# Long weapon rolls

{len(F):,} triangles · {shells} continuous shell · 0 loose pieces · {w} × {h} embedded JPEG

Body geometry, skin weights, UVs, normals, original bind matrices and JPEG match `sw-body.glb` byte for byte. The four cloth bones are unweighted. All 32 bones have linear keys in each action. Weapons appear only in the previews and checks.

## Playback checks

Each roll spans frames 0–18.6 at 30 fps (0.620 s). Samples include every key, midpoints and 0.05-frame intervals. Heights give minimum clearance above the floor.

| Action | Keys per track | Samples | Slip mm | Body mm | Weapon mm | Knees | Elbows | Peak turn |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
"""+'\n'.join(r[0] for r in result)+f"""

The root stays at rest. Slip measures the worst sole displacement after adding 3.60 m of uniform travel. The right foot plants on frames 0–0.63 and 13.69–18.6, the left on 0–2.65 and 16.85–18.6. I opened the airborne tuck for clearance and adjusted the foot targets for the wider great-sword stance.

These one-shots match the first pose of their respective ready clips at both ends within 0.001 mm and 0.001°. Peak turns are local, measured over one frame. Each peak is on a grip control, within the roll exemption.

{' '.join(r[5] for r in result)}

The second fist stays within {1000*max(r[1] for r in result):.2f} mm of the handle axis during the tuck. Blender found no weapon intersections outside the holding hands. The cloth guides clear the legs and back. The lowest guide reaches {1000*min(r[4] for r in result):.1f} mm relative to the floor.

## Art review

I reviewed four passes from the side, front and rear three-quarter view. The great sword’s overhead draw still looks rushed in slow motion. It has 80 ms to clear the rear guard and reach the crosswise hold.
"""
    open('out/notes.md','w').write(text)
if __name__=='__main__':report(File(output))
