"""Read an embedded glTF and evaluate the hero's skinned poses in game space."""
import struct, json
from pathlib import Path
import numpy as np

def rotation(q):
    x,y,z,w=q / np.linalg.norm(q)
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
                     [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
                     [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def sample(keys,values,t):
    i=max(0,min(np.searchsorted(keys,t)-1,len(keys)-2))
    if len(keys)<2: return values[0]
    f=np.clip((t-keys[i])/(keys[i+1]-keys[i]),0,1)
    a,b=values[i:i+2]
    if len(a)==4:
        dot=np.dot(a,b)
        if dot<0: b=-b
        if abs(dot)<.9995:
            th=np.arccos(abs(dot))
            return (np.sin((1-f)*th)*a+np.sin(f*th)*b)/np.sin(th)
    return a+(b-a)*f
class File:
    def __init__(self,path):
        glb=Path(path).read_bytes()
        n=struct.unpack_from('<I',glb,12)[0]
        self.j=json.loads(glb[20:20+n])
        self.data=memoryview(glb)[28+n:]
        self.nodes=self.j['nodes']
        self.id={node['name']:i for i,node in enumerate(self.nodes)}
        self.cache={}
    def view(self,v):
        view=self.j['bufferViews'][v]
        s=view.get('byteOffset',0)
        return self.data[s:s+view['byteLength']]
    def texture(self):
        return self.view(self.j['images'][0]['bufferView'])
    def attr(self,i):
        if i not in self.cache:
            a=self.j['accessors'][i]
            size={'VEC3':3,'VEC4':4,'VEC2':2,'SCALAR':1,'MAT4':16}[a['type']]
            fmt={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
            self.cache[i]=np.frombuffer(self.view(a['bufferView']),dtype=fmt,count=size*a['count'],offset=a.get('byteOffset',0)).reshape(-1,size)
        return self.cache[i]
    def pose(self,clip,time):
        anim=next(a for a in self.j['animations'] if a['name']==clip)
        nodes=[node.copy() for node in self.nodes]
        for c in anim['channels']:
            s=anim['samplers'][c['sampler']]
            target=c['target']
            nodes[target['node']][target['path']]=sample(self.attr(s['input']).ravel(),self.attr(s['output']),time)
        ws={}
        def calc(i,base):
            node=nodes[i]
            m=np.eye(4)
            if 'rotation' in node: m[:3,:3]=rotation(node['rotation'])
            if 'scale' in node: m[:3,:3]*=np.array(node['scale'])
            if 'translation' in node: m[:3,3]=node['translation']
            ws[i]=base@m
            for k in node.get('children',[]): calc(k,ws[i])
        for i in self.j['scenes'][0]['nodes']:calc(i,np.eye(4))
        return ws
    def meshes(self,pose=None):
        if pose:
            skin=self.j['skins'][0]
            ibms=self.attr(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
            matrices=np.array([pose[i] for i in skin['joints']])@ibms
        for mesh in self.j['meshes']:
            if mesh['name']=='sword':continue
            for prim in mesh['primitives']:
                a={k:self.attr(v) for k,v in prim['attributes'].items()}
                p=a['POSITION']
                if pose:
                    mat=(matrices[a['JOINTS_0']]*a['WEIGHTS_0'][:,:,None,None]).sum(1)
                    p=(mat[:,:3,:3]@p[:,:,None])[:,:,0]+mat[:,:3,3]
                yield p,self.attr(prim['indices']).reshape(-1,3),a['TEXCOORD_0']
if __name__=='__main__':
    model=File('refs/sw-hero.glb')
    for c in ['maul-ready','maul-idle','maul-run','maul-guard','rule-heavy','rule-light1','rule-light2']:
        for t in ([0,.3,.55,.8,1,1.25,1.4] if 'rule' in c else [0]):
            ws=model.pose(c,t)
            R,L=[ws[model.id['grip'+h]] for h in 'RL']
            print(c,t,'R',R[:3,3].round(2),'L in R',(np.linalg.inv(R)@L)[:3,3].round(3),'dir',R[:3,1].round(2),'edge',R[:3,2].round(2))
