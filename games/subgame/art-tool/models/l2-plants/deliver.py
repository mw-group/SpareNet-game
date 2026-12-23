import bpy, json, struct
from pathlib import Path
import numpy as np
def send(plants,atlas,mesh):
    # Export only a selected origin mesh. The proof stage stays local.
    painted=bpy.data.materials.new('set')
    painted.use_nodes=True
    graph=painted.node_tree
    tex=graph.nodes.new('ShaderNodeTexImage')
    tex.image=atlas
    graph.links.new(tex.outputs['Color'],graph.nodes['Principled BSDF'].inputs['Base Color'])
    graph.nodes['Principled BSDF'].inputs['Roughness'].default_value=1.
    for m in plants:
        data=mesh(m,painted)
        for prev in list(bpy.data.meshes):
            if prev!=data and prev.users==0:bpy.data.meshes.remove(prev)
        data.name='hard'
        ob=bpy.data.objects.new('hard',data)
        bpy.context.scene.collection.objects.link(ob)
        ob.select_set(True)
        bpy.context.view_layer.objects.active=ob
        path=Path('out',m.name+'.glb').resolve()
        bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,
            export_texcoords=True,export_normals=True,export_attributes=False,
            export_materials='EXPORT',export_image_format='AUTO',export_jpeg_quality=100,
            export_yup=True,export_apply=True,export_animations=False,export_skins=False,
            export_morph=False,export_cameras=False,export_lights=False,export_draco_mesh_compression_enable=False)
        bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.meshes.remove(data)
        verify(m,path)
def split(path):
    b=path.read_bytes()
    assert struct.unpack_from('<4sII',b)==(b'glTF',2,len(b))
    n=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+n]),b[28+n:]
def verify(m,path):
    doc,buf=split(path)
    def view(i):
        v=doc['bufferViews'][i]
        s=v.get('byteOffset',0)
        return buf[s:s+v['byteLength']]
    assert not set(doc)&{'skins','animations','cameras','lights'}
    assert len(doc['nodes'])==len(doc['meshes'])==len(doc['materials'])==len(doc['images'])==1
    node=doc['nodes'][0]
    assert set(node)<={'mesh','name'} and node['name']=='hard'
    mesh=doc['meshes'][0]
    assert mesh['name']=='hard' and len(mesh['primitives'])==1
    face=mesh['primitives'][0]
    assert set(face['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
    assert 'targets' not in face and 'extensions' not in face
    assert doc['accessors'][face['indices']]['count']==len(m.f)*3
    mat=doc['materials'][0]
    assert mat['name']=='set' and mat.get('alphaMode','OPAQUE')=='OPAQUE'
    assert mat['pbrMetallicRoughness']['baseColorTexture']['index']==0
    assert mat.get('doubleSided',False)
    img=doc['images'][0]
    assert img['mimeType']=='image/jpeg'
    assert view(img['bufferView'])==Path('tmp/set.jpg').read_bytes()
    pos=doc['accessors'][face['attributes']['POSITION']]
    old=Path('refs',('m2-far-bent' if m.name=='m2-bent-far' else m.name)+'.glb')
    d,_=split(old)
    bounds=[d['accessors'][p['attributes']['POSITION']] for part in d['meshes'] for p in part['primitives']]
    ref=np.array([np.min([a['min'] for a in bounds],0),np.max([a['max'] for a in bounds],0)])
    got=np.array([pos['min'],pos['max']])
    assert abs(got[0,1]-ref[0,1])<.00005
    diff=np.ptp(got,axis=0)/np.ptp(ref,axis=0)-1
    assert np.max(abs(diff))<.05
    print('Verified',m.name,'size delta %',(diff*100).round(3))

def audit(plants):
    from checks import atlas
    uv=[]
    for m in plants:
        doc,buf=split(Path('out',m.name+'.glb'))
        prim=doc['meshes'][0]['primitives'][0]
        def read(i):
            a=doc['accessors'][i]
            v=doc['bufferViews'][a['bufferView']]
            n={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]
            dtype={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]
            return np.frombuffer(buf,dtype,count=a['count']*n,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
        attr=prim['attributes']
        ids=read(prim['indices']).reshape(-1,3)
        points=read(attr['POSITION'])
        normals=read(attr['NORMAL'])
        assert np.allclose(np.linalg.norm(normals,axis=1),1,atol=.0001)
        assert np.allclose(points[ids],m.v[m.f][:,:,[0,2,1]]*[1,1,-1],atol=.00001)
        chart=read(attr['TEXCOORD_0'])[ids].astype(float)*512
        assert np.allclose(chart,m.uv,atol=.0001)
        uv.append(chart)
    return atlas(np.concatenate(uv))

def notes(plants,gap):
    lines=['# Slatemoor plants','',
        'All six files use material `set` and the same embedded 512 × 512 JPEG. The closest UV islands are %.1f pixels apart.'%gap,
        '', '| Mesh file | Triangles | Limit | Loose shells |','|---|---:|---:|---:|']
    for i in [0,5,1,2,3,4]:
        m=plants[i]
        lines.append(f'| {m.name}.glb | {len(m.f)} | {m.limit} | {m.parts} |')
    lines.extend(['',
        'The near thorn, gorse and heathers are continuous down to open rims below ground. The far thorn is closed. Each cotton stalk and its tuft form one double-sided piece.',
        '',
        'At 60 m the fork closes up and the crown changes a little in profile. The cotton blades can look very fine edge-on, and the heather bells soften up close.',''])
    Path('out/notes.md').write_text('\n'.join(lines))
