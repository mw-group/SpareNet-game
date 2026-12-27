"""Release tests in game space. No Blender data or authoring transforms used."""
from check import File,DEST,SOURCE,order,contacts,np,durations,Y,v,unit,length
from PIL import Image
import io
def shells(src):
    ids={}
    links=[]
    for k in np.round(np.column_stack((src.P,src.W)),5):
        links.append(ids.setdefault(tuple(k),len(ids)))
    parents=list(range(len(ids)))
    def root(i):
        while parents[i]!=i:
            parents[i]=parents[parents[i]]
            i=parents[i]
        return i
    for a,b,c in np.array(links)[src.T]:
        for e in (a,b):parents[root(e)]=root(c)
    return len(set(root(i) for i in range(len(ids))))
def travel(act,t):
    return 4.6*np.clip((t-31.5)/27,0,1) if act=='sweep' else 0.
def test(src,reference):
    g=src.g;ref=reference.g
    for k in ref.keys()-{'animations','buffers','bufferViews','accessors'}:assert g[k]==ref[k],k
    assert len(g['animations'])==9 and list(src.anim)==list(durations)
    assert g['accessors'][:13]==ref['accessors'][:13] and g['bufferViews'][:14]==ref['bufferViews'][:14]
    assert src.buf[:477932]==reference.buf[:477932]
    atlas=Image.open(io.BytesIO(src.jpg))
    assert atlas.size==(1024,1024) and atlas.format=='JPEG'
    for a in g['animations']:
        name=a['name'];n=durations[name]
        assert {(ch['target']['node'],ch['target']['path']) for ch in a['channels']}=={(i,path) for i in src.ids for path in ('translation','rotation','scale')}
        for samp in a['samplers']:
            t=src.read(samp['input']).ravel()*30
            assert np.min(np.diff(t))>0 and abs(t[-1]-n)<1.e-4 and np.max(np.diff(t))<1.00001
            assert np.allclose(np.min(abs(t[:,None]-np.arange(n+1)),axis=0),0,atol=1.e-5)
            assert np.isfinite(src.read(samp['output'])).all() and samp['interpolation']=='LINEAR'
        times,p,q,s=src.anim[name]
        assert np.max(abs(np.linalg.norm(q,axis=2)-1))<1.e-6 and np.min(s)>0
        assert np.all(np.sum(q[1:]*q[:-1],axis=2)>0)
        assert np.max(abs(p[:,0]))==0 and np.max(abs(np.diff(q[:,0],axis=0)))==0
    rows=[];low=slip=contact=ground=num=seam=slope=extension=plane=0
    verts={}
    sole=[np.where((src.W[:,order.index('foot'+k)]>.99)&(src.P[:,2]<.0001))[0] for k in 'LR']
    bottom=(src.W[:,order.index('board')]>.99)&(src.P[:,2]<.001)
    breast=np.linalg.norm(src.P-v(0,-.239,1.979),axis=1).argmin()
    for name,n in durations.items():
        ts=np.union1d(np.arange(0,n+.001,.125),np.round(src.anim[name][0],4))
        feet=[];bends=[];planes=[];minimum=0;hits=0;track=[];chest=[]
        for t in ts:
            d=src.player(name,t);p=src.skin(d);num+=1
            q,r=d['board']
            track.append(q-travel(name,t)*Y+r@v(.933 if name=='nudge' else 0,-.07 if name=='sweep' else 0,-.237))
            chest.append(p[breast])
            if t in (0,1,n-1,n):verts[name,t]=p
            minimum=min(minimum,float(p[:,2].min()))
            feet.append(p[sole]-travel(name,t)*Y)
            if ((name=='sweep' and (t<=3 or t>=18.6)) or
                 (name=='nudge' and (t<=3 or t>=44)) or
                 (name=='die' and t<=34) or name not in ('sweep','nudge','die')):
                ground=max(ground,np.abs(p[bottom,2]).max())
            prev=[]
            for k in 'LR':
                a,m=d['arm'+k];b,M=d['fore'+k];c=d['pole'][0]
                extension=max(extension,length(m[:,0])-1)
                u,w=unit(a-b),unit(c-b)
                bends.append(np.degrees(np.arccos(np.clip(u@w,-1,1))))
                prev.append(unit(np.cross(u,w)))
            planes.append(prev)
            pairs=contacts(src,p)
            if len(pairs):
                if not hits:print('first crossing',name,t,pairs[:3])
                hits+=len(pairs)
        contact+=hits
        b=np.array(planes)
        maxPlane=np.degrees(np.arccos(np.clip((b[1:]*b[:-1]).sum(2),-1,1))).max()
        plane=max(plane,maxPlane)
        assert maxPlane<45 and min(bends)>45 and max(bends)<178
        feet=np.array(feet)
        def skids(limit):
            out=0.
            for shoe in feet.transpose(1,0,2,3):
                on=shoe[:,:,2].min(axis=1)<=limit
                for part in np.split(np.arange(len(ts)),np.where(np.diff(on))[0]+1):
                    if on[part[0]]:
                        out=max(out,np.max(np.linalg.norm(np.ptp(shoe[part,:,:2],axis=0),axis=1)))
            return out
        planted=skids(.0001)
        near=skids(.010)
        low=min(low,minimum);slip=max(near,slip)
        print(name,len(ts),'floor',minimum,'slip',near,'hits',hits,'max plane change',maxPlane,flush=True)
        rows.append('| %s | %.2f | %.2f | %.2f | %.2f | %.1f–%.1f | %d |'%(name,n/30,max(0.,-minimum)*1000,planted*1000,near*1000,min(bends),max(bends),hits))
        if name in ('sweep','nudge'):
            pts=np.array(track)
            vel=np.diff(pts,axis=0)/np.diff(ts[:,None],axis=0)*30
            middle=(ts[:-1]+ts[1:])/60
            mag=np.linalg.norm(vel,axis=1)
            if name=='sweep':
                forward=-vel[:,1]
                idx=(middle>1.05)&(middle<1.95)
                thrust=forward[idx].mean()
                distance=pts[np.where(ts==31.5)[0][0],1]-pts[np.where(ts==58.5)[0][0],1]
                assert np.allclose(forward[idx],4.6/.9,atol=.001) and np.max(forward[~idx])<thrust
                fast=middle[mag.argmax()];fastv=mag.max()
                offset=max(abs(src.player(name,t)['board'][0][1]+1.1) for t in ts[(ts>=31.5)&(ts<=58.5)])
                assert offset<1.e-5
            else:
                edge=mag.max();strike=middle[mag.argmax()]
                width=src.player(name,24.6)['board'][0][0]-src.player(name,21)['board'][0][0]
                assert .70<strike<.82 and abs(width-1.5)<.001
        if name=='killed':
            heights=np.array(chest)[(ts>=18)&(ts<=31.5),2]
            h0,hmin,hmax=heights[0],heights.min(),heights.max()
    rest=reference.skin(reference.player('waits',0))
    for name,n in durations.items():
        for t in [0,n]:
            if name in ('die','open','killed') and t==n:continue
            prior={'killed':('open',66),'rise':('killed',48)}.get(name) if t==0 else None
            anchor=verts[prior] if prior else rest
            seam=max(seam,np.linalg.norm(verts[name,t]-anchor,axis=1).max())
            v0=verts[name,t+1]-verts[name,t] if not t else verts[name,t]-verts[name,t-1]
            if prior:v0-=verts[prior]-verts[prior[0],prior[1]-1]
            slope=max(slope,np.linalg.norm(v0,axis=1).max()*30)
    print('samples',num,'seams',seam,slope,'ground',ground,'contacts',contact,'arm stretch',extension,'shells',shells(src))
    assert low>-.015 and slip<.020 and ground<.002 and seam<1e-5 and slope<.001 and contact==0
    notes=f"""# The Sweeper

Nine new clips, 30 fps, linear keys on all 21 bones. The {len(src.T):,} triangles, {shells(src)} loose shells after welding UV and wrist splits (5 body and 2 tool shells before joining the shared wrist), single 1024 × 1024 JPEG, weights, joint tree, rest pose and inverse binds match the source. The original binary data before the animation tracks is byte-identical. No old clips are included.

## Playback checks

I skinned the exported GLB at {num:,} samples, every eighth frame plus the remaining key times. Distances below are in mm. Slip is the upper bound on horizontal drift of each sole vertex per plant, including the game's forward travel. The second slip column includes shoes within 10 mm of the ground.

| Clip | Seconds | Below floor | Slip | Slip ≤10 mm high | Elbow angle | Triangle crossings |
|---|---:|---:|---:|---:|---:|---:|
{chr(10).join(rows)}

Root translation stays zero. Maximum grounded board error is {ground*1000:.2f} mm. Elbow planes turn at most {plane:.1f}° between checks, with no reversal or limb crossing the trunk. The five returning clips close at waits. The open → killed → rise chain also meets at rest. Maximum seam errors are {seam*1000:.4f} mm in position and {slope*1000:.4f} mm/s in speed.

## Contact

- **sweep** travels {distance:.3f} m in four plants. The front face peaks at {thrust:.3f} m/s **forward** throughout 1.05–1.95 s, held 1.100 m ahead of the root. Its fastest motion in any direction is the downward knock at {fast:.3f} s ({fastv:.2f} m/s).
- **nudge** moves {width:.3f} m across the front during HIT. The leading end peaks at {edge:.2f} m/s at {strike:.3f} s.
- **killed** receives the thrust at {h0:.3f} m. The center of the breast stays between {hmin:.3f} and {hmax:.3f} m until withdrawal. The sword belongs to the other actor.

## Art review

Four Blender passes. I checked 12 evenly spaced views per motion from the front, side and above the hero, plus black silhouettes at 6 m. The least convincing detail is the last fold. The bell's top ring belongs to the collar, so the bell rolls against the hem while still tethered. The sleeves settle over the handle and the face-up board lies ahead. Arm reach stretches by up to {extension*100:.1f}% at the widest pull.

Build with `node blender.mjs make.py`, then `python3 -B deliver.py` for checks, film strips and the sheet.
"""
    with open('out/notes.md','w') as f:f.write(notes)
if __name__=='__main__':test(File(DEST),File(SOURCE))
