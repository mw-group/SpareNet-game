"""Geometry diagnostics in metres. Segment-triangle intersections and inter-sheet clearance."""
import numpy as np
import coast
def issues(m,detail=True):
    F,P=m.F,m.P
    edges={}
    for j,row in enumerate(F):
        for a,b in zip(row,np.roll(row,-1)):
            edges.setdefault(tuple(sorted([int(a),int(b)])),[]).append((j,int(np.sign(a-b))))
    bd=sum(len(v)==1 for v in edges.values())
    bad=sum(len(v)>2 or (len(v)==2 and sum(a[1] for a in v)!=0) for v in edges.values())
    E=np.array(list(edges))
    a,b=P[E].transpose(1,0,2)
    lengths=np.linalg.norm(b-a,axis=1)
    print(m.name,'vertices',len(P),'faces',len(F),'edges',len(E),'boundary',bd,'bad',bad,'min edge',round(lengths.min(),4))
    p,q,r=P[F].transpose(1,0,2)
    n=np.cross(q-p,r-p)
    areas=np.linalg.norm(n,axis=1)
    n/=areas[:,None]
    assert bd==0 if m.name.startswith("m3-pine") else bd>0
    assert not bad and min(areas)>1e-6 and lengths.min()>=.03
    if bd==0:
        assert np.sum(p*np.cross(q,r))>0 and len(P)-len(E)+len(F)==2
    def dot(a,b):return (a*b).sum(-1)
    a,b=a[:,None],b[:,None]
    t=dot(p-a,n)/(dot(b-a,n)+1e-38)
    s=a+t[:,:,None]*(b-a)
    inside=((dot(np.cross(p-s,q-s),n)>=-1.e-8)&(dot(np.cross(q-s,r-s),n)>=-1.e-8)&(dot(np.cross(r-s,p-s),n)>=-1.e-8))
    hits=(t>1.e-6)&(t<1-1.e-6)&inside&~(F[None,:,:,None]==E[:,None,None,:]).any((2,3))
    print('Intersections',hits.sum())
    if detail:
        for i,j in zip(*np.where(hits)):
            print('edge',E[i], 'triangle', F[j], 'point', s[i,j].round(3))
    # Connected regions by vertex
    comp=np.arange(len(P))
    for i,j in E:
        if comp[i]!=comp[j]:
            lo,hi=sorted([comp[i],comp[j]])
            comp[comp==hi]=lo
    assert not hits.any()
    if comp.max()>0:
        A=P[:,None,:]
        D=dot(A-p,n)
        s=A-D[:,:,None]*n
        near=(abs(D)<.01)&(comp[:,None]!=comp[F[:,0]])
        near&=((dot(np.cross(p-s,q-s),n)>=-1.e-8)&(dot(np.cross(q-s,r-s),n)>=-1.e-8)&(dot(np.cross(r-s,p-s),n)>=-1.e-8))
        for i,j in zip(*np.where(near)):
            print('near',i,F[j],round(D[i,j],4))
        assert not near.any()
        u,v=b-a,(b-a).transpose(1,0,2)
        w=a-a.transpose(1,0,2)
        A,B,C,D,K=dot(u,u),dot(u,v),dot(v,v),dot(u,w),dot(v,w)
        t=np.clip((B*K-C*D)/(A*C-B*B+1.e-24),0,1)
        l=np.clip((B*t+K)/C,0,1)
        t=np.clip((B*l-D)/A,0,1)
        d=np.linalg.norm(w+u*t[:,:,None]-v*l[:,:,None],axis=2)
        for c in np.unique(comp):
            for e in np.unique(comp):
                if c>=e: continue
                k=np.where((comp[E[:,0],None]==c)&(comp[E[None,:,0]]==e),d,np.inf)
                i,j=np.unravel_index(k.argmin(),k.shape)
                if k[i,j]<.015:print('close edges',E[i],E[j],round(k[i,j],4))
                assert k[i,j]>=.01
    return len(np.unique(comp))

def verify_uv(models):
    # The seven swatches are intentionally instanced. Measure through the
    # gutters between all distinct patches, including across model boundaries.
    charts={}
    for m in models:
        for uv,tag in zip(m.U,m.tags):
            key=(m.name,tag)
            charts.setdefault(key,[]).append(uv)
            assert abs(np.linalg.det(uv[1:]-uv[0]))>.01
    patches=[np.concatenate(t) for t in charts.values()]
    ranges=np.array([(p.min(0),p.max(0)) for p in patches])
    gap=ranges[:,None,0]-ranges[None,:,1]
    dist=np.linalg.norm(np.maximum(0,np.maximum(gap,gap.transpose(1,0,2))),axis=-1)
    minimum=dist[np.triu_indices(len(patches),1)].min()
    print('Minimum gutter between different UV charts',minimum)
    assert minimum>=8

def verify(models):
    import json,hashlib
    from pathlib import Path
    def load(path):
        buf=path.read_bytes()
        assert buf[:4]==b'glTF' and len(buf)==int.from_bytes(buf[8:12],'little')
        end=20+int.from_bytes(buf[12:16],'little')
        return json.loads(buf[20:end]),buf[end+8:]
    verify_uv(models.values())
    tex=Path('tmp/coast.jpg').read_bytes()
    assert tex[:2]==bytes.fromhex('ffd8')
    print('Shared JPEG',len(tex),'bytes',hashlib.sha256(tex).hexdigest())
    limits={'m3-pine':250,'m3-pine-far':36,'m3-dune':48,'m3-weed':90}
    rows=[]
    for key,m in models.items():
        j,b=load(Path('out')/(key+'.glb'))
        assert j['nodes']==[{'mesh':0,'name':'hard'}]
        assert len(j['meshes'])==1 and j['meshes'][0]['name']=='hard'
        assert not any(k in j for k in ('cameras','animations','skins','extensionsUsed'))
        [mat]=j['materials']
        assert mat['name']=='set' and mat['doubleSided'] and mat.get('alphaMode','OPAQUE')=='OPAQUE'
        assert mat['pbrMetallicRoughness']['baseColorTexture']['index']==0
        [im]=j['images']
        assert im['mimeType']=='image/jpeg' and len(j['textures'])==1
        v=j['bufferViews'][im['bufferView']]
        off=v.get('byteOffset',0)
        assert b[off:off+v['byteLength']]==tex
        [prim]=j['meshes'][0]['primitives']
        attrs=prim['attributes']
        assert set(attrs)=={'NORMAL','POSITION','TEXCOORD_0'} and prim.get('mode',4)==4
        def array(i,d):
            a=j['accessors'][i]
            v=j['bufferViews'][a['bufferView']]
            dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
            return np.frombuffer(b,dtype,count=d*a['count'],offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,d)
        p=array(attrs['POSITION'],3)
        uv=array(attrs['TEXCOORD_0'],2)
        n=array(attrs['NORMAL'],3)
        idx=array(prim['indices'],1).reshape(-1,3)
        assert len(m.F)==len(idx)<=limits[key]
        assert np.allclose(np.linalg.norm(n,axis=1),1.,atol=2.e-5)
        assert np.all((uv>=0)&(uv<=1))
        assert np.allclose(uv[idx]*512,m.U,atol=.001)
        assert np.allclose(p[idx],m.P[m.F][:,:,[0,2,1]]*[1,1,-1],atol=1.e-5)
        ref=load(Path('refs')/(key.replace('-far','')+'.glb'))[0]['accessors'][0]
        diff=abs(np.stack([p.min(0)-ref['min'],p.max(0)-ref['max']]))
        print('Bounds, maximum deviation in metres',round(diff.max(),6))
        assert diff.max()<.001
        shells=issues(m)
        rows.append(f'| {key} | {len(idx)} | {shells} |')
    return rows

if __name__=='__main__':
    verify({m.name:m for m in [coast.pine(),coast.far(),coast.dune(),coast.weed()]})
