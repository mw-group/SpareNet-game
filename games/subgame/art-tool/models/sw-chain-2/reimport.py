"""Round-trip check in Blender. Asset names, attributes, JPEG and welded boundaries."""
import os,sys,bpy,bmesh,struct,hashlib,json
from pathlib import Path
from collections import Counter
def run():
    results={}
    for path in sorted(Path('out').glob('*.glb')):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        raw=path.read_bytes()
        size=struct.unpack_from('<I',raw,12)[0]
        doc=json.loads(raw[20:20+size])
        view=doc['bufferViews'][doc['images'][0]['bufferView']]
        start=28+size+view.get('byteOffset',0)
        jpeg=raw[start:start+view['byteLength']]
        assert jpeg==Path('refs/chainset.jpg').read_bytes()
        bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
        obj,=list(bpy.context.scene.objects)
        assert obj.type=='MESH' and obj.data.name=='hard' and obj.matrix_world.is_identity
        me=obj.data
        assert len(me.uv_layers)==1 and len(me.color_attributes)==0
        assert me.materials[0].name=='set' and len(me.materials)==1
        bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000001)
        assert all(len(f.verts)==3 for f in bm.faces)
        holes=[e for e in bm.edges if e.is_boundary]
        assert len(holes)==(8 if 'steps' in path.name else 0)
        assert all(e.is_contiguous or e.is_boundary for e in bm.edges)
        assert all(v.is_manifold for v in bm.verts)
        assert bm.calc_volume(signed=True)>0
        unused=set(bm.faces);count=0
        while unused:
            count+=1
            stack=[unused.pop()]
            for f in stack:
                for e in f.edges:
                    for adj in e.link_faces:
                        if adj in unused:unused.remove(adj);stack.append(adj)
        results[path.stem]=dict(sha256=hashlib.sha256(jpeg).hexdigest(),triangles=len(bm.faces),shells=count,border=len(holes))
        print('verified',path.stem,results[path.stem])
        bm.free()
    assert len(results)==10
    Path('tmp/verified.json').write_text(json.dumps(results,indent=2))
