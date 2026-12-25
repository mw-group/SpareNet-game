"""Read back local TRS, evaluate as a game would and inspect the deformed skin."""
from acting import *
from bake import values,split,quat
from publish import read
from check import report
from inspect_asset import shells
from collections import defaultdict
Q=np.array([[1.,0,0],[0,0,-1],[0,1,0]])
def point(f):return f.p['hook']+f.r['hook']@yaw(22)@v(99,0,-240)

class File:
    def __init__(self,path):
        g,b=read(path)
        self.g=g;self.buf=b
        self.at={n['name']:i for i,n in enumerate(g['nodes'])}
        skin=g['skins'][0]
        ib=values(g,b,skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        self.ibm=dict(zip(skin['joints'],ib))
        self.tracks={}
        self.times={}
        for a in g['animations']:
            name=a['name']
            tracks={}
            for c in a['channels']:
                s=a['samplers'][c['sampler']]
                assert s['interpolation']=='LINEAR'
                times=values(g,b,s['input']).ravel().astype(float)*30.
                assert min(np.diff(times))>0 and times[0]==0
                if name in dur:assert abs(times[-1]-dur[name])<1e-4
                i=c['target']['node']
                path=c['target']['path']
                data=values(g,b,s['output'])
                if path=='rotation':
                    assert abs(np.linalg.norm(data,axis=1)-1).max()<1.e-5
                    data=[quat(a) for a in data]
                tracks[i,path]=data
            assert {i for i,k in tracks}==set(self.ibm)
            self.tracks[name]=tracks;self.times[name]=times
        self.meta={}
        for n,(parent,a,b) in bones.items():
            i=self.at[n];nd=g['nodes'][i]
            self.meta[n]=(i,parent,nd.get('translation',(0.,0.,0.)),quat(nd.get('rotation',(0.,0.,0.,1.))),nd.get('scale',(1.,1.,1.)))
    def __call__(self,n,t):
        tracks=self.tracks[n];times=self.times[n]
        k=min(len(times)-1,max(1,int(times.searchsorted(t))))
        u=min(1.,max(0.,float((t-times[k-1])/(times[k]-times[k-1]))))
        def value(i,path,default):
            a=tracks.get((i,path))
            if a is None:return default
            if path=='rotation':return a[k-1].slerp(a[k],u)
            return a[k-1]*(1.-u)+a[k]*u
        world={}
        f=Pose()
        for j,(i,parent,pos,rot,scale) in self.meta.items():
            loc=np.identity(4)
            q=value(i,'rotation',rot)
            loc[:3,:3]=np.array(q.to_matrix())*value(i,'scale',scale)
            loc[:3,3]=value(i,'translation',pos)
            a=world[j]=world[parent]@loc if parent else loc
            f.p[j]=Q@a[:3,3]*1000
            f.r[j]=Q@(a@self.ibm[i])[:3,:3]@Q.T
        # Cord scale is already included in the skin matrix.
        return f
def diff(f,g):
    return max(length(f.p[j]-g.p[j]) for j in bones),max(abs(f.r[j]-g.r[j]).max() for j in bones)
def intervals(n,s):
    end=dur[n]
    if n in travel:
        k=0 if n=='rake' else 1
        first=s==('R' if not k else 'L')
        if first:return [(0,travel[n][0]-3),((11.8,9.2)[k],(17.6,14)[k]),((21.5,18.4)[k],end)]
        return [(0,(11.8,9.2)[k]),((17.7,14.2)[k],end)]
    if n=='open':return [(0,8),(18,end)] if s=='R' else [(0,5),(15,end)]
    if n=='killed':return [(0,end)] if s=='R' else [(0,32),(43,end)]
    if n=='rise':return [(0,11),(22,end)] if s=='R' else [(0,3),(12,14),(24,end)]
    if n=='die':return [(0,7 if s=='R' else 8),(17 if s=='R' else 18,44)]
    return [(0,end)]
def slip(file,n):
    mx=0.
    for s in sides:
        for a,b in intervals(n,s):
            pts=[]
            for t in np.linspace(a,b,int(round(4*(b-a)))+1):
                f=file(n,t)
                pts.append([f.p[j]+f.r[j]@v(0,d,z)+game(n,t)*F for j,d,z in [('toe'+s,-71,-30),('foot'+s,69,-93)]])
            mx=max(mx,length(np.ptp(pts,axis=0)[0,:2]),length(np.ptp(pts,axis=0)[1,:2]))
    return mx

def check(src,dst):
    m=skin()
    file=File(dst);ref=File(src)
    a,b,c=split(ref.g)
    assert ref.buf[:c]==file.buf[:c]
    for k in ref.g:
        if k not in ('accessors','bufferViews','buffers','animations'):assert ref.g[k]==file.g[k]
    assert ref.g['accessors'][:a]==file.g['accessors'][:a]
    assert ref.g['bufferViews'][:b]==file.g['bufferViews'][:b]
    assert list(file.tracks)==list(dur)
    idle0=ref('idle',0)
    hits={};stats={};mismatch=[];flaw=0;root=0
    for n,end in dur.items():
        ts=file.times[n]
        contacts=defaultdict(list)
        glides=slip(file,n)
        prev=None;speeds=[];low=1e6;angles=[];maxerr=0
        for t in sorted(set(np.round(ts,4))|set(np.arange(0,end+.1,.25))):
            f=file(n,t)
            root=max(root,length(f.p['root']))
            if float(t).is_integer():
                expected=pose(n,t)
                maxerr=max(maxerr,diff(f,expected)[0])
            for x in m:low=min(low,float(f.deform(x)[:,2].min()))
            for pair in report(m,f):contacts['/'.join(pair)].append(float(t))
            for s in sides:
                for j,k,l in [('leg'+s,'shin'+s,'foot'+s),('arm'+s,'fore'+s,'handL' if s=='L' else 'cord')]:
                    d=f.p[k]-f.p[j];e=f.p[l]-f.p[k]
                    angles.append(angle(d,e))
                    if j=='armR':
                        # The elbow axis in upper sleeve space must keep its sign.
                        normal=f.r[j]@unit(np.cross(E-A,W-E))
                        if np.cross(unit(d),unit(e))@normal<-.0001:flaw+=1
                    if j=='armL':
                        normal=f.r[j]@unit(np.cross(EL-AL,WL-EL))
                        if np.cross(unit(d),unit(e))@normal<-.001:flaw+=1
                    if j.startswith('leg') and np.cross(unit(d),unit(e))@(f.r[j]@X)<-.0001:flaw+=1
            x=point(f)+game(n,t)*F
            if prev is not None:
                speeds.append((length(x-prev)*.03/(t-past),(t+past)/60,x))
            prev=x;past=t
        peak=max(speeds,key=lambda x:x[0])
        if n in windows:
            hits[n]=peak
            assert windows[n][2]<=peak[1]<=windows[n][3],peak
        if n not in ('reap','rake2','killed','rise'):
            mismatch.append(diff(idle0,file(n,0)))
        if n not in ('open','killed','die'):
            mismatch.append(diff(idle0,file(n,end)))
        print(n,'low %.3f slip %.3f angles %.2f to %.2f peak %.3f at %.4f IK error %.4f'%(low,glides,min(angles),max(angles),*peak[:2],maxerr))
        for j,tm in contacts.items():
            print('contact',j,*['%.2f-%.2f'%(a[0],a[-1]) for a in np.split(tm,np.nonzero(np.diff(tm)>.51)[0]+1)])
        stats[n]=(glides,low,min(angles),max(angles),contacts)
    for n,t,j in [('cast',43.5,'reap'),('rake',21.6,'rake2'),('open',66,'killed'),('killed',48,'rise')]:
        d=diff(file(n,t),file(j,0));print('join',n,j,d);mismatch.append(d)
    print('max join',np.max(mismatch,axis=0),'reversed',flaw,'root',root)
    print('cast',*[file('cast',t).p['hook'] for t in [28.5,35.4,39.6,43.5]],'reap',point(file('reap',22)))
    print('shells',*[shells(x) for x in m])
    return file,stats,hits,mismatch,flaw,root

def notes(file,stats,hits,mismatch,flaw,root):
    # Measure loop tangents directly on the stored channels. Quaternion
    # sign does not distinguish two orientations.
    for n in ('cast','rake','hurt','notice'):
        for (i,k),track in file.tracks[n].items():
            for a,b in ((0,-1),(0,1),(-2,-1)):
                p,q=np.array(track[a]),np.array(track[b])
                if k=='rotation' and p@q<0:q=-q
                assert np.allclose(p,q,atol=1e-7,rtol=0),(n,i,k,a,b)
    assert root==0 and not flaw
    assert np.max(mismatch,axis=0)[0]<.01
    handoff=file('cast',43.5)
    assert length(handoff.p['hook']-handoff.p['cord'])-100<.01
    mesh=skin()
    g=file.g
    num=sum(len(m.faces) for m in mesh)
    count=[len(shells(m)) for m in mesh]
    assert sum(g['accessors'][p['indices']]['count'] for m in g['meshes'] for p in m['primitives'])==3*num
    assert g['images'][0]['mimeType']=='image/jpeg'
    jpeg=g['bufferViews'][g['images'][0]['bufferView']]['byteOffset']
    offset=file.buf.index(b'\xff\xc0',jpeg)
    assert file.buf[offset+5:offset+9]==b'\x04\x00\x04\x00'
    reach=[-file('cast',q).p['hook'][1]*.001 for q in (28.5,35.4,39.6)]
    assert np.allclose(reach,[1.6,7.4,2.5],atol=.00001)
    height=np.array([file('cast',t).p['hook'][[0,2]] for t in np.arange(28.5,39.6,.025)])
    spread=np.ptp(height,axis=0)
    print('flight width, height change (mm)',spread)
    gap=flight(file)
    assert gap<1 and spread.max()<1
    lines=[
        '# Hook arm | Motion checks','',
        f'Blender 5.1 at 30 fps. The ten actions key all {len(bones)} bones with linear interpolation. The original mesh, skin, bind matrices, node transforms and embedded image match the supplied file. The animation set excludes idle and walk.','',
        f'{num:,} triangles in two meshes. One 1024 × 1024 JPEG. The {sum(count)} connected shells comprise {count[0]} in body and {count[1]} in arm after UV splits are joined within each mesh. The shared sleeve seam remains as supplied.','',
        '## Playback','',
        'The checks reconstruct local transforms and skinning from the GLB at every frame, every quarter frame and all additional keys. Slip measures the horizontal range of toe and heel during each plant, including 0.90 m of travel in rake and 0.60 m in rake2. Floor depth uses the lowest skinned vertex. Bend is elbow and knee flexion from straight.','',
        '| Action | Seconds | Slip (mm) | Below floor (mm) | Bend (°) | Peak tip time (s) | Speed (m/s) |',
        '|---|---:|---:|---:|---:|---:|---:|']
    for n,e in dur.items():
        slip_mm,low,mn,mx,contacts=stats[n]
        assert slip_mm<20 and low>=-15,(n,slip_mm,low)
        assert not contacts,(n,contacts)
        speed='— | —' if n not in hits else f'{hits[n][1]:.4f} | {hits[n][0]:.2f}'
        lines.append(f'| {n} | {e/30:.2f} | {slip_mm:.2f} | {max(-low,0):.2f} | {mn:.1f}–{mx:.1f} | {speed} |')
    lines+=['',
        'Peak times are midpoints of the fastest sampled intervals at the sharp tip. All four fall inside HIT. The cast hook joint reaches %.3f, %.3f and %.3f m at 0.95, 1.18 and 1.32 s, then returns to the cuff at 1.45 s. The flight height is 1.43 m. The reap point sticks %.3f m forward.'%(*reach,-point(file('reap',22))[1]*.001),'',
        f'Between 0.95 and 1.32 s the lateral range was {spread[0]:.2f} mm and height range was {spread[1]:.2f} mm, sampled at 0.025-frame intervals. At release and return the largest measured offset between the cord end and the hook socket was {gap:.2f} mm, including key midpoints.','',
        'Root displacement was zero. Signed knee and elbow checks found no reversed bends. The supplied triangle overlap test found no limb crossing the torso and no other nonadjacent intersections at the tested times.','',
        'The largest joint position mismatch across idle endpoints and the cast → reap, rake → rake2, open → killed and killed → rise transitions was %.5f mm. Cast, rake, hurt and notice close at idle with zero speed on both sides. Die holds its final pose. The other clips are one-way transitions.'%np.max(mismatch,axis=0)[0],'',
        '## Art review','',
        'I reviewed front, side and elevated strips and the four warning silhouettes. The apron still looks stiff over the raised knee in open. The cast is easiest to judge in profile because the line foreshortens head-on.','']
    with open('out/notes.md','w') as doc:doc.write('\n'.join(lines))

def flight(file):
    worst=[]
    times=file.times['cast']
    mids=(times[1:]+times[:-1])/2
    for t in np.r_[np.arange(27,44,.0125),mids[(mids>27)&(mids<44)]]:
        f=file('cast',t)
        delta=f.p['cord']+f.r['cord']@(100*D)-f.p['hook']
        worst.append((length(delta),float(t)))
    print('cord socket max error mm',max(worst))
    return max(worst)[0]
