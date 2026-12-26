"""Independent decoder and motion readings. Uses the binary values in the delivered GLB."""
from motion import *
file=unpack('out/sw-moves-striker.glb');g=file[0]
for k in ['nodes','meshes','skins','images','textures','materials','scenes']:assert gs[k]==g[k]
assert g['accessors'][:13]==gs['accessors'][:13]
for i in range(14):
    assert g['bufferViews'][i]==gs['bufferViews'][i]
    assert chunk(file,i)==chunk(src,i)
assert [a['name'] for a in g['animations']]==list(clips)
data={}
for a in g['animations']:
    n=a['name'];ts,tr=tracks(file,a)
    assert len(tr)==48 and all(sm['interpolation']=='LINEAR' for sm in a['samplers'])
    assert np.all(np.diff(ts)>0) and ts[0]==0 and abs(ts[-1]-clips[n])<.001
    assert not np.any(tr['root','translation']) and np.max(np.ptp(tr['root','rotation'],axis=0))==0
    ts=np.round(ts,5)
    scales=np.array([g['nodes'][ids[k]].get('scale',[1,1,1]) for k in names])
    data[n]=ts,np.stack([tr[k,'translation'] for k in names],axis=1),np.stack([tr[k,'rotation'] for k in names],axis=1)
ibm=read(file,skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float)
ibm=ibm[[skin['joints'].index(ids[k]) for k in names]]
parent=[names.index(bones[k][0]) if k!='root' else None for k in names]
def decode(n,t):
    ts,loc,q=data[n]
    i=min(len(ts)-2,max(0,np.searchsorted(ts,t)-1))
    a=np.clip((t-ts[i])/(ts[i+1]-ts[i]),0,1)
    c=np.arccos(np.clip((q[i]*q[i+1]).sum(1),-1,1))
    quat=q[i]*((1-a)*np.sinc((1-a)*c/pi))[:,None]+q[i+1]*(a*np.sinc(a*c/pi))[:,None]
    x,y,z,w=(quat/np.linalg.norm(quat,axis=1)[:,None]).T
    R=np.array([[1-2*y*y-2*z*z,2*x*y-2*w*z,2*x*z+2*w*y],[2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x],[2*x*z-2*w*y,2*y*z+2*w*x,1-2*x*x-2*y*y]]).transpose(2,0,1)
    M=np.tile(np.eye(4),(len(names),1,1));M[:,:3,:3]=R*scales[:,None,:];M[:,:3,3]=mix(loc[i],loc[i+1],a)
    for j,k in enumerate(parent[1:],1):M[j]=M[k]@M[j]
    sk=M@ibm
    rot=G@sk[:,:3,:3]@G.T
    pos=sk[:,:3,3]@G.T+(rot@np.stack([origin(k) for k in names])[:,:,None])[:,:,0]
    p=Pose();p.update(dict(zip(names,zip(pos,rot))));return p
sole={k:np.flatnonzero((body.W[:,names.index('foot'+k)]>.999)&(body.P[:,2]<.102)) for k in 'RL'}
def slip(P,n,t,band=.005,verbose=False):
    mx=0
    for k,idx in sole.items():
        a=P[:,idx].copy();a[:,:,1]+=np.array([travel(n,s) for s in t])[:,None]
        m=0;best=None
        for j,samples in enumerate(a.transpose(1,0,2)):
            contact=np.flatnonzero(samples[:,2]<band)
            for group in np.split(contact,np.flatnonzero(np.diff(contact)>1)+1):
                if len(group)<2:continue
                dist=norm(np.ptp(samples[group,:2],axis=0))
                if dist>m:m=dist;best=(j,t[group[0]],t[group[-1]],samples[group[0]].round(3),samples[group[-1]].round(3))
        mx=max(mx,m)
        if verbose:print(n,k,round(m*1000,2),best)
    return mx
