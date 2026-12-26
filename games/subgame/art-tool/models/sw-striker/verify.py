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
if __name__=='__main__':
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
