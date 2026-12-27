"""Independent sampler for the delivered bytes. No Blender runtime required."""
import json,struct,io
import numpy as np
from PIL import Image
from surface import *
from motion import pose,lengths
def rotq(q):
    x,y,z,w=q/np.linalg.norm(q)
    return I+2*v(-y*y-z*z,x*y-z*w,x*z+y*w,x*y+z*w,-x*x-z*z,y*z-x*w,x*z-y*w,y*z+x*w,-x*x-y*y).reshape(3,3)
T=np.array([[-1,0,0],[0,0,1],[0,1,0]])
class File:
    def __init__(self,path='out/sw-copyist.glb'):
        f=open(path,'rb')
        magic,version,total,n,typ=struct.unpack('<4sIII4s',f.read(20));self.g=g=json.loads(f.read(n))
        f.read(8);self.data=f.read();self.nodes=g['nodes']
        assert total==f.tell()
        self.tex=Image.open(io.BytesIO(self.buf(g['images'][0]['bufferView'])))
        self.img=np.array(self.tex.convert('L'),float)
        self.skin=g['skins'][0]
        self.joints=self.skin['joints']
        self.names=[self.nodes[i]['name'] for i in self.joints]
        self.inv=self.acc(self.skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        self.meshes={}
        for m in g['meshes']:
            p=m['primitives'][0]
            attrs=p['attributes']
            assert set(attrs)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
            V,N,U,J,W=[self.acc(attrs[k]) for k in ['POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0']]
            F=self.acc(p['indices']).reshape(-1,3)
            assert np.max(abs(W.sum(1)-1))<.00001
            self.meshes[m['name']]=(V,F,U[F],J,W)
        self.tracks={};self.times={}
        for a in g['animations']:
            c={}
            for q in a['channels']:
                tar=q['target'];sm=a['samplers'][q['sampler']]
                assert sm['interpolation']=='LINEAR'
                values=self.acc(sm['output']).astype(float)
                c[tar['node'],tar['path']]=values
                times=self.acc(sm['input']).flatten()*30
                assert np.allclose(times[[0,*range(2,len(times)-2),-1]],np.arange(lengths[a['name']]+1),atol=.0001)
                self.times[a['name']]=np.round(times,4)
            self.tracks[a['name']]=c
    def buf(self,i):
        b=self.g['bufferViews'][i];o=b.get('byteOffset',0)
        return self.data[o:o+b['byteLength']]
    def acc(self,i):
        a=self.g['accessors'][i]
        return np.frombuffer(self.buf(a['bufferView']),dtype={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]).reshape(a['count'],-1)
    def matrices(self,n=None,t=0):
        tracks=self.tracks.get(n,{})
        def at(i,k,d):
            if (i,k) not in tracks:return np.array(self.nodes[i].get(k,d))
            a=tracks[i,k];ts=self.times[n];j=np.searchsorted(ts,t,side='right')-1
            if t-ts[j]<1.e-7 or j+1>=len(a):return a[j]
            p,q=a[j:j+2];x=(t-ts[j])/(ts[j+1]-ts[j])
            if k=='rotation':
                if p@q<0:q=-q
                angle=np.arccos(min(1,p@q))
                if angle>.0001:return (p*sin(angle*(1-x))+q*sin(angle*x))/sin(angle)
            return mix(p,q,x)
        mat={}
        def visit(i,prev):
            local=np.eye(4);local[:3,:3]=rotq(at(i,'rotation',[0,0,0,1]))*at(i,'scale',[1,1,1])
            local[:3,3]=at(i,'translation',[0,0,0])
            mat[i]=prev@local
            for j in self.nodes[i].get('children',[]):visit(j,mat[i])
        for i in self.g['scenes'][0]['nodes']:visit(i,np.eye(4))
        return np.array([mat[i] for i in self.joints])@self.inv
    def model(self,n=None,t=0,frame=None):
        if frame is None:mat=self.matrices(n,t)[:,:3,:]
        else:
            Q=np.eye(4);Q[:3,:3]=T
            mat=np.array([T@frame.palette()[list(bones).index(b)]@Q for b in self.names])
        vs=[];fs=[];uv=[];offset=0
        for k in ['body']+(['sheet'] if n in ('writes','dry') else []):
            V,F,U,J,W=self.meshes[k]
            vs.append(np.einsum('nhij,nh,nj->ni',mat[J],W,np.c_[V,np.ones(len(V))])@T)
            fs.append(F+offset);uv.append(U)
            offset+=len(V)
        return np.concatenate(vs),np.concatenate(fs),np.concatenate(uv),self.img
    def validate(self):
        print('GLB',self.names,[(k,len(a[1])) for k,a in self.meshes.items()],self.tex.size,self.tex.format)
        assert set(self.names)==set(bones) and set(lengths)==set(self.tracks)
        assert np.max(abs(self.matrices()-np.eye(4)))<1e-5
        for n,d in lengths.items():
            c=self.tracks[n]
            assert set(x for x,path in c)==set(self.joints)
            root=self.joints[self.names.index('root')]
            assert all(np.max(abs(q-q[0]))<1e-6 for (j,p),q in c.items() if j==root)
            print(n,'loop error',max(np.max(abs(q[0]-q[-1])) for q in c.values()),'samplers',len(c))
            error=0;J=[]
            for t in range(d+1):
                A=self.matrices(n,t)[:,:3,:]
                Q=np.eye(4);Q[:3,:3]=T
                P=pose(n,t).palette()
                B=np.array([T@P[list(bones).index(b)]@Q for b in self.names])
                error=max(error,np.max(abs(A-B)))
                J.append(A)
            print('deform error',error)
            assert error<1e-5
            for (idx,p),q in c.items():
                if p=='rotation':
                    speed=np.degrees(np.arccos(np.clip(abs((q[1:]*q[:-1]).sum(1)),0,1)))*2
                    if speed.max()>18:print(self.nodes[idx]['name'],'peak angular change',speed.max(),np.argmax(speed))
        J=self.meshes['body'][3];W=self.meshes['body'][4];V=self.meshes['body'][0]@T
        for k,start in [('R',0),('L',9)]:
            ids=((J==self.names.index('foot'+k))&(W>.99)).any(1)&(V[:,2]<.005)
            assert ids.any()
            slip=0
            for offset in [start,start+18]:
                p=np.array([self.model('walks',t%36)[0][ids]+.05*t*Y for t in np.arange(offset,offset+10.001,.125)])
                slip=max(slip,np.max(np.linalg.norm(p-p[:1],axis=2)))
            print('planted',k,'max slip mm',1000*slip)
            assert slip<.015
        print('validated')
if __name__=='__main__':File().validate()
