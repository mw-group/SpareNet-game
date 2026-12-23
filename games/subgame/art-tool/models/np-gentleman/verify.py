"""Re-open the actual binary. Evaluate all exported vertex weights and sampled
transforms independently of Blender's animation system."""
import json,struct,sys
from pathlib import Path
import numpy as np
import motion
data=Path('out/np-gentleman.glb').read_bytes()
assert data[:4]==b'glTF'
n=struct.unpack_from('<I',data,12)[0]
doc=json.loads(data[20:20+n])
blob=data[n+28:]
nodes=doc['nodes']
def read(i):
    a=doc['accessors'][i]
    b=doc['bufferViews'][a['bufferView']]
    offset=b.get('byteOffset',0)+a.get('byteOffset',0)
    ty={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]
    nc={'VEC3':3,'MAT4':16,'SCALAR':1,'VEC2':2,'VEC4':4}[a['type']]
    val=np.frombuffer(blob,dtype=ty,count=a['count']*nc,offset=offset)
    return val.reshape((-1,nc))
mesh=doc['meshes'][0]
prim=mesh['primitives'][0]
attr=prim['attributes']
P=read(attr['POSITION']).astype(float)
normals=read(attr['NORMAL'])
w=read(attr['WEIGHTS_0']).astype(float)
uv=read(attr['TEXCOORD_0'])
joints=read(attr['JOINTS_0'])
tri=read(prim['indices']).reshape(-1,3).astype(int)
skin=doc['skins'][0]
j=skin['joints']
bind=read(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
traces={}
def rotation(quats):
    t=quats[...,:3]*2
    x,y,z=quats[...,0],quats[...,1],quats[...,2]
    q=quats[...,3]
    out=np.zeros((*x.shape,3,3))
    out[...,0,1]=-z;out[...,0,2]=y;out[...,1,0]=z;out[...,1,2]=-x;out[...,2,0]=-y;out[...,2,1]=x
    return np.eye(3)+2*(q[...,None,None]*out+out@out)
def check(verify_collisions=None):
    print('body',mesh['name'],len(P),'vertices',len(tri),'triangles','bounds',P.min(axis=0),P.max(axis=0))
    print('attributes',attr, 'materials',doc['materials'],'image',doc['images'])
    print('joints',len(j),'samplers',[(a['name'],len(a['channels']),len(read(a['samplers'][0]['input']))) for a in doc['animations']])
    assert len(tri)<=3500 and len(doc['meshes'])==len(mesh['primitives'])==len(doc['materials'])==len(doc['images'])==1
    assert doc['images'][0]['mimeType']=='image/jpeg' and mesh['name']=='body'
    assert 'cameras' not in doc and 'COLOR_0' not in attr and 'targets' not in prim
    assert np.max(abs(w.sum(axis=1)-1))<.00001 and np.max(abs(np.linalg.norm(normals,axis=1)-1))<1e-5
    p=uv[tri]
    d=p[:,1]-p[:,0];e=p[:,2]-p[:,0]
    A=.5*(d[:,0]*e[:,1]-d[:,1]*e[:,0])
    print('uv',uv.min(axis=0),uv.max(axis=0),'area',abs(A).sum(),'degenerate',sum(A==0))
    assert min(abs(A))>0
    # glTF seam duplicates all map back to exactly one unwrapped cage vertex.
    old=np.array(motion.P)
    old=old[:,[0,2,1]]*[1,1,-1]
    lookup=np.argmin(((P[:,None,:]-old[None,:,:])**2).sum(axis=2),axis=1)
    assert abs(P-old[lookup]).max()<1.e-5
    assert len(set(lookup))==len(old)
    edges={}
    for f in lookup[tri]:
        for a,b in zip(f,np.roll(f,1)):
            key=tuple(sorted([a,b]))
            edges[key]=edges.get(key,0)+1
    assert set(edges.values())=={2}
    neighbors=[set() for i in old]
    for a,b in edges:
        neighbors[a].add(b);neighbors[b].add(a)
    remain=set(range(len(old)));sizes=[]
    while remain:
        start=remain.pop();group={start}
        explore=[start]
        while explore:
            p=explore.pop()
            for t in neighbors[p]-group:
                group.add(t);remain.remove(t);explore.append(t)
        sizes.append(len(group))
    print('shells',sizes)
    assert len(sizes)==2
    assert {a['name'] for a in doc['animations']}==set(motion.clips)
    ordered=np.argsort(lookup,kind='stable')
    order=ordered[np.unique(lookup[ordered],return_index=True)[1]]
    for a in doc['animations']:
        clip=a['name'];N=motion.clips[clip]+1
        trs={}
        for channel in a['channels']:
            t=channel['target'];s=a['samplers'][channel['sampler']]
            vals=read(s['output'])
            keys=read(s['input'])[:,0]
            if len(keys)==N:assert np.max(abs(keys-np.arange(N)/30))<.00001
            else:
                assert np.max(abs(vals[0]-vals))<.00001
                vals=vals[0]
            trs[t['node'],t['path']]=vals
        matrices={}
        def resolve(i,base):
            node=nodes[i]
            def get(key,default):return np.array(trs.get((i,key),node.get(key,default)),dtype=float)
            local=np.zeros((N,4,4))
            local[:,:3,3]=get('translation',[0,0,0])
            local[:,:3,:3]=rotation(get('rotation',[0,0,0,1]))*get('scale',[1,1,1])[...,None,:]
            local[:,3,3]=1
            matrices[i]=base@local
            for sub in node.get('children',[]):resolve(sub,matrices[i])
        for i in doc['scenes'][0]['nodes']:resolve(i,np.eye(4))
        transforms=np.stack([matrices[k] for k in j],axis=1)@bind
        worst=0.;drift=0.
        for f in range(N):
            t=np.einsum('ijkl,ij->ikl',transforms[f,joints],w)
            result=np.einsum('ikj,ij->ik',t[:,:3,:3],P)+t[:,:3,3]
            pos=result[order][:,[0,2,1]]*[1,-1,1]
            if f==0:first=pos
            if f==N-1 and clip!='turn':assert np.max(abs(pos-first))<.00001
            if clip=='walk':
                if f>0:
                    side='L' if f<=18 else 'R'
                    foot=motion.weights[:,list(motion.bones).index('foot.'+side)]==1
                    drift=max(drift,np.max(abs((pos[foot]-prev[foot])-[0,.8/30,0])))
                prev=pos
            worst=max(worst,abs(pos-motion.pose(clip,f)).max())
            if verify_collisions:verify_collisions(clip,f,pos,lookup[tri])
            if f==N//2:traces[clip]=pos
        print(clip,'deformation error',worst,'foot drift per tick',drift)
        assert drift<.00001 and worst<.00001
if __name__=='__main__':check()
