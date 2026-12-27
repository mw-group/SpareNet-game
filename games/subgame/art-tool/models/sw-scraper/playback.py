"""Read the actual glTF skin, embedded JPEG and samplers without Blender."""
import struct,json,io
from types import SimpleNamespace
from PIL import Image
from motion import *
toGame=np.array([[1.,0.,0.],[0.,0.,1.],[0.,1.,0.]])
def matrix(q):
    x,y,z,w=q
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
                     [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
                     [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
class File:
    def __init__(self,path='out/sw-scraper.glb'):
        raw=open(path,'rb').read()
        sig,version,size,js=struct.unpack_from('<4sIII',raw)
        assert size==len(raw) and sig==b'glTF' and version==2
        self.g=g=json.loads(raw[20:20+js])
        self.buf=raw[28+js:]
        self.nodes=g['nodes']
        self.joints=g['skins'][0]['joints']
        self.names=[self.nodes[i]['name'] for i in self.joints]
        self.inv=self.arr(g['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        assert len(g['images'])==1
        self.tex=np.asarray(Image.open(io.BytesIO(self.block(g['images'][0]['bufferView']))))
        self.mesh={}
        for obj in g['meshes']:
            name=obj['name']
            p=obj['primitives'][0]
            data={key:self.arr(v) for key,v in p['attributes'].items()}
            assert set(data)=={'TEXCOORD_0','NORMAL','POSITION','JOINTS_0','WEIGHTS_0'}
            f=self.arr(p['indices']).astype(int).reshape(-1,3)
            uv=data['TEXCOORD_0'][f]*1024
            v=data['POSITION']
            assert np.max(abs(data['WEIGHTS_0'].sum(1)-1))<1.e-5
            self.mesh[name]=SimpleNamespace(p=v@toGame*1000,f=f,uv=uv,w=data['WEIGHTS_0'],j=data['JOINTS_0'].astype(int),name=name)
        self.actions={}
        for a in g['animations']:
            channels=[]
            for ch in a['channels']:
                s=a['samplers'][ch['sampler']]
                assert s['interpolation']=='LINEAR'
                time=self.arr(s['input']).ravel()*30
                channels.append((ch['target']['node'],ch['target']['path'],time,self.arr(s['output'])))
            self.actions[a['name']]=channels
    def block(self,i):
        b=self.g['bufferViews'][i];k=b.get('byteOffset',0)
        return self.buf[k:k+b['byteLength']]
    def arr(self,i):
        a=self.g['accessors'][i];B=self.block(a['bufferView'])
        d={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        return np.frombuffer(B,d,offset=a.get('byteOffset',0)).reshape(a['count'],-1).astype(float)
    def pose(self,action=None,t=0):
        nodes=[n.copy() for n in self.nodes]
        if action:
            for i,key,ts,vals in self.actions[action]:
                j=int(np.clip(ts.searchsorted(t)-1,0,len(ts)-2))
                u=np.clip((t-ts[j])/(ts[j+1]-ts[j]),0,1)
                a,b=vals[j:j+2]
                if key=='rotation':
                    if a@b<0:b=-b
                    theta=acos(np.clip(a@b,-1,1))
                    val=unit(lerp(a,b,u)) if theta<.001 else (a*sin((1-u)*theta)+b*sin(u*theta))/sin(theta)
                else:val=lerp(a,b,u)
                nodes[i][key]=val
        world={}
        def solve(i,parent):
            n=nodes[i];m=np.eye(4)
            m[:3,:3]=matrix(unit(np.array(n.get('rotation',[0,0,0,1]))))@np.diag(n.get('scale',[1,1,1]))
            m[:3,3]=n.get('translation',[0,0,0])
            world[i]=parent@m
            for j in n.get('children',[]):solve(j,world[i])
        for i in self.g['scenes'][0]['nodes']:solve(i,np.eye(4))
        self.loc={n:toGame@world[i][:3,3]*1000 for i,n in zip(self.joints,self.names)}
        P=np.stack([world[i] for i in self.joints])@self.inv
        return np.concatenate([toGame@P[:,:3,:3]@toGame,(toGame@P[:,:3,3:])*1000],2)
    def palette(self,f):
        return np.array([np.column_stack([f.r[n],f.p[n]-f.r[n]@bones[n][1]]) for n in self.names])
    def apply(self,P,flat=False):
        result=[]
        for name in ['body','flat' if flat else 'sack']:
            m=self.mesh[name]
            A=(P[m.j]*m.w[:,:,None,None]).sum(1)
            v=np.einsum('nij,nj->ni',A[:,:,:3],m.p)+A[:,:,3]
            result.append(SimpleNamespace(p=v,f=m.f,uv=m.uv))
        return result
def verify():
    g=File()
    print('dimensions',g.tex.shape,'mesh inventory',[(m.name,len(m.p),len(m.f)) for m in g.mesh.values()])
    print('rest inverse bind err',abs(g.pose()-np.eye(4)[:3]).max())
    assert set(g.actions)==set(lengths)
    for name,N in lengths.items():
        C=g.actions[name]
        assert set(i for i,key,T,vals in C if key=='rotation')==set(g.joints)
        assert all(abs(T[-1]-N)<.0001 and T[0]==0 and (np.diff(T)>0).all() for _,_,T,_ in C)
        seam=np.max(abs(g.pose(name,0)-g.pose(name,N)))
        print(name,'loop error',seam)
        e=0;drift=0;frames=[];floor=1000
        for t in np.arange(0,N,.125):
            P=g.pose(name,t)
            if t==int(t):
                reference=evaluate(name,t)
                e=max(e,max(norm(v-reference.p[key]) for key,v in g.loc.items()))
            assert norm(g.loc['root'])<1.e-6
            body=g.apply(P)[0]
            floor=min(floor,body.p[:,2].min())
            flight=True
            for k in sides:
                foot=g.loc['foot'+k]
                if foot[2]<85:flight=False
                if name=='scrapes':continue
                u=(t-(N/2 if k=='R' else 0))%N
                if u<=(5.6 if N==18 else 15.6):
                    expected=V(sides[k]*155,(257-110*u if N==18 else 266-40*u),84)
                    drift=max(drift,norm(foot-expected))
            if flight:frames.append(t)
        print('max joint position error at keys, planted foot error, lowest mesh z in mm',e,drift,floor,'seconds airborne',len(frames)/240)
        assert e<.12 and drift<20 and floor>-5
if __name__=='__main__':verify()
