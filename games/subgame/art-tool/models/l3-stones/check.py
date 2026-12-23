from sculpt import *
def crosscheck(m):
    F=np.array(m.F);P=np.array(m.P); T=P[F]
    edges=np.array(list(set(tuple(sorted((a,b))) for f in F for a,b in zip(f,np.roll(f,1)))))
    A,B=P[edges[:,0]],P[edges[:,1]]
    E=B-A
    V,U=T[:,1]-T[:,0],T[:,2]-T[:,0]
    a,b=np.where(np.amin(np.minimum(T.max(1)[None],np.maximum(A,B)[:,None])-np.maximum(T.min(1)[None],np.minimum(A,B)[:,None]),axis=-1)>=-1e-6)
    tri=F[b]
    J=~np.any((tri==edges[a,:1])|(tri==edges[a,1:]),axis=1)
    a,b=a[J],b[J]
    vec=A[a]-T[b,0]
    d=np.stack((V[b],U[b],-E[a]),-1);D=np.linalg.det(d)
    keep=abs(D)>1e-10
    p,q,r=np.linalg.solve(d[keep],vec[keep,:,None])[:,:,0].T
    idx=(p>0)&(q>0)&(p+q<1)&(r>0)&(r<1)
    assert not idx.any() and np.linalg.norm(E,axis=1).min()>=.05
    print(m.name,'intersections',list(zip(edges[a[keep][idx]].tolist(),F[b[keep][idx]].tolist()))[:18],'min edge',np.linalg.norm(E,axis=1).min().round(3),'vol',round(np.linalg.det(T).sum()/6,4))

def verify():
    """Read the packed files independently of Blender and re-weld the split UV seams."""
    from pathlib import Path
    import json,struct,hashlib,io
    from PIL import Image
    limits={'stack-a':170,'stack-b':300,'stack-c':80,'stack-a-far':24,'stack-b-far':40,'wall-long':520,'wall-low':320,'wall-end':460,'wall-long-far':50,'wall-end-far':40,'drift':90,'snail':240,'shells':90}
    expected={'m3-'+k+'.glb' for k in limits}|{'sheet.png','notes.md'}
    assert set(p.name for p in Path('out').iterdir())==expected
    assert Image.open('out/sheet.png').width==1600
    images=set()
    for key,count in limits.items():
        b=Path('out/m3-'+key+'.glb').read_bytes()
        magic,v,sz,n=struct.unpack_from('<4sIII',b)
        assert magic==b'glTF' and v==2 and sz==len(b)
        g=json.loads(b[20:20+n]);binary=b[28+n:]
        assert len(g['materials'])==len(g['meshes'])==len(g['images'])==len(g['textures'])==1
        assert g['materials'][0]['name']=='set' and g['meshes'][0]['name']=='hard'
        assert g['nodes']==[dict(name='hard',mesh=0)]
        assert g['images'][0]['mimeType']=='image/jpeg'
        assert len(g['meshes'][0]['primitives'])==1
        pr=g['meshes'][0]['primitives'][0]
        assert set(pr['attributes'])=={'NORMAL','TEXCOORD_0','POSITION'}
        def buf(i):
            v=g['bufferViews'][i];p=v.get('byteOffset',0)
            return binary[p:p+v['byteLength']]
        def field(k):
            a=g['accessors'][pr['attributes'][k] if k else pr['indices']]
            return np.frombuffer(buf(a['bufferView']),dtype='<f4' if k else '<u2').reshape(a['count'],-1)
        jpg=buf(g['images'][0]['bufferView'])
        images.add(hashlib.sha256(jpg).hexdigest())
        im=Image.open(io.BytesIO(jpg)); im.load()
        assert im.size==(1024,1024) and im.format=='JPEG' and im.mode=='RGB'
        pos=field('POSITION')
        normal=field('NORMAL')
        assert np.allclose(np.linalg.norm(normal,axis=1),1,atol=1e-5)
        uv=field('TEXCOORD_0')
        faces=field(None).reshape(-1,3)
        assert faces.max()<len(pos) and uv.min()>=0 and uv.max()<=1
        weld,ix=np.unique(pos,axis=0,return_inverse=True)
        m=Clay(key,count);m.P=weld[:,[0,2,1]]*[1,-1,1];m.F=ix.reshape(-1)[faces];m.T=uv[faces]*1024
        m.measure();crosscheck(m)
        assert min(m.density)>0 and (key.endswith('far') or min(m.density)>=70)
        assert m.components==(3 if key=='shells' else 1)
        assert abs(m.delta).max()<.05
        if key.endswith('far'):assert len(m.F)==2*len(m.P)-4
    assert len(images)==1
    print('Verified 13 GLBs. All embed the same JPEG',*images)
if __name__=='__main__':verify()
