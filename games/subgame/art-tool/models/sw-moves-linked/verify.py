"""Numerical readback of the delivered file. Run with python3 after proofing.py."""
from proofing import *
from pathlib import Path
def static(path):
    blob=Path(path).read_bytes()
    n=struct.unpack_from('<I',blob,12)[0]
    doc=json.loads(blob[20:20+n])
    return blob[n+28:n+28+652636],{k:v for k,v in doc.items() if k not in ['animations','buffers','bufferViews','accessors']},doc['accessors'][:13],doc['bufferViews'][:14]
assert static('refs/sw-linked.glb')==static('out/sw-moves-linked.glb')
assert list(game.clips)==list(clips)
def basis_for(i):
    return game.joints.index(game.ids[i])
def xyz(m,k,b=None):
    T=m[basis_for(k)]
    if b is None:b=bones[k][1]
    return conv@(T[:3,:3]@conv@b+T[:3,3])
def high(x):return float(np.max(x))
def maxdist(v,w):return high(norm(v-w,axis=-1))
initial=ref.read('hangs',0)[0]
original=ref.read()[0]
caps=[]
for s in (-1,1):
    x,y,h=(original-hold(1,s)).T
    def ring(delta):
        return np.flatnonzero((abs(h-.21*s*x+.14*y-delta)<.000005)&(abs(x)<.14))
    caps.append((ring(0.),ring(.0005)))
def seam(v):
    val=0.
    for a,b in caps:
        r=v[a];s=v[b]
        n=np.linalg.svd(r-r.mean(0),full_matrices=False)[-1][-1]
        val=max(val,high(abs((s-r.mean(0))@n)))
    return val*1000
def shellcount(f):
    adj=defaultdict(set)
    for a,b,c in f:
        for x,y in [(a,b),(b,c),(c,a)]:
            adj[x].add(y);adj[y].add(x)
    total=0
    while len(adj):
        q=[next(iter(adj))]
        for j in q:q.extend(adj.pop(j,()))
        total+=1
    return total
assert shellcount(lower[ref.mesh['lower'][1]])==1
assert shellcount(upper[ref.mesh['upper'][1]])==1
details={};times={};hands={};fingers={};farthest={};groups=defaultdict(list);crossings=defaultdict(list)
count=0;maxgap=0;maxroot=0;low=0;maxreach=0;minbend=999.;maxbend=0.;maxslip=0;maxdiff=0
for n,(ts,curves) in game.clips.items():
    assert all((b,path) in curves for b in game.joints for path in ('rotation','translation'))
    assert all(np.min(abs(ts*30-i))<.0001 for i in range(clips[n]+1)) and abs(ts[-1]*30-clips[n])<.0001
    assert all(np.isfinite(c).all() for c in curves.values())
    assert all(np.max(abs(norm(c,axis=1)-1))<1e-5 for (b,k),c in curves.items() if k=='rotation')
    maxroot=max(maxroot,high(abs(curves[game.ids['root'],'translation'])))
    gap=0;maxdown=0;wrist=[];tips=[];head=[];holdpts=[];bends=[];peak=[];foot=[]
    for j,sec in enumerate(ts):
        t=round(float(sec)*30,3);m=game.pose(n,j)
        p,d,hide=act(n,t)
        # Include the impact sample even where the game removes the lower shell on that tick.
        mask=hide and (n,t) not in [('torn',33),('pulled',39)]
        v,f,q=read(n,t,mask)
        
        maxdiff=max(maxdiff,maxdist(v,extract(p,d,mask)[0]))
        count+=1
        if n!='die' and not (n=='torn' and t>21) and not(n=='pulled' and t>27):
            gap=max(gap,seam(v))
        maxdown=max(maxdown,high(v[:,2]))
        wrist.append([xyz(m,'hand'+k)+d for k,s in sides()])
        tips.append([xyz(m,'fingers'+k)+d for k,s in sides()])
        head.append(xyz(m,'dhead')+d)
        holdpts.append(xyz(m,'ahands')+d)
        foot.append(xyz(m,'alegs'))
        peak.append(high(v[:,2]))
        for i,a in enumerate('a' if mask else 'abcd'):
            for k,s in sides():
                A=xyz(m,a+'arm'+k)
                E=xyz(m,a+'fore'+k)
                B=xyz(m,a+'hands',hold(i+1,s)) if i<3 else xyz(m,'hand'+k)
                bends.append(float(np.arccos(np.clip(unit(E-A)@unit(B-E),-1,1))*180/pi))
        coll=collisions((v,f,q))
        for (a,b),_,_ in coll:
            if ('coat' in a or 'head' in a or 'coat' in b or 'head' in b) and any(tag in a+b for tag in ('leg','knee','arm','palm','digit')):
                crossings[n].append((t,a,b))
            groups[n,a,b].append(t)
    maxslip=max(maxslip,high(norm(foot,axis=1)))
    minbend=min(minbend,min(bends));maxbend=max(maxbend,max(bends))
    details[n]=(len(ts),maxdown,gap,min(bends),max(bends),len(set(t for t,*_ in crossings[n])))
    print(n,details[n])
    maxgap=max(maxgap,gap);low=max(low,maxdown)
    times[n]=np.round(ts.astype(float)*30,3)
    hands[n]=np.array(wrist);fingers[n]=np.array(tips);farthest[n]=np.array(peak)
    if n=='torn':fall=np.array(holdpts)[33]-holdpts[21]
    if n=='open':face=8.86-head[-1][2]
print('CONTACTS',[(k,len(set(v))) for k,v in groups.items()])
print('TRUNK',dict(crossings))
print('max skin delta',maxdiff,'root',maxroot,'knees',maxslip)
assert maxdiff<.00003 and maxgap<10 and maxroot<1e-8 and low<8.875
def marker(n,t):
    return hands[n][np.argmin(abs(times[n]-t))]
def speed(n,points):
    vel=norm(np.diff(points[n],axis=0),axis=-1)*30/np.diff(times[n])[:,None]
    idx=vel.argmax(0)
    return [(times[n][i+1]/30,vel[i,k]) for k,i in enumerate(idx)]
for n in ['reach','clap']:
    print('peak',n,speed(n,hands),speed(n,fingers))
for n,t in [('reach',18),('reach',33),('clap',12),('clap',27.6),('reach-hold',48),('reach-hold',75),('pulled',13.5)]:
    print(n,t,marker(n,t).round(4))
transitions=[('reach',40.5,'reach-hold',0),('reach',40.5,'pulled',0),('reach-hold',78,'reach-back',0),('open',66,'killed',0),('killed',48,'rise',0),('torn',42,'pulled',48),('torn',42,'die',0)]
err=max(maxdist(read(a,i,False)[0],read(b,j,False)[0]) for a,i,b,j in transitions)
for n in ('notice','reach','clap','torn','hurt','open'):
    err=max(err,maxdist(read(n,0)[0],initial))
for n in ('notice','reach','reach-back','clap','hurt','rise'):
    err=max(err,maxdist(read(n,clips[n])[0],initial))
velerr=max(maxdist(read(n,1)[0]-read(n,0)[0],read(n,clips[n])[0]-read(n,clips[n]-1)[0])*30 for n in ('notice','reach','clap','hurt'))
print('links, seam',err,velerr,'fall',fall)
def hold(n,a,b):
    h=hands[n][(times[n]>=a)&(times[n]<=b)]
    return maxdist(h,h[0])*1e3
height=high(read('reach-hold',48)[0][:,2])
print('depth under beam',height)
lines=['# The Hand-over-Hand · motion checks','',
 'The GLB contains the 12 new actions at 30 fps. All 45 bones have linear rotation and position tracks. Extra samples mark the strike and hold boundaries. The 3,200 triangles, two connected shells (one each in `upper` and `lower`), single 1024 × 1024 JPEG, weights and bind data match the supplied file byte for byte. The node hierarchy and rest transforms also match.','',
 '## Playback','',
 'Both sides of the detachable seam are weighted to `ahands`. For `torn` and `pulled`, add the animated `lower.translation` to the lower shell **after skinning**, in model space, once. A viewer following standard glTF skinning ignores translation on a skinned mesh node, so the two parts stay joined in that viewer. The proof sheet includes this game-side offset. Hide `lower` from frame 33 in `torn`, frame 39 in `pulled`, and throughout `die`. The frame at removal was included in the floor test.','',
 '## Readback','',
 f'Tested {count} samples from the GLB, including all integer frames. The largest vertex difference from the IK bake was {1000*maxdiff:.4f} mm. Root travel was {1000*maxroot:.3f} mm. No steps or planted feet occur. The hooks slip {1000*maxslip:.0f} mm under the excessive weight in `pulled`.','',
 f'The greatest gap normal to either A–B contact cap was {maxgap:.3f} mm before release. B–C and C–D share vertices, so the gap there is zero. The floor is at −8.86 m. Maximum penetration was {max(0,low-8.86)*1000:.2f} mm.','',
 f'The largest difference across seven linked poses and all specified `hangs` endpoints was {err*1000:.4f} mm. For the four actions returning directly to their own start, the largest difference in one-sided endpoint velocities was {velerr:.5f} m/s. No idle loop is included.','',
 '| Action | Seconds | Samples | Lowest clearance (m) | Elbow flexion (°) | Limb–torso or head contacts¹ |',
 '|:---|---:|---:|---:|---:|---:|']
for n,(l,down,gap,lo,hi,k) in details.items():
    lines.append(f'| {n} | {clips[n]/30:.2f} | {l} | {8.86-down:.3f} | {lo:.1f}–{hi:.1f} | {k} |')
lines+=['','¹ Number of samples with nonadjacent triangle crossings between limbs and coat or head. Elbow flexion is the change in direction from upper arm to forearm. The solver uses a bend pole and keeps the elbows off the straight line. The shared leg bones provide no separate knee angle.','',
 '## Contact timing','',
 'Speeds use consecutive exported samples, dated at the end of each interval. The final approach to the reach target is fastest on the interval ending at 1.100 s. The clap peaks during the closing arc and reaches prayer at 0.920 s. Position and spread use the midpoint and separation of the wrist controls.','',
 '| Blow | Left peak | Right peak | Contact (Y, Z) | Warning span | Wrist drift during hold |',
 '|:---|---:|---:|---:|---:|---:|']
for n,t,a,b in [('reach',33,18,30.6),('clap',27.6,12,22.8)]:
    pts=marker(n,t);x,z,h=pts.mean(0);l,r=speed(n,hands)[::-1];span=norm(marker(n,a)[0]-marker(n,a)[1])
    lines.append(f'| {n} | {l[1]:.2f} m/s at {l[0]:.3f} s | {r[1]:.2f} m/s at {r[0]:.3f} s | ({-h:.3f}, {-z:.3f}) m | {span:.3f} m | {hold(n,a,b):.3f} mm |')
up=marker('reach-hold',48).mean(0);over=marker('reach-hold',75).mean(0)
lines+=['',f'The reach warning sinks {marker("reach",18).mean(0)[2]-marker("reach",0).mean(0)[2]:.3f} m. The lift rises {marker("reach-hold",0).mean(0)[2]-up[2]:.3f} m to Y { -up[2]:+.3f} m, Z {-up[1]:.3f} m. At 2.50 s the hands are at Y {-over[2]:+.3f} m, Z {-over[1]:.3f} m. The folded mass extends {height:.2f} m below the beam.','',
 f'The ankle carrier drops {fall[2]:.3f} m in `torn`. In `pulled` the hands sink {marker("pulled",13.5).mean(0)[2]-marker("pulled",0).mean(0)[2]:.3f} m. In `open` the fingertips end {8.86-farthest["open"][-1]:.3f} m above the floor and the head pivot is at {face:.3f} m.','',
 '## Limits','',
 'A has one paired grip and no finger joints. The release is staggered at the elbows and wrists. I would like more separation in the tight turn of the lift and its return. Some cuff, trouser and rag triangles overlap in the coil and falls. Arm length varies under load.','',
 'Rebuild with `node blender.mjs make.py`, then `python3 proofing.py` and `python3 verify.py`. The three-view film strips are in `tmp/*-review.jpg`.']
Path('out/notes.md').write_text('\n'.join(lines)+'\n')
