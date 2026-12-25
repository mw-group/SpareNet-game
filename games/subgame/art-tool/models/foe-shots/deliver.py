"""Write selected Blender meshes and verify the final, on-disk assets."""
import bpy
import numpy as np
import struct,json,hashlib
from pathlib import Path
from inspectglb import read
from preserve import region
from collections import Counter

def glb(path,g,b):
    b+=b'\0'*(-len(b)%4)
    g['buffers'][0]['byteLength']=len(b)
    s=json.dumps(g,separators=(',',':')).encode('utf8')
    s+=b' '*(-len(s)%4)
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(b),len(s),b'JSON')+s+
                     struct.pack('<I4s',len(b),b'BIN\0')+b)

def write(name,ob,jpeg):
    work=Path('tmp')/(name+'.glb')
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active=ob
    bpy.ops.export_scene.gltf(filepath=str(work.resolve()),export_format='GLB',use_selection=True,
        export_yup=True,export_image_format='AUTO',export_normals=True,export_texcoords=True,
        export_morph=False,export_animations=False,export_cameras=False,export_lights=False,
        export_skins=False,export_draco_mesh_compression_enable=False)
    ref,_=read('refs/'+name+'.glb')
    g,src=read(work)
    assert len(g['nodes'])==len(g['meshes'])==len(g['images'])==1
    # Blender can suffix the second 'page' object in the same scene.
    g['nodes'][0]['name']=ref['nodes'][0]['name']
    g['meshes'][0]['name']=ref['meshes'][0]['name']
    g['scenes'][0]['name']=name
    # A conventional core base colour channel plus unlit for standalone viewing.
    for mat in g['materials']:
        tex=mat['pbrMetallicRoughness']['baseColorTexture']
        assert g['textures'][tex['index']]['source']==0
        tex['index']=0
        label=mat['name']
        mat.clear()
        mat.update(name=label,pbrMetallicRoughness={'metallicFactor':0,'roughnessFactor':1,'baseColorTexture':tex},
                   extensions={'KHR_materials_unlit':{}})
    g['textures']=g['textures'][:1]
    g['extensionsUsed']=['KHR_materials_unlit']
    im=g['images'][0]
    im.update(mimeType='image/jpeg',name='Briar Post')
    # Always use the original JPEG bytes. Never recompress already-painted pixels.
    b=bytearray()
    for i,v in enumerate(g['bufferViews']):
        chunk=jpeg if i==im['bufferView'] else src[region(g,i)]
        b+=b'\0'*(-len(b)%4)
        v.update(byteOffset=len(b),byteLength=len(chunk))
        b+=chunk
    dest=Path('out')/work.name
    glb(dest,g,bytes(b))
    return dest

def stream(g,data,i):
    a=g['accessors'][i]
    v=g['bufferViews'][a['bufferView']]
    dt={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
    n={'SCALAR':1,'VEC3':3,'VEC2':2}[a['type']]
    off=v.get('byteOffset',0)+a.get('byteOffset',0)
    return np.ndarray((a['count'],n),dtype=dt,buffer=data,offset=off,
        strides=(v.get('byteStride',n*np.dtype(dt).itemsize),np.dtype(dt).itemsize))

def audit(path,limit,expected,jpeg):
    g,b=read(path);ref,_=read('refs/'+path.name)
    assert len(g['images'])==len(g['textures'])==1
    assert b[region(g,g['images'][0]['bufferView'])]==jpeg
    assert not set(g)&{'animations','skins','cameras','extensionsRequired'}
    assert g['nodes']==ref['nodes'] and len(g['meshes'])==1
    assert g['meshes'][0]['name']==ref['meshes'][0]['name']
    assert {m['name'] for m in g['materials']}==({'body','eyes_shine'} if path.stem=='m2-spark' else {'body'})
    for m in g['materials']:
        assert m['pbrMetallicRoughness']['baseColorTexture']['index']==0
        assert m.get('alphaMode','OPAQUE')=='OPAQUE'
    verts={};edges=Counter();links={};tris=0;maps=[]
    for p in g['meshes'][0]['primitives']:
        assert set(p['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
        assert p.get('mode',4)==4 and 'targets' not in p
        v,n,uv=[stream(g,b,p['attributes'][k]) for k in ('POSITION','NORMAL','TEXCOORD_0')]
        assert np.allclose(np.linalg.norm(n,axis=1),1.,atol=.0001)
        assert np.isfinite(v).all() and uv.min()>0 and uv.max()<1
        ids=stream(g,b,p['indices']).reshape(-1,3)
        maps.extend(uv[ids]*512)
        index=np.array([verts.setdefault(tuple(x),len(verts)) for x in v])
        for a,c,d in index[ids]:
            for i,j in [(a,c),(c,d),(d,a)]:
                edges[i,j]+=1
                links.setdefault(i,set()).add(j)
            tris+=1
    assert all(n==1 and edges[j,i]==1 for (i,j),n in edges.items())
    vv=np.array(list(verts))
    shortest=min(np.linalg.norm(vv[i]-vv[j]) for i,j in edges)
    assert shortest>=.012
    seen=set();shells=0
    for k in links:
        if k in seen:continue
        seen.add(k);shells+=1
        q=[k]
        for u in q:
            for v in links[u]-seen:seen.add(v);q.append(v)
    assert tris<=limit and [tris,shells,0,0]==expected
    points=[ref['accessors'][p['attributes']['POSITION']] for p in ref['meshes'][0]['primitives']]
    lo=np.min([a['min'] for a in points],axis=0);hi=np.max([a['max'] for a in points],axis=0)
    dev=np.ptp(vv,axis=0)/(hi-lo)-1
    assert np.abs(dev).max()<.05
    assert np.all(np.maximum(abs(vv.min(0)-lo),abs(vv.max(0)-hi))<.05*(hi-lo))
    print(path, 'game XYZ', np.ptp(vv,axis=0).round(4), 'size delta %',(100*dev).round(2),
          'tris',tris,'shells',shells,'min edge mm',round(shortest*1000,1))
    return maps

def gutters(maps):
    # Test distances between islands on the compressed atlas, across all files.
    a=np.array(maps,dtype=float)
    b=np.roll(a,-1,axis=1)
    def det(p,q):return p[...,0]*q[...,1]-p[...,1]*q[...,0]
    area=abs(det(a[:,0]-a[:,1],a[:,2]-a[:,1]))*.5
    assert area.min()>1.e-4
    possible=(a.max(1)[:,None]+12>a.min(1)).all(-1)
    i,j=np.where(np.triu(possible&possible.T,1))
    s=a[i,:,None,:];e=b[i,:,None,:];p=a[j,None,:,:];q=b[j,None,:,:]
    def dist(s,e,p):
        u=e-s
        t=np.clip(((p-s)*u).sum(-1)/(u*u).sum(-1),0,1)
        return np.linalg.norm(p-s-t[...,None]*u,axis=-1).min((1,2))
    d=np.minimum(dist(s,e,p),dist(p,q,s))
    hit=(det(e-s,p-s)*det(e-s,q-s)<-1e-5)&(det(q-p,s-p)*det(q-p,e-p)<-1e-5)
    assert not np.any(hit)
    groups=np.arange(len(a))
    for l,r in zip(i[d<1.e-4],j[d<1.e-4]):groups[groups==groups[l]]=groups[r]
    minimum=d[groups[i]!=groups[j]].min()
    print('Atlas coverage %.2f%%, %i islands, minimum gutter %.3fpx'%(100*area.sum()/512**2,len(set(groups)),minimum))
    assert minimum>=7.999

def package(objs,assets,info):
    jpeg=Path('tmp/paint.jpg').read_bytes()
    assert jpeg[:2]==b'\xff\xd8' and len(jpeg)<=80000
    print('Shared JPEG',len(jpeg),hashlib.sha256(jpeg).hexdigest())
    charts=[]
    for name,ob in objs.items():
        path=write(name,ob,jpeg)
        charts.extend(audit(path,assets[name][1],info[name],jpeg))
    gutters(charts)
    rows='\n'.join('| %s | %s | %s |'%(n,q[0],q[1]) for n,q in info.items())
    Path('out/notes.md').write_text(f"""# Briar Post

| Model | Triangles | Loose shells |
| --- | ---: | ---: |
{rows}

All four embed the same opaque 512 × 512 base colour JPEG ({len(jpeg):,} bytes).
Shells are counted before UV splits. The spark has a flame and a winding briar. The thorn ring is one continuous wreath with two separate torn letters. The seals, the little thorns pinning the letters and the fold shadows are painted.

I’d like a smoother curve on the flame tail and on the tallest shoots in close-up. At 256 × 256 the little envelope stamps soften before the red seals do.

Rebuild with `node blender.mjs make.py`. The unlit turnarounds and distance checks go to `tmp/`.
""")

def reimport(objs):
    # Round-trip the delivered binary including the final texture and UV splits.
    expected={k:{tuple(round(x,5) for x in v.co) for v in o.data.vertices} for k,o in objs.items()}
    for name,coords in expected.items():
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(Path('out',name+'.glb').resolve()))
        ob,=bpy.context.scene.objects
        assert ob.type=='MESH' and len(ob.data.uv_layers)==1 and not ob.data.color_attributes
        assert {tuple(round(x,5) for x in v.co) for v in ob.data.vertices}==coords
        assert ob.matrix_world.is_identity and ob.parent is None and not ob.data.shape_keys
        textures=[n.image for m in ob.data.materials for n in m.node_tree.nodes if n.type=='TEX_IMAGE']
        assert textures and all(tuple(tex.size)==(512,512) for tex in textures)
        print('Reimport OK',name,ob.name,len(ob.data.polygons),'faces and',len(coords),'positions')
