"""Independent glTF player. Read the bytes back, interpolate local TRS, evaluate
world transforms and multiply by the original inverse bind palette."""
from metrics import *
doc,raw=read(output)
for field in ('nodes','meshes','skins','materials','images','samplers','textures','scenes','extensionsUsed'):
    assert doc[field]==g[field]
assert doc['accessors'][:13]==g['accessors'][:13] and doc['bufferViews'][:14]==g['bufferViews'][:14]
assert view(6,doc,raw)==view(6) and raw[:1074420]==buf[:1074420]
assert [a['name'] for a in doc['animations']]==list(clips)
nodes=g['nodes']
J=[n['name'] for n in nodes]
ids=np.array([J.index(n) for n in bones])
parents={ch:i for i,n in enumerate(nodes) for ch in n.get('children',[])}
skin=g['skins'][0]
ib=acc(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float)
ib=ib[[skin['joints'].index(i) for i in ids]]
bind=np.linalg.inv(ib)
C=np.eye(4);C[:3,:3]=[X,Z,-Y]
B=C.T@bind
rest=np.array([np.concatenate([j.get('translation',O),j.get('rotation',(0,0,0,1)),j.get('scale',(1,1,1))]) for j in nodes],float)
def parse(g,buf):
    for a in g['animations']:
        ts=acc(a['samplers'][0]['input'],g,buf).ravel().astype(float)*30
        ts=np.round(ts,4)
        n=a['name']
        keys=np.tile(rest,(len(ts),1,1))
        keyed=set()
        for c in a['channels']:
            ch=c['target'];path=ch['path'];i=ch['node']
            s=a['samplers'][c['sampler']]
            assert s['interpolation']=='LINEAR' and s['input']==a['samplers'][0]['input']
            vals=acc(s['output'],g,buf)
            if path=='rotation':
                assert np.all((vals[:-1]*vals[1:]).sum(1)>0)
                keyed.add(J[i])
            keys[:,i,{'rotation':slice(3,7),'translation':slice(3),'scale':slice(7,10)}[path]]=vals
        if n in clips:
            assert set(bones)==keyed and abs(ts[-1]-clips[n])<1e-4
            assert np.isin(np.arange(clips[n]+1),ts).all()
            assert np.array_equal(keys[:,J.index('root')],np.tile(rest[J.index('root')],(len(ts),1)))
        yield n,(ts,keys)
bank=dict(parse(g,buf));bank.update(parse(doc,raw))
def matrices(n,frames):
    ts,K=bank[n]
    i=np.clip(np.searchsorted(ts,frames)-1,0,len(ts)-2)
    a,b=K[i],K[i+1]
    t=((frames-ts[i])/(ts[i+1]-ts[i]))[:,None,None]
    vals=lerp(a,b,t)
    u,w=a[:,:,3:7],b[:,:,3:7]
    ang=np.arccos(np.clip((u*w).sum(-1,keepdims=True),0,.9999999999))
    r=(u*np.sin(ang*(1-t))+w*np.sin(ang*t))/np.sin(ang)
    x,y,z,w=(r/np.linalg.norm(r,axis=-1,keepdims=True)).transpose(2,0,1)
    M=np.tile(np.eye(4),(len(i),len(J),1,1))
    M[:,:,:3,3]=vals[:,:,:3]
    M[:,:,:3,:3]=np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),
        2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1).reshape(len(i),len(J),3,3)*vals[:,:,None,7:10]
    for j in ids:
        if j in parents:M[:,j]=M[:,parents[j]]@M[:,j]
    return (C.T@M[:,ids]@ib@C)[:,:,:3]
def player(n,frames):
    for t,matrix in zip(frames,matrices(n,np.array(frames))):
        m=int(n=='retch' and t>=78)
        p,_,w,_=meshes[m]
        yield deform_mat(matrix,p,w),m

def links():
    tests=[('weigh',120,'weigh',0),('eat',60,'eat',0),('notice',0,'weigh',0),('armback',0,'armsweep',37.5),
          ('killed',0,'open',66),('killed',48,'open',66),('rise',0,'open',66),('retch',120,'float',0)]
    for n in clips:
        if n not in ('weigh','notice','armback','eat','killed','rise'):tests.append((n,0,'idle',0))
        if n not in ('weigh','eat','open','killed','retch'):tests.append((n,clips[n],'idle',0))
    errs=[]
    for n,t,a,u in tests:
        m=int(a=='float')
        p=next(player(n,[t]))[0];q=next(player(a,[u]))[0] if m==0 else deform_mat(matrices(a,np.array([u]))[0],meshes[m][0],meshes[m][2])
        err=np.linalg.norm(p-q,axis=1).max()
        if err>1e-5:print('link',n,t,a,u,err)
        errs.append(err)
    return max(errs)
if __name__=='__main__':
    print('transitions', links())
    for n in clips:
        times=bank[n][0]
        M=matrices(n,times)
        err=max(abs(m-sample(n,t).matrices()).max() for m,t in zip(M,times))
        print(n,err)
