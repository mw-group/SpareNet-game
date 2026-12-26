import numpy as np, json,struct
from control import *
from geometry import body,cabinet
blob=open('out/sw-shutin.glb','rb').read()
chunk=int.from_bytes(blob[12:16],'little')
g=json.loads(blob[20:20+chunk]);buf=blob[28+chunk:]
def access(i):
    a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
    n=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)[a['type']]
    return np.frombuffer(buf,dtype={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']],count=n*a['count'],offset=b.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
def charts(tris):
    edges={};cc=list(range(len(tris)))
    def find(i):
        while i!=cc[i]:
            i=cc[i]
        return i
    for i,tri in enumerate(tris):
        for j in range(3):
            e=tuple(sorted([tuple(tri[j]),tuple(tri[(j+1)%3])]))
            if e in edges:cc[find(i)]=find(edges[e])
            else:edges[e]=i
    islands={}
    for i in range(len(tris)):islands.setdefault(find(i),[]).append(i)
    boxes=[]
    for ids in islands.values():
        pts=tris[ids].reshape(-1,2)
        boxes.append([*pts.min(0),*pts.max(0)])
    print(len(boxes),'UV islands')
    for i,(x,y,u,t) in enumerate(boxes):
        for bx,by,bu,bt in boxes[:i]:
            d=np.hypot(max(0,x-bu,bx-u),max(0,y-bt,by-t))
            if d<7.999:print('tight',np.round([x,y,u,t],2),np.round([bx,by,bu,bt],2),round(d,1))
def rot(q):
    x,y,z,w=q/np.linalg.norm(q)
    return np.array([[1-2*(y*y+z*z),2*x*y-2*z*w,2*x*z+2*y*w],[2*x*y+2*z*w,1-2*(x*x+z*z),2*y*z-2*x*w],[2*x*z-2*y*w,2*y*z+2*x*w,1-2*(x*x+y*y)]])
joints=g['skins'][0]['joints']
ibm=access(g['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
def sample(clip,time):
    props={}
    for c in clip['channels']:
        tar=c['target']
        assert tar['node'] in joints
        sampler=clip['samplers'][c['sampler']]
        assert sampler['interpolation']=='LINEAR'
        ts=access(sampler['input'])[:,0];values=access(sampler['output'])
        i=max(1,min(ts.searchsorted(time),len(ts)-1))
        f=(time-ts[i-1])/(ts[i]-ts[i-1]);x,y=values[i-1].astype(float),values[i].astype(float)
        if tar['path']=='rotation' and x@y<0:y=-y
        props.setdefault(tar['node'],{})[tar['path']]=mix(x,y,f)
    assert len(props)==len(joints)
    result={}
    def evaluate(i,G):
        n={**g['nodes'][i],**props.get(i,{})}
        mat=np.eye(4);mat[:3,:3]=rot(np.array(n.get('rotation',(0,0,0,1))))@np.diag(n.get('scale',(1,1,1)))
        mat[:3,3]=n.get('translation',O)
        result[i]=G@mat
        for j in n.get('children',[]):evaluate(j,G@mat)
    for i in g['scenes'][0]['nodes']:evaluate(i,np.eye(4))
    return np.stack([result[i] for i in joints])@ibm
def readmesh(m):
    p=m['primitives'][0];a={n:access(i) for n,i in p['attributes'].items()}
    print(m['name'],list(a),np.max((a['WEIGHTS_0']>0).sum(1)))
    assert set(a)==set(['POSITION','NORMAL','JOINTS_0','WEIGHTS_0','TEXCOORD_0'])
    return a,access(p['indices']).reshape(-1,3)
def skin(a,T):
    L=np.einsum('ij,ijkl->ikl',a['WEIGHTS_0'],T[a['JOINTS_0']])
    q=np.einsum('ijk,ik->ij',L[:,:3,:3],a['POSITION'])+L[:,:3,3]
    return q[:,[0,2,1]]*v(1,-1,1)
if __name__=='__main__':
    ms=[readmesh(m) for m in g['meshes']]
    uv=np.concatenate([a['TEXCOORD_0'][f]*1024 for a,f in ms])
    print('UV area',np.abs(np.linalg.det(uv[:,:2]-uv[:,2:3])).sum()*.5/1024**2)
    charts(uv)
    print('triangles',len(uv),len(blob),'bytes')
    src={'body':body(),'case':cabinet()}
    mapping=[]
    for mesh,(a,_) in zip(g['meshes'],ms):
        m=src[mesh['name']];idx={tuple(np.round(p,5)):i for i,p in enumerate(m.V)}
        x=skin(a,np.tile(np.eye(4),(22,1,1)))
        mapping.append([idx[tuple(np.round(p,5))] if tuple(np.round(p,5)) in idx else np.argmin(np.linalg.norm(m.V-p,axis=1)) for p in x])
    for clip in g['animations']:
        n=clip['name'];errs=[];slips=[]
        for t in np.linspace(0,lengths[n],20):
            T=sample(clip,t/30)
            for mesh,(a,_),ind in zip(g['meshes'],ms,mapping):
                m=src[mesh['name']]
                err=skin(a,T)-deformed(m,motion(n,t))[ind]
                errs.append(np.max(np.linalg.norm(err,axis=1)))
        print(n,'max sample discrepancy in m',max(errs))
        if n=='walk':
            for k,offset in [('L',0),('R',19.5)]:
                j=[g['nodes'][i]['name'] for i in joints].index('foot'+k)
                for u in np.arange(0,19.501,.125):
                    T=sample(clip,(u+offset)/30)[j]
                    a=legrest(k)[2]
                    p=T@np.r_[a[0],a[2],-a[1],1.]
                    slips.append(np.linalg.norm(p[:3]-v(S[k]*.205,.115,-.04*(u-9.75))))
            print('max contact error in mm',max(slips)*1e3)
