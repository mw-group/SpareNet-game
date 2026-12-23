"""Read the actual GLB streams, check all records and optionally reimport them."""
from pathlib import Path
import json,struct
import numpy as np
from plants import bounds,limits
from atlas import patch,pad,size

def validate(name):
    data=Path('out',name+'.glb').read_bytes()
    magic,ver,n,length,k=struct.unpack_from('<4sIII4s',data)
    assert magic==b'glTF' and ver==2 and n==len(data) and k==b'JSON' and length%4==0
    doc=json.loads(data[20:20+length])
    start=28+length
    assert struct.unpack_from('<I4s',data,start-8)==(n-start,b'BIN\0')
    assert doc['nodes']==[{'mesh':0,'name':'hard'}]
    assert len(doc['meshes'])==1 and doc['meshes'][0]['name']=='hard'
    assert not any(k in doc for k in ('cameras','animations','lights','skins'))
    mat,=doc['materials']
    assert mat['name']=='set' and mat['doubleSided'] and mat.get('alphaMode','OPAQUE')=='OPAQUE'
    assert mat['pbrMetallicRoughness']['baseColorTexture']['index']==0
    img,=doc['images']
    assert img['mimeType']=='image/jpeg' and len(doc['textures'])==1
    def view(idx):
        v=doc['bufferViews'][idx]
        assert v['byteOffset']%4==0
        lo=start+v['byteOffset']
        return data[lo:lo+v['byteLength']]
    pic=view(img['bufferView'])
    assert pic==Path('tmp/atlas.jpg').read_bytes() and pic[:2]==b'\xff\xd8'
    assert struct.unpack_from('>HH',pic,pic.index(b'\xff\xc0')+5)==(size,size)
    def read(i):
        a=doc['accessors'][i]
        buf=np.frombuffer(view(a['bufferView']),{5126:'<f4',5123:'<u2'}[a['componentType']])
        return buf.reshape(a['count'],-1)
    prim,=doc['meshes'][0]['primitives']
    attrs=prim['attributes']
    assert set(attrs)=={'POSITION','TEXCOORD_0','NORMAL'} and prim.get('mode',4)==4
    xyz,uv,norm=[read(attrs[a]) for a in ['POSITION','TEXCOORD_0','NORMAL']]
    idx=read(prim['indices']).reshape(-1,3)
    assert len(idx)<=limits[name] and len(idx)>0
    assert len(norm)==len(xyz)==len(uv)
    assert np.allclose(np.linalg.norm(norm,axis=1),1,atol=1e-5)
    a,b=bounds(name)
    assert np.allclose(xyz.min(axis=0),[a.x,a.z,-b.y],atol=1.e-6)
    assert np.allclose(xyz.max(axis=0),[b.x,b.z,-a.y],atol=1.e-6)
    p=xyz[idx].astype(float)
    t=uv[idx].astype(float)*size
    assert np.all(np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)>1.e-9)
    u=t[:,1]-t[:,0];v=t[:,2]-t[:,0]
    assert np.all(np.abs(u[:,0]*v[:,1]-u[:,1]*v[:,0])>1.e-6)
    # Every triangle must fit within one paint swatch including the gutter.
    covered=np.zeros(len(idx),bool)
    for x,y,w,h in patch.values():
        lo=np.array([x,y])+pad-.001
        hi=np.array([x+w,y+h])-pad+.001
        covered |= ((t>=lo)&(t<=hi)).all(axis=(1,2))
    assert np.all(covered)
    print('verified',name,len(idx),'tris, bounds, texture and attributes')
    return len(idx)

def reopen():
    import bpy
    for name in limits:
        tris=validate(name)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(Path('out',name+'.glb').resolve()))
        ob,=bpy.context.scene.objects
        assert ob.name=='hard' and ob.data.name=='hard' and len(ob.data.polygons)==tris
        assert len(ob.data.uv_layers)==1 and len(ob.data.color_attributes)==0
        assert ob.data.materials[0].name=='set'
        assert not ob.data.materials[0].use_backface_culling
        assert len([k for k in ob.data.materials[0].node_tree.nodes if k.type=='TEX_IMAGE'])==1
        a,b=bounds(name)
        assert np.allclose(ob.dimensions,b-a,atol=.00001)
        print('reimported',name)
