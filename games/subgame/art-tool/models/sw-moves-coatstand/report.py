"""Round-trip tests on the GLB, using the game's linear travel and signed bends from refs/validate.py."""
from choreography import *
from pathlib import Path
from PIL import Image
def shells(obj):
    _,idx=np.unique(np.round(obj['P'],6),axis=0,return_inverse=True)
    F=idx[obj['F']]
    nbr=[set() for _ in range(idx.max()+1)]
    for face in F:
        for j in face:nbr[j].update(face)
    left=set(range(len(nbr)));groups=0
    while left:
        todo=[left.pop()];groups+=1
        for j in todo:
            todo.extend(nbr[j]&left)
            left-=nbr[j]
    return groups
def planted_slip(i,frames,ts):
    # Track a fixed point on the shoe at the toe rocker through each stance.
    # During flat contact every other sole point undergoes the same translation.
    worst=0
    for k in sides:
        tracks=[[]]
        for f,t in zip(frames,ts):
            on=feet(i,t)[k][3]
            if on:
                pivot=v(0,.20,-.08)
                tracks[-1].append(f.pos('foot'+k)+f.rot('foot'+k)@pivot+travel(i,t)*Y)
            elif tracks[-1]:tracks.append([])
        for track in tracks:
            if len(track)>1:
                p=np.array(track)
                worst=max(worst,np.linalg.norm(p[:,None]-p[None],axis=2).max())
    return worst*1000
def check():
    gl=Source('out/sw-moves-coatstand.glb')
    body=Source('refs/sw-body.glb')
    assert gl.image(0)==body.image(0) and gl.image(1)==stand.image(0)
    for key in ('P','F','J','W','U'):assert np.array_equal(gl.meshes[0][key],body.meshes[0][key])
    assert gl.g['nodes'][:28]==walk.g['nodes'][:28]
    assert gl.g['nodes'][31:]==walk.g['nodes'][31:]
    assert len(gl.names)==32 and list(gl.clips)==titles
    assert set(gl.g['meshes'][0]['primitives'][0]['attributes'])=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
    assert np.all(gl.meshes[1]['D'][:,gl.names.index('gripR')]==1)
    sizes=[Image.open(io.BytesIO(gl.image(i))).size for i in range(2)]
    counts=[len(m['F']) for m in gl.meshes]
    parts=[shells(m) for m in gl.meshes]
    rows=[];peaks=[];startend=[];joints=[];root=0
    for i,(n,(ts0,channels)) in enumerate(gl.clips.items()):
        assert abs(ts0[-1]-dur[i])<1e-6
        assert all(s['interpolation']=='LINEAR' for s in gl.g['animations'][i]['samplers'])
        assert all((j,'rotation') in channels for j in gl.joints)
        ts=np.unique(np.round(np.r_[ts0,(ts0[1:]+ts0[:-1])*.5,np.arange(0,dur[i],1/30)],6))
        fs=[gl.frame(n,t)for t in ts]
        full=np.r_[np.arange(0,dur[i],1/30),dur[i]]
        frames=[gl.frame(n,t)for t in full]
        root=max(root,max(norm(f.pos('root')) for f in fs))
        assert max(angle(f.rot('root')) for f in fs)<.1
        turns=[(*maxturn(f,g),t) for f,g,t in zip(frames,frames[1:],full[1:])]
        bends=[[bend(f,a+k,b+k)for f in fs for k in sides] for a,b in [('leg','shin'),('arm','fore')]]
        verts=np.stack([gl.verts(f) for f in fs])
        low=verts[:,:,2].min()
        if i!=7:
            # Asset's last hook is at 1.6962 m. Use the centre of the terminal plane.
            g=np.array([f.pos('gripR') for f in fs])
            tip=g+1.696*np.stack([direction(f)for f in fs])
            speed=np.linalg.norm(np.diff(tip,axis=0),axis=1)/np.diff(ts)
            k=speed.argmax();peak=.5*(ts[k]+ts[k+1])
            P=np.stack([gl.verts(f,1) for f in fs])
            low=min(low,P[:,:,2].min())
            window=(ts>=hit[i][0])&(ts<=hit[i][1])
            mx=np.argmax(np.linalg.norm(tip[window,:2],axis=1))
            T=tip[window][mx]
            peaks.append((peak,norm(T[:2]),T[2],ts[window][mx]))
            slip=planted_slip(i,fs,ts)
            startend.append((positionerr(fs[-1],rdy),maxturn(fs[-1],rdy)[0]))
            if i in (0,1,2,3):
                target=rdy if i in (0,3) else gl.frame(titles[i-1],.74)
                startend.append((positionerr(fs[0],target),maxturn(fs[0],target)[0]))
            if i==3:
                spin=[]
                for f in fs:
                    D=direction(f)
                    R=yaw(degrees(atan2(*D[:2])))@pitch(-degrees(np.arcsin(D[2])))
                    h=R.T@f.rot('gripR')@walk.B['gripR'][:,2]
                    spin.append(degrees(atan2(-h[0],-h[2])))
                spin=np.interp([.10,.42,.56],ts,spin)
                twist=np.diff(spin)
                wait=tip[(ts>=.10)&(ts<=.42)]
                still=np.linalg.norm(wait-wait[0],axis=1).max()
            if i==5:
                base=gl.meshes[0]['P']
                knee=min(verts[0,(base[:,0]>0)&(abs(base[:,2]-.516)<.09),2])
            if i==6:
                entry=verts[0,:,2].min()
                touch=ts[P[:,:,2].min(1)<.001]
                first=touch[0];last=touch[-1]
        else:
            slip=None
            h=.00001
            q=gl.frame(n,h);r=gl.frame(n,dur[i]-h)
            seam=positionerr(fs[0],fs[-1])
            speedgap=max(norm((q.pos(b)-fs[0].pos(b)-fs[-1].pos(b)+r.pos(b))/h) for b in gl.names)
            head=gl.meshes[0]['D'][:,gl.names.index('head')]>.8
            fist=np.array([f.pos('gripL')[2] for f in fs])-verts[:,head,2].max(1)
            dot=min((f.rot('gripL')@walk.B['gripL'])[2,2] for f in fs)
            vertical=min((f.rot('foreL')@rest['foreL'][1])[2,0] for f in fs)
        rows.append(f"| {n} | {dur[i]:.2f} | {len(ts0)} | {slip if slip is None else round(slip,2)} | {max(0.,-low*1000):.2f} | {min(bends[0]):.1f}–{max(bends[0]):.1f} | {min(bends[1]):.1f}–{max(bends[1]):.1f} | {max(turns)[0]:.1f} |".replace('None','air'))
        print(rows[-1])
    print('Peak times, reach, height, time at reach',np.round(peaks,4))
    print('max seam error',np.max(startend,axis=0),'glide',seam,speedgap,'height',fist.min(),fist.max(),dot,vertical)
    print('entry',entry,'knee',knee,'fall',first,last,'twist',twist,still)
    print('shells',parts)
    assert json.loads(Path('tmp/contacts.json').read_text())==[]
    for j,n in enumerate(titles[:7]):
        assert hit[j][0]<=peaks[j][0]<=hit[j][1]
    def pair(a,t,b,u):
        chans=gl.clips[a][1]
        target=walk if b=='pole-ready' else gl
        for k in target.clips[b][1]:
            x=chans[k][t];y=target.clips[b][1][k][u]
            if k[1]=='rotation' and x@y<0:x=-x
            assert np.max(abs(x-y))<1e-6,(a,b,k,x,y)
    for n in titles[:7]:pair(n,-1,'pole-ready',0)
    for i in (0,3):pair(titles[i],0,'pole-ready',0)
    for i in (1,2):
        pair(titles[i],0,titles[i-1],np.searchsorted(gl.clips[titles[i-1]][0],.74))
    summary=f"""# Coat stand

{sum(counts):,} triangles across {sum(parts)} connected shells after welding UV splits. The body has {counts[0]:,} triangles and the stand has {counts[1]}. Both reference JPEGs are unchanged, {sizes[0][0]} × {sizes[0][1]} for Porcelain and {sizes[1][0]} × {sizes[1][1]} for Washi. Keeping the supplied art requires two textures, as in the accepted pole animations.

## Playback checks

All 32 bones have linear keys in each of the eight clips. The root stays at zero. The figures below use the exported skin at all keys, midpoints and 30 fps frames. Slip is the greatest separation of the same sole contact point within a plant after adding the specified game travel. Push-off rolls about the toe. Floor values include the weapon. Turns are maximum local rotations over one 30 fps frame.

| Action | Seconds | Samples | Slip mm | Below floor mm | Knee ° | Elbow ° | Turn ° |
|---|---:|---:|---:|---:|---:|---:|---:|
{chr(10).join(rows)}

All seven finishes and the light1 and heavy openings match pole-ready on every channel. Light2 and light3 start at the previous cut’s 0.74 s key. Run opens on push-off. Roll opens with the rear knee {1000*knee:.1f} mm above ground. Fall opens {1000*entry:.1f} mm up and the hooks first contact at {first:.3f} s, rattle and release at {last:.2f} s.

All seven peak crown speeds fall inside HIT, at {', '.join(f'{p[0]:.3f}' for p in peaks)} s in clip order. Peak horizontal reaches at the crown’s terminal plane are {peaks[0][1]:.3f}, {peaks[1][1]:.3f} and {peaks[2][1]:.3f} m for the light chain, {peaks[3][1]:.3f} m for heavy and {peaks[5][1]:.3f} m for roll. During the heavy catch the centre moves {still*1000:.1f} mm as the hooks turn {twist[0]:.1f}°, followed by a {twist[1]:.1f}° wrench.

Blender mesh checks found no weapon contacts outside the right hand and no cloth centreline crossings through the back or legs beyond the attachment area. Cloth is unskinned. The glide hides the stand by scaling gripR to one millionth inside the fist. The shield face uses gripL local +Z. The vertical forearm puts the fist {fist.min():.3f}–{fist.max():.3f} m above the head. The loop closes to {1000*seam:.3f} mm with {speedgap:.5f} m/s maximum joint velocity difference.

## Artist’s note

The leftmost part of the low sweep has less reach than the centre. I kept clearance for the flared butt and the planted knee. The glide fist also falls a little short of 45 cm at one end of the sway.

Rebuild with `node blender.mjs make.py`. The Blender scene and contact checks are saved in `tmp/`. The unlit sheet and checks can also be regenerated separately with `python3 sheet.py` and `python3 report.py`.
"""
    Path('out/notes.md').write_text(summary)
if __name__=='__main__':check()
