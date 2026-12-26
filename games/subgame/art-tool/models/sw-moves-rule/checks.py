from motions import *
from itertools import groupby

def shells(m):
    _,ids=np.unique(m['P'].round(5),axis=0,return_inverse=True)
    group={i:{i} for i in set(ids)}
    for tri in ids[m['F']]:
        a,b,c=tri
        for j in (b,c):
            u,w=group[a],group[j]
            if u is w:continue
            if len(u)<len(w):u,w=w,u
            u.update(w)
            for i in w:group[i]=u
    return len({id(a) for a in group.values()})
def runslip(frames):
    slips=[]
    for on,seq in groupby(frames,lambda a:a is not None):
        if on:
            p=np.array(list(seq))
            slips.append(1000*np.max(np.linalg.norm(p[:,None,:]-p[None,:,:],axis=2)))
    return max(slips+[0])
def check(file,write=False):
    r=Reader(file);ready=readysrc();w=Reader('refs/sw-rule.glb');body=Reader('refs/sw-body.glb')
    assert [*r.clips]==['rule-'+k for k in info] and set(bones)==set(r.names)
    assert all(r.block(i)==body.block(i) for i in range(7))
    assert r.block(7)==ready.block(7) and r.block(8)==w.block(4)
    assert all(r.nodes[i]==ready.nodes[i] for i in ready.joints)
    assert all(a['interpolation']=='LINEAR' for g in r.g['animations'] for a in g['samplers'])
    assert all(r.names[i]=='gripR' for i in r.meshes[1]['J'][:,0])
    print('shells',[shells(m) for m in r.meshes])
    rows=[];strikes=[]
    for name,(ts,ch) in r.clips.items():
        n=name[5:]
        dur,start,end,dist,a,b,hit=info[n]
        assert abs(ts[-1]-dur)<1e-6 and ts[0]==0 and (np.diff(ts)>0).all()
        for j in r.joints:
            assert (j,'rotation') in ch
            if j in [r.ids['hips'],r.ids['root']]:assert (j,'translation') in ch
        # Compare the keyed TRS components, accounting for the quaternion double cover
        def same(i,source,j):
            for key,u in ch.items():
                x,y=u[i],source[key][j]
                assert np.array_equal(x,y) or (key[1]=='rotation' and np.array_equal(x,-y)),(n,key,x,y)
        same(-1,ready.clips['pole-ready'][1],0)
        if n in ('heavy','light1'):same(0,ready.clips['pole-ready'][1],0)
        if n=='light2':
            ct,data=r.clips['rule-light1']
            same(0,data,ct.searchsorted(.98))
        tests=np.unique(np.round(np.r_[ts,(ts[1:]+ts[:-1])/2,np.arange(0,dur,1/30)],7))
        tests=tests[tests<=dur+1e-6]
        ff=[];lows=[];foot={k:[] for k in sides};track=[];knee=[];elbow=[]
        for t in tests:
            f=r.pose(name,t);ff.append(f)
            assert norm(f.pos('root'))<1e-7 and angle(f.rot('root'))<.1
            vtx=r.skin(f)
            lows.append(min(v[:,2].min() for v in vtx))
            d=direction(f)
            track.append((point(f),abs(degrees(atan2(d[0],d[1])))))
            source=pose(n,t)
            for k in sides:
                knee.append(bend(f,'leg'+k,'shin'+k))
                elbow.append(bend(f,'arm'+k,'fore'+k))
                if not source.plant[k]:
                    foot[k].append(None)
                    continue
                idx='foot'+k
                # Track the same material point through flat, heel and toe pivots.
                _,turn,tilt,dz=source.footdata[k]
                u=v(0,.199 if tilt>=0 else -.058,-.08)
                anchor=(f.pos(idx)+travel(n,t)*Y+f.rot(idx)@u-yaw(turn)@u)[:2]
                foot[k].append(anchor)
        slip=max(runslip(a) for a in foot.values())
        under=max(0.,-min(lows)*1000)
        ang=max(value for _,value in track)
        p=np.array([k for k,_ in track]);y=point(r.pose(name,hit))
        act=2 if n in ('light2','fall-hit') else 1
        speed=(1 if act==1 else -1)*np.diff(p[:,act])/np.diff(tests)
        pick=speed.argmax()
        fast=(tests[pick]+tests[pick+1])*.5
        # local angular displacement from the actual LINEAR rotation tracks
        turn=[]
        for t in np.arange(0,dur,1/30):
            u=min(dur,t+1/30)
            def sample(t):
                j=np.abs(ts-t).argmin()
                return np.array([R[j] for (_,kind),R in ch.items() if kind=='rotation'])
            s=sample(t);d=sample(u)
            delta=np.abs((s*d).sum(1)/np.linalg.norm(s,axis=1)/np.linalg.norm(d,axis=1))
            turn.append((degrees(2*acos(min(1,delta.min()))),t,u))
        outside=max(a for a,t,u in turn if u<=start+1e-6 or t>=end-1e-6)
        peak=max(turn)[0]
        rows.append(f'| {name} | {dur:.2f} | {len(ts)} | {slip:.2f} | {under:.2f} | {min(knee):.1f}–{max(knee):.1f} | {min(elbow):.1f}–{max(elbow):.1f} | {outside:.1f} / {peak:.1f} | {ang:.2f} |')
        strikes.append(f'| {name} | {start:.2f}–{end:.2f} | {fast:.3f} | {hit:.2f} | {y[1]:.3f} | {y[2]:.3f} |')
        print(rows[-1],strikes[-1])
        assert 0<min(knee+elbow) and max(knee+elbow)<=150
        assert start<fast<end and slip<15 and under<10 and ang<12 and outside<60
        if n=='heavy':
            idx=(tests>=.44)&(tests<=.6)
            reference=r.pose(name,.44)
            freeze=max(norm(f.pos(k)+Y*travel(n,t)-reference.pos(k)) for t,f,use in zip(tests,ff,idx) if use for k in bones if k!='root')
            print('freeze',freeze)
        if n=='light2':
            print('zenith',min(degrees(asin(direction(f)[2])) for f,t in zip(ff,tests) if .26<=t<=.46))
    if write:notes(r,rows,strikes,freeze)

def notes(r,rows,strikes,freeze):
    counts=[len(m['F']) for m in r.meshes]
    count=sum(shells(m) for m in r.meshes)
    report=f"""# The Rule

{sum(counts):,} triangles in {count} connected shells after welding UV splits. The mannequin has {counts[0]:,} triangles and the rule has {counts[1]}. I kept both original base-colour JPEGs, 1024 × 1024 and 512 × 512, as in the accepted pole files. Repacking into one image would change the approved artwork. The body buffers and both images match the supplied files byte for byte. The rule is rigid on gripR. The sword and old actions are absent.

## Export checks

Blender 5.1 reimported six actions and 32 joints, including four unweighted cloth bones. All tracks use linear interpolation at 30 fps with extra keys around contacts. Root translation stays zero. All six end exactly on pole-ready. The first light and heavy start there. The second light starts on the first light at 0.98 s. The other starts are a running push, a low right knee and a fall with both soles about 50 mm up. No loops.

| Action | s | Keys per track | Slip mm | Below floor mm | Knee ° | Elbow ° | Turn ° outside hit / overall | Max yaw ° |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
{os.linesep.join(rows)}

I sampled the exported skin at every key, every midpoint and every frame. Slip is maximum horizontal drift during each continuous plant after adding the game step and accounting for heel and toe pivots. Floor depth includes the rule. Bends are signed. Turn is the biggest local rotation over a 30 fps frame. The collision pass checks the mesh against the staff outside the grip and the cloth bone lines against the body.

## Contact

Forward reach is relative to the root, before game travel. Peak time measures the fastest forward component on thrusts and downward component on drops. Height is at the end of the centre line. The flat rule edge reaches the floor first.

| Action | Hit s | Peak s | Contact s | Forward m | Height m |
|---|---:|---:|---:|---:|---:|
{os.linesep.join(strikes)}

The heavy hold moves less than {max(.001,round(freeze*1000+.001,3)):.3f} mm in game space from 0.44 to 0.60 s. The hips offset 66.7 mm of game travel during the last 20 ms. The fall uses a reversed grip and turns the rule in the closed hand during extraction.

## Art review

Four passes of twelve evenly spaced poses from the side, front and rear three-quarter view, plus a five-metre rear check and tip traces. I revised the planted tip, elbow paths, knee landings and the light combo handoff. The heavy recovery still covers a lot of ground in two quick foot placements. From directly behind, the shaft foreshortens enough that the shoulder and left arm carry most of the cue.
"""
    with open('out/notes.md','w') as out:out.write(report)
if __name__=='__main__':check('out/sw-moves-rule.glb',True)
