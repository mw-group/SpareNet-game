import sys,os
sys.path.insert(0,os.path.abspath('refs'))
import inspectglb
sys.modules['refs.inspectglb']=inspectglb
from validate import *
from inspectglb import read
class Asset(File):
    def __init__(self,path='refs/sw-body.glb'):
        self.g,self.bin=read(path)
        g=self.g
        sk=g['skins'][0];self.joints=sk['joints']
        self.nodes=g['nodes'];self.ids={n['name']:i for i,n in enumerate(self.nodes)}
        self.bind=dict(zip(self.joints,self.arr(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)))
        self.names=[self.nodes[j]['name'] for j in self.joints]
        self.meshes=[]
        for m in g['meshes']:
            p=m['primitives'][0];att=p['attributes']
            P=self.arr(att['POSITION'])[:,[0,2,1]]*[-1.,1.,1.]
            J=self.arr(att['JOINTS_0']).astype(int)
            W=self.arr(att['WEIGHTS_0'])
            w=np.zeros((len(P),len(self.joints)))
            np.add.at(w,(np.arange(len(P))[:,None],J),W)
            F=self.arr(p['indices']).astype('i').reshape(-1,3)
            U=self.arr(att['TEXCOORD_0'])
            skin=(w[:,:,None]*np.c_[P,np.ones(len(P))][:,None,:]).reshape(len(P),-1)
            self.meshes.append(dict(P=P,F=F,U=U,W=w,names=self.names,skin=skin,tags=np.array(self.names)[w.argmax(1)]))
        b=g['bufferViews'][g['images'][0]['bufferView']]
        self.jpeg=self.bin[b['byteOffset']:b['byteOffset']+b['byteLength']]
        self.clips={}
        for a in g.get('animations',[]):
            data={}
            for ch in a['channels']:
                s=a['samplers'][ch['sampler']];dest=ch['target']
                assert s['interpolation']=='LINEAR'
                ts=np.round(self.arr(s['input']).ravel()*30,5)
                data[dest['node'],dest['path']]=self.arr(s['output'])
            self.clips[a['name']]=(ts,data)
