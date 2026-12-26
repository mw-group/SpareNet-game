"""Load the studio's reference skeleton and evaluate the actual glTF channels, including bone scales."""
import sys,os,json,struct,types,io
sys.path.insert(0,os.path.abspath('refs'))
from rig import *
from moves import torso
from math import pi
def read(file):
    with open(file,'rb') as stream:
        stream.seek(12)
        g=json.loads(stream.read(struct.unpack('<I4s',stream.read(8))[0]))
        stream.read(8)
        return g,stream.read()
# Supply the small utility imports missing from the reference bundle.
sys.modules['inspectglb']=sys.modules['refs.inspectglb']=sys.modules[__name__]
sys.modules['metrics']=sys.modules['sample']=sys.modules[__name__]
from validate import File,orient,C,transform,bend,maxturn,positionerr
def clothbones():
    bone('cape1','chest',v(0,-.13,1.42),v(0,-.16,1.05))
    bone('cape2','cape1',v(0,-.16,1.05),v(0,-.18,.62))
    bone('skirtF','hips',v(0,.11,.98),v(0,.13,.55))
    bone('skirtB','hips',v(0,-.12,.98),v(0,-.15,.55))
clothbones()
class Source(File):
    def __init__(self,file):
        self.g,self.bin=read(file)
        g=self.g
        self.nodes=g['nodes'];self.ids={n['name']:i for i,n in enumerate(self.nodes)}
        self.clips={}
        if 'skins' not in g:return
        skin=g['skins'][0];self.joints=skin['joints']
        self.bind=dict(zip(self.joints,self.arr(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)))
        self.B={self.nodes[i]['name']:C@a[:3,:3].T for i,a in self.bind.items()}
        self.names=list(self.B)
        self.meshes=[]
        for m in g['meshes']:
            p=m['primitives'][0];a=p['attributes'];P=self.arr(a['POSITION'])@C
            W=self.arr(a['WEIGHTS_0']);J=self.arr(a['JOINTS_0']).astype(int)
            D=np.zeros((len(P),len(self.names)))
            np.add.at(D,(np.arange(len(P))[:,None],J),W)
            self.meshes.append(dict(P=P,J=J,W=W,D=D,U=self.arr(a['TEXCOORD_0']),F=self.arr(p['indices']).astype(int).reshape(-1,3),tex=p['material']))
        for a in g['animations']:
            data={}
            for ch in a['channels']:
                s=a['samplers'][ch['sampler']];dest=ch['target']
                ts=np.round(self.arr(s['input']).ravel(),6)
                data[dest['node'],dest['path']]=self.arr(s['output'])
            self.clips[a['name']]=(ts,data)
    def image(self,i):
        b=self.g['bufferViews'][self.g['images'][i]['bufferView']]
        k=b.get('byteOffset',0)
        return self.bin[k:k+b['byteLength']]
    def frame(self,n,t):
        # Reference evaluator, using seconds as input
        return self.pose(n,t)
    def verts(self,f,idx=0):
        m=self.meshes[idx];M=f.palette(self.names)
        return np.einsum('nij,nj->ni',(m['D']@M.reshape(-1,12)).reshape(-1,3,4),np.c_[m['P'],np.ones(len(m['P']))])
    def sample(self,n,t):
        f=self.frame(n,t)
        return [self.verts(f,j) for j in range(1 if n=='glide' else 2)]
def direction(f,k='R'):return f.rot('grip'+k)@rest['grip'+k][1][:,0]
walk=Source('refs/sw-moves-polewalk.glb')
rdy=walk.frame('pole-ready',0)
stand=Source('refs/sw-coatstand.glb')
pole=stand.arr(0)
if __name__=='__main__':
    np.set_printoptions(precision=3,suppress=True)
    f=rdy
    for n in bones:
        print(n,f.pos(n), 'dir', f.rot(n)@rest[n][1][:,0], 'R/P/L',np.round([degrees(atan2(f.rot(n)[0,1],f.rot(n)[1,1])),degrees(np.arcsin(-f.rot(n)[2,1])),degrees(atan2(-f.rot(n)[2,0],f.rot(n)[2,2]))],1))
    print(walk.B['gripR'],direction(f), f.rot('gripR')@walk.B['gripR'])
    print('gripL',f.rot('gripL')@walk.B['gripL'])
    print('Crown',np.unique(pole[:,1].round(2)))
    polefile=Source('refs/sw-moves-pole.glb')
    for n,(ts,_) in list(polefile.clips.items())[:7]:
        print(n)
        for t in np.linspace(0,ts[-1],8):
            f=polefile.frame(n,t)
            G=f.pos('gripR')
            print('%.2f'%t,'hips',f.pos('hips'),'G',G,'tip',G+1.696*direction(f),'feet',np.round([f.pos('foot'+s)[1:] for s in sides],2).ravel())
