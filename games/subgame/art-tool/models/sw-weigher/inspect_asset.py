"""Independent GLB reader, using joint node indices (the beam also has a mesh node)."""
import numpy as np,json,struct,io
from PIL import Image
from motion import motion,lengths,extreme,bones
from preview import joints
from math import acos,sin
def quat(q):
    x,y,z,w=q
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
        [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
        [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
C=np.array([[-1.,0,0],[0,0,1],[0,1,0]])
class File:
    def __init__(self):
        d=open('out/sw-weigher.glb','rb').read()
        size=struct.unpack_from('<I',d,12)[0]
        g=self.g=json.loads(d[20:20+size]);buf=d[28+size:]
        def view(i):
            v=g['bufferViews'][i];o=v.get('byteOffset',0)
            return buf[o:o+v['byteLength']]
        def access(i):
            a=g['accessors'][i]
            return np.frombuffer(view(a['bufferView']),dtype={5126:'<f4',5125:'<u4',5123:'<u2',5121:'B'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
        im=Image.open(io.BytesIO(view(g['images'][0]['bufferView'])))
        assert im.format=='JPEG' and im.size==(1024,1024) and len(g['images'])==1
        assert np.ptp(np.asarray(im.convert('RGB')),axis=2).max()==0
        self.img=np.array(im.convert('L'),float)
        self.nodes=g['nodes'];self.skin=g['skins'][0]
        self.links=self.skin['joints']
        self.names=[self.nodes[i]['name'] for i in self.links]
        self.ibm=access(self.skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        assert set(self.names)==set(bones)
        pos=[];weights=[];idx=[];coords=[];faces=[];sizes={}
        for m in g['meshes']:
            p=m['primitives'][0];a=p['attributes']
            assert set(a)=={'POSITION','NORMAL','JOINTS_0','WEIGHTS_0','TEXCOORD_0'}
            t=access(p['indices']).reshape(-1,3).astype(int)
            sizes[m['name']]=len(t)
            faces.append(t+sum(len(x) for x in pos))
            coords.append(access(a['TEXCOORD_0'])[t])
            pos.append(access(a['POSITION']))
            idx.append(access(a['JOINTS_0']));weights.append(access(a['WEIGHTS_0']))
        self.f=np.vstack(faces);self.uv=np.concatenate(coords)
        print('Triangles',sizes,'image',im.format,im.size,'joints',len(self.names))
        assert sizes['beam']<=420 and sum(sizes.values())<=3200
        self.P=np.vstack(pos)@C;self.W=np.zeros((len(self.P),len(self.names)))
        for j in range(4):
            self.W[np.arange(len(self.P)),np.vstack(idx)[:,j]]+=np.vstack(weights)[:,j]
        assert np.max(abs(self.W.sum(1)-1))<1.e-5
        self.weights=self.W[:,[self.names.index(n) for n in bones]]
        self.clips={}
        for a in g['animations']:
            channels={}
            for channel in a['channels']:
                s=a['samplers'][channel['sampler']]
                assert s['interpolation']=='LINEAR'
                t=access(s['input']).ravel().astype(float)*30
                tag=channel['target']
                channels[tag['node'],tag['path']]=access(s['output']).astype(float)
            assert all((i,'rotation') in channels for i in self.links)
            assert all(np.max(abs(A[-1]-A[0]))<1.e-5 for A in channels.values())
            assert all(np.max(abs(A-A[0]))<1.e-6 for (i,k),A in channels.items() if self.nodes[i]['name']=='root')
            self.clips[a['name']]=t,channels
        assert set(self.clips)==set(lengths)
    def sample(self,name,t):
        tx,channels=self.clips[name]
        i=int(np.clip(tx.searchsorted(t)-1,0,len(tx)-2));u=np.clip((t-tx[i])/(tx[i+1]-tx[i]),0,1)
        def get(j,k,default):
            if (j,k) not in channels:return self.nodes[j].get(k,default)
            data=channels[j,k];a=data[i];b=data[i+1]
            if k=='rotation':
                d=np.dot(a,b)
                if d<0:b=-b;d=-d
                if d<.9999:
                    r=acos(d)
                    return (sin(r*(1-u))*a+sin(r*u)*b)/sin(r)
            v=a+(b-a)*u
            return v if k!='rotation' else v/np.linalg.norm(v)
        transforms={}
        def walk(j,parent):
            a=np.eye(4);a[:3,:3]=quat(get(j,'rotation',[0,0,0,1]))*get(j,'scale',[1,1,1])
            a[:3,3]=get(j,'translation',[0,0,0])
            m=transforms[j]=parent@a
            for h in self.nodes[j].get('children',[]):walk(h,m)
        for j in self.g['scenes'][0]['nodes']:walk(j,np.eye(4))
        pal=(np.array([transforms[j] for j in self.links])@self.ibm)[:,:3,:]
        return ((self.W@pal.reshape(-1,12)).reshape(-1,3,4)@np.column_stack((self.P@C,np.ones(len(self.P))))[:,:,None])[:,:,0]@C
    def pose(self,name,spin=0):
        return joints(self.P,self.weights,extreme(name,spin))
def validate(a):
    for name,(ts,channels) in a.clips.items():
        assert abs(lengths[name]-ts[-1])<.0001
        err=0
        for t in ts:
            delta=a.sample(name,t)-joints(a.P,a.weights,motion(name,t))
            err=max(err,np.linalg.norm(delta,axis=1).max())
        print(name,len(ts),'samples, duration',ts[-1]/30,'max control to skin deviation',round(float(err*1000),4),'mm')
        assert err<.001
    for k,offset in [('R',0),('L',22.5)]:
        sole=(a.weights[:,list(bones).index('foot'+k)]>.9999)&(a.P[:,2]<.003)
        foot=a.sample('rounds',offset)[sole]
        slip=0
        for t in np.arange(0,22.51,.125):
            delta=a.sample('rounds',offset+t)[sole]-foot+[0,t/15,0]
            slip=max(slip,np.linalg.norm(delta,axis=1).max())
        print(k,'plant vertices',sole.sum(),'max slip mm',round(1000*float(slip),4))
        assert slip<.015
if __name__=='__main__':validate(File())
