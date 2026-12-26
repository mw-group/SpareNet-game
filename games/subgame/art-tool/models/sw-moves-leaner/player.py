"""Read and skin the actual delivery. No dependence on the source control rig."""
import numpy as np,json,struct,io

from pathlib import Path
def rot(q):
    x,y,z,w=np.array(q)/np.linalg.norm(q)
    return np.array([[1-2*y*y-2*z*z,2*x*y-2*w*z,2*x*z+2*w*y],
                     [2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x],
                     [2*x*z-2*w*y,2*y*z+2*w*x,1-2*x*x-2*y*y]])
class Model:
    def __init__(self,path='refs/sw-leaner.glb'):
        b=Path(path).read_bytes()
        magic,version,length,size,tag=struct.unpack('<4sIII4s',b[:20])
        assert length==len(b) and magic==b'glTF' and version==2
        self.g=g=json.loads(b[20:20+size])
        def buf(i):
            d=g['bufferViews'][i];a=28+size+d.get('byteOffset',0)
            return b[a:a+d['byteLength']]
        def acc(i):
            s=g['accessors'][i]
            return np.frombuffer(buf(s['bufferView']),dtype={5126:'<f4',5123:'<u2',5121:'u1'}[s['componentType']]).reshape(s['count'],-1)
        self.nodes=g['nodes']
        self.joints=g['skins'][0]['joints']
        self.names=[self.nodes[i]['name'] for i in self.joints]
        self.inverse=acc(g['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        mesh=g['meshes'][0]['primitives'][0]
        self.F=acc(mesh['indices']).reshape(-1,3).astype(int)
        a={k:acc(v) for k,v in mesh['attributes'].items()}
        texcoord=a['TEXCOORD_0'].astype(float);texcoord[:,1]=1-texcoord[:,1]
        self.UV=texcoord[self.F]
        self.pos=a['POSITION']
        self.W=a['WEIGHTS_0']
        assert np.allclose(self.W.sum(1),1)
        self.J=a['JOINTS_0']
        self.A={};self.T={}
        for anim in g['animations']:
            tracks={}
            for ch in anim['channels']:
                sam=anim['samplers'][ch['sampler']]
                assert sam['interpolation']=='LINEAR'
                t=ch['target'];values=acc(sam['output']).astype(float)
                tracks[t['node'],t['path']]=values
                tm=acc(sam['input']).ravel()
                self.T[anim["name"]]=np.round(tm.astype(float)*30,4)
            assert set(j for j,p in tracks)==set(self.joints)
            self.A[anim['name']]=tracks
    def pose(self,name=None,t=0):
        tracks=self.A.get(name,{})
        def sample(j,k,default):
            if (j,k) not in tracks:return self.nodes[j].get(k,default)
            a=tracks[j,k]
            ts=self.T[name];i=min(len(a)-2,max(0,np.searchsorted(ts,t)-1));r=(t-ts[i])/(ts[i+1]-ts[i])
            p,q=a[i],a[i+1]
            if len(p)==4 and abs(p@q)<.99995:
                assert p@q>0
                w=np.arccos(p@q)
                return (np.sin(w-r*w)*p+np.sin(r*w)*q)/np.sin(w)
            return (1-r)*p+r*q
        self.M={}
        def recurse(i,parent):
            a=np.eye(4)
            a[:3,:3]=rot(sample(i,'rotation',[0,0,0,1]))
            a[:3,3]=sample(i,'translation',[0,0,0])
            self.M[i]=parent@a
            for j in self.nodes[i].get('children',[]):recurse(j,self.M[i])
        recurse(0,np.eye(4))
        skin=np.stack([self.M[i] for i in self.joints])@self.inverse
        R=(skin[self.J]*self.W[:,:,None,None]).sum(1)
        p=(R[:,:3,:3]*self.pos[:,None,:]).sum(2)+R[:,:3,3]
        return p[:,[0,2,1]]*[1,-1,1]
