"""Inspect and sample final GLB independently. Positions are converted back to Z up."""
import json,struct,io
from PIL import Image
from forms import *
def rot(q):
    x,y,z,w=np.moveaxis(q,-1,0)
    return np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),
                    2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),
                    2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1).reshape(*q.shape[:-1],3,3)
class File:
    def __init__(self,path='out/sw-turntaker.glb'):
        f=open(path,'rb');f.seek(12);n=struct.unpack('<I',f.read(4))[0];f.read(4)
        g=self.g=json.loads(f.read(n));f.read(8);buf=f.read()
        def view(i):
            v=g['bufferViews'][i];o=v.get('byteOffset',0)
            return buf[o:o+v['byteLength']]
        def attr(i):
            a=g['accessors'][i]
            return np.frombuffer(view(a['bufferView']),dtype={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
        assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
        im=Image.open(io.BytesIO(view(g['images'][0]['bufferView'])))
        assert im.size==(1024,1024)
        self.atlas=np.ascontiguousarray(im.convert('L'))
        assert np.ptp(np.array(im),axis=-1).max()==0
        self.chars={}
        self.nodes=g['nodes'];self.names={a['name']:i for i,a in enumerate(self.nodes)}
        self.anim={}
        for clip in g['animations']:
            anim=self.anim[clip['name']]={}
            for c in clip['channels']:
                s=clip['samplers'][c['sampler']]
                assert s['interpolation']=='LINEAR'
                dest=c['target']
                anim[dest['node'],dest['path']]=(attr(s['input']).flatten().astype(float)*30,attr(s['output']).astype(float))
        for a in g['nodes']:
            if 'mesh' not in a:continue
            prim=g['meshes'][a['mesh']]['primitives'][0]
            p={k:attr(v) for k,v in prim['attributes'].items()}
            assert set(p)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
            skin=g['skins'][a['skin']]
            names=[self.nodes[j]['name'] for j in skin['joints']]
            j=np.array(skin['joints'])[p['JOINTS_0']]
            w=p['WEIGHTS_0'].astype(float)
            assert np.allclose(w.sum(1),1)
            ib=attr(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
            F=attr(prim['indices']).reshape(-1,3)
            self.chars[a['name']]=(np.column_stack((p['POSITION'],np.ones(len(j)))),F,p['TEXCOORD_0'][F]*1024,j,w,ib[p['JOINTS_0']])
        def seq(idx,pr):
            self.tree.append((idx,pr))
            for j in self.nodes[idx].get('children',[]):seq(j,idx)
        self.tree=[]
        for i in g['scenes'][g['scene']]['nodes']:seq(i,None)
        self.q=np.array([n.get('rotation',[0,0,0,1]) for n in self.nodes],float)
        self.t=np.array([n.get('translation',[0,0,0]) for n in self.nodes],float)
    def sample(self,name,t):
        q=self.q.copy();loc=self.t.copy()
        if name:
            for (n,k),(ts,v) in self.anim[name].items():
                j=max(1,min(len(v)-1,ts.searchsorted(t)))
                r=np.clip((t-ts[j-1])/(ts[j]-ts[j-1]),0,1)
                if k=='rotation':
                    b=-v[j] if v[j-1]@v[j]<0 else v[j]
                    q[n]=unit(mix(v[j-1],b,r))
                else:loc[n]=mix(v[j-1],v[j],r)
        M=np.tile(np.eye(4),(len(q),1,1))
        M[:,:3,:3]=rot(q);M[:,:3,3]=loc
        for i,p in self.tree:
            if p is not None:M[i]=M[p]@M[i]
        return M
    def shot(self,name,t,special=None,show='abs'):
        M=self.sample(name,t)
        res=[]
        for key,(p,f,u,j,w,ib) in self.chars.items():
            if key[0] not in show:continue
            v=np.einsum('nk,nkij,nj->ni',w,M[j]@ib,p)
            res.append((v[:,[0,2,1]]*[1,-1,1],f,u))
        return res
    def test(self):
        assert set(self.anim)==set(lengths) and len(self.g['skins'][0]['joints'])==len(bind)
        print('meshes',[(key,len(v[1])) for key,v in self.chars.items()],'bones',len(bind))
        models=build()
        for clip,N in lengths.items():
            anim=self.anim[clip]
            assert all((self.names[n],'rotation') in anim for n in bind)
            for ts,v in anim.values():
                assert abs(ts[-1]-N)<1e-4 and np.max(abs(v[0]-v[-1]))<1e-5
            assert all(np.abs(self.sample(clip,t)[self.names['root']]-self.sample(clip,0)[self.names['root']]).max()<1e-6 for t in (1,N/3,N*.75,N))
            err=[]
            for t in (0,7,N//2,N-1):
                q=evaluate(clip,t)
                for m in models:
                    P=m.deform(q)
                    ob=self.shot(clip,t,show=m.name[0])[0]
                    err.append(abs(ob[0].min(0)-P.min(0)).max())
                    err.append(abs(ob[0].max(0)-P.max(0)).max())
            print(clip,'max bbox err',max(err))
            if clip.startswith('walk'):
                c,v=(B,1.6) if clip.endswith('2') else (A,2.1)
                x0={}
                vecs=[]
                for t in np.arange(0,N,.125):
                    k='L' if t<N/2 else 'R'
                    id=self.names[c.n+'foot'+k]
                    p,f,u,j,w,ib=self.chars[c.n[0]]
                    mask=np.where((j==id)&(w>.9999))
                    A0=self.sample(clip,t)[id]@ib[mask[0][0],mask[1][0]]
                    # One rigid planted point at heel, middle of the sole, then toe.
                    phase=t%(N/2)
                    y=.085 if phase<.155*N/2 else (-.245 if phase>.79*N/2 else 0)
                    off=(-.995 if c==A else .995)+sides[k]*c.hw
                    x=A0@V(off,0,-y,1)
                    ref=V(sides[k]*.161,.094-v*N/120+v*phase/30,0)+rz(sides[k]*5)@V(0,y,0)
                    vecs.append(np.linalg.norm(x[[0,2,1]]*[1,-1,1]-ref))
                print('max plant error mm',np.max(vecs)*1000)
        p=np.concatenate([p for p,f,u in self.shot(None,0)])
        print('default',p.min(0),p.max(0))
if __name__=='__main__':File().test()
