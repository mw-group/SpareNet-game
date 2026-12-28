"""Independent Blender import and footprint of every UV chart in the packed JPEG."""
import numpy as np
import bpy

def islands(f,uv):
    # Unique glTF vertices split along UV seams. Index connectivity therefore
    # identifies complete UV charts including the caps.
    parent=np.arange(len(uv))
    for a,b,c in f:
        old=parent[a]
        if parent[b]!=old:parent[parent==parent[b]]=old
        if parent[c]!=old:parent[parent==parent[c]]=old
    for j in np.unique(parent):
        patch=uv[parent==j]*1024
        yield (patch.min(0),patch.max(0))
def verify(m,data):
    boxes=[]
    area=0
    for key,(g,p,f,a,b) in data.items():
        uv=a['TEXCOORD_0'].astype(float)
        boxes.extend(islands(f,uv))
        uvtriples=uv[f]
        d=uvtriples[:,1:]-uvtriples[:,:1]
        signed=np.linalg.det(d)/2
        assert np.all(signed>0),key
        area+=signed.sum()
    lo,hi=np.array(boxes).transpose(1,0,2)
    i,j=np.triu_indices(len(lo),1)
    space=np.linalg.norm(np.maximum(0,np.maximum(lo[i]-hi[j],lo[j]-hi[i])),axis=-1).min()
    print('Atlas',len(boxes),'charts',space,'texel gap',area,'coverage')
    assert space>=8
    for key in data:
        m.clean()
        result=bpy.ops.import_scene.gltf(filepath=str(m.root/'out'/(key+'.glb')),merge_vertices=True)
        assert 'FINISHED' in result and len(m.sc.objects)==1
        ob=m.sc.objects[0]
        ref=m.refs[key][0]
        assert ob.name==ref['nodes'][0]['name'] and ob.data.name==ref['meshes'][0]['name']
        assert tuple(ob.location)==(0,0,0) and tuple(ob.scale)==(1,1,1)
        assert ob.data.materials[0].name==ref['materials'][0]['name']
        assert len(ob.data.uv_layers)==1 and not len(ob.data.color_attributes)
        assert len(ob.data.polygons)==len(data[key][2])
        xyz=np.asarray([v.co[:] for v in ob.data.vertices])
        assert np.allclose(xyz.min(0),m.refs[key][1].min(0)) and np.allclose(xyz.max(0),m.refs[key][1].max(0))
    return len(boxes),space,area
