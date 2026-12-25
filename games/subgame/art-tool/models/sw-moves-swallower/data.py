import os,sys,json,struct
sys.path.insert(0,os.path.abspath('refs'))
from moves import *
source='refs/sw-swallower.glb'
output='out/sw-moves-swallower.glb'
def read(path):
    r=open(path,'rb').read()
    size=struct.unpack_from('<I',r,12)[0]
    return json.loads(r[20:20+size]),bytearray(r[28+size:])
g,buf=read(source)
def view(i,g=g,buf=buf):
    spec=g['bufferViews'][i]
    start=spec.get('byteOffset',0)
    return buf[start:start+spec['byteLength']]
def acc(i,g=g,buf=buf):
    a=g['accessors'][i]
    return np.frombuffer(view(a['bufferView'],g,buf),{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
def mesh(m):
    p=g['meshes'][m]['primitives'][0]
    P,N,uv,J,W=[acc(p['attributes'][i]) for i in ['POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0']]
    P=P@np.array([X,Z,-Y])
    F=acc(p['indices']).astype('i').reshape(-1,3)
    ids=np.array([list(bones).index(g['nodes'][i]['name']) for i in g['skins'][0]['joints']])
    w=np.zeros((len(P),len(bones)))
    np.add.at(w,(np.arange(len(P))[:,None],ids[J]),W)
    return P,F,w,uv
meshes=[mesh(i) for i in range(2)]
P,F,W,UV=meshes[0]
def deform(f,m=0):
    P,F,W,U=meshes[m]
    return deform_mat(f.matrices(),P,W)
def deform_mat(A,P,W):
    return np.einsum('nij,nj->ni',(W@A.reshape(len(bones),12)).reshape(-1,3,4),np.column_stack([P,np.ones(len(P))]))
if __name__=='__main__':
    for P,F,W,U in meshes:
        print(P.shape,F.shape)
        for i,n in enumerate(bones):
            p=P[W.argmax(1)==i]
            if len(p) and not n.endswith('R'):
                print(n,len(p),np.round(p.min(0),3),np.round(p.max(0),3))
        print('sole',np.round(P[(P[:,2]<.001)&(P[:,0]>0)],2))
