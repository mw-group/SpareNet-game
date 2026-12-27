import json,struct,io
import numpy as np
from PIL import Image
def read(path):
    data=open(path,'rb').read()
    length,=struct.unpack_from('<I',data,12)
    return json.loads(data[20:20+length]),data[28+length:]
def quatmat(q):
    x,y,z,w=q
    return np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]])
class File:
    def __init__(self,path):
        g,buf=read(path)
        def block(i):
            v=g['bufferViews'][i];j=v.get('byteOffset',0)
            return buf[j:j+v['byteLength']]
        def ptr(i):
            a=g['accessors'][i]
            return np.frombuffer(block(a['bufferView']),dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
        self.g=g
        mesh=g['meshes'][0]['primitives'][0]
        a={k:ptr(i) for k,i in mesh['attributes'].items()}
        self.p=a['POSITION'].astype(float);self.n=a['NORMAL'];self.uv=a['TEXCOORD_0']
        self.w=a['WEIGHTS_0'];self.j=a['JOINTS_0']
        self.f=ptr(mesh['indices']).reshape(-1,3)
        self.tex=Image.open(io.BytesIO(block(g['images'][0]['bufferView']))).convert('RGB')
        self.names=[n['name'] for n in g['nodes']]
        self.bones=g['skins'][0]['joints']
        self.ib=ptr(g['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        self.clips={}
        for c in g.get('animations',[]):
            tracks={}
            for channel in c['channels']:
                t=channel['target'];s=c['samplers'][channel['sampler']]
                tracks[t['node'],t['path']]=ptr(s['output'])
            self.clips[c['name']]=(ptr(s['input']).flatten(),tracks)
    def pose(self,clip=None,frame=0):
        tracks={} if clip is None else self.clips[clip][1]
        g=self.g
        pose=np.zeros((len(self.names),4,4))
        def node(j,parent):
            n=g['nodes'][j];m=np.eye(4)
            def path(k,d):return tracks[j,k][frame] if (j,k) in tracks else n.get(k,d)
            m[:3,:3]=quatmat(path('rotation',[0,0,0,1]))
            m[:3,3]=path('translation',[0,0,0])
            pose[j]=parent@m
            for x in n.get('children',[]):node(x,pose[j])
        for j in g['scenes'][0]['nodes']:node(j,np.eye(4))
        palette=pose[self.bones]@self.ib
        p=np.einsum('ij,ijkl,il->ik',self.w,palette[self.j,:3,:],np.column_stack((self.p,np.ones(len(self.p)))))
        return p[:,[0,2,1]]*[1,-1,1],pose
if __name__=='__main__':
    import sys
    a=File(sys.argv[1]);p,q=a.pose()
    print(a.names,a.tex.size,len(a.f),len(p),p.min(0),p.max(0),a.g['materials'])
    print(a.g['nodes'][a.names.index('hips')])
