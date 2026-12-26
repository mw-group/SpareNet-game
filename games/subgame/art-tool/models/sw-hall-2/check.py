"""Read-back checks on the actual game files. Run with python3 check.py."""
import json, struct, hashlib
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from forms import Skin,stretch,net,stack,weights,T
def read(sk,limit):
    raw=Path('out/'+sk.name+'.glb').read_bytes()
    magic,ver,size,head,mark=struct.unpack_from('<4sIII4s',raw)
    assert (magic,ver,size,mark)==(b'glTF',2,len(raw),b'JSON')
    doc=json.loads(raw[20:20+head])
    binary=raw[28+head:]
    def block(i):
        v=doc['bufferViews'][i]
        return binary[v['byteOffset']:v['byteOffset']+v['byteLength']]
    assert all(len(doc[k])==1 for k in ['nodes','meshes','materials','images','textures'])
    assert doc['materials'][0]['name']=='set' and doc['meshes'][0]['name']=='hard'
    assert doc['nodes'][0]=={'name':'hard','mesh':0}
    assert not set(['cameras','skins','animations','lights']).intersection(doc)
    inc=block(doc['images'][0]['bufferView'])
    assert inc==Path('refs/things.jpg').read_bytes()
    def array(i):
        a=doc['accessors'][i]
        return np.frombuffer(block(a['bufferView']),dtype={5126:'<f4',5123:'<u2'}[a['componentType']]).reshape(a['count'],-1)
    prim,=doc['meshes'][0]['primitives']
    assert set(prim['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
    idx=array(prim['indices']).reshape(-1,3)
    assert 0<len(idx)<=limit and len(idx)==len(sk.f)
    def geom(key):return array(prim['attributes'][key])[idx].astype(float)
    p=geom('POSITION')[:,:,[0,2,1]]*[1,-1,1]
    n=geom('NORMAL')[:,:,[0,2,1]]*[1,-1,1]
    uv=geom('TEXCOORD_0')*1024
    normal=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    normal/=np.linalg.norm(normal,axis=-1)[:,None]
    assert (np.sum(normal[:,None]*n,axis=-1)>.9999).all()
    out=Skin(sk.name)
    verts=np.vstack([pp for pp,*_ in sk.f])
    for pt,tex,(orig,expected,trim,nm) in zip(p,uv,sk.f):
        x,y,r,b=T.get(trim,trim)
        assert np.all(tex>=[x-.001,y-.001]) and np.all(tex<=[r+.001,b+.001]),(nm,trim,tex,expected,pt,orig)
        assert all(np.min(np.linalg.norm(verts-v,axis=1))<.00001 for v in pt)
        out.f.append((pt,tex,trim,nm))
    vals=np.array([stretch(p,u) for p,u,*_ in out.f])
    ratio=np.max(vals[:,0]/vals[:,1])
    assert ratio<1.4
    print(out.name,len(idx),'triangles',out.bbox().round(3).tolist(),'density',np.round(np.percentile(vals,[0,50,100]),1),'stretch %.3f'%ratio,hashlib.sha256(inc).hexdigest())
    return out
def overlap(a,b,angles,el=0,ppm=158):
    from forms import rot
    result=[]
    meshes=[(np.vstack([p for p,*_ in s.f])-a.bbox().mean(0)) for s in (a,b)]
    for az in angles:
        R=(rot(el,np.array([1.,0.,0.]))@rot(az))[[0,2]].T
        masks=[]
        for mesh in meshes:
            xy=(mesh@R+5)*ppm
            canvas=Image.new('1',(ppm*10,ppm*10))
            draw=ImageDraw.Draw(canvas)
            for tri in xy.reshape(-1,6).tolist():draw.polygon(tri,1)
            masks.append(np.array(canvas))
        u,v=masks
        result.append(float(np.sum(u&v)/np.sum(u|v)))
    return np.array(result)
if __name__=='__main__':
    for fn,limits in [(net,(190,60)),(stack,(240,40)),(weights,(420,90))]:
        a,b=[read(fn(far),limits[far]) for far in (0,1)]
        angles=range(0,180,2)
        ratios=overlap(a,b,angles)
        top=overlap(a,b,[0],90)[0]
        print('Minimum horizontal IoU %.2f%% at %d deg. Vertical %.2f%%.'%(100*min(ratios),angles[np.argmin(ratios)],100*top),flush=True)
    assert Image.open('out/sheet.png').width==1600
