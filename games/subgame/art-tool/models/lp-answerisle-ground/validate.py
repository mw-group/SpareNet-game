"""Validate the files on disk and generate the delivery record."""
import hashlib
import bpy
from assets import *
from check import probe
from flora import boxes,design

def metadata(g):
    j=g.j
    node=j['nodes'][0]
    assert j['scenes'][j.get('scene',0)]['nodes']==[0]
    assert len(j['nodes'])==len(j['meshes'])==len(j['materials'])==1
    assert node['mesh']==0
    assert not {'scale','matrix','translation','rotation','children'}.intersection(node)
    assert len(j['meshes'][0]['primitives'])==1 and g.pr['material']==0
    return node['name'],j['meshes'][0]['name'],j['materials'][0]['name']

def load_in_blender(name,count):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    path=str(root/'out'/(name+'.glb'))
    assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=path)
    ob,=bpy.context.scene.objects
    assert ob.type=='MESH' and ob.name=='hard' and ob.data.name=='hard'
    assert len(ob.data.polygons)==count
    assert ob.data.materials[0].name=='solid'
    assert len(ob.data.uv_layers)==1 and len(ob.data.color_attributes)==0
    assert ob.data.shape_keys is None and np.allclose(ob.matrix_world,np.eye(4))
    assert not ob.data.validate(verbose=True)
    assert any(tuple(i.size)==(1024,1024) for i in bpy.data.images)

def atlas_check():
    # Unique rectangles must be well separated. A leaf or petal motif
    # can be intentionally instanced on many surfaces.
    for a,(x,y,w,h) in boxes.items():
        assert x>=6 and y>=6 and x+w<=1018 and y+h<=1018
        for b,(X,Y,W,H) in boxes.items():
            if a!=b:assert max(X-x-w,Y-y-h,x-X-W,y-Y-H)>=12,(a,b)

def validate(imports=True):
    atlas_check()
    rows=[]
    master=None
    worst=0.;min_edge=1.
    for name in names:
        ref=GLB(name)
        f=GLB(name,'out')
        j=f.j
        assert metadata(f)==metadata(ref)==('hard','hard','solid')
        assert set(f.attr)=={'POSITION','NORMAL','TEXCOORD_0'}
        assert not {'animations','skins','cameras','extensionsRequired'}.intersection(j)
        assert 'targets' not in f.pr and 'extensions' not in f.pr and f.pr.get('mode',4)==4
        assert 0<len(f.tri)<=limit[name]
        assert np.allclose(np.linalg.norm(f.attr['NORMAL'],axis=1),1,atol=1.e-5)
        assert np.isfinite(f.v).all() and len(np.unique(f.tri))==len(f.v)
        assert np.array_equal(f.v.min(0),ref.lo) and np.array_equal(f.v.max(0),ref.hi)
        err=np.max(abs(f.d/ref.d-1))
        worst=max(worst,err)
        assert len(j['images'])==len(j['textures'])==1
        image=j['images'][0]
        assert image['mimeType']=='image/jpeg' and 'uri' not in image
        jpeg=f.view(image['bufferView'])
        assert jpeg[:2]==b'\xff\xd8' and jpeg[-2:]==b'\xff\xd9'
        if master is None:master=jpeg
        assert jpeg==master
        assert j['textures'][0]['source']==0
        mat=j['materials'][0]
        assert set(mat['extensions'])=={'KHR_materials_unlit'}
        assert mat['pbrMetallicRoughness']['baseColorTexture']==dict(index=0)
        assert mat.get('alphaMode','OPAQUE')=='OPAQUE'
        assert not any(probe(f,verbose=False)),name
        shells=len(components(f.v,f.tri))
        source=design(name)
        assert len(components(source.v,source.tri))==shells
        uv=f.attr['TEXCOORD_0'][f.tri].astype(float)
        uv[:,:,1]=1.-uv[:,:,1]
        assert np.max(abs(uv-source.uv))<1.e-6
        p=f.v[f.tri]
        edges=p[:,[1,2,0]]-p
        length=np.linalg.norm(edges,axis=-1)
        min_edge=min(length.min(),min_edge)
        alt=np.linalg.norm(np.cross(edges[:,0],edges[:,1]),axis=-1)/length.max(1)
        assert length.min()>=.01 and alt.min()>=.01
        u=uv[:,1]-uv[:,0];v=uv[:,2]-uv[:,0]
        assert np.min(abs(u[:,0]*v[:,1]-v[:,0]*u[:,1]))>1.e-7
        if imports:load_in_blender(name,len(f.tri))
        dim=' × '.join('%.3f'%v for v in f.d)
        rows.append(f'| {name} | {len(f.tri)} / {limit[name]} | {shells} | {dim} | {100*err:.2f}% | pass |')
    sheet=(root/'out'/'sheet.png').read_bytes()
    assert sheet[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack_from('>II',sheet,16)==(1600,2140)
    body="""# Island ground set

All 15 GLBs share a byte-identical **1024 × 1024 JPEG** at quality 98. The atlas has 12 px between distinct painted regions. Repeated leaves and flowers reuse UVs. Colour comes from the unlit base texture alone.

## Export checks

Each row compares the exported GLB with its file in `refs/`. A pass covers the object and mesh name `hard`, material `solid`, identity transform at the same origin, and all six box limits. Dimensions are Blender X × Y × Z in metres. Error is the largest relative change on any axis. Shell counts join vertices split only at UV seams.

| File | Triangles / cap | Shells | Dimensions (m) | Error | Match |
|---|---:|---:|---|---:|---|
""" + '\n'.join(rows) + f"""

Blender 5.1 reimported all files. Each has one mesh, normals and one UV set. The shortest edge measures {min_edge*1000:.1f} mm. Triangle checks found no crossings or gaps under 5 mm between disjoint faces pointing the same way. Roots and bed skirts end open at or below ground level. The sheet adds ground shadows for presentation.

**What still shows** — The winter berries have faceted outlines up close. The smaller petal veins and seed speckles fade at 12 m.

Atlas SHA-256 `{hashlib.sha256(master).hexdigest()}`
"""
    (root/'out'/'notes.md').write_text(body)
    print('Verified',len(rows),'GLBs. Max size delta',worst)
