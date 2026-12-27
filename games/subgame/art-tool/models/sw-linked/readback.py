"""Read the shipped glTF channels and evaluate linear blend skinning independently of Blender."""
import json,struct,io
import numpy as np
from PIL import Image
from motion import *
from collections import Counter
G=V(1,1,1)
conv=V(1,0,0),V(0,0,-1),V(0,-1,0)
conv=np.array(conv)
def matrix(q,t,s=G):
    x,y,z,w=q/np.linalg.norm(q)
    M=np.eye(4);M[:3,3]=t
    M[:3,:3]=np.array([[1-2*(y*y+z*z),2*x*y-2*z*w,2*x*z+2*y*w],[2*x*y+2*z*w,1-2*(x*x+z*z),2*y*z-2*x*w],[2*x*z-2*y*w,2*y*z+2*x*w,1-2*(x*x+y*y)]])*s
    return M
class Game:
    def __init__(self,path='out/sw-linked.glb'):
        d=open(path,'rb').read()
        assert d[:4]==b'glTF' and struct.unpack_from('<I',d,8)[0]==len(d)
        n=struct.unpack_from('<I',d,12)[0];self.g=g=json.loads(d[20:20+n]);buf=d[n+28:]
        def view(i):
            b=g['bufferViews'][i];j=b.get('byteOffset',0)
            return buf[j:j+b['byteLength']]
        def get(j):
            a=g['accessors'][j]
            return np.frombuffer(view(a['bufferView']),dtype={5126:'<f',5125:'<I',5123:'<H',5121:'B'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
        assert len(g['images'])==len(g['materials'])==len(g['textures'])==len(g['skins'])==1
        self.texture=Image.open(io.BytesIO(view(g['images'][0]['bufferView'])))
        assert self.texture.format=='JPEG' and self.texture.size==(1024,1024)
        self.tex=np.asarray(self.texture,dtype='f')
        skin=g['skins'][0];self.joints=skin['joints']
        self.bind=get(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        assert len(self.joints)<=46 and skin['name']=='sw-linked'
        self.clips={}
        for a in g['animations']:
            curves={}
            for c in a['channels']:
                s=a['samplers'][c['sampler']];ts=get(s['input'])[:,0]
                assert s['interpolation']=='LINEAR'
                target=c['target']
                curves[target['node'],target['path']]=get(s['output'])
            self.clips[a['name']]=ts,curves
        self.mesh={}
        for m in g['meshes']:
            p=m['primitives'][0];a={k:get(i) for k,i in p['attributes'].items()}
            assert set(a)=={'POSITION','NORMAL','JOINTS_0','WEIGHTS_0','TEXCOORD_0'}
            v=a['POSITION'];f=get(p['indices']).reshape(-1,3).astype('i')
            self.mesh[m['name']]=(v,f,a['TEXCOORD_0'][f],a['JOINTS_0'],a['WEIGHTS_0'])
        self.ids={n['name']:j for j,n in enumerate(g['nodes'])}
    def pose(self,name=None,t=0):
        if name==None:return np.tile(np.eye(4),(len(self.joints),1,1))
        if name in self.clips:
            curves=self.clips[name][1]
            def channel(i,n,k,d):
                a=curves.get((i,k))
                return a[int(t)].astype(float) if a is not None else np.array(n.get(k,d),float)
            world={}
            def walk(i,par):
                n=self.g['nodes'][i]
                loc=matrix(channel(i,n,'rotation',[0,0,0,1]),channel(i,n,'translation',O),channel(i,n,'scale',G))
                world[i]=par@loc
                for k in n.get('children',[]):walk(k,world[i])
            for i in self.g['scenes'][0]['nodes']:walk(i,np.eye(4))
            return np.array([world[i] for i in self.joints])@self.bind
        frame=pose(name,t);result=[]
        for j in self.joints:
            k=self.g['nodes'][j]['name'];o=bones[k][1]
            p,r=frame.get(k,(o,I))
            transform=np.eye(4);transform[:3,:3]=conv@r@conv;transform[:3,3]=conv@(p-r@o)
            result.append(transform)
        return np.array(result)
    def read(self,name=None,t=0,skin=None):
        if skin is None:skin=self.pose(name,t)
        v=[];f=[];uv=[];offset=0
        for m,(p,faces,q,j,w) in self.mesh.items():
            if name=='release' and m=='lower':continue
            mat=np.einsum('ab,abcd->acd',w,skin[j])[:,:3]
            x=np.einsum('ijk,ik->ij',mat[:,:,:3],p)+mat[:,:,3]
            v.append(x@conv)
            f.append(faces[:,::-1]+offset);offset+=len(x)
            uv.append(q[:,::-1])
        return np.vstack(v),np.vstack(f),np.vstack(uv)
def test():
    gl=Game()
    print(gl.g['extensionsUsed'],list(gl.mesh),len(gl.joints),'bones')
    assert len(gl.mesh)==2 and len(gl.clips)==2
    for m,(p,f,q,j,w) in gl.mesh.items():
        assert np.max(abs(w.sum(1)-1))<1e-5 and w.min()>=0
        ids,inv=np.unique(p,axis=0,return_inverse=True)
        tri=inv[f];e=np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]])
        print(m,len(f),'triangles',len(ids),'welded vertices',Counter(Counter(map(tuple,np.sort(e,axis=1))).values()))
        assert np.max(abs(np.bincount(np.unique(np.sort(e,axis=1),axis=0,return_inverse=True)[1])-2))==0
    for name,(ts,c) in gl.clips.items():
        print(name,len(ts),ts[-1],len(c))
        assert np.allclose(ts,np.arange(len(ts))/30)
        assert all(np.array_equal(x[0],x[-1]) for x in c.values())
        assert all(np.allclose(x,x[0]) for (b,k),x in c.items() if b==gl.ids['root'])
        assert all((j,'rotation') in c for j in gl.joints)
        vs=[];err=[]
        for t in range(len(ts)):
            skin=gl.pose(name,t)
            v,f,q=gl.read(name,t,skin);vs.append(v)
            ref=pose(name,t)
            for i,j in enumerate(gl.joints):
                k=gl.g['nodes'][j]['name']
                p,r=ref[k];o=bones[k][1]
                err.append(norm(skin[i][:3,3]-conv@(p-r@o)))
        v=np.array(vs)
        print('tip h',v[:,:,2].max(1).min(),v[:,:,2].max(),'max matrix deviation',max(err))
        print('velocity seam',np.max(abs(v[1]-v[0]-(v[-1]-v[-2]))))
        wrist=[]
        for t in range(len(ts)):
            m=gl.pose(name,t)
            x=[]
            for k,s in sides():
                n='hand'+k;tr=m[gl.joints.index(gl.ids[n])]
                x.append((tr[:3,:3]@conv@bones[n][1]+tr[:3,3])[0])
            wrist.append(np.mean(x))
        print('mean wrist x',min(wrist),max(wrist))
    for k in ['gather','full','forward','release']:
        v=gl.read(k)[0];print(k,v.min(0),v.max(0))
if __name__=='__main__':test()
def margin(gl):
    import atlas
    UV=np.vstack([q for p,f,q,j,w in gl.mesh.values()])
    pts,idx=np.unique((1024*UV).reshape(-1,2),axis=0,return_inverse=True)
    idx=idx.reshape(-1,3)
    island=np.empty(len(pts),int)
    charts=list(atlas.patches(range(len(idx)),atlas.neighbours(idx,set())))
    for i,ch in enumerate(charts):island[idx[ch]]=i
    e=np.vstack([idx[:,[k,k-1]] for k in range(3)])
    edges,c=np.unique(np.sort(e,axis=1),axis=0,return_counts=True)
    e=edges[c==1];u,v=pts[e].transpose(1,0,2);d=v-u
    best=1e8
    for j,x in enumerate(pts):
        a=x-u;b=np.clip((d*a).sum(1)/(d*d).sum(1),0,1)
        dist=np.linalg.norm(a-b[:,None]*d,axis=1)
        best=min(best,dist[island[e[:,0]]!=island[j]].min())
    print('UV charts',len(charts),'minimum spacing',best)
    assert best>=8
if __name__=='__main__':margin(Game())
