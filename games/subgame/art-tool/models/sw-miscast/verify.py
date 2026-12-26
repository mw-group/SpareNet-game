"""Independent glTF playback. Inspects the delivery, including its raw JPEG and inverse binds."""
import json,struct,io
from PIL import Image
from proof import *
def Q(q):
    x,y,z,w=q/np.linalg.norm(q)
    return np.array([[1-2*y*y-2*z*z,2*x*y-2*w*z,2*x*z+2*w*y],[2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x],[2*x*z-2*w*y,2*y*z+2*w*x,1-2*x*x-2*y*y]])
def slerp(a,b,q):
    if a@b<0:b=-b
    t=np.arccos(min(1.,a@b))
    if t<.00001:return unit(mix(a,b,q))
    return (a*sin((1-q)*t)+b*sin(q*t))/sin(t)
class Glb:
    def __init__(self,filename='out/sw-miscast.glb'):
        buf=open(filename,'rb').read()
        length=struct.unpack_from('<I',buf,12)[0]
        g=self.g=json.loads(buf[20:20+length]);body=buf[28+length:]
        def view(i):
            r=g['bufferViews'][i];st=r.get('byteOffset',0)
            return body[st:st+r['byteLength']]
        def get(i):
            a=g['accessors'][i];d={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
            dtype={5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}[a['componentType']]
            y=np.frombuffer(view(a['bufferView']),dtype,a['count']*d,offset=a.get('byteOffset',0))
            return y.reshape(-1,d)
        assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
        im=np.asarray(Image.open(io.BytesIO(view(g['images'][0]['bufferView']))))
        assert im.shape==(1024,1024,3) and np.max(np.ptp(im,axis=-1))==0
        self.tex=im[:,:,0]
        s=g['skins'][0];self.ids=s['joints']
        self.names=[g['nodes'][i]['name'] for i in self.ids]
        self.ibms=get(s['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float)
        assert set(self.names)==set(bind)
        data=[]
        for m in g['meshes']:
            p=m['primitives'][0];a={n:get(i) for n,i in p['attributes'].items()}
            assert set(a)=={'POSITION','TEXCOORD_0','NORMAL','JOINTS_0','WEIGHTS_0'}
            x=a['POSITION'].astype(float)@rx(-90)
            w=np.zeros((len(x),len(self.ids)))
            for j in range(4):
                w[np.arange(len(w)),a['JOINTS_0'][:,j]]+=a['WEIGHTS_0'][:,j]
            assert np.allclose(w.sum(1),1)
            f=get(p['indices']).reshape(-1,3).astype(int);uv=a['TEXCOORD_0'][f]*1024
            print(m['name'],len(f),'tri',len(w),'verts',np.count_nonzero(w,axis=1).max(),'influences')
            data.append((np.column_stack([x,np.ones(len(x))]),w[:,[self.names.index(n) for n in bind]],f,uv))
        self.data=join(data)
        self.clips={}
        for clip in g['animations']:
            n=clip['name'];channels={}
            for c in clip['channels']:
                a=clip['samplers'][c['sampler']];b=c['target']
                assert a['interpolation']=='LINEAR'
                values=get(a['output']).astype(float);ts=get(a['input']).ravel().astype(float)*30
                assert abs(ts[-1]-DUR[n])<.0001
                channels[b['node'],b['path']]=values
            assert set(i for i,path in channels)==set(self.ids)
            assert len(channels)==3*len(self.ids)
            self.clips[n]=(ts,channels)
        assert list(self.clips)==list(DUR)
    def pose(self,n,t):
        ts,ch=self.clips[n];idx=max(0,min(len(ts)-2,np.searchsorted(ts,t)-1));u=(t-ts[idx])/(ts[idx+1]-ts[idx])
        def get(i,path):
            a,b=ch[i,path][idx:idx+2]
            return slerp(a,b,u) if path=='rotation' else mix(a,b,u)
        world={}
        def visit(i,parent):
            M=np.eye(4)
            M[:3,3]=get(i,'translation');M[:3,:3]=Q(get(i,'rotation'))@np.diag(get(i,'scale'))
            world[i]=parent@M
            for k in self.g['nodes'][i].get('children',[]):visit(k,world[i])
        visit(self.ids[0],np.eye(4))
        out={}
        for name,i,inv in zip(self.names,self.ids,self.ibms):
            A=world[i]@inv
            M=rx(90)@A[:3,:3]@rx(-90)
            h,R=bind[name];out[name]=(M@h+rx(90)@A[:3,3],M@R)
        return out
    def points(self,n,t=0):return skin(self.data,self.pose(n,t))
    def check(self):
        print('textures',self.g['textures'])
        for n,(ts,ch) in self.clips.items():
            errors=[];scales=[];floors=[]
            for t in range(DUR[n]+1):
                f=self.pose(n,t)
                errors.append(np.max(abs(deform(f)-deform(pose(n,t)))))
                z=skin(self.data,f)[:,2];floors.append(z.min())
                scales.extend(np.linalg.norm(m,axis=0)[1] for p,m in f.values())
                assert np.max(abs(deform(f)[0]-np.eye(4)[:3]))<.00001
            print(n,'max delta',round(max(errors),6),'floor',round(min(floors),5),'scales',round(min(scales),3),round(max(scales),3))
            assert max(errors)<1e-4
            if not n.startswith('melt'):
                assert np.max(abs(self.points(n,0)-self.points(n,DUR[n])))<.00001
            else:
                for t,i in [(0,n[4]),(27,n[5])]:
                    assert np.max(abs(self.points(n,t)-self.points(list(DUR)[int(i)*2],0)))<.00001
            if n in SPEED:self.contacts(n)
    def contacts(self,n):
        N=DUR[n];data=self.data
        worst=0
        for k,s in SIDES.items():
            for member,stance,start in [('shin',{'creeps':.42,'stalks':.495,'sways':.485}[n],0)]+([('tip',.425,N*.5-1)] if n=='creeps' else []):
                start+=0 if s<0 else N*.5
                j=list(bind).index(member+k)
                mask=(data[1][:,j]==1)
                local=(data[0][:,:3]-bind[member+k][0])@bind[member+k][1]
                mask&=local[:,1]>local[mask,1].max()-.0001
                trace=[]
                for t in np.arange(start,start+stance*N,.125):
                    trace.append(self.points(n,t%N)[mask]-Y*t*SPEED[n]/30)
                worst=max(worst,np.linalg.norm(np.ptp(trace,axis=0),axis=1).max())
        print('  maximum planted travel',round(worst*1000,3),'mm')
        assert worst<.020
if __name__=='__main__':
    e=Glb();e.check()
