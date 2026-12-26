"""Read the final GLB as an engine would, including joint lookup by skin index."""
import struct,io,json
from PIL import Image
from form import *
from motion import bones,lengths,stoops,trudge,lies,testpose
from examine import collision,view
from types import SimpleNamespace
def slerp(a,b,t):
    if a@b<0:b=-b
    th=np.arccos(np.clip(a@b,-1.,1.))
    if th<.0008:return unit(mix(a,b,t))
    return (a*sin((1-t)*th)+b*sin(t*th))/sin(th)
def matrix(q):
    x,y,z,w=unit(q)
    return np.array([[1-2*y*y-2*z*z,2*x*y-2*w*z,2*x*z+2*w*y],[2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x],[2*x*z-2*w*y,2*y*z+2*w*x,1-2*x*x-2*y*y]])
def pos(v):return v[:,[0,2,1]]*1000
class Read:
    def __init__(self,path='out/sw-paving.glb'):
        data=open(path,'rb').read()
        n=struct.unpack_from('<I',data,12)[0]
        self.g=g=json.loads(data[20:20+n]);buf=data[28+n:]
        def raw(i):
            view=g['bufferViews'][i];k=view.get('byteOffset',0);return buf[k:k+view['byteLength']]
        def read(i):
            a=g['accessors'][i];dt={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]
            return np.frombuffer(raw(a['bufferView']),dt).reshape(a['count'],-1)
        self.image=Image.open(io.BytesIO(raw(g['images'][0]['bufferView'])))
        self.tex=np.array(self.image.convert('L'),float)
        sk=g['skins'][0];self.j=sk['joints'];self.bind=read(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        self.boneNames=[g['nodes'][i]['name'] for i in self.j]
        self.meshes={}
        self.tracks={}
        self.base=[(np.array(n.get('translation',[0,0,0]),float),np.array(n.get('rotation',[0,0,0,1]),float),np.array(n.get('scale',[1,1,1]),float)) for n in g['nodes']]
        for m in g['meshes']:
            pr,=m['primitives']
            attr={k:read(a) for k,a in pr['attributes'].items()}
            assert set(attr)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
            w=attr['WEIGHTS_0'];j=attr['JOINTS_0']
            assert np.max(abs(w.sum(1)-1))<1e-5
            f=read(pr['indices']).reshape(-1,3).astype(int)
            v=attr['POSITION']
            mesh=SimpleNamespace(v=pos(v),f=f,uv=attr['TEXCOORD_0'][f]*1024,p=np.column_stack([v,np.ones(len(v))]),j=j,w=w,zone=['tri']*len(f))
            self.meshes[m['name']]=mesh
        for a in g['animations']:
            tracks={}
            for c in a['channels']:
                sampler=a['samplers'][c['sampler']]
                assert sampler.get('interpolation','LINEAR')=='LINEAR'
                i=c['target']['node'];kind=c['target']['path']
                ts=read(sampler['input']).ravel().astype(float)*30
                values=read(sampler['output']).astype(float)
                assert abs(ts[-1]-lengths[a['name']])<.0001
                assert abs(values[0]-values[-1]).max()<1e-5
                if g['nodes'][i]['name']=='root': assert np.ptp(values,axis=0).max()<1e-6
                tracks[(i,int(kind=='rotation'))]=(ts,values)
            assert {i for i,k in tracks}==set(self.j)
            self.tracks[a['name']]=tracks
    def local(self,action=None,t=0):
        data=[list(el) for el in self.base]
        for (i,k),(ts,r) in self.tracks.get(action,{}).items():
            m=np.clip(np.searchsorted(ts,t),1,len(ts)-1)
            dt=np.clip((t-ts[m-1])/(ts[m]-ts[m-1]),0,1)
            data[i][k]=(slerp if k else mix)(r[m-1],r[m],dt)
        return data
    def pose(self,action=None,t=0):
        data=self.local(action,t)
        if action=='rise':
            data=[(mix(a,d,t/9),slerp(b,e,t/9),c) for (a,b,c),(d,e,h) in zip(self.local('lies'),self.local('stoops'))]
        mats={}
        def walk(i,mat):
            a,r,s=data[i];L=np.eye(4)
            L[:3,:3]=matrix(r)*s;L[:3,3]=a
            mats[i]=mat@L
            for child in self.g['nodes'][i].get('children',[]):walk(child,mats[i])
        for i in self.g['scenes'][0]['nodes']:walk(i,np.eye(4))
        return np.asarray([mats[i] for i in self.j])@self.bind
    def model(self,action=None,t=0):
        palette=self.pose(action,t)
        out=[]
        for n,m in self.meshes.items():
            M=(palette[m.j]*m.w[:,:,None,None]).sum(1)
            out.append((m,pos((M@m.p[:,:,None])[:,:3,0])))
        return out

def check():
    gl=Read()
    print(gl.tex.shape,gl.tex.mean(),np.max(np.ptp(np.asarray(gl.image).astype(int),axis=-1)),gl.boneNames)
    for n in ['body','slab']:
        m=gl.meshes[n]
        print(n,len(m.f),np.count_nonzero(m.w,axis=1).max(),m.v.min(0),m.v.max(0))
    for n,src in [('body',body()),('slab',stone())]:
        m=gl.meshes[n]
        unique,inv=np.unique(m.v,axis=0,return_inverse=True)
        nearest=np.array([np.linalg.norm(src.v-p,axis=1).argmin() for p in unique])
        m.orig=nearest[inv.ravel()]
        print(n,'base err',abs(m.v-src.v[m.orig]).max(),'uv range',m.uv.min(),m.uv.max())
        for act,fn in [('lies',lies),('stoops',stoops),('trudge',trudge)]:
            errs=[]
            for t in range(lengths[act]+1):
                v=next(v for ob,v in gl.model(act,t) if ob is m)
                errs.append(abs(fn(t).skin(src)[m.orig]-v).max())
            print(n,act,'maximum difference from IK in mm',max(errs))
    for k in sides:
        m=gl.meshes['body'];b=gl.boneNames.index('foot'+k)
        foot=m.j[:,0]==b
        toe=np.where(foot&(m.v[:,2]<.1))[0]
        idx=toe[m.v[toe,1].argmax()]
        pts=np.array([gl.model('trudge',(t+(24 if k=='R' else 0))%48)[0][1][idx] for t in np.arange(0,26.01,.1)])
        fixed=pts+np.arange(len(pts))[:,None]*5*D
        print(k,'toe contact excursion mm',np.ptp(fixed,0))
    surface=[];level=[];high=[]
    for t in np.arange(0,60.01,.25):
        (b,v),(s,w)=gl.model('lies',t)
        z=w[:,2].max();surface.append(z);level.append(np.ptp(w[(s.orig>=61),2]))
        hand=np.isin(b.j,[gl.boneNames.index('hand'+k) for k in sides])
        high.append(v[(b.w*hand).sum(1)<.999,2].max())
    print('lies',min(surface),max(surface),surface[0],'level error',max(level),'highest non-hand',max(high))
    im=Image.new('L',(1560,1050))
    for i in range(15):
        a,t=('rise',i) if i<10 else [('stoops',8),('stoops',57),('lies',0),('trudge',7),('trudge',17)][i-10]
        im.paste(view(gl.model(a,t),54 if i<10 else [10,165,84,80,10][i-10],8,(312,350),tex=gl.tex,aa=2,bg=172),((i%5)*312,i//5*350))
    im.save('tmp/export.png')
if __name__=='__main__':check()
