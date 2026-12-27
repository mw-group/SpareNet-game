"""Exact GLB data, in the working axes of the supplied control rig."""
import sys,os,json,struct
import numpy as np
from math import *
C=np.array([[-1.,0,0],[0,0,1],[0,1,0]])
def read(path):
    d=open(path,'rb').read();n=struct.unpack_from('<I',d,12)[0]
    return json.loads(d[20:20+n]),bytearray(d[28+n:])
def write(path,g,buf):
    buf.extend(b'\0'*(-len(buf)%4))
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode()
    s+=b' '*(-len(s)%4)
    with open(path,'wb') as fp:fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def quat(q):
    x,y,z,w=q
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
        [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
        [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
class Asset:
    def __init__(self,path='refs/sw-weigher.glb'):
        g,self.buf=read(path);self.g=g
        def view(i):
            d=g['bufferViews'][i];off=d.get('byteOffset',0)
            return self.buf[off:off+d['byteLength']]
        def access(i):
            a=g['accessors'][i]
            return np.frombuffer(view(a['bufferView']),dtype={5126:'<f4',5125:'<u4',5123:'<u2',5121:'B'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
        self.jpg=view(g['images'][0]['bufferView'])
        self.ids=g['skins'][0]['joints']
        self.names=[g['nodes'][i]['name'] for i in self.ids]
        self.ibm=access(g['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float)
        self.rest=np.linalg.inv(self.ibm)
        self.par={}
        for i in self.ids:
            for j in g['nodes'][i].get('children',[]): self.par[j]=i
        pos=[];faces=[];uv=[];W=[]
        for m in g['meshes']:
            p=m['primitives'][0];a=p['attributes']
            f=access(p['indices']).reshape(-1,3).astype(int)
            faces.append(f+sum(map(len,pos)));pos.append(access(a['POSITION']))
            uv.append(access(a['TEXCOORD_0'])[f])
            weights=np.zeros((len(pos[-1]),len(self.names)))
            for j,w in zip(access(a['JOINTS_0']).T,access(a['WEIGHTS_0']).T):
                weights[np.arange(len(weights)),j]+=w
            W.append(weights)
        self.P=np.vstack(pos)@C;self.W=np.vstack(W);self.f=np.vstack(faces);self.uv=np.vstack(uv)
        self.clips={}
        for a in g['animations']:
            channels={}
            for ch in a['channels']:
                s=a['samplers'][ch['sampler']]
                assert s['interpolation']=='LINEAR'
                t=access(s['input']).ravel().astype(float)*30
                target=ch['target'];channels[target['node'],target['path']]=access(s['output']).astype(float)
            self.clips[a['name']]=t,channels
    def palette(self,name,t):
        times,data=self.clips[name]
        i=int(np.clip(times.searchsorted(t)-1,0,len(times)-2))
        f=np.clip((t-times[i])/(times[i+1]-times[i]),0,1)
        def get(n,k,default):
            if (n,k) not in data:return self.g['nodes'][n].get(k,default)
            a,b=data[n,k][i:i+2]
            if k=='rotation':
                d=a@b
                if d<0:b=-b;d=-d
                if d<.9999:
                    r=acos(d)
                    return (sin(r*(1-f))*a+sin(r*f)*b)/sin(r)
            v=a+(b-a)*f
            return v if k!='rotation' else v/np.linalg.norm(v)
        m={}
        for n in self.ids:
            a=np.eye(4);a[:3,:3]=quat(get(n,'rotation',[0,0,0,1]))*get(n,'scale',[1,1,1])
            a[:3,3]=get(n,'translation',[0,0,0])
            m[n]=m[self.par[n]]@a if n in self.par else a
        pal=np.array(list(m.values()))@self.ibm
        out=C@pal[:,:3];out[:,:,:3]=out[:,:,:3]@C
        return out
    def skin(self,pal):
        return np.einsum('ijk,ik->ij',(self.W@pal.reshape(len(self.names),12)).reshape(-1,3,4),np.c_[self.P,np.ones(len(self.P))])
    def sample(self,name,t):
        return self.skin(self.palette(name,t))
    def texture(self):
        import io
        from PIL import Image
        im=Image.open(io.BytesIO(self.jpg))
        assert im.size==(1024,1024) and im.format=='JPEG'
        return np.asarray(im.convert('L'),float)
if __name__=='__main__':
    a=Asset()
    for n,p,r in zip(a.names,a.palette('waits',0),a.rest):
        x=C@r[:3,3]
        print(n,x.round(4),(p[:,:3]@x+p[:,3]).round(5),(p[:,:3]*1000).round().astype(int).flatten())
