"""Read the supplied glTF skin directly, including the left hand socket."""
import numpy as np
import json,struct
from math import sin,cos,pi

class GLB:
    def __init__(self,path):
        self.data=open(path,'rb').read()
        n=struct.unpack_from('<I',self.data,12)[0]
        self.g=json.loads(self.data[20:20+n])
        self.offset=28+n
    def view(self,i):
        v=self.g['bufferViews'][i]
        start=self.offset+v.get('byteOffset',0)
        return self.data[start:start+v['byteLength']]
    def texture(self):
        return self.view(self.g['images'][0]['bufferView'])
    def read(self,i):
        a=self.g['accessors'][i]
        n={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1,'MAT4':16}[a['type']]
        dtype={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1',5122:'<i2'}[a['componentType']]
        result=np.frombuffer(self.view(a['bufferView']),dtype=dtype,offset=a.get('byteOffset',0),count=a['count']*n)
        if a.get('normalized'):result=result/np.iinfo(dtype).max
        return result.reshape(-1,n)
    def pose(self,clip,t):
        g=self.g
        nodes=[n.copy() for n in g['nodes']]
        if clip:
            anim=next(a for a in g['animations'] if a['name']==clip)
            for c in anim['channels']:
                s=anim['samplers'][c['sampler']]
                time=self.read(s['input']).ravel()
                a=self.read(s['output'])
                v=t*time[-1]
                j=min(len(time)-1,np.searchsorted(time,v))
                u=0 if j==0 else (v-time[j-1])/(time[j]-time[j-1])
                x,y=a[j-1],a[j]
                if c['target']['path']=='rotation' and x@y<0:x=-x
                nodes[c['target']['node']][c['target']['path']]=x*(1-u)+y*u
        self.M={}
        def walk(i,P):
            n=nodes[i]
            x,y,z,w=np.asarray(n.get('rotation',[0.,0,0,1]),float)
            skew=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
            L=np.eye(4)
            L[:3,:3]=(np.eye(3)+2*(skew@skew+w*skew)/(x*x+y*y+z*z+w*w))@np.diag(n.get('scale',[1]*3))
            L[:3,3]=n.get('translation',[0]*3)
            self.M[i]=self.M[n.get('name',i)]=P@L
            for j in n.get('children',[]):walk(j,P@L)
        for i in g['scenes'][0]['nodes']:walk(i,np.eye(4))
        skin=g['skins'][0]
        bind=self.read(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        self.skin=np.array([self.M[i] for i in skin['joints']])@bind
        return self
    def parts(self):
        for m in self.g['meshes']:
            for p in m['primitives']:
                data={k:self.read(v) for k,v in p['attributes'].items()}
                pos=data['POSITION'].astype(float)
                if 'JOINTS_0' in data:
                    matrices=(self.skin[data['JOINTS_0']]*data['WEIGHTS_0'][:,:,None,None]).sum(axis=1)
                    pos=(matrices[:,:3,:3]@pos[:,:,None]).squeeze(-1)+matrices[:,:3,3]
                yield m['name'],pos,data['TEXCOORD_0'],self.read(p['indices']).reshape(-1,3)
if __name__=='__main__':
    hero=GLB('refs/sw-hero.glb')
    for clip in [None,'ready','guard','idle','parry','walk']:
        M=hero.pose(clip,.23).M
        print(clip)
        for node in ('foreL','handL','gripL'):
            print(node, M[node][:3,:].round(3))
