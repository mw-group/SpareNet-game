"""Checks on the finished binary, independent of Blender state."""
from geo import *
from asset import output
from bake import joins,starts,ends,lengths
from pathlib import Path
def sign_angle(u,v,normal):
    a=np.cross(u,v)
    return np.degrees(np.arctan2((a*normal).sum(-1),(u*v).sum(-1)))
def topology(x):
    from collections import Counter
    edges=Counter(tuple(sorted(e)) for t in x.tris for e in zip(t,np.roll(t,1)))
    assert set(edges.values())=={2}
    groups=list(range(len(x.p)))
    def find(i):
        while groups[i]!=i:i=groups[i]
        return i
    for i,j in edges:groups[find(i)]=find(j)
    return len({find(i) for i in range(len(x.p))})
def interleave(src,idx):
    c=src.channels(idx)
    def tracks(i):
        o={}
        for k,a in c.items():
            mid=(a[:-1].astype(float)+a[1:])*.5
            # Midway between unit quaternions slerp equals normalized lerp
            if k[1]=='rotation':mid/=np.linalg.norm(mid,axis=1)[:,None]
            o[k]=mid
        return o
    src.channels=tracks
    try:return src.frames(idx)
    finally:del src.channels
def audit(reports=True,checkmid=True):
    src=File(output);original=File()
    for k in original.g.keys()-{'animations','accessors','bufferViews','buffers'}:assert original.g[k]==src.g[k]
    assert original.g['accessors'][:13]==src.g['accessors'][:13]
    assert original.g['bufferViews'][:14]==src.g['bufferViews'][:14]
    before=src.g['bufferViews'][14]["byteOffset"]
    assert src.buf[:before]==original.buf[:before]
    assert len(src.g['animations'])==len(lengths)
    idle=original.channels();
    pos0={n:C.bones[n][1] for n in src.names}
    rows=[];problems=[];count=0
    shell=[topology(x) for x in (m,s)]
    print('Shells',shell)
    allch={};positions={};speeds={}
    angles={};seams=[]
    for idx,(name,duration) in enumerate(lengths.items()):
        anim=src.g['animations'][idx]
        assert anim['name']==name
        for sampler in anim['samplers']:
            assert sampler['interpolation']=='LINEAR'
            assert np.array_equal(src.get(sampler['input']),np.array(np.arange(duration+1)/30,dtype='f'))
        tracks=allch[name]=src.channels(idx);assert tracks.keys()==idle.keys()
        for (j,path),a in tracks.items():
            assert np.isfinite(a).all() and len(a)==duration+1
            if path=='rotation':
                assert np.allclose(np.linalg.norm(a,axis=1),1)
                assert np.all((a[1:]*a[:-1]).sum(1)>0)
            if path=='scale':assert a.min()>0
            if j==1:assert (a==idle[j,path][0]).all()
            if name in starts:assert np.array_equal(a[0],idle[j,path][0])
            if name in ends:assert np.array_equal(a[-1],idle[j,path][0])
            if name in starts and name in ends:
                r=a.astype(float)
                de=(r[1]-r[0])-(r[-1]-r[-2])
                if path=='rotation':de-=r[0]*(de@r[0])
                seams.append(np.abs(de).max())
        T=src.frames(idx)
        def mat(n):return T[:,src.names.index(n)]
        def pt(n):
            q=mat(n)
            return q[:,:,:3]@pos0[n]+q[:,:,3]
        bends=[[],[]]
        for k in 'LR':
            for h,(a,b,c) in enumerate([('arm','fore','hand'),('leg','shin','foot')]):
                a+=k;b+=k;c+=k
                pole=C.unit(np.cross(pos0[b]-pos0[a],pos0[c]-pos0[b]))
                angle=sign_angle(pt(b)-pt(a),pt(c)-pt(b),mat(a)[:,:,:3]@pole)
                bends[h].extend(angle)
        angles[name]=[[min(b),max(b)] for b in bends]
        assert min(np.ravel(bends))>0 and max(np.ravel(bends))<155
        frames=positions[name]=np.array([skin(m,t) for t in T])
        count+=len(frames)
        V=frames
        if checkmid:
            M=interleave(src,idx)
            V=np.empty((duration*2+1,len(m.p),3));V[::2]=frames;V[1::2]=[skin(m,t) for t in M]
        hits=[]
        for t,P in enumerate(V):
            h=intersections(P)
            if len(h):hits.append((name,t/(2 if checkmid else 1),details(P)))
        problems.extend(hits)
        slip=0
        for k in 'LR':
            ids=(m.weights[:,src.names.index('foot'+k)]>.99)&(np.abs(m.p[:,2])<.02)
            foot=V[:,ids]
            planted=foot[:,:,2].min(1)<=15
            # Include the complete interval when any part of the sole is within 15 mm.
            for start,end in np.flatnonzero(np.diff(np.r_[False,planted,False])).reshape(-1,2):
                load=foot[start:end,:,:2]
                slip=max(slip,np.linalg.norm(load-load[0],axis=2).max())
        minz=V[:,:,2].min()
        speeds[name]=np.linalg.norm(np.diff(frames[:,457:477].mean(1),axis=0),axis=1)*.03
        print(name,len(frames),'min z',round(minz,3),'slip',round(slip,3),'elbows, knees',np.round(angles[name],1).tolist(),'hits',len(hits),hits[:3])
        assert minz>=-15 and slip<20
        a,b=angles[name]
        rows.append(f'| {name} | {duration/30:.2f} | {len(frames)} | {slip:.2f} | {max(0.,-minz):.2f} | {a[0]:.1f}–{a[1]:.1f} | {b[0]:.1f}–{b[1]:.1f} | {len(hits)} |')
    print('Seam',max(seams))
    for x,i,y,j in joins:
        assert all(np.array_equal(a[i],allch[y][k][j]) for k,a in allch[x].items())
    R=positions['die'][-1,437:477,2].min()
    k=positions['killed'][:,88]
    ds=np.diff(k[:,1])*.03
    peak=ds.argmax()+1
    print('contact',R,'breast peak',peak,ds.max(),'bell peak',speeds['call'].argmax()+1,speeds['call'].max())
    assert peak==18 and speeds['call'].argmax()==47 and abs(R)<2
    print('intersections:',problems[:14])
    if reports:
        assert not problems
        notes(rows,count,shell,peaks=(speeds['call'].max(),ds.max()),rim=R,seam=max(seams))
def notes(rows,count,shell,peaks,rim,seam):
    err=float(Path('tmp/error.txt').read_text())
    text=f"""# The Caller

{len(F):,} triangles ({len(m.tris):,} on the character and {len(s.tris)} on the stool). One 512 × 512 JPEG. {sum(shell)} closed shells after welding UV and normal seams. The body is one shell. The stool and its wedge account for the other two.

All mesh, texture, skin and inverse bind bytes match the reference. Node hierarchy, names, rest transforms and materials are unchanged. The file contains only the eight requested actions. All 24 bones have linear translation, rotation and scale keys at 30 fps. Frame numbers below start at zero.

## Playback checks

I decoded the GLB and checked all {count} frames and {count-len(rows)} intervening half frames. The worst position difference between Blender’s evaluated armature and the decoded keys was {err:.4f} mm. The root and stool stay fixed. None of the clips has a step or game travel.

| Action | Seconds | Keys per channel | Slip mm | Below floor mm | Elbow ° | Knee ° | Crossings |
|---|---:|---:|---:|---:|---:|---:|---:|
{chr(10).join(rows)}

Slip is the largest horizontal displacement of a sole vertex within each uninterrupted contact interval, while the lowest point of that foot is within 15 mm of the ground. The feet leave the floor only in die. Joint angles are signed flexion about the transformed bind bend axis, with zero at straight. Neither elbow nor knee reversed. Disjoint triangle tests covered self-intersection, limbs against the trunk and contact with the stool. The final bell rim is {rim:.2f} mm relative to floor level.

The three clips that return to their own starting pose (notice, call and hurt) close exactly. Across translation, scale and quaternion tangent components the largest endpoint velocity mismatch was {seam:.2g} per frame. Other clips are one-shots. Choke starts on call frame 33. Open → killed → rise joins are identical on every channel. All remaining neutral endpoints match the first frame of the supplied idle.

## Timing

- Call reaches full chest scale 1.50 at frame 45. The bell centre peaks at {peaks[0]:.2f} m/s from frame 47 to 48, arriving upright at 1.60 s. The two throat pulses travel from the collar to the rim through frame 78. The empty hold lasts to frame 126.
- Killed receives the player’s thrust. The centre of the breast recoils fastest from frame 17 to 18 at {peaks[1]:.2f} m/s along the thrust axis. The hold ends at 1.05 s, between frames 31 and 32. The sword belongs to the player, so the measured speed is the caller’s response.

## Art review

The eyes are painted. I used a quick head turn followed by a heavier horn lift for the glance. The raised bell briefly hides much of the face from straight ahead. The upper coat tail stays a little stiff on the floor because both tails share one control.

Rebuild with `node blender.mjs make.py`. The three-view film strips, player view, timing details and silhouette tests are saved in `tmp/`.
"""
    Path('out/notes.md').write_text(text)
if __name__=='__main__':audit(False)
