"""Read the shipped file from scratch, without Blender. Evaluate its skin
matrices and bilinear unlit base colour, including every baked frame."""
import json,struct,io
from types import SimpleNamespace
import numpy as np
from PIL import Image
from control import *
def read():
    d=open('out/sw-sunk.glb','rb').read()
    assert struct.unpack_from('<4sII',d)==(b'glTF',2,len(d))
    n=struct.unpack_from('<I',d,12)[0]
    return json.loads(d[20:20+n]),d[28+n:]
def rotation(q):
    x,y,z,w=q/np.linalg.norm(q)
    M=np.array([[0,-z,y],[z,0,-x],[-y,x,0.]])
    return np.eye(3)+2*(w*M+M@M)
def mat(spec):
    m=np.eye(4)
    m[:3,:3]=rotation(np.asarray(spec.get('rotation',[0.,0.,0.,1.]),float))*spec.get('scale',1.)
    m[:3,3]=spec.get('translation',0.)
    return m
def blender(x):return x[:,[0,2,1]]*v(1,-1,1)
class Asset:
 def __init__(a):
    g,d=read();a.g=g
    assert len(g['materials'])==len(g['images'])==1
    assert not g.get('cameras') and not g.get('lights') and 'KHR_draco_mesh_compression' not in g.get('extensionsUsed',[])
    def view(j):
        s=g['bufferViews'][j];b=s.get('byteOffset',0)
        return d[b:b+s['byteLength']]
    def ac(j):
        s=g['accessors'][j]
        return np.frombuffer(view(s['bufferView']),{5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[s['componentType']],offset=s.get('byteOffset',0)).reshape(s['count'],-1)
    image=Image.open(io.BytesIO(view(g['images'][0]['bufferView'])))
    assert image.size==(512,512) and image.format=='JPEG'
    rgb=np.array(image.convert('RGB'))
    assert np.ptp(rgb,axis=2).max()==0
    a.tex=rgb[:,:,0].astype(float)
    a.mesh={}
    a.nodes=g['nodes']
    sk=g['skins'][0]
    a.joints=sk['joints'];a.names=[a.nodes[i]['name'] for i in a.joints]
    assert set(a.names)==set(bones)
    a.inv=ac(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    for ob in g['meshes']:
        p,=ob['primitives'];att={k:ac(i) for k,i in p['attributes'].items()}
        assert set(att)=={'POSITION','NORMAL','TEXCOORD_0','WEIGHTS_0','JOINTS_0'}
        tri=ac(p['indices']).reshape(-1,3)
        uv=att['TEXCOORD_0'][tri]*512
        P=att['POSITION'];N=att['NORMAL']
        xyz=blender(P)
        W=np.zeros((len(P),len(a.names)))
        for i in range(4):W[np.arange(len(P)),att['JOINTS_0'][:,i]]+=att['WEIGHTS_0'][:,i]
        assert np.allclose(W.sum(1),1) and np.isfinite(N).all() and np.isfinite(uv).all()
        assert not p.get('targets')
        m=SimpleNamespace(xyz=xyz,f=tri,uv=uv,W=W,orig=P)
        a.mesh[ob['name']]=m
    a.clips={}
    for an in g['animations']:
        tracks={}
        for ch in an['channels']:
            samp=an['samplers'][ch['sampler']]
            assert samp.get('interpolation','LINEAR')=='LINEAR'
            t=ac(samp['input']).ravel();value=ac(samp['output'])
            node=ch['target']['node'];path=ch['target']['path']
            assert np.isfinite(value).all() and np.allclose(value[0],value[-1])
            if path=='rotation':
                assert np.allclose(norm(value),1,atol=1e-6)
                assert ((value[1:]*value[:-1]).sum(1)>0).all()
            if node==a.joints[0]:assert np.allclose(value,value[0])
            assert len(t)==lengths[an['name']]+1 and np.allclose(t*30,np.arange(len(t)))
            tracks[node,path]=value
        assert set(i for i,_ in tracks)==set(a.joints)
        a.clips[an['name']]=tracks
 def pose(a,name=None,t=0):
    nodes=[dict(n) for n in a.nodes]
    if name:
        for (i,path),values in a.clips[name].items():
            lo=int(np.floor(t));hi=min(lo+1,len(values)-1)
            nodes[i][path]=mix(values[lo],values[hi],t-lo)
    glob={}
    def walk(i,parent):
        glob[i]=parent@mat(nodes[i])
        for k in nodes[i].get('children',[]):walk(k,glob[i])
    for i in a.g['scenes'][0]['nodes']:walk(i,np.eye(4))
    deform=np.array([glob[j] for j in a.joints])@a.inv
    return {n:blender(a.weight(m,m.orig,deform[:,:3,:])) for n,m in a.mesh.items()}
 def weight(a,m,P,matrices):
    T=(m.W@matrices.reshape(-1,12)).reshape(-1,3,4)
    return T[:,:,3]+np.einsum('ijk,ik->ij',T[:,:,:3],P)
 def stress(a,name):
    pal=testpose(name).palette();matrices=np.stack([pal[n] for n in a.names])
    return {k:a.weight(m,m.xyz,matrices) for k,m in a.mesh.items()}
 def check(a):
    assert set(a.clips)==set(lengths)
    assert sum(len(m.f) for m in a.mesh.values())<=2000
    assert set(a.mesh)=={'body','wave','wake'}
    for n,m in a.mesh.items():
        e=norm(a.pose()[n]-m.xyz).max()
        print(n,len(m.f),'tris',m.xyz.min(0).round(4),m.xyz.max(0).round(4),'bind error',e,'max weights',np.sum(m.W>0,1).max())
        assert e<1.e-5
    for clip,tracks in a.clips.items():
        peaks=[];w=[];b=[];err=[];loop=[]
        for j in range(lengths[clip]+1):
            P=a.pose(clip,j)
            peaks.append(P['body'][:,2].max());w.append(P['wave'][:,2].max());b.append(P['wake'][:,2].max())
            if j not in (1,lengths[clip]-1):
                f=motion(clip,j);pal=f.palette();matrices=np.stack([pal[n] for n in a.names])
                for k,m in a.mesh.items():
                    err.append(norm(P[k]-a.weight(m,m.xyz,matrices)).max())
        for (i,path),v0 in tracks.items():
            if path=='rotation':
                x,y,z=map(rotation,v0[[-2,0,1]])
                loop.append(abs(x.T@y-y.T@z).max())
            else:loop.append(abs((v0[-2]-v0[0])-(v0[0]-v0[1])).max())
        print(clip,len(peaks),'frames. z max',max(peaks),'wave',min(w),max(w),'wake',min(b),max(b),'pose error',max(err),'velocity seam',max(loop))
        assert max(peaks)<0 and max(err)<.0001 and max(loop)<1.e-5
if __name__=='__main__':Asset().check()
