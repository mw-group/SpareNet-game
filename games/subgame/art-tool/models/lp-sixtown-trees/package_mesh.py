"""A small GLB serializer so that the embedded JPEG is never transcoded by exporters."""
import json,struct,hashlib
from pathlib import Path
import bpy
import numpy as np
from verify import orient,intersect,adjacency,clearance
from forms import Model,rects
LIMITS=[990,990,990,1070,830,1610,1170]

def serialize(name,m,refs,jpg):
    orient(m)
    me=bpy.data.meshes.new(name)
    me.from_pydata(m.v.tolist(),[],m.faces.tolist())
    me.update()
    assert not me.validate()
    me.shade_smooth()
    tex=me.uv_layers.new(name='UVMap')
    tex.data.foreach_set('uv',m.uv.astype('f').ravel())
    normals=np.empty((len(me.vertices),3),dtype='f')
    me.vertices.foreach_get('normal',normals.ravel())
    assert np.linalg.norm(normals,axis=1).min()>.99
    data=bytearray()
    g=dict(asset=dict(version='2.0',generator='Blender 5.1 | Six Town'),scene=0,
        scenes=[dict(nodes=list(range(len(refs))))],nodes=[],meshes=[],materials=[],
        images=[dict(name='Six Town',mimeType='image/jpeg',bufferView=0)],
        textures=[dict(sampler=0,source=0)],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],
        extensionsUsed=['KHR_materials_unlit'],accessors=[],bufferViews=[])
    def view(s,target=None):
        d=dict(buffer=0,byteOffset=len(data),byteLength=len(s))
        if target:d['target']=target
        g['bufferViews'].append(d)
        data.extend(s)
        data.extend(bytes(-len(data)%4))
        return len(g['bufferViews'])-1
    view(jpg)
    def arr(a,kind,bounds=False):
        idx=kind=='SCALAR'
        a=np.asarray(a,dtype='<u2' if idx else '<f4')
        d=dict(bufferView=view(a.tobytes(),34963 if idx else 34962),componentType=5123 if idx else 5126,count=len(a),type=kind)
        if bounds:d.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        g['accessors'].append(d)
        return len(g['accessors'])-1
    for i,(ob,mesh,mat,*_) in enumerate(refs):
        g['nodes'].append(dict(name=ob,mesh=i))
        g['materials'].append(dict(name=mat,extensions=dict(KHR_materials_unlit={}),pbrMetallicRoughness=dict(
            baseColorTexture=dict(index=0,texCoord=0),metallicFactor=0.,roughnessFactor=.75)))
        take=m.mat==i
        corners=m.faces[take].ravel()
        uv=m.uv[take].reshape(-1,2)
        uv[:,1]=1-uv[:,1]
        pts,indices=np.unique(np.column_stack([corners,uv]),axis=0,return_inverse=True)
        verts=pts[:,0].astype(int)
        def axis(v):return v[verts][:,[0,2,1]]*[1,1,-1]
        attr=dict(POSITION=arr(axis(m.v),'VEC3',True),NORMAL=arr(axis(normals),'VEC3'),TEXCOORD_0=arr(pts[:,1:],'VEC2'))
        g['meshes'].append(dict(name=mesh,primitives=[dict(attributes=attr,indices=arr(indices.ravel(),'SCALAR'),material=i,mode=4)]))
    g['buffers']=[dict(byteLength=len(data))]
    blob=json.dumps(g,separators=(',',':'),ensure_ascii=True).encode()
    blob+=b' '*(-len(blob)%4)
    path=Path('out',name+'.glb')
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(blob)+len(data)+28,len(blob),b'JSON')+blob+struct.pack('<I4s',len(data),b'BIN')+data)
    return path

def inspect(refs,read,jpg):
    # Build the proof sheet from exactly what the engine receives, in Blender axes.
    assert jpg[:2]==bytes.fromhex('ffd8')
    pic=bpy.data.images.load(str(Path('tmp/orchard.jpg').resolve()),check_existing=True)
    assert tuple(pic.size)==(1024,1024)
    models={}
    report=[];names=[];bounds=[];maxdelta=0
    for (name,old),limit in zip(refs.items(),LIMITS):
        parts,g,buf=read('out/'+name+'.glb')
        source_nodes=read('refs/'+name+'.glb')[1]['nodes']
        assert source_nodes==g['nodes']
        assert [p[:3] for p in old]==[p[:3] for p in parts]
        assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg' and buf(g['images'][0]['bufferView'])==jpg
        assert all(set(n)=={'name','mesh'} for n in g['nodes'])
        assert all(d['pbrMetallicRoughness']['baseColorTexture']['index']==0 for d in g['materials'])
        assert set(g).isdisjoint(['animations','cameras','skins'])
        verts=[];faces=[];uv=[];mats=[]
        for i,((ob,mesh,mat,v,f,attrs),source) in enumerate(zip(parts,old)):
            assert set(attrs)=={'POSITION','TEXCOORD_0','NORMAL'}
            assert np.max(abs(np.linalg.norm(attrs['NORMAL'],axis=1)-1))<1e-4
            assert f.max()<len(v)
            assert np.isfinite(v).all()
            new=np.array([v.min(0),v.max(0)])
            before=np.array([source[3].min(0),source[3].max(0)])
            diff=np.max(abs(new-before))
            maxdelta=max(maxdelta,diff)
            assert diff<.000001,(name,mesh,new,before)
            desc=' / '.join('`'+k+'`' for k in (ob,mesh,mat))
            names.append('| '+name+' | '+desc+' | match | identity |')
            def box(p):return ' '.join(f'{val:.5f}' if abs(val)>.000005 else '0' for val in p)
            bounds.append(f'| {name} · {ob} | {box(before[0])} | {box(before[1])} | {diff*1000:.4f} |')
            faces.append(f.astype(int)+sum(map(len,verts)))
            verts.append(v)
            uv.append(attrs['TEXCOORD_0'][f]*[1,-1]+[0,1])
            mats.extend([i]*len(f))
        model=Model()
        model.v,idx=np.unique(np.concatenate(verts),axis=0,return_inverse=True)
        model.faces=idx.ravel()[np.concatenate(faces)]
        model.uv=np.concatenate(uv)
        model.mat=np.asarray(mats)
        models[name]=model
        edges,groups,direction=adjacency(model.faces)
        assert all(len(t)==2 for t in edges.values()) and (direction==1).all()
        assert all(np.linalg.det(model.v[model.faces[q]]).sum()>0 for q in groups)
        assert not intersect(model,True) and not intersect(model)
        clearance(model)
        p=model.v[model.faces]
        length=np.linalg.norm(p-np.roll(p,1,axis=1),axis=-1).min()
        assert length>=.01
        assert model.uv.min()>0 and model.uv.max()<1
        n=len(model.faces)
        assert n<=limit
        report.append(f'| {name} | {n} / {limit} | {len(groups)} | {1000*length:.1f} |')
        print(name,'GLB checked',n,'triangles',len(groups),'shells')
    for a,(off,dim) in rects.items():
        for b,(q,s) in rects.items():
            if a!=b:assert np.max(np.maximum(q-off-dim,off-q-s))>=10
    notes="""# Six Town · Scenery

| File | Triangles / limit | Shells | Shortest edge (mm) |
|---|---:|---:|---:|
"""+'\n'.join(report)+"""

Shells are counted after welding equal positions. The mushrooms are three separate shells. The cottage has one body and six inset panes. They close into one shell across the material boundary. All files pass the closure, winding, intersection, 5 mm clearance and UV overlap checks.

## Atlas

All seven files embed the same 1024 × 1024 JPEG at quality 98. Each unlit material uses only base colour. UV charts have 10 px gutters. The apple and cherry trees share their bark chart.

JPEG SHA-256  \
"""+hashlib.sha256(jpg).hexdigest()+"""

## Read-back comparison

The script compared original and exported GLBs. Identity means an origin of (0, 0, 0), no rotation and unit scale in both. Front is Blender −Y, exported as glTF +Z.

| File | Object / mesh / material | Names | Transform |
|---|---|---|---|
"""+'\n'.join(names)+"""

Blender XYZ bounds in metres apply to both versions. Δ measures the largest difference before rounding.

| File · object | Minimum XYZ | Maximum XYZ | Δ mm |
|---|---|---|---:|
"""+'\n'.join(bounds)+"""

## Art review

The roots and stem bases continue below zero as in the originals. The sheet shows the visible part above ground. The apples still show some facets up close, and the smallest blossoms lose their gold centres at phone scale.

## Rebuild

`node blender.mjs make.py` rebuilds and checks the set. `tmp/turn.png` shows all six views, and `tmp/distance.png` shows a 10 m perspective view.
"""
    Path('out/notes.md').write_text(notes)
    return models
