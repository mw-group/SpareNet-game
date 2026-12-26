import sys,os,json,struct
sys.path.insert(0,os.path.abspath('refs'))
from motion import *
from transition import blend, rise as tween
from rig import smooth,ramp
flip=np.eye(3)[[0,2,1]]
def mat(q):
    x,y,z,w=unit(q)
    return np.array([[1-2*y*y-2*z*z,2*x*y-2*w*z,2*x*z+2*w*y],[2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x],[2*x*z-2*w*y,2*y*z+2*w*x,1-2*x*x-2*y*y]])
def slerp(q,p,t):
    if q@p<0:p=-p
    a=np.arccos(np.clip(q@p,-1,1))
    if a<.001:return unit(mix(q,p,t))
    return (q*sin(a*(1-t))+p*sin(t*a))/sin(a)
class File:
    def __init__(self,path):
        data=open(path,'rb').read()
        n=struct.unpack_from('<I',data,12)[0]
        self.g=g=json.loads(data[20:20+n]);self.buf=data[28+n:]
        self.j=g['skins'][0]['joints'];self.ids={g['nodes'][i]['name']:i for i in self.j}
        self.tracks={}
        self.bind=self.read(g['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        for a in g['animations']:
            track={}
            for c in a['channels']:
                s=a['samplers'][c['sampler']];i=c['target']['node']
                assert s.get('interpolation','LINEAR')=='LINEAR'
                track[i,c['target']['path']]=(self.read(s['input']).ravel()*30.,self.read(s['output']))
            self.tracks[a['name']]=track
    def raw(self,i):
        v=self.g['bufferViews'][i];k=v.get('byteOffset',0)
        return self.buf[k:k+v['byteLength']]
    def read(self,i):
        a=self.g['accessors'][i]
        return np.frombuffer(self.raw(a['bufferView']),{5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']]).reshape(a['count'],-1).astype(float)
    def matrices(self,clip=None,t=0):
        tracks=self.tracks.get(clip,{})
        model={}
        for n,(pa,a,b) in bones.items():
            i=self.ids[n];node=self.g['nodes'][i]
            def get(k,d):
                if (i,k) not in tracks:return node.get(k,d)
                ts,r=tracks[i,k]
                if t<=ts[0]:return r[0]
                if t>=ts[-1]:return r[-1]
                m=np.searchsorted(ts,t)
                frac=(t-ts[m-1])/(ts[m]-ts[m-1])
                return (slerp if k=='rotation' else mix)(r[m-1],r[m],frac)
            M=np.eye(4)
            M[:3,:3]=mat(get('rotation',[0,0,0,1]))*node.get('scale',[1,1,1])
            M[:3,3]=get('translation',[0,0,0])
            model[n]=model[pa]@M if pa else M
        return model
    def pose(self,clip,t=0):
        m=self.matrices(clip,t);p=Pose(O)
        for n,i in self.ids.items():
            r=flip@(m[n]@self.bind[self.j.index(i)])[:3,:3]@flip
            p.set(n,flip@m[n][:3,3]*1000,r)
        return p
src=File('refs/sw-paving.glb')
def clean(f):
    for n in f.r:
        u,_,v=np.linalg.svd(f.r[n])
        f.r[n]=u@v
    f.r['root']=I
    return f
idle=clean(src.pose('stoops'));flat=clean(src.pose('lies'))
