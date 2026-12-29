"""Skin both delivered meshes at every original key and track edge stretch."""
import numpy as np
from verify import load,array

def rotation(q):
    x,y,z,w=q.T
    return np.stack([1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y),
                     2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-x*w),
                     2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)],1).reshape(-1,3,3)
def transforms(pair,clip):
    g,b=pair
    n=len(array(pair,clip['samplers'][0]['input'])) if clip else 1
    nodes=[g['nodes'][i]for i in g['skins'][0]['joints']]
    q=np.tile(np.array([v['rotation'] for v in nodes]),(n,1,1))
    t=np.tile(np.array([v['translation'] for v in nodes]),(n,1,1))
    par={j:i for i,v in enumerate(nodes) for j in v.get('children',[])}
    if clip:
        for channel in clip['channels']:
            target=channel['target'];field={'rotation':q,'translation':t}[target['path']]
            field[:,target['node']]=array(pair,clip['samplers'][channel['sampler']]['output'])
    M=np.zeros((n,len(nodes),4,4))
    M[:,:,:3,:3]=rotation(q.reshape(-1,4)).reshape(n,len(nodes),3,3)
    M[:,:,:3,3]=t
    M[:,:,3,3]=1
    M[:,0,:3,:3]*=nodes[0]['scale'][0]
    for i in range(1,len(nodes)):M[:,i]=M[:,par[i]]@M[:,i]
    bind=array(pair,0).reshape(-1,4,4).transpose(0,2,1)
    return (M@bind)[:,:,:3,:].astype('f')
def core(pair):
    p=[];w=[];j=[];f=[]
    for prim in pair[0]['meshes'][0]['primitives']:
        attrs=prim['attributes']
        f.append(array(pair,prim['indices']).reshape(-1,3).astype(int)+sum(map(len,p)))
        for out,n in zip([p,w,j],['POSITION','WEIGHTS_0','JOINTS_0']):out.append(array(pair,attrs[n]))
    p=np.concatenate(p);w=np.concatenate(w);j=np.concatenate(j);f=np.concatenate(f)
    E=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1),axis=0)
    L=np.linalg.norm(p[E[:,0]]-p[E[:,1]],axis=1)
    X=np.zeros((len(p),40,4),'f')
    for k in range(4):
        X[np.arange(len(p)),j[:,k],:3]+=p*w[:,k,None]
        X[np.arange(len(p)),j[:,k],3]+=w[:,k]
    X=X.reshape(len(p),-1)
    def animate(M):
        with np.errstate(divide='ignore',over='ignore',invalid='ignore'):
            out=(X@M.transpose(1,3,0,2).reshape(160,-1)).reshape(len(p),len(M),3)
        assert np.isfinite(out).all()
        return out
    assert abs(animate(transforms(pair,None))[:,0]-p).max()<.00001
    return p,E,L,animate

def check():
    pair=load('out/cv-cop-2.glb')
    far=load('out/cv-cop-2-far.glb')
    total=0
    for asset in [pair,far]:
        p,e,d,animate=core(asset)
        print('Rest position reproduced to 0.01 mm. Vertices',len(p))
        total=0;maximum=0
        for clip in pair[0]['animations']:
            M=transforms(pair,clip);total+=len(M)
            poses=animate(M)
            assert np.isfinite(poses).all()
            for k in range(0,len(M),20):
                a,b=e.T
                v=poses[a,k:k+20]-poses[b,k:k+20]
                now=np.sqrt(np.einsum('ijk,ijk->ij',v,v))
                dev=now-d[:,None]
                if dev.max()>maximum:
                    idx,f=np.unravel_index(dev.argmax(),dev.shape)
                    maximum=dev.max();critical=(clip['name'],k+f,p[a[idx]],p[b[idx]],d[idx],now[idx,f])
        print('Key samples',total,'largest extension',maximum,critical)
    return total
if __name__=='__main__':check()
