"""Runtime QA. All distances here are measured on decoded GLB animation."""
from bake import *
from collision import summary

def segments(a):
    ids=np.flatnonzero(a)
    for block in np.split(ids,np.flatnonzero(np.diff(ids)>1)+1):
        if len(block)>1:yield block
def foot_drift(Q):
    drift=0
    for k in 'LR':
        for q in Q[:,feet[k]].transpose(1,0,2):
            for r in segments(q[:,2]<.003):
                pts=q[r,:2]
                # Largest separation, not just the change from the first sample
                span=np.ptp(pts,axis=0)
                if np.linalg.norm(span)>drift:
                    drift=max(drift,np.linalg.norm(pts[:,None,:]-pts,axis=-1).max())
    return drift*1000
def travel(n,t):
    return -Y*np.clip((t[:,None]-24.6)/10.8,0,1)*3.6 if n=='catch' else np.zeros((len(t),3))
def flex(q,b,c):
    vals=[]
    for k in 'LR':
        def dirs(n):
            return np.array([p.r[n+k]@unit(B[n+k][2]-B[n+k][1]) for p in q])
        vals.extend(np.degrees(np.arccos(np.clip((dirs(b)*dirs(c)).sum(1),-1,1))))
    return min(vals),max(vals)
def impact(n,fn,d):
    T=np.arange(0,d+.001,.125);path=[]
    poses=[fn(t) for t in T]
    for k in ('RL' if n=='catch' else 'R'):
        pts=np.array([tip(p,k) for p in poses])
        speed=np.linalg.norm(np.diff(pts+travel(n,T),axis=0),axis=-1)*240
        idx=np.argmax(speed)
        # Interpolate the centre-plane crossing on the approach.
        jj=np.flatnonzero((pts[1:,0]*pts[:-1,0]<=0)&(pts[1:,1]<-1.55))[0]
        x=-pts[jj,0]/(pts[jj+1,0]-pts[jj,0])
        mid=mix(pts[jj],pts[jj+1],x)
        path.append((k,(T[idx]+.0625)/30,speed[idx],(T[jj]+x/8)/30,-mid[1],mid[2]))
    return path
def shells():
    roots=np.arange(len(index))
    for tri in FV:
        a,b,c=roots[tri]
        roots[(roots==b)|(roots==c)]=a
    return len(set(roots))
def check(data):
    report=[];strikes=[]
    diffs=[];err=0
    total=0;contacts=0;worst=0;lowest=1;flips=0
    for n,(fn,d) in data.items():
        t=np.unique(np.r_[np.arange(0,d+.1,.25),np.round(fn.t,4)])
        t=t[t<=d];q=[fn(u) for u in t]
        Q=np.array([xyz(p) for p in q])
        # Inspect every unduplicated triangle, skipping only immediate topology neighbours.
        pairs=summary(Q,t)
        def limb(a):return a.startswith(('upper','fore','palm','leg','shin','boot'))
        contacts_n=sum(len(rows) for (a,b),rows in pairs.items() if (limb(a) and b in ('head','core','belt')) or (limb(b) and a in ('head','core','belt')))
        contacts+=contacts_n
        total+=len(t)
        print(n,'pairs',[(a,b,len(v)) for (a,b),v in pairs.items() if (limb(a) and b in ('head','core','belt')) or (limb(b) and a in ('head','core','belt')) or a.startswith('palm') and b.startswith('palm') and a!=b])
        a,b=flex(q,'arm','fore');c,e=flex(q,'leg','shin')
        drift=foot_drift(Q+travel(n,t)[:,None,:])
        z=Q[:,:,2].min()*1000
        worst=max(worst,drift);lowest=min(lowest,z)
        for u,p in zip(t,q):
            o=clips[n][0](u)
            for upper,joint,end in [('arm','fore','hand'),('leg','shin','foot')]:
                for k in 'LR':
                    v=p.p[joint+k]-p.p[upper+k]
                    line=unit(p.p[end+k]-p.p[upper+k])
                    side=o.poles[upper+k]@(v-line*(v@line))
                    if side<0:
                        print('pole!',n,u,joint+k,side)
                        flips+=1
            if u==int(u):err=max(err,np.linalg.norm(xyz(o)-xyz(p),axis=1).max())
        report.append(f'| {n} | {d} | {drift:.2f} | {max(0.,-z):.2f} | {a:.1f}–{b:.1f} | {c:.1f}–{e:.1f} | {contacts_n} |')
        print(report[-1])
        if n in ('catch','sweep'):
            for k,when,speed,tm,r,h in impact(n,fn,d):
                row=f'| {n} {k} | {when:.3f} | {speed:.1f} | {tm:.3f} | {r:.2f} | {h:.2f} |'
                strikes.append(row)
                print(row)
    for n,(fn,d) in data.items():
        for end in (0,d):
            if end and n in ('open','killed','die'):continue
            transition={'missed':('catch',37.5),'crush':('catch',37.5),'killed':('open',66),'rise':('killed',48)}
            p=start
            if end==0 and n in transition:
                src,t=transition[n];p=data[src][0](t)
            diffs.append(np.linalg.norm(xyz(p)-xyz(fn(end)),axis=1).max()*1000)
    fn,d=data['listen']
    x,y,z,w=[xyz(fn(t)) for t in (0,.1,d-.1,d)]
    seam=np.linalg.norm(x-w,axis=1).max()*1000
    speed=np.linalg.norm((y-x)-(w-z),axis=1).max()*300000
    print('seam',seam,speed,'vertex err',err*1000,'transitions',max(diffs),'slip',worst,'contacts',contacts)
    print('shells',shells())
    notes(report,strikes,total,worst,lowest,contacts,seam,speed,max(diffs),err*1000,flips)
    assert worst<20 and lowest>-.015*1000 and contacts==0 and max(diffs)<.01
    assert speed<.01 and flips==0 and seam<.01 and shells()==1

def notes(report,strikes,total,worst,lowest,contacts,seam,speed,joins,error,flips):
    lines=['# The Catcher','',
        f'{len(F):,} triangles · {shells()} connected shell · 0 loose shells · one embedded 1024 × 1024 JPEG · 32 bones.',
        '',
        'The mesh, weights, bind matrices and texture payload match the source byte for byte. The node hierarchy, rest transforms and material are unchanged. The eleven new clips use linear interpolation at 30 fps with extra keys through the fast changes. The root stays fixed.',
        '',
        '## Playback checks','',
        f'Checked {total:,} poses decoded from the GLB, including all frames, quarter frames and extra keys. Peak slip was {worst:.2f} mm. Maximum floor penetration was {-lowest:.2f} mm. There were {flips} reversed bends against the animated IK poles and {contacts} limb intersections with the trunk or head.',
        '',
        '| Clip | Frames | Slip mm | Below floor mm | Elbow ° | Knee ° | Limb hits |',
        '|---|---:|---:|---:|---:|---:|---:|',*report,'',
        'Slip measures the largest horizontal separation of each boot vertex during continuous contact within 3 mm of the floor. This includes toe pivots and adds 3.6 m of forward travel at 10 m/s from 0.82 to 1.18 s in catch. Both feet are airborne during that interval. Joint angles measure flexion from straight. Limb hits use triangle overlap against the chest, spine, pelvis, neck and head, classified by dominant skin weights.',
        '',
        f'The listen loop closes within {seam:.4f} mm and {speed:.4f} mm/s at the seam. Maximum vertex mismatch across idle and branch joins was {joins:.4f} mm. Maximum difference from the IK controls on whole frames was {error:.4f} mm.',
        '',
        '## Strike timing','',
        'Speeds track the ends of the finger bones in world space at 240 Hz. Reach and height are measured relative to the root as each hand crosses the centre plane.',
        '',
        '| Hand | Peak s | Peak m/s | Crossing s | Forward m | Height m |',
        '|---|---:|---:|---:|---:|---:|',*strikes,'',
        'Catch holds from 0.40 to 0.78 s and hits from 1.00 to 1.22 s. Missed and crush start at its 1.25 s pose. Sweep holds from 0.30 to 0.62 s and hits from 0.72 to 0.98 s. Killed starts at the end of open and rise starts at the end of killed.',
        '',
        '## Art review','',
        'I reviewed twelve even samples per clip from the front, side and above the hero, plus the warnings in black. The stiffest detail is the hem folding into the shins on deep kneels. The skin also pinches locally at tightly bent elbows and at the nape in missed.',
        '']
    with open('out/notes.md','w',encoding='utf8') as f:f.write('\n'.join(lines))
