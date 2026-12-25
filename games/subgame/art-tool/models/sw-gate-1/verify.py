"""Independent checks on the serialized data and a round trip through Blender."""
import bpy,struct,json,hashlib
from collections import defaultdict
from pathlib import Path
from mathutils import Matrix
import numpy as np
import atlas as A, studio as S

def read(path):
    raw=path.read_bytes()
    magic,version,size,j,typ=struct.unpack_from('<4sIII4s',raw)
    assert (magic,version,size,typ)==(b'glTF',2,len(raw),b'JSON')
    doc=json.loads(raw[20:20+j])
    b,typ=struct.unpack_from('<I4s',raw,20+j)
    assert typ==b'BIN\0' and b+j+28==size
    binary=raw[28+j:]
    def extract(i):
        vw=doc['bufferViews'][i]
        o=vw.get('byteOffset',0)
        return binary[o:o+vw['byteLength']]
    def floats(i):
        x=doc['accessors'][i]
        data=extract(x['bufferView'])
        return np.frombuffer(data,'<f4' if x['componentType']==5126 else '<u2').reshape(x['count'],-1)
    lamp='lamp' in path.stem
    assert len(doc['images'])==len(doc['textures'])==1
    assert doc['images'][0]['mimeType']=='image/jpeg'
    assert list(m['name'] for m in doc['meshes'])==(['hard','hard-light'] if lamp else ['hard'])
    assert list(m['name'] for m in doc['materials'])==(['set','lit_shine'] if lamp else ['set'])
    assert all(set(node)=={'mesh','name'} for node in doc['nodes'])
    image=extract(doc['images'][0]['bufferView'])
    assert image==(A.ROOT/'tmp/atlas.jpg').read_bytes()
    triangles=0
    xyz=[]
    shells=[]
    densities=[]
    for mesh in doc['meshes']:
        p=mesh['primitives'][0]
        at=p['attributes']
        assert set(at)=={'POSITION','NORMAL','TEXCOORD_0'}
        assert doc['materials'][p['material']]['pbrMetallicRoughness']['baseColorTexture']['index']==0
        I=floats(p['indices']).reshape(-1,3)
        P=floats(at['POSITION'])
        xyz.extend(P)
        N=floats(at['NORMAL'])
        T=floats(at['TEXCOORD_0'])
        assert len(P)==len(N)==len(T)
        assert I.max()<len(P)
        assert T.min()>=0 and T.max()<=1
        assert np.max(np.abs(np.linalg.norm(N,axis=1)-1))<.0001
        U,V,W=P[I].transpose(1,0,2)
        area=np.cross(V-U,W-U)
        assert ((area*N[I[:,0]]).sum(axis=1)>0).all()
        u,v,w=T[I].transpose(1,0,2)
        a,b=v-u,w-u
        dens=1024*np.sqrt(abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])/np.linalg.norm(area,axis=1))
        densities.extend(dens.tolist())
        triangles+=len(I)
        graph=defaultdict(set)
        for tri in I:
            face=[tuple(P[k]) for k in tri]
            for pt in face:graph[pt].update(face)
        count=0
        while graph:
            q=[next(iter(graph))];count+=1
            while q:
                pt=q.pop()
                if pt in graph:q.extend(graph.pop(pt))
        shells.append(count)
    if '-far' not in path.stem:assert min(densities)>=99.999
    if path.stem=='sw-road':
        p=np.asarray(xyz)
        for a,b in [(0,2),(2,0)]:
            for side in (-2,2):
                e=p[p[:,a]==side]
                assert (e[:,1]==0).all() and np.allclose(np.unique(e[:,b]),np.linspace(-2,2,7),atol=1e-6)
    print(path.stem,triangles,shells,np.round(np.ptp(xyz,axis=0),3))
    return triangles,hashlib.sha256(image).hexdigest()

def test():
    limits={'road':90,'wall':150,'arch':520,'steps':260,'pier':170,'lamp':640,'wall-far':12,'steps-far':24,'pier-far':20,'lamp-far':60,'arch-far':70}
    S.init()
    allfiles=list((A.ROOT/'out').glob('*.glb'))
    assert sorted(f.stem for f in allfiles)==sorted('sw-'+k for k in limits)
    digests=set();models={}
    mat=S.material('Ink','tmp/atlas.jpg')
    for key,budget in limits.items():
        path=A.ROOT/'out'/('sw-'+key+'.glb')
        triangles,digest=read(path)
        assert triangles<=budget
        digests.add(digest)
        old=set(bpy.data.objects)
        res=bpy.ops.import_scene.gltf(filepath=str(path),import_pack_images=False,merge_vertices=False)
        assert 'FINISHED' in res
        obs=[o for o in bpy.data.objects if o not in old and o.type=='MESH']
        assert len(obs)==(2 if 'lamp' in key else 1)
        assert sum(len(o.data.polygons) for o in obs)==triangles
        for o in obs:
            assert o.matrix_world==Matrix.Identity(4)
            assert len(o.data.uv_layers)==1 and not o.data.color_attributes
            assert tuple(o.data.materials[0].node_tree.nodes.get('Image Texture').image.size)==(1024,1024)
            o.hide_render=True
            o.data.materials[0]=mat
        models[key]=obs
    assert len(digests)==1
    print('Shared JPEG',next(iter(digests)))
    # A 50 m stand-off, horizontal field of view 60 degrees at 1600 pixels.
    panels=[]
    for j,az in enumerate([0,31]):
        for i,tail in enumerate(['','-far']):
            for key,cx in zip(['arch','wall','pier','steps','lamp'],[185,452,604,767,973]):
                ob=models[key+tail]
                from math import radians
                M=Matrix.Rotation(radians(8),4,'X')@Matrix.Rotation(radians(az),4,'Z')
                points=np.array([M@v.co for o in ob for v in o.data.vertices])
                panels.append((key+tail,cx,131+(j*2+i)*259,np.ptp(points[:,0])*27.71,269,az,8))
    S.layout(models,panels,'tmp/import.png',1051,1038,9)
    S.check('tmp/import.png')
