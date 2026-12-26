"""Validate the GLBs, including geometry after welding UV and normal splits."""
import pathlib,struct,json
import numpy as np
from io import BytesIO
from PIL import Image
from collections import Counter
import pan

def check(path,far):
    b=path.read_bytes()
    magic,version,length,n,js=struct.unpack_from('<4s4I',b)
    assert magic==b'glTF' and version==2 and length==len(b)
    doc=json.loads(b[20:20+n])
    def data(i):
        view=doc['bufferViews'][i]
        start=28+n+view.get('byteOffset',0)
        return b[start:start+view['byteLength']]
    def accessor(i,width):
        a=doc['accessors'][i]
        dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        values=np.frombuffer(data(a['bufferView']),dtype).reshape(-1,width)
        assert len(values)==a['count'] and np.isfinite(values).all()
        return values
    assert doc['extensionsUsed']==['KHR_materials_unlit']
    assert all(k not in doc for k in ('cameras','animations','skins'))
    assert len(doc['nodes'])==len(doc['meshes'])==len(doc['materials'])==len(doc['images'])==1
    assert doc['nodes'][0]==dict(name='hard',mesh=0)
    assert doc['meshes'][0]['name']=='hard' and doc['materials'][0]['name']=='set'
    assert doc['images'][0]['mimeType']=='image/jpeg'
    jpg=data(doc['images'][0]['bufferView'])
    im=Image.open(BytesIO(jpg))
    assert im.size==(1024,1024) and im.format=='JPEG' and im.mode=='RGB'
    prim,=doc['meshes'][0]['primitives']
    attr=prim['attributes']
    assert set(attr)=={'POSITION','TEXCOORD_0','NORMAL'}
    xyz=accessor(attr['POSITION'],3).astype(float)
    norm=accessor(attr['NORMAL'],3).astype(float)
    uv=accessor(attr['TEXCOORD_0'],2)
    assert np.allclose(np.linalg.norm(norm,axis=1),1,atol=.0001)
    f=accessor(prim['indices'],1).reshape(-1,3)
    assert len(f)<=[420,120][far]
    assert (uv*1024>=8).all() and (uv*1024<=1016).all()
    xyz,inv=np.unique(xyz,axis=0,return_inverse=True)
    t=inv.reshape(-1)[f]
    pts=xyz[t]
    e=Counter((int(a),int(b)) for face in t for a,b in zip(face,np.roll(face,1)))
    assert max(e.values())==1
    assert len(np.unique(np.sort(t,axis=1),axis=0))==len(f)
    assert np.linalg.norm(pts-np.roll(pts,1,1),axis=2).min()>=.6
    groups=[set([i]) for i in range(len(xyz))]
    for a,b in e:
        if groups[a] is groups[b]:continue
        v=groups[a]|groups[b]
        for k in v:groups[k]=v
    print(path.name,len(f),'triangles',len({id(g) for g in groups}),'shells')
    print('XYZ extents (glTF)',xyz.min(0),xyz.max(0),'size',np.ptp(xyz,axis=0))
    n=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])
    ar=np.linalg.norm(n,axis=1)
    assert ar.min()>0
    n/=ar[:,None]
    # Sample the surface by area on an equal barycentric grid.
    st=uv[f]*1024.
    atlas=np.asarray(im,dtype=float)
    av=[]
    for i in range(21):
        for j in range(21-i):
            r=(i+.3333)/21;s=(j+.3333)/21
            x,y=(st[:,0]*r+st[:,1]*s+st[:,2]*(1-r-s)).astype('i').T
            av.append(atlas[y,x].mean(-1))
    av=np.mean(av,axis=0)
    mask=np.max(pts[:,:,1],axis=1)<=20.
    border=np.min(pts[:,:,1],axis=1)==20
    print('Mean brightness',round(np.average(av,weights=ar),2),'under',round(np.average(av[mask],weights=ar[mask]),2),'lip',round(np.average(av[border],weights=ar[border]),2))
    # Find non-adjacent, similarly-facing triangles within 30 cm.
    # Triangle-to-triangle separating axes include coplanar edge normals.
    close=[]
    a,b=np.triu_indices(len(t),1)
    lo=pts.min(1); hi=pts.max(1)
    pairs=((n[a]*n[b]).sum(-1)>.66)&(lo[a]-.3<=hi[b]).all(-1)&(lo[b]-.3<=hi[a]).all(-1)
    for i,j in zip(a[pairs],b[pairs]):
        if not set(t[i]).isdisjoint(t[j]):continue
        p,q=pts[i],pts[j]
        u=p-np.roll(p,1,0);v=q-np.roll(q,1,0)
        axes=np.vstack((n[i],n[j],np.cross(u,n[i]),np.cross(v,n[j]),np.cross(u[:,None],v[None,:]).reshape(-1,3)))
        axes=axes[np.linalg.norm(axes,axis=1)>1e-7]
        axes/=np.linalg.norm(axes,axis=1)[:,None]
        x=p@axes.T;y=q@axes.T
        dist=max((x.min(0)-y.max(0)).max(),(y.min(0)-x.max(0)).max())
        if dist<.2999:close.append((i,j,round(dist,4),round(n[i]@n[j],2)))
    assert not close, close[:12]
    # Check for any non-adjacent edge crossing a triangle interior in
    # the serialized mesh. Ignore shared edges, contact and coplanarity.
    e1=pts[:,1]-pts[:,0];e2=pts[:,2]-pts[:,0]
    for i,face in enumerate(pts):
        independent=~np.isin(t,t[i]).any(1)
        for p,q in zip(face,np.roll(face,1,0)):
            c=np.cross(q-p,e2);det=(c*e1).sum(1)
            inv=np.divide(1.,det,out=np.zeros_like(det),where=abs(det)>1e-8)
            u=inv*((p-pts[:,0])*c).sum(1)
            r=np.cross(p-pts[:,0],e1)
            v=inv*(r*(q-p)).sum(1)
            d=inv*(r*e2).sum(1)
            eps=.00001
            hits=(u>eps)&(v>eps)&(u+v<1-eps)&(d>eps)&(d<1-eps)&independent
            assert not hits.any(),(i,np.where(hits)[0])
    # UV-welded vertices and hard normals must survive the Blender roundtrip.
    model=pan.Model().build(far)
    target=np.array(model.xyz)[model.tris,:]
    target=target[:,:,[0,2,1]]*[1,1,-1]
    assert np.allclose(target,pts,atol=.0001)
    assert np.allclose(st.reshape(-1,2),model.st,atol=.001)
    return jpg
def check_all():
    from panfile import prove,OUT,NAMES
    from page import W,H
    jpg=check(OUT/NAMES[0],False)
    assert check(OUT/NAMES[1],True)==jpg
    with Image.open(OUT/'sheet.png') as page:
        assert page.size==(W,H) and W==1600 and page.mode=='RGB'
        page.verify()
    print(len(jpg),'bytes, identical embedded JPEGs')
    return prove()


if __name__=='__main__':
    check_all()
