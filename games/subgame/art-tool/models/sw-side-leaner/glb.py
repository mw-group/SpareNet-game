"""Animation-only GLB writer and independent skin player, in the style of refs/deliver.py and refs/player.py."""
import sys,struct,json
from pathlib import Path
import numpy as np
import support
sys.modules['refs.rig']=support
from refs import motion
sys.modules['motion']=motion
from refs import deliver
from support import I,unit
ref=Path('refs/sw-leaner.glb')
target=Path('out/sw-side-leaner.glb')
def rot(q):
    x,y,z,w=unit(q)
    return np.array([[1-2*y*y-2*z*z,2*x*y-2*w*z,2*x*z+2*w*y],
                     [2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x],
                     [2*x*z-2*w*y,2*y*z+2*w*x,1-2*x*x-2*y*y]])
class File:
    def __init__(self,path):
        b=path.read_bytes()
        magic,version,length,size,tag=struct.unpack('<4sIII4s',b[:20])
        assert length==len(b) and magic==b'glTF' and version==2
        self.g=g=json.loads(b[20:20+size])
        self.bin=b[28+size:]
        self.texbytes=self.buf(g['images'][0]['bufferView'])
        self.nodes=g['nodes']
        self.joints=g['skins'][0]['joints']
        self.names=[self.nodes[i]['name'] for i in self.joints]
        self.idx=dict(zip(self.names,self.joints))
        self.inverse=self.acc(g['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        m=g['meshes'][0]['primitives'][0]
        self.F=self.acc(m['indices']).reshape(-1,3).astype(int)
        a={k:self.acc(j) for k,j in m['attributes'].items()}
        self.UV=a['TEXCOORD_0'][self.F]*[1,-1]+[0,1]
        self.pos=a['POSITION'].astype(float)
        self.J=a['JOINTS_0']
        self.W=a['WEIGHTS_0'].astype(float)
        self.W/=self.W.sum(1)[:,None]
        self.A={}
        for anim in g['animations']:
            tr={}
            for ch in anim['channels']:
                s=anim['samplers'][ch['sampler']]
                assert s['interpolation']=='LINEAR'
                t=ch['target'];q=self.acc(s['output']).astype(float)
                assert np.allclose(self.acc(s['input']).ravel(),np.arange(len(q))/30)
                assert np.array_equal(q[0],q[-1])
                tr[t['node'],t['path']]=q
            self.A[anim['name']]=tr
            assert set(j for j,p in tr)==set(self.joints)
    def buf(self,i):
        b=self.g['bufferViews'][i];o=b.get('byteOffset',0)
        return self.bin[o:o+b['byteLength']]
    def acc(self,i):
        a=self.g['accessors'][i]
        return np.frombuffer(self.buf(a['bufferView']),dtype={5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']]).reshape(a['count'],-1)
    def pose(self,name=None,t=0):
        tr=self.A.get(name,{})
        def sample(j,k,value):
            if (j,k) not in tr:return self.nodes[j].get(k,value)
            a=tr[j,k];i=min(len(a)-2,int(t));r=t-i
            p,q=a[i],a[i+1]
            if not r:return p
            if r==1:return q
            if len(p)==4 and p@q<.99999:
                assert p@q>0
                w=np.arccos(p@q)
                return (np.sin((1-r)*w)*p+np.sin(r*w)*q)/np.sin(w)
            return (1-r)*p+r*q
        self.M={}
        def visit(i,parent):
            a=np.eye(4)
            a[:3,:3]=rot(sample(i,'rotation',[0,0,0,1]))
            a[:3,3]=sample(i,'translation',[0,0,0])
            self.M[i]=parent@a
            for j in self.nodes[i].get('children',[]):visit(j,self.M[i])
        visit(0,np.eye(4))
        self.skin=np.stack([self.M[i] for i in self.joints])@self.inverse
        R=(self.skin[self.J]*self.W[:,:,None,None]).sum(1)
        p=(R[:,:3,:3]*self.pos[:,None,:]).sum(2)+R[:,:3,3]
        return p[:,[0,2,1]]*[1,-1,1]
    def bone(self,n):return self.M[self.idx[n]][:3,3]
    def sole(self,k):return (np.isin(self.J,[self.names.index('toe'+k),self.names.index('foot'+k)])*self.W).sum(1)>.99999

def bake():
    from steps import N,pose,score
    clips={}
    for name in score:
        poses=[pose(name,i) for i in range(N+1)]
        errors={n:max((round(1000*f.errors[n],2),i) for i,f in enumerate(poses)) for n in poses[0].errors}
        print(name,'IK residuals (mm,frame)',errors)
        tracks={}
        for n in motion.bones:
            tracks[n,'rotation']=deliver.keys(n,poses)
            if n=='hips':tracks[n,'translation']=deliver.shift(poses)
        clips[name]=tracks
    return clips
def save(clips):
    m=File(ref);g=m.g
    # In the source GLB all static arrays and the embedded JPEG precede
    # the animations. Keep the full static section including padding.
    first=min(s['input'] for a in g['animations'] for s in a['samplers'])
    vi=g['accessors'][first]['bufferView']
    data=bytearray(m.bin[:g['bufferViews'][vi]['byteOffset']])
    g['accessors']=g['accessors'][:first];g['bufferViews']=g['bufferViews'][:vi]
    g['animations']=[]
    def acc(a,kind):
        a=np.array(a,'<f4')
        spec=dict(bufferView=len(g['bufferViews']),componentType=5126,type=kind,count=len(a))
        if kind=='SCALAR':spec.update(min=[float(a[0])],max=[float(a[-1])])
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=a.nbytes))
        g['accessors'].append(spec);data.extend(a.tobytes())
        return len(g['accessors'])-1
    for name,tracks in clips.items():
        a=dict(name=name,samplers=[],channels=[]);g['animations'].append(a)
        tid=acc(np.arange(len(next(iter(tracks.values()))))/30.,'SCALAR')
        for (n,path),values in tracks.items():
            a['channels'].append(dict(sampler=len(a['samplers']),target=dict(node=m.idx[n],path=path)))
            a['samplers'].append(dict(input=tid,interpolation='LINEAR',output=acc(values,'VEC4' if path=='rotation' else 'VEC3')))
    g['buffers']=[dict(byteLength=len(data))]
    j=json.dumps(g,separators=(',',':'),allow_nan=False).encode()
    j+=b' '*(-len(j)%4)
    target.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(data)+len(j),len(j),b'JSON')+j+struct.pack('<I4s',len(data),b'BIN\0')+data)
