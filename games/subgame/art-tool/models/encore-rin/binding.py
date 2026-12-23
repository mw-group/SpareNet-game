# Resolve bind matrices and sample the exported channels themselves.
def inspect_bind(gl,access):
    import numpy as np
    nodes=gl['nodes'];skin=gl['skins'][0]
    joints=skin['joints'];names=[nodes[j]['name'] for j in joints]
    inverse=access(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    parent={c:i for i,n in enumerate(nodes) for c in n.get('children',[])}
    def matrix(n):
        x,y,z,w=n.get('rotation',[0,0,0,1])
        m=np.eye(4)
        m[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
            [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
            [2*(x*z-y*w),2*(z*y+x*w),1-2*(x*x+y*y)]])*n.get('scale',[1,1,1])
        m[:3,3]=n.get('translation',[0,0,0])
        return m
    def sample(t=None):
        n=[dict(a) for a in nodes]
        if t!=None:
            act=gl['animations'][0]
            for chan in act['channels']:
                target=chan['target'];s=act['samplers'][chan['sampler']]
                times=access(s['input']).ravel();vals=access(s['output'])
                n[target['node']][target['path']]=vals[np.argmin(abs(times-t))].astype(float)
        def get(i):
            m=matrix(n[i])
            return get(parent[i])@m if i in parent else m
        return np.stack([get(i) for i in joints])
    base=sample()
    print('rest error',abs(base@inverse-np.eye(4)).max())
    assert np.max(abs(base@inverse-np.eye(4)))<.0001
    for i,name in enumerate(names):
        if name.endswith('L'):
            err=max(abs(base[i,:3,3]*[-1,1,1]-base[names.index(name[:-1]+'R'),:3,3]))
            assert err<.00001,(name,err)
    a=gl['meshes'][0]['primitives'][0]['attributes']
    p=access(a['POSITION']);weights=access(a['WEIGHTS_0']);ids=access(a['JOINTS_0'])
    samples=[]
    for t in (0,1,2):
        m=sample(t)
        skinning=np.einsum('ik,ikab->iab',weights,(m@inverse)[ids])
        points=np.einsum('iab,ib->ia',skinning,np.column_stack((p,np.ones(len(p)))))
        print('time',t,'left wrist',np.round(m[names.index('handL'),:3,3],4),'foot level',points[:,1].min())
        samples.append(points)
    print('loop mismatch',np.max(abs(samples[2]-samples[0])),'breathing motion',np.max(abs(samples[1]-samples[0])))
if __name__=='__main__':
    exec(open("verify.py").read().replace("return len(tris),len(sizes)","inspect_bind(gl,access)"))
