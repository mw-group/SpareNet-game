"""Read the authoritative skin, bind transforms, and handoff pose without a re-export."""
import sys,struct,json,rig
from pathlib import Path
sys.modules['refs.rig']=rig
from refs.controls import *
from rig import *
def unpack(path):
    raw=Path(path).read_bytes()
    end=20+struct.unpack_from('<I',raw,12)[0]
    return json.loads(raw[20:end]),raw[end+8:]
def chunk(src,i):
    g,data=src;r=g['bufferViews'][i];off=r.get('byteOffset',0)
    return data[off:off+r['byteLength']]
def read(src,i):
    a=src[0]['accessors'][i]
    return np.frombuffer(chunk(src,a['bufferView']),{5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]).reshape(a['count'],-1)
def mat(q,t):
    x,y,z,w=q/np.linalg.norm(q)
    a=np.eye(4)
    a[:3,:3]=[[1-2*y*y-2*z*z,2*x*y-2*w*z,2*x*z+2*w*y],[2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x],[2*x*z-2*w*y,2*y*z+2*w*x,1-2*x*x-2*y*y]]
    a[:3,3]=t;return a
src=unpack('refs/sw-striker.glb')
gs=src[0]
ids={n['name']:i for i,n in enumerate(gs['nodes'])}
skin=gs['skins'][0]
G=np.array([[-1,0,0],[0,0,1],[0,1,0.]])
def world(loc):
    r={}
    for n,(par,*_) in bones.items():
        r[n]=(r[par] if par else np.eye(4))@loc[n]
    return r
binds=world({n:mat(np.array(gs['nodes'][ids[n]]['rotation']),gs['nodes'][ids[n]].get('translation',O)) for n in names})
basis={n:G@a[:3,:3] for n,a in binds.items()}
def tracks(glb,a):
    tr={}
    for c in a['channels']:
        sam=a['samplers'][c['sampler']];target=c['target']
        ts=read(glb,sam['input'])[:,0].astype(float)
        tr[glb[0]['nodes'][target['node']]['name'],target['path']]=read(glb,sam['output']).astype(float)
    return ts*30,tr
_,start=tracks(src,gs['animations'][0])
initial=world({n:mat(start[n,'rotation'][0],start[n,'translation'][0]) for n in names})
rest=Pose()
for n,r in initial.items():rest[n]=(G@r[:3,3],G@r[:3,:3]@basis[n].T)
class Surface:
    def __init__(self,m):
        self.name=m['name']
        pr=m['primitives'][0];a={k:read(src,t) for k,t in pr['attributes'].items()}
        self.P=a['POSITION']@G.T;self.uv=a['TEXCOORD_0']
        self.F=read(src,pr['indices']).reshape(-1,3).astype(int)
        self.W=np.zeros((len(self.P),len(names)))
        joints=np.array([names.index(gs['nodes'][i]['name']) for i in skin['joints']])
        np.add.at(self.W,(np.arange(len(self.P))[:,None],joints[a['JOINTS_0']]),a['WEIGHTS_0'])
        self.reg=np.array(names)[self.W[self.F].sum(1).argmax(1)]
body,hammer=ms=[Surface(m) for m in gs['meshes']]
