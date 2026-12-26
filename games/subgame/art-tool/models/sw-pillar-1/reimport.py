"""Separate interoperability check with the stock Blender glTF importer."""
from pathlib import Path
import json, bpy
import numpy as np
def run():
    stats=json.loads(Path('tmp/stats.json').read_text())
    borders={}
    for path in sorted(Path('out').glob('*.glb')):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        result=bpy.ops.import_scene.gltf(filepath=str(path.resolve()),merge_vertices=False)
        assert 'FINISHED' in result
        assert len(bpy.context.scene.objects)==1
        ob=bpy.context.scene.objects[0]
        m=ob.data
        assert ob.type=='MESH' and m.name=='hard' and m.materials[0].name=='set'
        assert len(m.materials)==1 and not m.color_attributes and len(m.uv_layers)==1
        assert len(m.polygons)==stats[path.stem][0]
        assert not m.validate()
        loc=np.array([tuple(ob.matrix_world @ v.co) for v in m.vertices])
        assert np.isfinite(loc).all()
        edges={}
        for f in m.polygons:
            assert f.area>1e-9
            for a,b in f.edge_keys:
                edge=tuple(sorted((tuple(loc[a].round(5)),tuple(loc[b].round(5)))))
                edges[edge]=edges.get(edge,0)+1
        assert max(edges.values())<=2
        borders[path.stem]=set(k for k,n in edges.items() if n==1)
        assert len(borders[path.stem])==stats[path.stem][2]
        assert all(np.isfinite(uv.uv).all() and min(uv.uv)>=0 and max(uv.uv)<=1 for uv in m.uv_layers[0].data)
        images=[node.image for node in m.materials[0].node_tree.nodes if node.type=='TEX_IMAGE']
        assert len(images)==1 and images[0].size[:]==(1024,1024)
        print('checked',path.stem)
    for end in ('','-far'):
        assert borders['sw-shaft'+end]==borders['sw-shaft-b'+end]
        shaft=borders['sw-needle'+end]
        tip=borders['sw-needle-tip'+end]
        assert set(e for e in shaft if e[0][2]==8)==tip
        assert set(tuple(tuple(p[:2]) for p in e) for e in shaft if e[0][2]==0)==set(tuple(tuple(p[:2]) for p in e) for e in tip)
    assert len(borders)==24
    print('Read all 24 GLBs. The shaft borders and open needle rings match at each LOD.')
