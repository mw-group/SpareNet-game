"""Small read-only glTF reader for validating exports and posing the reference in the proof."""
import json, struct, io
import numpy as np
from PIL import Image

def rot(q):
    x,y,z,w=q/np.linalg.norm(q)
    return np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],
                    [2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],
                    [2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]])

class Glb:
    def __init__(self,file):
        data=open(file,'rb').read()
        assert data[:4]==b'glTF'
        n=struct.unpack_from('<I',data,12)[0]
        self.d=json.loads(data[20:20+n])
        self.b=data[28+n:]
        self.tex=Image.open(io.BytesIO(self.view(self.d['images'][0]['bufferView']))).convert('RGB')
        self.nodes=self.d['nodes']
        self.mesh=[]
        for mesh in self.d['meshes']:
            p=mesh['primitives'][0]
            a={k:self.acc(v) for k,v in p['attributes'].items()}
            self.mesh.append((a,self.acc(p['indices']).reshape(-1,3)))
    def view(self,i):
        v=self.d['bufferViews'][i]
        j=v.get('byteOffset',0)
        return self.b[j:j+v['byteLength']]
    def acc(self,i):
        a=self.d['accessors'][i]
        v=self.d['bufferViews'][a['bufferView']]
        col={'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16,'SCALAR':1}[a['type']]
        dtype=np.dtype({5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']])
        return np.ndarray((a['count'],col),dtype,buffer=self.b,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',col*dtype.itemsize),dtype.itemsize))
    def pose(self,act='',time=0):
        nd=[n.copy() for n in self.nodes]
        if act:
            ani=next(a for a in self.d['animations'] if a['name']==act)
            for c in ani['channels']:
                t=c['target']
                s=ani['samplers'][c['sampler']]
                ts=self.acc(s['input']).ravel()
                values=self.acc(s['output'])
                i=np.clip(np.searchsorted(ts,time),1,len(ts)-1)
                if len(ts)==1: val=values[0]
                else:
                    f=np.clip((time-ts[i-1])/(ts[i]-ts[i-1]),0,1)
                    a,b=values[i-1],values[i]
                    if t['path']=='rotation' and a@b<0: b=-b
                    val=a*(1-f)+b*f
                nd[t['node']][t['path']]=val
        mats={}
        def walk(i,mat):
            n=nd[i]
            m=np.identity(4)
            m[:3,3]=n.get('translation',[0,0,0])
            m[:3,:3]=rot(n.get('rotation',[0,0,0,1]))*n.get('scale',[1,1,1])
            mats[i]=mat@m
            for j in n.get('children',[]):walk(j,mats[i])
        for i in self.d['scenes'][0]['nodes']: walk(i,np.identity(4))
        return mats
    def skin(self,mats):
        skin=self.d['skins'][0]
        mat=np.array([mats[i] for i in skin['joints']])@self.acc(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        for a,f in self.mesh:
            m=(mat[a['JOINTS_0']]*a['WEIGHTS_0'][:,:,None,None]).sum(1)
            p=(m[:,:3,:3]@a['POSITION'][:,:,None]).squeeze(2)+m[:,:3,3]
            yield p,a['TEXCOORD_0'],f
if __name__=='__main__':
    hero=Glb('refs/sw-hero.glb')
    np.set_printoptions(precision=3,suppress=True)
    for act in ['','ready','idle','maul-ready','rule-light1','rule-heavy','maul-guard','pole-ready','guard','light1','maul-idle','maul-run','parry']:
        ani=next((a for a in hero.d['animations'] if a['name']==act),None)
        maxt=max(hero.acc(s['input'])[-1,0] for s in ani['samplers']) if ani else 0
        print(act,round(maxt,3))
        for t in np.linspace(0,maxt,4)[:(3 if 'rule' in act else 1)]:
            m=hero.pose(act,t)
            print(m[3][:3,3],m[3][:3,1],m[3][:3,2],(np.linalg.inv(m[3])@m[9])[:3,3])
            if act=='':print('Original blade bounds in grip',[(p.min(0),p.max(0)) for p in [(hero.mesh[-1][0]['POSITION']-m[3][:3,3])@m[3][:3,:3]]])
