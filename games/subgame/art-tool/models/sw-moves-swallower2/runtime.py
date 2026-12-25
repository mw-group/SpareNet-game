"""Independent glTF sampler. Reconstruct joint matrices from runtime TRS
and inverse binds. Return world deltas in Blender coordinates."""
from asset import *
def matrix(t,r,s):
    x,y,z,w=np.moveaxis(r/np.linalg.norm(r,axis=-1,keepdims=True),-1,0)
    a=np.zeros(r.shape+(4,))
    a[...,3,3]=1
    a[...,:3,3]=t
    a[...,0,0]=1-2*(y*y+z*z); a[...,0,1]=2*(x*y-z*w);a[...,0,2]=2*(x*z+y*w)
    a[...,1,0]=2*(x*y+z*w); a[...,1,1]=1-2*(x*x+z*z);a[...,1,2]=2*(y*z-x*w)
    a[...,2,0]=2*(x*z-y*w); a[...,2,1]=2*(y*z+x*w);a[...,2,2]=1-2*(x*x+y*y)
    a[...,:3,:3]*=s[...,None,:]
    return a
def palette(g,buf,anim,t):
    t=np.atleast_1d(t)
    nodes=g['nodes']
    def defaults(key,value):
        return np.broadcast_to(np.array([n.get(key,value) for n in nodes],float),(len(t),len(nodes),len(value))).copy()
    data=dict(translation=defaults('translation',O),rotation=defaults('rotation',[0,0,0,1]),scale=defaults('scale',[1,1,1]))
    for c in anim['channels']:
        path=c['target']['path'];sam=anim['samplers'][c['sampler']]
        assert sam['interpolation']=='LINEAR'
        keys=acc(sam['input'],g,buf).astype(float).ravel()*30
        A=acc(sam['output'],g,buf).astype(float)
        i=np.clip(np.searchsorted(keys,t)-1,0,len(keys)-2)
        f=np.clip((t-keys[i])/(keys[i+1]-keys[i]),0,1)[:,None]
        a,b=A[i],A[i+1]
        if path=='rotation':
            dot=(a*b).sum(1,keepdims=True)
            assert dot.min()>-1e-6
            theta=np.arccos(np.clip(dot,-1,1))
            inv=np.sinc(theta/pi)
            val=((1-f)*np.sinc((1-f)*theta/pi)*a+f*np.sinc(f*theta/pi)*b)/inv
        else:val=a+(b-a)*f
        data[path][:,c['target']['node']]=val
    M=matrix(data['translation'],data['rotation'],data['scale'])
    def visit(i,parent=None):
        if parent is not None:M[:,i]=M[:,parent]@M[:,i]
        for j in nodes[i].get('children',[]):visit(j,i)
    for i in g['scenes'][0]['nodes']:visit(i)
    ib=acc(g['skins'][0]['inverseBindMatrices'],g,buf).reshape(-1,4,4).transpose(0,2,1)
    conversion=np.eye(4);conversion[:3,:3]=G
    return (conversion.T@(M[:,g['skins'][0]['joints']]@ib)[:,np.argsort(jointmap)]@conversion)[:,:,:3,:]
hom=np.column_stack((P,np.ones(len(P))))
def deform(m):
    skin_mats=np.einsum('nb,bij->nij',W,m)
    xyz=np.einsum('nij,nj->ni',skin_mats,hom)
    assert np.isfinite(xyz).all()
    return xyz
def point(ms,n,tip=False):
    return ms[:,list(bones).index(n)]@np.r_[bones[n][2 if tip else 1],1]
def travel_at(n,t,travel):
    d,a,b=travel.get(n,(0,0,1))
    return -Y*d*np.clip((np.atleast_1d(t)[:,None]/30-a)/(b-a),0,1)
if __name__=='__main__':
    from motion import *
    g,b=read('out/sw-moves-swallower2.glb')
    for a in g['animations']:
        n=a['name']
        t=np.asarray(keys(n))
        M=palette(g,b,a,t)
        diff=np.abs(M-np.array([sample_motion(n,f).matrices() for f in t]))
        print(n,diff.max(),t[np.unravel_index(diff.argmax(),diff.shape)[0]],'bone',list(bones)[np.unravel_index(diff.argmax(),diff.shape)[1]])
