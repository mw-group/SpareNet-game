"""Independent playback of the GLB samples and intervening SLERPs."""
from source import *
from choreography import lengths
from PIL import Image
from io import BytesIO
g,data=readfile('out/sw-moves-knotter.glb')
assert [i['name'] for i in g['animations']]==list(lengths)
assert all(g[k]==src[k] for k in src if k not in ['animations','buffers','bufferViews','accessors'])
assert src['accessors'][:7]==g['accessors'][:7] and src['bufferViews'][:8]==g['bufferViews'][:8]
end=src['bufferViews'][8]['byteOffset']
assert data[:end]==buf[:end] and len(data)==g['buffers'][0]['byteLength']
def block(i):return read(i,g,data).astype(float)
tex=g['bufferViews'][g['images'][0]['bufferView']]
img=Image.open(BytesIO(data[tex['byteOffset']:tex['byteOffset']+tex['byteLength']]))
P=block(0);F=block(5).astype(int).reshape(-1,3)
xyz,inv=np.unique(P,axis=0,return_inverse=True);adj=[set() for _ in xyz]
for a,b,c in inv.ravel()[F]:
    adj[a].update([b,c]);adj[b].update([c,a]);adj[c].update([a,b])
free=set(range(len(adj)));count=0
while free:
    part=[free.pop()]
    for i in part:
        for j in adj[i]:
            if j in free:free.remove(j);part.append(j)
    count+=1
W=np.zeros((len(P),len(names)))
for i,(js,ws) in enumerate(zip(block(3).astype(int),block(4))):
    for j,w in zip(js,ws):W[i,j]+=w
W=W[ix];mesh=np.column_stack([P[ix],np.ones(len(ix))])
class Clip:
    def __init__(self,ac):
        self.name=ac['name'];path={}
        for ch in ac['channels']:
            s=ac['samplers'][ch['sampler']]
            assert s['interpolation']=='LINEAR'
            i=Jids.index(ch['target']['node'])
            T=block(s['input']).ravel()
            if path:assert np.array_equal(T,self.T)
            self.T=T
            path[i,ch['target']['path']]=block(s['output'])
        self.q=np.array([path[i,'rotation'] for i in range(len(names))]).transpose(1,0,2)
        self.x=path[1,'translation']
        assert len(path)==35 and np.max(np.abs(self.q[:,0]-q0[0]))<1e-6
        assert T[0]==0 and abs(T[-1]*30-lengths[self.name])<1e-5 and np.all(np.diff(T)>0)
        assert np.max(np.abs(np.linalg.norm(self.q,axis=2)-1))<1e-5
        assert np.min((self.q[:-1]*self.q[1:]).sum(2))>0
    def play(self,frame):
        t=min(frame/30,self.T[-1])
        i=np.clip(np.searchsorted(self.T,t)-1,0,len(self.T)-2)
        u=(t-self.T[i])/(self.T[i+1]-self.T[i])
        a,b=self.q[i:i+2]
        ang=np.arccos(np.clip((unit(a)*unit(b)).sum(1),-1,1))[:,None]/np.pi
        q=((1-u)*a*np.sinc((1-u)*ang)+u*b*np.sinc(u*ang))/np.sinc(ang)
        x=x0.copy();x[1]=mix(*self.x[i:i+2],u)
        r=world(q,x)
        return r[:,:3,3]@M.T,(W@(r@ibm)[:,:3].reshape(len(names),12)).reshape(-1,3,4)
    def skin(self,t):
        p,w=self.play(t)
        return p,np.einsum('ijk,ik->ij',w,mesh)@M.T
clips={ac['name']:Clip(ac) for ac in g['animations']}
contacts=json.loads(Path('tmp/contacts.json').read_text())
def peak(n,u,v,fn):
    ts=np.arange(u,v+.0001,1/60)
    x=np.array([fn(*clips[n].skin(t)) for t in ts])
    speed=np.linalg.norm(np.diff(x,axis=0),axis=1)*1800
    k=speed.argmax()
    return (ts[k]+ts[k+1])/60,speed[k]
assert np.array_equal(clips['notice'].q[0],Qstart) and np.array_equal(clips['notice'].x[0],Tstart[1])
first=clips['notice'].skin(0)[1];looperrors=[];limits=defaultdict(list)
def norm(x):return np.linalg.norm(x,axis=-1)
def j(n):return names.index(n)
for n,clip in clips.items():
    L=lengths[n]
    if n not in ['rise','killed']:assert norm(clip.skin(0)[1]-first).max()<1e-5
    if n not in ['die','open','killed']:assert norm(clip.skin(L)[1]-first).max()<1e-5
    t=np.unique(np.r_[np.arange(0,L+.01,.25),np.round(clip.T*30,4)])
    dataX=[clip.skin(x) for x in t]
    joints=np.stack([a for a,b in dataX]);skin=np.stack([b for a,b in dataX])
    assert norm(joints[:,0]).max()<1e-6
    floor=skin[:,:,2].min()*1000
    slip=0.
    for k in sides:
        sole=skin[:,m.marks['sole'+k]]
        if n=='open':plant=t<=18
        elif n=='die':plant=t<=60
        elif n=='rise':plant=t>=18
        elif n=='killed':plant=np.zeros(len(t),bool)
        else:plant=t>=0
        slip=max(slip,norm(sole[plant]-first[m.marks['sole'+k]]).max(initial=0)*1000)
        # Track each individual contact patch through heel and toe roll.
        for pt in sole.transpose(1,0,2):
            grounded=pt[:,2]<.002
            for seg in np.split(pt,np.flatnonzero(grounded[:-1]!=grounded[1:])+1):
                if len(seg) and seg[0,2]<.002:slip=max(slip,norm(seg[:,:2]-seg[0,:2]).max()*1000)
        for kind,chain in [('knee',('leg','shin','foot')),('elbow',('arm','fore','hand'))]:
            a,b,c=[joints[:,j(h+k)] for h in chain]
            x,y=unit(a-b),unit(c-b)
            angle=np.degrees(np.arccos(np.clip((x*y).sum(1),-1,1)))
            axis=unit(np.cross(x,y))
            rot=np.degrees(np.arccos(np.clip((axis[1:]*axis[:-1]).sum(1),-1,1)))
            limits[kind].append((angle.min(),angle.max(),rot.max()))
    crossed=sum(any(('coat' in pair and ('arm' in pair or 'leg' in pair or 'cord' in pair)) for pair in c) for c in contacts[n].values())
    print(n,'samples',len(t),'min',round(floor,3),'slip',round(slip,3),'trunk',crossed,'any contact',sum(bool(c) for c in contacts[n].values()))
    if n=='noose':print('top of load',skin[(t>=12)&(t<=28),-338:,2].max())
    if n=='die':print('end ball floor',skin[-1,-338:,2].min())
    if n=='open':print('breast',joints[-1,j('chest')], 'ball floor',skin[-1,-338:,2].min())
    if n=='pulls':
        dt=.001
        seam=norm(skin[-1]-skin[0]).max()
        seamv=norm((clip.skin(dt)[1]-skin[0]+clip.skin(L-dt)[1]-skin[-1])*30/dt).max()
        print('seam',seam,seamv)
        assert seam<1e-6 and seamv<1e-5
    looperrors.append((n,len(t),slip,floor,crossed))
for k,val in limits.items():
    print(k,'min max angle',min(a for a,b,c in val),max(b for a,b,c in val),'max plane change',max(c for a,b,c in val))
for a,b in [('open','killed'),('killed','rise')]:
    print('link',a,b,norm(clips[a].skin(lengths[a])[1]-clips[b].skin(0)[1]).max())
def tips(x):
    return np.stack([x[m.marks['cordR'+str(k)][-1]].mean(0) for k in range(5)])
release=peak('noose',0,66,lambda p,x:p[j('gripR')])
lash=peak('slap',0,51,lambda p,x:tips(x).mean(0))
print('grip',release,'lash',lash)
print('grip at release',clips['noose'].skin(31.5)[0][j('gripR')])
print('slap',tips(clips['slap'].skin(20.625)[1]))
from study import hits
between=defaultdict(list)
for name,clip in clips.items():
    for t in (clip.T[:-1]+clip.T[1:])*15:
        h=hits(clip.skin(t)[1])
        if h:between[name].append((round(float(t),4),dict(h)))
    if between[name]:print('interframe',name,between[name][:30])
for a,b in [('open','killed'),('killed','rise')]:
    assert norm(clips[a].skin(lengths[a])[1]-clips[b].skin(0)[1]).max()<1e-6
def extent(k):
    e=limits[k]
    assert min(a for a,b,c in e)>1 and max(b for a,b,c in e)<179 and max(c for a,b,c in e)<90
    return f'{min(a for a,b,c in e):.1f}–{max(b for a,b,c in e):.1f}°'
def poseheight(n,t,b):
    return clips[n].skin(t)[0][j(b),2]
assert not any(between.values()) and not any(any(r.values()) for r in contacts.values())
assert all(slip<20 and z>-15 for n,nt,slip,z,c in looperrors)
assert abs(release[0]-1.05)<.01 and .6<=lash[0]<=.74
cross=tips(clips['slap'].skin(20.625)[1])[2]
assert abs(cross[0])<.03 and abs(cross[1]+1.6)<.03
thrust=peak('killed',0,48,lambda p,x:p[j('chest')])
load=max(clips['noose'].skin(t)[1][-338:,2].max() for t in np.arange(12,28.01,.25))
rows=[]
for n,nt,slip,z,c in looperrors:
    sole='airborne' if n=='killed' else '%.2f'%slip
    rows.append(f'| {n} | {lengths[n]/30:.2f} | {nt} | {sole} | {max(0,-z):.2f} | {c} |')
notes=f"""# The Knotter · motion set

{len(F):,} triangles, {count} closed shells (figure, kerchief knot, ball), one embedded {img.width} × {img.height} {img.format}. The original mesh, weights, UVs, normals, inverse bind matrices and image bytes match the reference. The 34 bones and rest transforms are unchanged. Only the nine new actions are present.

## Playback checks

The GLB was decoded independently at every frame, quarter frames and all additional keys. All channels use linear interpolation at 30 fps. Root translation is zero. No clip has a game travel interval. Slip includes the greatest displacement of a planted sole point and horizontal travel during heel or toe contact. Floor depth is positive downwards.

| Action | Seconds | Samples | Slip (mm) | Floor depth (mm) | Limb–trunk crossings |
|---|---:|---:|---:|---:|---:|
{chr(10).join(rows)}

- Knee angles span {extent('knee')} and elbows {extent('elbow')}. The largest change of bend plane between samples was {max(v[2] for l in limits.values() for v in l):.1f}°. No joint reversed. Triangle tests found no intersections between nonadjacent faces at {sum(len(c.T) for c in clips.values())} keyed poses and {sum(len(c.T)-1 for c in clips.values())} intervening midpoints.
- The pulls loop closes with {seam*1000:.3f} mm position error and {seamv:.6f} m/s velocity error. The open → killed → rise joins match exactly. All other shared endpoints match the first knots pose.
- In noose the load reaches {load:.3f} m. Peak gripR speed is {release[1]:.2f} m/s at {release[0]:.3f} s. Release is keyed at 1.050 s, {poseheight('noose',31.5,'gripR'):.3f} m high. The game supplies the loop.
- In slap the five fingertip centres move fastest as a group at {lash[0]:.3f} s ({lash[1]:.2f} m/s). At 0.688 s the middle strand is {-cross[1]:.3f} m forward and {cross[2]:.3f} m high. Speeds were sampled at 1,800 Hz.
- Open rests on the ball with the chest joint {poseheight('open',66,'chest'):.3f} m high. Killed reacts to the external sword from 0.600 s through the draw at 1.050 s. Peak chest response is {thrust[0]:.3f} s.

## Art review

I reviewed twelve evenly spaced poses per clip from the front, side and above the hero, plus black warnings at 6 m. The fine finger crossing in die is clearest from above. In profile the three outer strands move together on the shared finger chain.
"""
Path('out/notes.md').write_text(notes)
