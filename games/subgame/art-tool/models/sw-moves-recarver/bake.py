"""Bake controller channels to the unchanged reference joint bases."""
from tweak import *
import copy
out='out/sw-moves-recarver.glb'
def turnangle(x,y,z):
    return atan2(z@np.cross(x,y),x@y)
def rotate(z,th):
    x,y,w=z
    return cos(th)*I+(1-cos(th))*np.outer(z,z)+sin(th)*np.array([[0,-w,y],[w,0,-x],[-y,x,0]])
def smooth_roll(c,fs,ts):
    # Stabilise the radius and tool about their own long axes. IK fixes the
    # endpoints. Near parallel axes the inferred twist is underdetermined.
    def filt(q,w):
        n=len(w)//2
        return np.convolve(np.pad(q,(n,n),'edge'),np.array(w)/sum(w),'valid')
    for k,s in sides.items():
        arm,fore,hand,tool=[n+k for n in ('arm','fore','hand','grip')]
        prev=None;roll=[];radius=[];tau=[];F=[];G=[]
        for f in fs:
            z=f.rot[fore]@down[k]
            ref=unit(np.cross(f.rot[arm]@np.cross(down[k],-Y),z));F.append((z,ref))
            radius.append(turnangle(ref,-f.rot[fore]@Y,z));tau.append(turnangle(ref,-f.rot[hand]@Y,z))
            a=-s*f.rot[tool]@Y
            b=f.rot[tool]@down[k]
            if prev is None:y=b
            else:
                # Shortest-arc parallel transport
                p,u=prev
                y=unit(u-((u@a)/(1+p@a))*(p+a))
            prev=a,y;G.append((a,y))
            roll.append(turnangle(y,b,a))
        # Smooth a bounded wrist swivel. Pole flips cannot twist the mesh.
        tau=np.array(tau)
        tau=filt(np.clip(tau,-1.82,1.82),[1,2,3,4,5,4,3,2,1])
        radius=filt(np.clip(radius,-1.02,1.02),[1,2,3,4,5,4,3,2,1])
        # The mallet face and the flat edge are symmetrical. Match the
        # contact normal exactly and distribute the grip roll between beats.
        pinned={ts[0]:roll[0],ts[-1]:roll[-1]}
        if k=='L':
            for t in c.taps:
                j=np.argmin(abs(ts-t));a,y=G[j]
                u=fs[j].rot['gripR']@Y
                pinned[t]=turnangle(y,axes(a,u)[:,1],a)
        elif c.lock:
            j=np.searchsorted(ts,c.lock[0]);h=np.searchsorted(ts,c.lock[1],side='right')-1
            for index in [j,h]:pinned[ts[index]]=roll[index]
        for j in range(10,len(ts)-7,10):
            if min(abs(ts[j]-t) for t in pinned)>3:
                pinned[ts[j]]=roll[j]
        if c.lock and k=='R':
            pinned={t:b for t,b in pinned.items() if t<=c.lock[0] or t>=c.lock[1]-.4}
        track={}
        val=pinned[ts[0]]
        for t in sorted(pinned):
            val+=atan2(sin(pinned[t]-val),cos(pinned[t]-val))
            track[t]=v(val)
        curve=Track(track);sm=[curve(t)[0] for t in ts]
        for i,(f,t) in enumerate(zip(fs,ts)):
            if t==0 or t==c.N:continue
            if c.lock and c.lock[0]<=t<=c.lock[1] and k=='R':continue
            z,y=F[i];a,b=G[i]
            w=smooth(min(t,c.N-t)/2)
            if c.lock and k=='R':
                w*=smooth(max(c.lock[0]-t,t-c.lock[1])/1.75)
            for n,th in [(fore,radius[i]),(hand,tau[i])]:
                d=turnangle(-f.rot[n]@Y,rotate(z,th)@y,z)
                f.rot[n]=rotate(z,w*d)@f.rot[n]
            d=turnangle(f.rot[tool]@down[k],rotate(a,sm[i])@b,a)
            f.rot[tool]=rotate(a,d*w)@f.rot[tool]
def frames(c):
    # Half exposures plus tool contact and release keys
    beats={'chisel':[40,71],'cross':[40,52],'peck':[26],'drop':[11,78],'hurt':[2],'hurt2':[1]}
    extra=[t+j*.25 for t in beats.get(c.name,[]) for j in range(24)]
    ts=np.unique(np.r_[np.arange(0,c.N+.01,.5),.1,c.N-.1,c.taps,extra])
    fs=[c.pose(t) for t in ts]
    smooth_roll(c,fs,ts)
    if c.start is c.end or c.name in ['drop','rise','open','killed']:
        fs[1]=fs[0];fs[-2]=fs[-1]
    return ts,fs
def write():
    g=copy.deepcopy(src.doc)
    # Everything up to the first time accessor belongs to the accepted asset.
    i=g['animations'][0]['samplers'][0]['input'];j=g['accessors'][i]['bufferView']
    buf=bytearray(src.data[:g['bufferViews'][j]['byteOffset']])
    g['bufferViews']=g['bufferViews'][:j];g['accessors']=g['accessors'][:i];g['animations']=[]
    def add(q,ty):
        q=np.ascontiguousarray(q,dtype='<f4')
        a=dict(bufferView=len(g['bufferViews']),componentType=5126,count=len(q),type=ty)
        if ty=='SCALAR':a.update(min=[0.],max=[float(q[-1])])
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=q.nbytes))
        g['accessors'].append(a);buf.extend(q.tobytes())
        return len(g['accessors'])-1
    for c in clips.values():
        ts,fs=frames(c)
        an=dict(name=c.name,channels=[],samplers=[]);g['animations'].append(an)
        time=add(ts/30,'SCALAR')
        def track(path,q):
            an['channels'].append(dict(sampler=len(an['samplers']),target=dict(node=1+names.index(n),path=path)))
            an['samplers'].append(dict(input=time,output=add(q,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for n,(p,a,b) in bones.items():
            rs=[]
            for f in fs:
                q=quaternion(basis[p].T@f.rot[p].T@f.rot[n]@basis[n] if p else I)
                if rs and q@rs[-1]<0:q=-q
                rs.append(q)
            track('rotation',rs)
            if n=='hips':track('translation',[swap@f.pos[n] for f in fs])
            if n=='gripR':
                track('translation',[basis[p].T@f.rot[p].T@(f.pos[n]-f.pos[p]) for f in fs])
    g['buffers']=[dict(byteLength=len(buf))]
    data=json.dumps(g,separators=(',',':')).encode()
    data+=b' '*(-len(data)%4)
    open(out,'wb').write(struct.pack('<4sIII4s',b'glTF',2,28+len(data)+len(buf),len(data),b'JSON')+data+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def read():
    asset=File(out)
    for k in ('meshes','nodes','skins','materials','images','textures'):assert asset.doc[k]==src.doc[k]
    assert asset.data[:904092]==src.data[:904092]
    res={}
    for an in asset.doc['animations']:
        t,tr=asset.tracks(an)
        c=clips[an['name']]
        assert len(tr)==27 and abs(t[-1]-c.N)<1e-4 and np.all(np.diff(t)>0)
        res[c.name]=(np.round(t,4),[asset.pose(tr,i) for i in range(len(t))])
    return res
if __name__=='__main__':write();read()
