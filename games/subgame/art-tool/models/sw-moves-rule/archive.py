"""Skin and sample the actual glTF data, in the control rig's +Y-forward frame."""
import os,sys,struct,json
sys.path.insert(0,os.path.abspath('refs'))
from moves import *
# Same basis and palette calculation as validate.py
C=np.array([[-1,0,0],[0,0,1],[0,1,0]])
def read(path):
    with open(path,'rb') as fp: b=fp.read()
    j=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+j]),b[28+j:]
def orient(q):
    x,y,z,w=unit(np.asarray(q))
    return I+2*np.array([[-y*y-z*z,x*y-z*w,x*z+y*w],[x*y+z*w,-x*x-z*z,y*z-x*w],[x*z-y*w,y*z+x*w,-x*x-y*y]])
def transform(r,t):
    a=np.eye(4); a[:3,:3]=orient(r); a[:3,3]=t;return a
def affine(node):
    return transform(node.get('rotation',[0,0,0,1]),node.get('translation',[0,0,0]))
def readysrc(): return Reader('refs/sw-moves-polewalk.glb')
class Reader:
    def __init__(self,path):
        g,b=read(path)
        self.g=g;self.bin=b
        self.nodes=g['nodes'];self.ids={n['name']:i for i,n in enumerate(self.nodes)}
        if 'skins' not in g:return
        skin=g['skins'][0];self.joints=skin['joints']
        self.names=[self.nodes[j]['name'] for j in self.joints]
        self.bind=dict(zip(self.joints,self.arr(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)))
        self.meshes=[]
        for m in g['meshes']:
            p=m['primitives'][0];a=p['attributes']
            F=self.arr(p['indices']).astype(int).reshape(-1,3)
            P=self.arr(a['POSITION'])@C
            self.meshes.append(dict(P=P,F=F,U=self.arr(a['TEXCOORD_0']),W=self.arr(a['WEIGHTS_0']),J=self.arr(a['JOINTS_0']).astype(int)))
        self.clips={}
        for a in g['animations']:
            data={}
            for ch in a['channels']:
                s=a['samplers'][ch['sampler']];dest=ch['target']
                ts=np.round(self.arr(s['input']).ravel(),7)
                data[dest['node'],dest['path']]=self.arr(s['output'])
            self.clips[a['name']]=(ts,data)
    def block(self,i):
        v=self.g['bufferViews'][i];o=v.get('byteOffset',0)
        return self.bin[o:o+v['byteLength']]
    def arr(self,i):
        a=self.g['accessors'][i]
        return np.frombuffer(self.block(a['bufferView']),offset=a.get('byteOffset',0),dtype={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]).reshape(a['count'],-1).astype(float)
    def pose(self,n,t):
        ts,data=self.clips[n]
        j=max(0,min(len(ts)-2,ts.searchsorted(t)-1))
        q=sat((t-ts[j])/(ts[j+1]-ts[j]))
        def get(i,path,default):
            if (i,path) not in data:return self.nodes[i].get(path,default)
            a,b=data[i,path][j:j+2]
            if path=='rotation':
                d=a@b
                if d<0:b=-b;d=-d
                if d<.9995:
                    ang=acos(d)
                    return (a*sin((1-q)*ang)+b*sin(q*ang))/sin(ang)
            return mix(a,b,q)
        f=Frame()
        def walk(i,M):
            T=M@transform(get(i,'rotation',[0,0,0,1]),get(i,'translation',[0,0,0]))
            name=self.nodes[i]['name']
            if i in self.bind:
                A=T@self.bind[i]
                f.d[name]=(C@T[:3,3],C@A[:3,:3]@C)
            for k in self.nodes[i].get('children',[]):walk(k,T)
        walk(self.ids['sw-human'],np.eye(4))
        return f
    def skin(self,f):
        mats=np.array([np.column_stack((f.rot(n),f.pos(n)-f.rot(n)@(C@np.linalg.inv(self.bind[j])[:3,3]))) for n,j in zip(self.names,self.joints)])
        return [np.einsum('vi,vijk,vk->vj',m['W'],mats[m['J']],np.c_[m['P'],np.ones(len(m['P']))]) for m in self.meshes]
def direction(f):
    return f.rot('gripR')@rest['gripR'][1][:,0]
def point(f):return f.pos('gripR')+2*direction(f)
def bend(f,joint,distal):
    a=f.rot(joint)@rest[joint][1]
    b=f.rot(distal)@rest[distal][1][:,0]
    return degrees(atan2(-a[:,1]@b,a[:,0]@b))
def maxturn(f,g):
    return max((angle((f.rot(p).T@f.rot(n)).T@g.rot(p).T@g.rot(n)),n) for n,(p,*_) in bones.items() if p)
if __name__=='__main__':
    r=readysrc()
    f=r.pose('pole-ready',0);a=ready(0)
    for k,(p,R) in f.d.items():
        print(k,p.round(4), (angle(R.T@a.rot(k)) if k in a.d else ''), R.round(4) if k in ['handR','chest','shoulderR','shoulderL','head','skirtF','skirtB','cape1','cape2'] else '')
    print('D',direction(f),'point',point(f),'hint',f.rot('handR')@rest['handR'][1][:,0])
    for name in ('pole-light1','pole-poke','pole-heavy','pole-run-hit'):
        g=Reader('refs/sw-moves-pole.glb')
        for t in np.linspace(0,g.clips[name][0][-1],11):
            p=g.pose(name,t)
            print(name,round(t,2),*(p.pos(k).round(2) for k in ['hips','gripR','footR','footL']),direction(p).round(2))
