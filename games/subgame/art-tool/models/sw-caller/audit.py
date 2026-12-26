"""Round trip beyond the DCC. Decode attributes and evaluate the real glTF hierarchy."""
import numpy as np,struct,json,io
from PIL import Image
import form,publish,controls,inspect_mesh
class GLB:
    def __init__(self,path='out/sw-caller.glb'):
        with open(path,'rb') as f:b=f.read()
        magic,v,size,n,typ=struct.unpack_from('<4sIII4s',b)
        assert magic==b'glTF' and v==2 and size==len(b)
        self.g=g=json.loads(b[20:20+n]);self.buf=b[28+n:]
        assert len(self.buf)==g['buffers'][0]['byteLength']
        assert len(g['images'])==1 and len(g['materials'])==1
        image=self.raw(g['images'][0]['bufferView'])
        tex=Image.open(io.BytesIO(image));assert tex.format=='JPEG' and tex.size==(512,512)
        self.texture=tex.convert('RGB')
        self.jpeg=image
        self.nodes=g['nodes'];self.parents={i:j for j,n in enumerate(self.nodes) for i in n.get('children',[])}
        self.joints=g['skins'][0]['joints'];self.names=[self.nodes[i]['name'] for i in self.joints]
        assert self.names==list(controls.bones)
        self.bind=self.access(g['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        self.meshes=[]
        for num,m in enumerate(g['meshes']):
            p=m['primitives'][0]
            a={k:self.access(i) for k,i in p['attributes'].items()}
            assert not any(k.startswith('COLOR') for k in a)
            P=a['POSITION'];N=a['NORMAL'];uv=a['TEXCOORD_0']
            f=self.access(p['indices']).reshape(-1,3).astype(int)
            w=a['WEIGHTS_0'];j=a['JOINTS_0']
            assert np.allclose(w.sum(1),1.) and np.allclose(np.linalg.norm(N,axis=1),1) and ((uv>=0)&(uv<=1)).all()
            if m['name']=='stool':assert not j.any()
            xyz,sel,idx=np.unique(P,axis=0,return_index=True,return_inverse=True);idx=idx.reshape(-1)
            assert np.allclose(w[sel][idx],w) and (j[sel][idx]==j).all()
            f2=idx[f]
            e=np.sort(np.stack([f2,np.roll(f2,-1,1)],axis=-1).reshape(-1,2),axis=1)
            edges,counts=np.unique(e,axis=0,return_counts=True)
            assert np.all(counts==2)
            print(m['name'],len(f),'triangles',len(sel),'welded vertices',len(P),'export verts', (len(sel)-len(edges)+len(f))//2,'closed shells')
            self.meshes.append((xyz,f2,j[sel],w[sel],uv[f]*512,N[sel]))
        assert sum(len(m[1]) for m in self.meshes)<=2200
        a=g['animations'][0];self.tracks={}
        assert len(g['animations'])==1 and a['name']=='idle'
        for channel in a['channels']:
            s=a['samplers'][channel['sampler']];t=channel['target']
            assert s['interpolation']=='LINEAR'
            ts=self.access(s['input']);assert np.allclose(ts,np.arange(121)/30)
            vals=self.access(s['output'])
            assert np.array_equal(vals[0],vals[-1])
            if t['path']=='rotation':
                assert np.allclose(np.linalg.norm(vals,axis=1),1.)
                assert np.linalg.norm((vals[1]+vals[-2])-2*vals[0]*np.dot(vals[1],vals[0]))<1e-6
            else:assert np.allclose(vals[1]-vals[0],vals[-1]-vals[-2],atol=2.e-7)
            if t['node']==1:assert (vals==vals[0]).all()
            self.tracks[t['node'],t['path']]=vals
        assert len(self.tracks)==3*len(self.joints)
    def raw(self,i):
        v=self.g['bufferViews'][i];o=v.get('byteOffset',0)
        return self.buf[o:o+v['byteLength']]
    def access(self,i):
        a=self.g['accessors'][i]
        r=np.frombuffer(self.raw(a['bufferView']),{5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']])
        return r if a['type']=='SCALAR' else r.reshape(a['count'],-1)
    def palette(self,t):
        M={0:np.eye(4)}
        for i in self.joints:
            def get(path,default):
                return self.nodes[i].get(path,default) if t is None else self.tracks[i,path][t].astype(float)
            a=get('translation',[0.,0.,0.]);q=get('rotation',[0.,0.,0.,1.]);s=get('scale',[1.,1.,1.])
            x,y,z,w=controls.unit(q)
            skew=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
            m=np.eye(4)
            m[:3,:3]=(np.eye(3)+2*skew@(skew+np.eye(3)*w))*s;m[:3,3]=a
            M[i]=M[self.parents[i]]@m
        return np.array([M[i] for i in self.joints])@self.bind
    def data(self,t=None,pose=None):
        if pose is None:skin=self.palette(t)
        out=[]
        for P,F,J,W,uv,normal in self.meshes:
            if pose is not None:
                mat=pose.matrices()[J];p=P@publish.Q*1000
            else:mat=skin[J,:,:3+1][:,:,:3,:];p=P
            T=(W[:,:,None,None]*mat).sum(1)
            pt=(T[:,:,:3]@p[:,:,None])[:,:,0]+T[:,:,3]
            if pose is None:pt=pt@publish.Q*1000
            out.append((pt,normal@publish.Q,F,uv,np.array([self.names[i] for i in J[F[:,0],0]])))
        return out
def run():
    f=GLB()
    assert np.max(np.abs(f.palette(None)-np.eye(4)))<1e-6
    r=f.data()
    print('overall bounds',np.vstack([m[0] for m in r]).min(0),np.vstack([m[0] for m in r]).max(0))
    inspect_mesh.check(r)
    crossings=[];worst=0
    for i in range(121):
        data=f.data(i)
        hits=inspect_mesh.check(data,False)
        if hits:crossings.append((i,len(hits)))
        if i not in (1,119):
            actual=f.data(pose=controls.idle(i))
            worst=max(worst,np.abs(actual[0][0]-data[0][0]).max())
    print('121 samples / frames with crossings',crossings,'peak bake error mm',worst)
    for mode in ('sky','knees','fall'):
        d=f.data(pose=controls.test_pose(mode,form.body()))
        print(mode);inspect_mesh.check(d)
if __name__=='__main__':run()
