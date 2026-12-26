"""Inspect the binary provided to the runtime, including subframe FK and vertex travel."""
import numpy as np,json,struct,io
from PIL import Image
from control import *
raw=open('out/sw-catcher.glb','rb').read()
sz=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+sz]);buf=raw[28+sz:]
nodes=g['nodes'];ids={n['name']:i for i,n in enumerate(nodes)}
names={i:n['name'] for i,n in enumerate(nodes)}
def read(i):
    a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
    dim={'VEC3':3,'VEC2':2,'VEC4':4,'MAT4':16,'SCALAR':1}[a['type']]
    kind={5126:'f4',5121:'u1',5123:'u2',5125:'u4'}[a['componentType']]
    return np.frombuffer(buf,dtype='<'+kind,count=a['count']*dim,offset=a.get('byteOffset',0)+v.get('byteOffset',0)).reshape(-1,dim)
assert len(g['images'])==len(g['meshes'])==len(g['skins'])==1
im=g['images'][0];v=g['bufferViews'][im['bufferView']]
pic=Image.open(io.BytesIO(buf[v['byteOffset']:v['byteOffset']+v['byteLength']]))
print('texture',pic.size,pic.format)
assert pic.size==(1024,1024) and pic.format=='JPEG'
pr=g['meshes'][0]['primitives'][0]
att={k:read(v) for k,v in pr['attributes'].items()}
P=att['POSITION'];V=att['WEIGHTS_0'];J=att['JOINTS_0'];F=read(pr['indices']).reshape(-1,3)
assert {'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}==att.keys()
assert np.max(np.abs(V.sum(1)-1))<.0001
print('triangles',len(F),'bounds',P.min(0),P.max(0),'max weights',(V>0).sum(1).max())
assert not g.get('cameras') and len(F)<=3000
sk=g['skins'][0];joints=sk['joints'];inv=read(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
assert set(names[j] for j in joints)==set(B)
def mat(q):
    x,y,z,w=q/np.linalg.norm(q)
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def fk(t):
    a=np.searchsorted(ts,t,side='right').clip(1,len(ts)-1)-1
    interp=(t-ts[a])/(ts[a+1]-ts[a]);M={}
    for j in joints:
        nod=nodes[j];parent=B[names[j]][0]
        r=rotation[j]
        q=r[a]*(1-interp)+r[a+1]*interp
        tr=nod.get('translation',O)
        if names[j]=='hips':tr=ht[a]*(1-interp)+ht[a+1]*interp
        local=np.eye(4);local[:3,:3]=mat(q);local[:3,3]=tr
        M[j]=local if parent is None else M[ids[parent]]@local
    return np.stack([M[j] for j in joints])@inv
def posed(t,mask):
    A=(fk(t)[J[mask]]*V[mask,:,None,None]).sum(axis=1)
    return np.einsum('ijk,ik->ij',A[:,:3,:],np.c_[P[mask],np.ones(len(A))])
def toworld(Q):return np.stack([Q[:,0],Q[:,2],-Q[:,1]],axis=1)
assert [a['name'] for a in g['animations']]==['idle','walk']
for anim in g['animations']:
    name=anim['name'];fn,total=motions[name];rotation={}
    for c in anim['channels']:
        tar=c['target'];samp=anim['samplers'][c['sampler']];assert samp['interpolation']=='LINEAR'
        ts=read(samp['input'])[:,0].astype(float)*30
        d=read(samp['output']).astype(float)
        if tar['path']=='rotation':rotation[tar['node']]=d
        else:ht=d
        assert np.max(abs(d[0]-d[-1]))<1e-5
    assert set(rotation)==set(joints)
    assert abs(ts[-1]-total)<1e-5
    assert np.ptp(rotation[ids['root']],axis=0).max()<1e-7
    maxerr=0
    for t in range(total):
        pose=fn(t);pals=fk(t)
        for j,n in enumerate(joints):
            ctrl=names[n]
            rest=B[ctrl][1]
            now=pals[j]@vec(rest[0],rest[2],-rest[1],1)
            maxerr=max(maxerr,np.linalg.norm(now[:3]-toworld(pose.p[ctrl][None])[0]))
    print(name,'joints',len(joints),'max control error (mm)',maxerr*1000)
    assert maxerr<.0001
    if name=='walk':
        for s,k in sides:
            mask=(P[:,0]*s>.18)&(P[:,0]*s<.46)&(P[:,1]<.002)
            start=0 if s==1 else 15
            data=np.array([posed(t+start,mask)+vec(0,0,t/15) for t in np.arange(0,13.001,.125)])
            err=np.linalg.norm(data-data[0],axis=2).max()
            print(k,mask.sum(),'sole points, peak drift (mm)',err*1000)
            assert err<.015
# Connected components in position space and in UV space, then exact boundary distances.
def groups(positions):
    byvert={};root=list(range(len(F)))
    def top(i):
        while i!=root[i]:i=root[i]
        return i
    for i,t in enumerate(positions[F]):
        for v in t:
            root[top(i)]=top(byvert.setdefault(tuple(v),i))
    return np.array([top(i) for i in range(len(F))])
print('connected shells',len(set(groups(P))))
uv=att['TEXCOORD_0'].astype(float)*1024
group=groups(uv)
edges={}
for ct,tri in zip(group,uv[F]):
    for i in range(3):
        key=tuple(sorted((tuple(tri[i]),tuple(tri[i-1]))))
        if key in edges:del edges[key]
        else:edges[key]=ct
S,T=np.array(list(edges)).transpose(1,0,2)
group=np.array(list(edges.values()))
minimum=1e4
for j in range(0,len(S),120):
    delta=S[j:j+120,None]-S[None]
    axis=T-S
    proj=np.einsum('ijk,jk->ij',delta,axis)/np.maximum((axis**2).sum(1),1e-9)
    distances=np.linalg.norm(delta-np.clip(proj,0,1)[:,:,None]*axis,axis=-1)
    minimum=min(minimum,distances[group[j:j+120,None]!=group[None]].min())
print('islands',len(set(group)),'minimum gutter (px)',round(minimum,3))
assert minimum>=8
a=np.linalg.norm(np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]),axis=1)
b=np.linalg.det(uv[F][:,1:]-uv[F][:,:1])
print('density, min and median',np.sqrt(abs(b)/a).min(),np.median(np.sqrt(abs(b)/a)),'UV coverage',abs(b).sum()*.5/1024**2)
