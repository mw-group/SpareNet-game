import os,sys,json,struct
here=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,here+'/refs')
from moves import *
def read(path):
    raw=open(path,'rb').read()
    size=struct.unpack_from('<I',raw,12)[0]
    return json.loads(raw[20:20+size]),bytearray(raw[28+size:])
def view(i,g,b):
    a=g['bufferViews'][i]
    start=a.get('byteOffset',0)
    return memoryview(b)[start:start+a['byteLength']]
def acc(i,g,b):
    a=g['accessors'][i]
    return np.frombuffer(view(a['bufferView'],g,b),{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
base,data=read(here+'/refs/sw-swallower.glb')
names=[n['name'] for n in base['nodes']]
jointnames=[names[i] for i in base['skins'][0]['joints']]
jointmap=np.array([list(bones).index(n) for n in jointnames])
G=np.array([X,Z,-Y])
def mesh(i=1):
    prim=base['meshes'][i]['primitives'][0]
    attr=lambda f:acc(prim['attributes'][f],base,data)
    P=attr('POSITION')[:,[0,2,1]].astype(float)
    P[:,1]*=-1
    assert np.isfinite(P).all()
    W=np.zeros((len(P),len(bones)))
    np.add.at(W,(np.arange(len(P))[:,None],jointmap[attr('JOINTS_0')]),attr('WEIGHTS_0'))
    return P,W,attr('TEXCOORD_0'),acc(prim['indices'],base,data).reshape(-1,3).astype('i')
P,W,UV,F=mesh()
labels=np.array(list(bones))[W.argmax(axis=1)]
if __name__=='__main__':
    for n in bones:
        m=P[labels==n]
        if len(m):print(n,len(m),m.min(0).round(3),m.max(0).round(3))
    print(base['nodes'][34])
    print('0',afloat(0).pos)
def shells(points,tri):
    # Rejoin copies at split texture seams.
    ps,ids=np.unique(points,axis=0,return_inverse=True)
    ids=ids.reshape(-1)
    parent=np.arange(len(ps))
    def root(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    for a,b,c in ids[tri]:
        parent[root(a)]=root(b)
        parent[root(c)]=root(b)
    f=np.array([root(i) for i in ids])
    _,indices,counts=np.unique(f[tri[:,0]],return_inverse=True,return_counts=True)
    order=np.argsort(-counts)
    return counts[order], np.argsort(order)[indices]
