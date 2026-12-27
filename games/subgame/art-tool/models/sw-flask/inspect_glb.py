"""Standalone checks of the actual exported glTF accessors, shells and embedded textures."""
from figures import scene_read
import numpy as np
from pathlib import Path
from PIL import Image
from collections import Counter
import io,struct
def pieces(path,quiet=False):
    info,acc,view=scene_read(path)
    assert not set(['animations','cameras','skins']).intersection(info)
    assert len(info['images'])==len(info['materials'])==1
    img=info['images'][0]
    raw=view(img['bufferView'])
    cut=path.stem=='sw-flask-cord'
    assert (info['materials'][0].get('alphaMode')=='MASK')==cut
    assert raw==(Path('tmp')/(path.stem+('.png' if cut else '.jpg'))).read_bytes()
    im=Image.open(io.BytesIO(raw))
    assert im.format==('PNG' if cut else 'JPEG') and im.size==(512,512)
    a=np.array(im)
    assert np.max(np.ptp(a[:,:,:3],axis=2))==0
    assert not info['materials'][0]['name'].endswith('_shine')
    if cut:assert a[:,:,3].min()==0 and a[:,:,3].max()==255
    tri_count=shells=0
    meshes=[]
    for node,mesh in zip(info['nodes'],info['meshes']):
        assert not set(['matrix','rotation','scale']).intersection(node)
        assert node['name']==mesh['name']
        p=mesh['primitives'][0]
        attr=p['attributes']
        assert set(attr)=={'NORMAL','POSITION','TEXCOORD_0'}
        x,n,uv=[acc(attr[k]) for k in ('POSITION','NORMAL','TEXCOORD_0')]
        assert np.isfinite(x).all() and np.allclose(np.linalg.norm(n,axis=1),1,atol=.001)
        assert uv.min()>=0 and uv.max()<=1
        t=acc(p['indices']).reshape(-1,3)
        xyz=x+node.get('translation',[0,0,0])
        if mesh['name']=='salt' and path.stem=='sw-flask':
            assert abs(x[:,1].min())<.00001
        pts,ix=np.unique(x,axis=0,return_inverse=True)
        tr=ix.ravel()[t]
        g=[{i} for i in range(len(pts))]
        for a,b,c in tr:
            l=g[a]|g[b]|g[c]
            for j in l:g[j]=l
        shell_count=len(set(tuple(sorted(k)) for k in g))
        assert shell_count==1
        shells+=shell_count
        edges=Counter((a,b) for f in tr for a,b in zip(f,np.roll(f,-1)))
        holes=[k for k in edges if k[::-1] not in edges]
        assert max(edges.values())==1
        if len(info['meshes'])==1 or node['name']=='flask':
            assert not holes
        assert np.min(np.linalg.norm(np.cross(x[t[:,1]]-x[t[:,0]],x[t[:,2]]-x[t[:,0]]),axis=1))>1e-11
        area=np.abs(np.linalg.det(np.diff(uv[t]*512,axis=1)))*.5
        assert area.min()>.001
        tri_count+=len(t)
        if mesh['name'].startswith('knot'):assert len(t)<=34
        if node['name']=='salt' and path.stem=='sw-flask':assert len(t)<=60
        if not quiet:
            print(node['name'],len(t),'tris',shell_count,'shell','boundary',len(holes),'UV area',round(area.sum()*100/512**2,2),'%','min',round(area.min(),3))
        meshes.append((node['name'],xyz*1000,t,uv))
    pts=np.vstack([a[1] for a in meshes])
    assert tri_count<={'sw-flask':700,'sw-flask-cord':220,'sw-flask-salt':160}[path.stem]
    if not quiet:print(path.name,'bounds mm',pts.min(0).round(2),pts.max(0).round(2),'size',np.ptp(pts,axis=0).round(2),'tris',tri_count,'shells',shells)
    return meshes

def crossing(segments,triangles):
    # Strict segment vs triangle interior
    x,d=segments[:,0],segments[:,1]-segments[:,0]
    a=triangles[:,0];e=triangles[:,1]-a;f=triangles[:,2]-a
    h=np.cross(d[:,None,:],f)
    det=(h*e).sum(2)
    s=x[:,None,:]-a
    q=np.cross(s,e)
    den=np.where(abs(det)>1e-8,det,np.inf)
    u=(s*h).sum(2)/den;v=(d[:,None,:]*q).sum(2)/den;t=(f*q).sum(2)/den
    return ((t>.00001)&(t<.99999)&(u>.00001)&(v>.00001)&(u+v<.99999))
def intersections(meshes):
    for i,(m,x,t,uv) in enumerate(meshes):
        for j,(n,y,f,uv1) in enumerate(meshes):
            if (x.max(0)<y.min(0)).any() or (x.min(0)>y.max(0)).any():continue
            seg=x[np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]])]
            count=crossing(seg,y[f]).sum()
            assert not count,('intersections',m,n,count)
if __name__=='__main__':
    for path in sorted(Path('out').glob('*.glb')):
        m=pieces(path)
        intersections(m)
    assert Image.open('out/sheet.png').size==(1600,2432)
    Path('out/notes.md').write_text("""# The Dew Bottle

| File | Triangles | Connected shells | Embedded base colour |
| --- | ---: | ---: | --- |
| sw-flask.glb | 700 | 12 | 512 × 512 JPEG |
| sw-flask-cord.glb | 220 | 1 | 512 × 512 PNG with cutout frays |
| sw-flask-salt.glb | 152 | 1 | 512 × 512 JPEG |

The continuous bottle and stopper use 464 triangles. Show `knot1` through `knot10` in order, 20 triangles each. Scale the 36-triangle `salt` mesh on local Y from 0 to 1 about its bottom edge. Hide it at zero. Shell counts ignore UV splits.

I followed the individual texture and hand-origin instructions. The cord and ties are thinner than 12 mm. The ties and painted salt sit within 6 mm of the glass so they follow its shape.

The compromise I notice most is the deposit. It sits on the opaque glass as a painted reflection, so its edge can project slightly past the belly at partial height. The hero has a closed fist, so the two loose items rest across his curled fingers.
""")
