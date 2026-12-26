import os,sys,json,struct
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'refs'))
from control import *
def unpack(path):
    raw=open(path,'rb').read()
    n=struct.unpack_from('<I',raw,12)[0]
    return json.loads(raw[20:20+n]),raw[28+n:]
base='refs/sw-catcher.glb'
output='out/sw-moves-catcher.glb'
g,buf=unpack(base)
def read(i,G=g,raw=buf):
    a=G['accessors'][i];v=G['bufferViews'][a['bufferView']]
    dim={'VEC3':3,'VEC2':2,'VEC4':4,'MAT4':16,'SCALAR':1}[a['type']]
    typ={5126:'f4',5121:'u1',5123:'u2',5125:'u4'}[a['componentType']]
    return np.frombuffer(raw,dtype='<'+typ,count=a['count']*dim,offset=a.get('byteOffset',0)+v.get('byteOffset',0)).reshape(-1,dim)
nodes=g['nodes'];ids={n['name']:i for i,n in enumerate(nodes)}
skin=g['skins'][0]
js=skin['joints']
C=np.array([[1,0,0],[0,0,-1],[0,1,0.]])
prim=g['meshes'][0]['primitives'][0]
att={k:read(v) for k,v in prim['attributes'].items()}
P=att['POSITION']@C.T
F=read(prim['indices']).reshape(-1,3).astype('i')
UV=att['TEXCOORD_0'].copy()
UV[:,1]=1-UV[:,1]
W=np.zeros((len(P),len(B)))
for j in range(4):
    W[np.arange(len(P)),att['JOINTS_0'][:,j]]+=att['WEIGHTS_0'][:,j]
names=[nodes[j]["name"] for j in js]
reorder=[names.index(n) for n in B]
W=W[:,reorder]
uvpos,index,mapid=np.unique(P,axis=0,return_index=True,return_inverse=True)
FV=mapid[F]
ib=read(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
Rb={n:C@inv[:3,:3].T for n,inv in zip(names,ib)}
vw=g['bufferViews'][g['images'][0]['bufferView']]
jpg=buf[vw['byteOffset']:vw['byteOffset']+vw['byteLength']]
dome=np.array(list(B))[W.argmax(1)]
def group(prefix):return np.array([any(n.startswith(t) for t in prefix.split()) for n in dome])
feet={k:group('foot'+k+' toe'+k) for s,k in sides}
hands={k:group('hand'+k+' thumb'+k+' fingers'+k) for s,k in sides}
soles={k:feet[k]&(P[:,2]<.001) for s,k in sides}
def xyz(p):return p.skin(P,W)
def tip(p,k):return p.p['fingers'+k]+p.r['fingers'+k]@(B['fingers'+k][2]-B['fingers'+k][1])
def palm(p,k):return p.p['hand'+k]+p.r['hand'+k]@vec(0,-.08,-.192)
start=idle(0)
