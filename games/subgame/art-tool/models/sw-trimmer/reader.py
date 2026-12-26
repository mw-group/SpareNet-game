"""Read the final GLB without launching Blender. Also used to proof the exported motion."""
import json,struct,io
import numpy as np
from PIL import Image
def rot(q):
    x,y,z,w=q/np.linalg.norm(q)
    return np.array([[1-2*y*y-2*z*z,2*x*y-2*w*z,2*x*z+2*w*y],
                     [2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x],
                     [2*x*z-2*w*y,2*y*z+2*w*x,1-2*x*x-2*y*y]])
def sample(q,t):
    if len(q[0])==3:return q[0]*(1-t)+q[1]*t
    a,b=q;d=a@b
    if d<0:b=-b;d=-d
    if d>.99999:return a*(1-t)+b*t
    theta=np.arccos(d)
    return (a*np.sin(theta*(1-t))+b*np.sin(theta*t))/np.sin(theta)
class GLB:
    def __init__(self,path='out/sw-trimmer.glb'):
        b=open(path,'rb').read();t=struct.unpack_from('<I',b,12)[0]
        g=self.g=json.loads(b[20:20+t]);self.buf=b[28+t:]
        self.nodes=g['nodes']
        self.ids={n['name']:j for j,n in enumerate(self.nodes)}
        prim=g['meshes'][0]['primitives'][0]
        def get(key):return self.a(prim['attributes'][key])
        self.F=self.a(prim['indices']).reshape(-1,3)
        self.P=get('POSITION')
        self.UV=get('TEXCOORD_0')[self.F]*512
        self.W=get('WEIGHTS_0')
        self.J=get('JOINTS_0')
        self.sk=g['skins'][0]
        self.B=self.a(self.sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        self.anim={}
        for an in g['animations']:
            channels=[]
            for ch in an['channels']:
                sampler=an['samplers'][ch['sampler']]
                assert sampler['interpolation']=='LINEAR'
                channels.append((ch['target']['node'],ch['target']['path'],self.a(sampler['input']).ravel()*30,self.a(sampler['output'])))
            self.anim[an['name']]=channels
        img=Image.open(io.BytesIO(self.chunk(g['images'][0]['bufferView'])))
        print('Atlas',img.format,img.size,img.mode,np.ptp(np.array(img).astype(int),axis=2).max())
        self.atlas=np.asarray(img.convert('L'))
    def chunk(self,i):
        v=self.g['bufferViews'][i];k=v.get('byteOffset',0)
        return self.buf[k:k+v['byteLength']]
    def a(self,i):
        a=self.g['accessors'][i]
        t={5125:'<u4',5126:'<f4',5121:'u1',5123:'<u2'}[a['componentType']]
        x=np.frombuffer(self.chunk(a['bufferView']),t,offset=a.get('byteOffset',0)).reshape(a['count'],-1)
        return x.astype(float) if x.dtype.kind=='f' else x.astype(int)
    def pose(self,name=None,frame=0):
        local=[dict(n) for n in self.nodes]
        if name:
            for j,path,t,v in self.anim[name]:
                i=np.clip(t.searchsorted(frame)-1,0,len(t)-2)
                local[j][path]=sample(v[i:i+2],np.clip((frame-t[i])/(t[i+1]-t[i]),0,1))
        self.world={}
        def walk(n,m):
            ob=local[n]
            a=np.eye(4); a[:3,:3]=rot(np.asarray(ob.get('rotation',[0,0,0,1.])))
            a[:3,3]=ob.get('translation',[0,0,0])
            self.world[n]=m@a
            for j in ob.get('children',[]):walk(j,self.world[n])
        for n in self.g['scenes'][0]['nodes']:walk(n,np.eye(4))
        D=np.stack([self.world[n] for n in self.sk['joints']])@self.B
        p=np.einsum('ni,nijk,nk->nj',self.W,D[self.J],np.column_stack((self.P,np.ones(len(self.P)))))
        return p[:,[0,2,1]]*[-1,1,1]
    def loc(self,n):
        return self.world[self.ids[n]][[0,2,1],3]*[-1,1,1]
def verify():
    from form import design,finish,skin,names,clips,stand
    from testform import crossing
    asset=GLB()
    P,W,F,UV,A,K=finish(design())
    key=lambda p:tuple(np.round(p*1e5).astype(int))
    ix={key(p):j for j,p in enumerate(P)}
    order=np.array([np.argmin(np.linalg.norm(P-p,axis=1)) for p in asset.P[:,[0,2,1]]*[-1,1,1]])
    unsplit=np.unique(order,return_index=True)[1]
    print('default error',np.max(abs(skin(P,W,stand())[order]-asset.pose())))
    for n,(duration,fn) in clips.items():
        print(n,'times',len(asset.anim[n][0][2]),'duration',asset.anim[n][0][2][-1]/30)
        ns=set()
        for j,path,t,v in asset.anim[n]:
            ns.add(asset.nodes[j]['name'])
            assert np.max(np.abs(v[0]-v[-1]))<1.e-5
            if asset.nodes[j]['name']=='root':assert np.ptp(v,0).max()==0
        assert set(names)==ns
        errors=[];plant=[];hits=[]
        for t in np.arange(0,duration,.125):
            f=fn(t)
            p=asset.pose(n,t)[unsplit]
            if (t*2)%1==0:errors.append(np.max(abs(skin(P,W,f)-p)))
            h=crossing(p,F)
            if len(h):hits.append((t,len(h)))
            if n=='scurries':
                for k,sgn,lag in [('R',1,0),('L',-1,7.5)]:
                    u=(t-lag)%15
                    if u>5:continue
                    toe=asset.world[asset.ids['foot'+k]]@asset.B[asset.sk['joints'].index(asset.ids['foot'+k])]@np.array([-.062*sgn,0.,-.045+.149,1])
                    plant.append(np.linalg.norm(toe[:3]-np.array([-.074*sgn,0.,.248+.149-.12*u])))
        print('max error at frames',max(errors),'max slip',max(plant,default=0),'crossings',hits[:10])
if __name__=='__main__':verify()
