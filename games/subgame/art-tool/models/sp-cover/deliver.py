import bpy,os,json,struct
from shape import models,np
from display import geometry,obj
from pathlib import Path

def read(fn):
    data=fn.read_bytes()
    magic,ver,size,jlen,kind=struct.unpack('<4sIII4s',data[:20])
    assert magic==b'glTF' and ver==2 and size==len(data) and kind==b'JSON'
    doc=json.loads(data[20:20+jlen])
    body=data[28+jlen:]
    return doc,body

def encode(path,doc,body):
    txt=json.dumps(doc,separators=(',',':')).encode('utf8')
    txt+=b' '*(-len(txt)%4)
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(txt)+28+len(body),len(txt),b'JSON')+txt+struct.pack('<I4s',len(body),b'BIN\0')+body)

def view(doc,body,i):
    v=doc['bufferViews'][i]
    return body[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]

def export(tex):
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    mat=bpy.data.materials.new('Marigold');mat.use_nodes=True
    graph=mat.node_tree
    bs=graph.nodes.get('Principled BSDF')
    image=graph.nodes.new('ShaderNodeTexImage')
    image.image=tex
    graph.links.new(image.outputs[0],bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value=1.
    for m in models.values():
        ob=obj(m.name,geometry(m,mat))
        ob.select_set(True)
        bpy.context.view_layer.objects.active=ob
        path=Path('out',m.name+'.glb').absolute()
        bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',export_yup=True,use_selection=True,export_apply=True,export_image_format='AUTO',export_materials='EXPORT',export_texcoords=True,export_normals=True,export_vertex_color='NONE',export_animations=False,export_cameras=False,export_lights=False,export_skins=False,export_morph=False,export_draco_mesh_compression_enable=False)
        ob.select_set(False)
        doc,body=read(path)
        # Keep the engine-facing base colour in the standard PBR slot and mark the preview unlit.
        doc['materials']=[dict(name='Marigold',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),extensions=dict(KHR_materials_unlit={}))]
        doc['extensionsUsed']=['KHR_materials_unlit']
        encode(path,doc,body)
    verify()

def verify():
    image=Path('atlas.jpg').read_bytes()
    assert image.startswith(b'\xff\xd8')
    for m in models.values():
        doc,data=read(Path('out',m.name+'.glb'))
        assert len(doc['nodes'])==len(doc['meshes'])==len(doc['materials'])==len(doc['images'])==len(doc['textures'])==1
        assert set(doc['nodes'][0])=={'mesh','name'}
        assert doc['images'][0]['mimeType']=='image/jpeg' and view(doc,data,doc['images'][0]['bufferView'])==image
        assert len(doc['meshes'][0]['primitives'])==1
        prim=doc['meshes'][0]['primitives'][0]
        assert set(prim['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
        assert 'targets' not in prim
        def acc(idx):
            a=doc['accessors'][idx]
            b=view(doc,data,a['bufferView'])
            return np.frombuffer(b,dtype={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
        tri=acc(prim['indices']).reshape(-1,3)
        xyz,nrm,uv=[acc(prim['attributes'][k]) for k in ('POSITION','NORMAL','TEXCOORD_0')]
        assert len(tri)==len(m.f)<=m.limit and np.allclose(xyz[:,1].min(),-.1)
        assert np.isfinite(xyz).all() and np.allclose(np.linalg.norm(nrm,axis=1),1,atol=1.e-5)
        assert np.allclose(xyz[tri],(m.v[np.array(m.f)][:,:,[0,2,1]]*[1,1,-1]),atol=1e-6)
        assert np.allclose(uv[tri]*[1,-1]+[0,1],m.uv,atol=1.e-6)
        print('Verified',m.name,len(tri),'tris',len(xyz),'vertices',len(image),'shared JPEG bytes')

def notes():
    lines=['# Winter meadow cover','',
           'Every GLB embeds the same 1024 × 1024 JPEG at quality 98. The 41 UV islands have at least 10 pixels of separation. Marigold is a single opaque, unlit base-colour material.','',
           '| Model | Triangles | Limit | Connected shells | Width × depth × height (m) |',
           '|---|---:|---:|---:|---:|']
    for m in models.values():
        dimensions=' × '.join(f'{n:.3f}' for n in m.size)
        lines.append(f'| {m.name} | {len(m.f)} | {m.limit} | {m.shells} | {dimensions} |')
    lines += ['','Height starts at the snow surface. Each open base extends 0.10 m below it. The two crates and half barrel have separate shells. Counts join coincident vertices across UV seams. The sheet scales each view to fit.','',
              'Up close, the oranges show facets along their crowns, and the broken wall’s end faces have softer detail than its front. The bucket handle and scarf fringe are painted.','',
              'Rebuild from the project folder with `node blender.mjs make.py`. Add `review detail` to render the extra angle, distance and close-up checks.']
    Path('out/notes.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
