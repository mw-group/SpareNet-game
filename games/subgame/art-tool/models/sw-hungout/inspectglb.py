"""Minimal independent player for this rig. Every sample uses the GLB joint palette and embedded JPEG."""
import io,json,struct
import numpy as np
from PIL import Image
import rig,cloth
def transform(q):
    x,y,z,w=q/np.linalg.norm(q)
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
          [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
          [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def trs(t,r,s):
    M=np.eye(4);M[:3,:3]=transform(np.array(r))*np.array(s);M[:3,3]=t
    return M
class Player:
    def __init__(self):
        b=open('out/sw-hungout.glb','rb').read()
        magic,version,length,l=struct.unpack_from('<4sIII',b)
        assert magic==b'glTF' and version==2 and length==len(b)
        g=self.g=json.loads(b[20:20+l])
        data=b[28+l:]
        def view(i):
            v=g['bufferViews'][i];a=v.get('byteOffset',0)
            return data[a:a+v['byteLength']]
        def read(i):
            a=g['accessors'][i]
            n={'SCALAR':1,'VEC3':3,'VEC2':2,'VEC4':4,'MAT4':16}[a['type']]
            tp={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]
            return np.frombuffer(view(a['bufferView']),tp,offset=a.get('byteOffset',0)).reshape(-1,n)
        assert len(g['meshes'])==len(g['skins'])==len(g['animations'])==len(g['images'])==len(g['materials'])==1
        p=g['meshes'][0]['primitives'][0];attr={k:read(i) for k,i in p['attributes'].items()}
        assert set(attr)=={'POSITION','NORMAL','TEXCOORD_0','WEIGHTS_0','JOINTS_0'}
        assert not ('targets' in p or 'cameras' in g or 'KHR_draco_mesh_compression' in g.get('extensionsUsed',[]))
        self.f=read(p['indices']).reshape(-1,3)
        self.P=attr['POSITION'].astype(float);self.uv=attr['TEXCOORD_0'][self.f]*512
        self.j=attr['JOINTS_0'];self.w=attr['WEIGHTS_0']
        assert np.allclose(self.w.sum(1),1,atol=1e-6) and self.w.min()>=0
        assert len(self.f)<=1600
        skin=g['skins'][0];self.joints=skin['joints']
        self.inv=read(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        self.N=g['nodes'];self.names={n['name']:i for i,n in enumerate(self.N)}
        self.parent={c:i for i,n in enumerate(self.N) for c in n.get('children',[])}
        anim=g['animations'][0];assert anim['name']=='hangs'
        self.ch={}
        for ch in anim['channels']:
            s=anim['samplers'][ch['sampler']]
            assert s['interpolation']=='LINEAR'
            times=read(s['input']).ravel()
            assert np.allclose(times,np.arange(151)/30)
            a=read(s['output']);assert np.allclose(a[0],a[-1]) and np.allclose(a[1]-a[0],a[-1]-a[-2],atol=3e-7)
            if ch['target']['path']=='rotation':
                assert (abs(np.linalg.norm(a,axis=1)-1)<1e-5).all()
                assert ((a[:-1]*a[1:]).sum(1)>0).all()
            self.ch[ch['target']['node'],ch['target']['path']]=a
        for n,(par,_,_) in rig.bones.items():
            i=self.names[n];assert self.N[self.parent[i]]['name']==(par or 'sw-hungout')
            assert (i,'rotation') in self.ch
            if n=='root':
                for path in ('translation','rotation','scale'):assert np.array_equal(self.ch[i,path].min(0),self.ch[i,path].max(0))
        pic=Image.open(io.BytesIO(view(g['images'][0]['bufferView'])))
        assert pic.format=='JPEG' and pic.size==(512,512)
        rgb=np.array(pic.convert('RGB'))
        assert np.ptp(rgb,axis=2).max()==0
        self.texture=rgb[:,:,0].astype(float)
        self.m=cloth.make()
        self.original=self.P[:,[0,2,1]]*[1,-1,1]
        lut={tuple(q):i for i,q in enumerate(self.m.P.astype('f'))}
        self.ids=np.array([lut[tuple(q)] for q in self.original.astype('f')])
        assert len(set(self.ids))==len(lut)
        from collections import Counter
        edges=Counter();neighbors=[set() for _ in lut]
        for tri in self.ids[self.f]:
            for i,j in zip(tri,tri[[1,2,0]]):
                edges[i,j]+=1
                neighbors[i].add(j)
        assert all(c==1 and edges[j,i]==1 for (i,j),c in edges.items())
        todo=set(range(len(lut)))
        shells=[]
        while todo:
            reach=[todo.pop()]
            for i in reach:
                for j in neighbors[i]:
                    if j in todo:todo.remove(j);reach.append(j)
            shells.append(len(reach))
        assert sorted(shells)==[48,48,708]
        print('welded shells',shells,'min edge',min(np.linalg.norm(self.m.P[i]-self.m.P[j]) for i,j in edges))
        print('GLB',len(self.f),'tris',len(self.P),'corners after splits',len(set(self.ids)),'spatial vertices',len(self.joints),'bones')
    def frame(self,k):
        G={}
        def mat(i):
            if i in G:return G[i]
            n=self.N[i]
            def get(d,default):
                if (i,d) not in self.ch:return n.get(d,default)
                return self.ch[i,d][k]
            T=trs(get('translation',[0,0,0]),get('rotation',[0,0,0,1]),get('scale',[1,1,1]))
            if i in self.parent:T=mat(self.parent[i])@T
            G[i]=T
            return T
        pal=np.array([mat(j) for j in self.joints])@self.inv
        assert np.allclose(G[self.names['all']][:3,3],[0,2.30,0],atol=2.e-6)
        M=np.einsum('ij,ijkl->ikl',self.w,pal[self.j])
        v=np.einsum('ijk,ik->ij',M[:,:3,:3],self.P)+M[:,:3,3]
        return v[:,[0,2,1]]*[1,-1,1]
    def pose(self,p):
        return p.deform(self.m)[self.ids]
    def verify(self):
        V=np.array([self.frame(i) for i in range(151)])
        e=max(abs(self.pose(rig.hangs(i))-v).max() for i,v in enumerate(V))
        print('max deviation from solver',e,'max frame delta',np.linalg.norm(np.diff(V,axis=0),axis=2).max())
        assert e<.00001
        assert np.allclose(V[0],V[-1])
        print('Bounds',V[0].min(0),V[0].max(0))
        return V
if __name__=='__main__':Player().verify()
