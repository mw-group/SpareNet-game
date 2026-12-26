import sys,os,struct,json
sys.path.insert(0,os.path.abspath('refs'))
import controls as ctrl
from controls import *
from export import swap,quaternion,bind,mat
class File:
    def __init__(self,path):
        data=open(path,'rb').read()
        magic,ver,total,size=struct.unpack_from('<4sIII',data)
        assert magic==b'glTF' and ver==2 and total==len(data)
        self.doc=json.loads(data[20:20+size]);self.data=data[size+28:]
    def raw(self,k):
        r=self.doc['bufferViews'][k];i=r['byteOffset']
        return self.data[i:i+r['byteLength']]
    def get(self,k):
        r=self.doc['accessors'][k]
        return np.frombuffer(self.raw(r['bufferView']),{5126:'<f4',5123:'<u2',5121:'u1'}[r['componentType']]).reshape(r['count'],-1)
    def tracks(self,an):
        out={}
        for c in an['channels']:
            s=an['samplers'][c['sampler']];assert s['interpolation']=='LINEAR'
            t=self.get(s['input']).ravel().astype(float)*30
            out[names[c['target']['node']-1],c['target']['path']]=self.get(s['output']).astype(float)
        return t,out
    def pose(self,tracks,i):
        f=Pose.__new__(Pose)
        f.pos={};f.rot={};f.res={}
        f.w={}
        for j,(n,(p,a,b)) in enumerate(bones.items()):
            f.w[n]=(f.w[p] if p else swap.T)@mat(unit(tracks[n,'rotation'][i]))
            f.rot[n]=f.w[n]@basis[n].T
            u=tracks[n,'translation'][i] if (n,'translation') in tracks else self.doc['nodes'][j+1].get('translation',O)
            f.pos[n]=f.pos[p]+f.w[p]@u if p else O
        return f
src=File('refs/sw-recarver.glb')
basis=bind()
anchors=[src.pose(src.tracks(an)[1],0) for an in src.doc['animations'][:2]]
ctrl.hang=anchors[0].pos['hips'][2]
class Mesh:
    def __init__(self,m):
        self.name=m['name'];p=m['primitives'][0]
        vals={n:src.get(i) for n,i in p['attributes'].items()}
        self.tri=src.get(p['indices']).reshape(-1,3)
        self.uv=vals['TEXCOORD_0']
        self.weights=np.zeros((len(self.uv),len(names)))
        np.add.at(self.weights,(np.arange(len(self.uv))[:,None],vals['JOINTS_0']),vals['WEIGHTS_0'])
        self.V=vals['POSITION']@swap-.02*Z
        self.P=np.column_stack([self.V,np.ones(len(self.V))])
        self.labels=np.array(names)[self.weights.argmax(1)]
    def pose(self,f):
        M=(self.weights@f.palette().reshape(len(names),12)).reshape(-1,3,4)
        return np.einsum('ijk,ik->ij',M,self.P)
ms=list(map(Mesh,src.doc['meshes']))
if __name__=='__main__':
    for g,f in zip(anchors,[idle(0),idle2(0)]):
        for n in names:
            print(n,g.pos[n].round(4),round(norm(g.pos[n]-f.pos[n]),4),round(np.linalg.norm(g.rot[n]-f.rot[n]),4))
        for k,s in sides.items():
            print('tool',k,-s*g.rot['grip'+k]@Y)
            print('elbow',g.rot['arm'+k]@-Y, f.rot['arm'+k]@-Y)
        for m in ms:print(m.name,m.pose(g).min(0),m.pose(g).max(0))
