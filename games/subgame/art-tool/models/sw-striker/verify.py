"""Read back the GLB with plain python3 and evaluate the skinned motion, including subframes."""
import struct,json,io
import numpy as np
from PIL import Image
from controls import *
data=open('out/sw-striker.glb','rb').read()
end=struct.unpack_from('<I',data,12)[0]+20
g=json.loads(data[20:end])
def chunk(i):
    r=g['bufferViews'][i];pos=end+8+r.get('byteOffset',0)
    return memoryview(data)[pos:pos+r['byteLength']]
def access(i):
    a=g['accessors'][i];return np.frombuffer(chunk(a['bufferView']),{5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]).reshape(a['count'],-1)
def mat(q,t):
    x,y,z,w=q/np.linalg.norm(q)
    a=np.eye(4)
    a[:3,:3]=[[1-2*y*y-2*z*z,2*x*y-2*w*z,2*x*z+2*w*y],[2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x],[2*x*z-2*w*y,2*y*z+2*w*x,1-2*x*x-2*y*y]]
    a[:3,3]=t;return a
ids={n['name']:i for i,n in enumerate(g['nodes'])}
skin=g['skins'][0];ibm=access(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
tracks={}
for anim in g['animations']:
    clip=anim['name'];D={}
    for c in anim['channels']:
        sm=anim['samplers'][c['sampler']];target=c['target'];name=g['nodes'][target['node']]['name']
        assert sm['interpolation']=='LINEAR'
        ts=access(sm['input'])[:,0].astype(float)*30
        D[name,target['path']]=access(sm['output']).astype(float)
    assert len(D)==2*len(names) and abs(ts[-1]-clips[clip])<.001
    assert all(np.max(np.abs(q[-1]-q[0]))<1e-5 for q in D.values())
    assert np.ptp(D['root','rotation'],0).max()<1e-6
    tracks[clip]=ts,D
def matrices(clip,frame):
    ts,D=tracks[clip]
    i=min(len(ts)-2,max(0,np.searchsorted(ts,frame)-1))
    s=np.clip((frame-ts[i])/(ts[i+1]-ts[i]),0,1)
    p={}
    for n in names:
        t=D[n,'translation'];q=D[n,'rotation']
        c=acos(np.clip(q[i]@q[i+1],-1,1))
        if c<.001:rot=mix(q[i],q[i+1],s)
        else:rot=q[i]*sin((1-s)*c)+q[i+1]*sin(s*c)
        p[n]=(p[bones[n][0]] if n!='root' else np.eye(4))@mat(rot,mix(t[i],t[i+1],s))
    pal=np.stack([p[g['nodes'][j]['name']] for j in skin['joints']])@ibm
    return p,pal
meshes={}
for me in g['meshes']:
    pr=me['primitives'][0]
    at={k:access(j) for k,j in pr['attributes'].items()}
    print(me['name'],len(access(pr['indices']))//3,at.keys(),np.max(abs(at['WEIGHTS_0'].sum(1)-1)))
    joints=at['JOINTS_0']
    meshes[me['name']]=np.column_stack((at['POSITION'],np.ones(len(joints)))),at['WEIGHTS_0'],joints
def points(mesh,pal):
    P,w,J=meshes[mesh]
    return np.einsum('ijkl,ij,il->ik',pal[J],w,P)[:,:3]

def verify_assets():
    """Validate watertight geometry after welding the exporter's UV splits."""
    from collections import Counter,defaultdict
    assert set(meshes)=={'body','hammer'} and set(tracks)==set(clips)
    assert len(g['skins'])==len(g['images'])==len(g['materials'])==1
    assert 'KHR_materials_unlit' in g['materials'][0]['extensions']
    assert not g.get('cameras') and 'KHR_lights_punctual' not in g['extensionsUsed']
    assert 'sw-striker' in ids and len(skin['joints'])==24
    triangles=0
    islands=[]
    for obj in g['meshes']:
        prim,=obj['primitives']
        assert not prim.get('targets') and 'KHR_draco_mesh_compression' not in prim.get('extensions',{})
        attrs={k:access(j) for k,j in prim['attributes'].items()}
        assert set(attrs)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
        assert np.max(abs(np.linalg.norm(attrs['NORMAL'],axis=1)-1))<.0001
        assert np.max(abs(attrs['WEIGHTS_0'].sum(axis=1)-1))<.0001
        assert attrs['WEIGHTS_0'].shape[1]==4
        P,inv=np.unique(attrs['POSITION'],axis=0,return_inverse=True)
        inv=inv.ravel()
        F=access(prim['indices']).reshape(-1,3)
        triangles+=len(F)
        uv=attrs['TEXCOORD_0']*1024
        assert uv.min()>=0 and uv.max()<=1024
        geom=inv[F]
        edges=Counter()
        uv_links=defaultdict(list)
        links=defaultdict(set)
        for fi,(raw,welded) in enumerate(zip(F,geom)):
            for k in range(3):
                a,b=welded[k-1],welded[k]
                edges[(a,b)]+=1
                links[a].add(b)
                uv_links[tuple(sorted([(a,*uv[raw[k-1]]),(b,*uv[raw[k]])]))].append(fi)
        assert all(count==edges[(b,a)]==1 for (a,b),count in edges.items())
        seen={0};todo=[0]
        while todo:
            new=links[todo.pop()]-seen
            seen.update(new);todo.extend(new)
        assert len(seen)==len(P)
        shortest=min(np.linalg.norm(P[a]-P[b]) for a,b in edges)
        assert shortest>=.012-1e-6
        if obj['name']=='body':
            assert abs(P[:,1].max()-1.80)<1e-6 and abs(P[:,1].min())<1e-6
        else:assert len(F)<=260
        adj=defaultdict(set)
        for faces in uv_links.values():
            for fi in faces:adj[fi].update(faces)
        remaining=set(range(len(F)))
        while remaining:
            comp=[remaining.pop()]
            for fi in comp:
                fresh=adj[fi]&remaining
                remaining-=fresh
                comp.extend(fresh)
            tri=uv[F[comp]]
            det=np.linalg.det(tri[:,1:]-tri[:,:1])
            assert det.min()>0 or det.max()<0
            islands.append((tri.min((0,1)),tri.max((0,1))))
        print(obj['name'],len(P),'welded vertices, one closed shell, shortest edge %.3f mm'%(1000*shortest))
    margin=min(np.linalg.norm(np.maximum(0,np.maximum(c-b,a-d)))
        for i,(a,b) in enumerate(islands) for c,d in islands[:i])
    assert triangles<=3200 and margin>=7.999
    print(len(islands),'UV islands, minimum box gap %.3f px'%margin)

if __name__=='__main__':
    verify_assets()
    im=Image.open(io.BytesIO(chunk(g['images'][0]['bufferView'])))
    print(im.size,im.format,'chroma maximum',np.ptp(np.asarray(im.convert('RGB')),2).max())
    for n,d in clips.items():
        vals=[];A=[];G=[];err=[]
        for frame in np.arange(0,d+.1,.125):
            p,pal=matrices(n,frame)
            q=points('hammer',pal);g1=q[:,1].argmin()
            vals.append([frame,q[g1,1],q[g1,2]])
            A.append([p['foot'+k][:3,3] for k in sides])
            if frame%1==0:
                f=pose(n,frame)
                err.extend([norm(p[k][:3,3]-f[k][0][[0,2,1]]*[-1,1,1]) for k in names])
            if 30<=frame<=42:G.append(q)
        print(n,'min clearance',min(t[1] for t in vals),'max joint difference',max(err))
        if n=='work':
            print('30-42 maximum drift',np.max(np.ptp(G,axis=0)), 'first/last touches',[v for v in vals if v[1]<1e-5][::96])
        if n=='trudge':
            for s,k in enumerate(sides):
                r=np.array(A)[144*s:144*s+145,s,:]
                r[:,2]+=np.arange(145)*.05/8
                print(k,'slip in mm',np.ptp(r,0)*1000)
