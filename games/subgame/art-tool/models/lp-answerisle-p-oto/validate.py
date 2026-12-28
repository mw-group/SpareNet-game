# Validate the actual GLB without relying on Blender's choice of bone tails or
# its quaternion interpolation. Sample four times per 24 fps frame.
from mathutils import Quaternion
def skin_check(file,reference=False):
    pair=loadglb(file)
    doc,raw=pair
    sk=doc['skins'][0];nodes=doc['nodes']
    ib=readacc(pair,sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    p=doc['meshes'][0]['primitives'][0]
    att={name:readacc(pair,i) for name,i in p['attributes'].items()}
    xyz,orig,remap=np.unique(att['POSITION'],axis=0,return_index=True,return_inverse=True)
    if reference:
        # The old remeshed prototype has coincident vertices with differing
        # weight sets. Retain every sample to measure its lowest footprint.
        xyz=att['POSITION']
        orig=remap=np.arange(len(xyz))
    xyz4=np.column_stack([xyz,np.ones(len(xyz))])
    remap=remap.flatten()
    tris=remap[readacc(pair,p['indices']).flatten()].reshape(-1,3).tolist()
    weights=att['WEIGHTS_0'][orig]
    joints=att['JOINTS_0'][orig]
    assert np.array_equal(weights[remap],att['WEIGHTS_0']) and np.array_equal(joints[remap],att['JOINTS_0'])
    if reference:weights=weights.astype(float)/255
    parents={c:i for i,n in enumerate(nodes) for c in n.get('children',[])}
    def quat(q):return Quaternion((q[3],q[0],q[1],q[2])).normalized()
    bind=[(Vector(n.get('translation',[0]*3)),quat(n.get('rotation',[0,0,0,1])),Vector(n.get('scale',[1]*3))) for n in nodes]
    def matrices(trs):
        memo={}
        def world(i):
            if i not in memo:
                local=Matrix.LocRotScale(*trs[i])
                memo[i]=world(parents[i])@local if i in parents else local
            return memo[i]
        return np.asarray([world(i) for i in sk['joints']])@ib
    assert abs(matrices(bind)-np.eye(4)).max()<2e-6
    blended=np.zeros((len(xyz),len(sk['joints'])))
    for i in range(4):blended[np.arange(len(xyz)),joints[:,i]]+=weights[:,i]
    def frame(channels,t):
        rest=[list(q) for q in bind]
        for node,path,ts,vals,hold in channels:
            k=max(0,int(np.searchsorted(ts,t,side='right')-1))
            j=min(len(ts)-1,k+1)
            fac=0 if j==k or hold else max(0.,min(1.,float((t-ts[k])/(ts[j]-ts[k]))))
            if path=='rotation':
                rest[node][1]=quat(vals[k]).slerp(quat(vals[j]),fac)
            else:rest[node][0 if path=='translation' else 2]=Vector(vals[k]).lerp(Vector(vals[j]),fac)
        mat=matrices(rest)[:,:3]
        return np.einsum('nij,nj->ni',(blended@mat.reshape(-1,12)).reshape(-1,3,4),xyz4)
    count=0;problems=0;floor={}
    for action in doc['animations']:
        if reference and action['name']!='pick':continue
        channels=[]
        for ch in action['channels']:
            target=ch['target'];s=action['samplers'][ch['sampler']]
            ts=readacc(pair,s['input']).ravel().astype('d')
            channels.append((target['node'],target['path'],ts,readacc(pair,s['output']),s.get('interpolation')=='STEP'))
        t1=max(ts[-1] for _,_,ts,_,_ in channels)
        results=[];lowest=(1,None)
        for t in np.linspace(0,t1,round(t1*96)+1):
            loc=frame(channels,t)
            hits=0 if reference else intersections(loc,tris)
            if loc[:,1].min()<lowest[0]:lowest=loc[:,1].min(),xyz4[loc[:,1].argmin()]
            results.append((hits,loc[:,1].min(),t))
        floor[action['name']]=float(lowest[0])
        if not reference:
            print('Runtime check',action['name'],len(results),'worst intersections',max(h for h,y,t in results),'min y',round(float(lowest[0]),5))
        count+=len(results)
        problems+=sum(1 for h,y,t in results if h>0)
    if not reference:print('Checked',count,'poses, overlap in',problems)
    return count,problems,floor
count,issues,minY=skin_check(dst)
source_floor=skin_check(src,True)[2]
assert issues==0
