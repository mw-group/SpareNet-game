"""Export from the final Blender meshes. Verify the embedded payload, names and budgets."""
from collections import defaultdict
import struct,hashlib,json
sizes=[(1,2.05,1.10),(1,2.05,1.10),(1.20,.6,2.05),(.46,.4,.6),(.24,.24,.42),(.45,.5,.92),(.7,.5,1.75),(.96,.05,2.1),(1.24,.268,2.24),(1.5,.25,2.3),(.18,.22,.32),(.9,.34,.8),(.34,.34,.55),(.60,.48,.86)]
targets=dict(zip(budgets,sizes))
def check_glb(key):
    data=Path('out/np-'+key+'.glb').read_bytes()
    header,version,total,n,kind=struct.unpack_from('<4sIII4s',data)
    assert header==b'glTF' and version==2 and total==len(data) and kind==b'JSON'
    doc=json.loads(data[20:20+n])
    binary=data[28+n:]
    if len(doc['textures'])>1:
        assert all(t==doc['textures'][0] for t in doc['textures'])
        doc['textures']=doc['textures'][:1]
        for m in doc['materials']:m['pbrMetallicRoughness']['baseColorTexture']['index']=0
        compact=json.dumps(doc,separators=(',',':')).encode('utf8')
        compact+=b' '*(-len(compact)%4)
        buf=struct.pack('<4sIII4s',header,version,total+len(compact)-n,len(compact),kind)+compact+data[20+n:]
        Path('out/np-'+key+'.glb').write_bytes(buf)
        return check_glb(key)
    assert len(doc['images'])==1 and doc['images'][0]['mimeType']=='image/jpeg'
    b=doc['bufferViews'][doc['images'][0]['bufferView']]
    j=b.get('byteOffset',0)
    payload=binary[j:j+b['byteLength']]
    assert payload==Path('tmp/atlas.jpg').read_bytes()
    assert all('pbrMetallicRoughness' in m and m['pbrMetallicRoughness']['baseColorTexture']['index']==0 for m in doc['materials'])
    def unpack(ai):
        a=doc['accessors'][ai]
        v=doc['bufferViews'][a['bufferView']]
        start=v.get('byteOffset',0)+a.get('byteOffset',0)
        size={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]
        dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        return np.frombuffer(binary,dtype,count=a['count']*size,offset=start).reshape((-1,size))
    components=[];points=[];count=0
    for node in doc['nodes']:
        assert 'mesh' in node and 'rotation' not in node and 'scale' not in node and 'matrix' not in node
        pos=node.get('translation',(0,0,0))
        mesh=doc['meshes'][node['mesh']]
        assert mesh['name']==node['name']
        for part in mesh['primitives']:
            attr=part['attributes']
            assert set(attr)=={'POSITION','NORMAL','TEXCOORD_0'}
            assert not part.get('targets') and not part.get('extensions')
            assert np.allclose(np.linalg.norm(unpack(attr['NORMAL']),axis=1),1,atol=.001)
            uv=unpack(attr['TEXCOORD_0'])
            assert np.all(uv>=-.0001) and np.all(uv<=1.0001)
            pts=unpack(attr['POSITION'])+np.array(pos)
            faces=unpack(part['indices']).reshape((-1,3))
            assert np.max(faces)<len(pts)
            count+=len(faces)
            points.extend(list(pts))
            adj=defaultdict(set)
            for a,b,c in faces:
                x,y,z=[tuple(np.round(pts[idx],6)) for idx in [a,b,c]]
                adj[x].update((y,z));adj[y].update((x,z));adj[z].update((x,y))
            while adj:
                todo={next(iter(adj))};cl=set()
                while todo:
                    pt=todo.pop();cl.add(pt)
                    todo.update(adj.pop(pt,set())-cl)
                components.append(cl)
    dims=np.ptp(points,axis=0)[[0,2,1]]
    print('GLB',key, count, len(components),dims.round(4), [v['name'] for v in doc['nodes']])
    assert count<=budgets[key],key
    assert np.all(abs(dims/targets[key]-1)<=.03001),key
    assert not any(doc.get(k) for k in ['cameras','animations','skins','extensionsRequired'])
    return count,len(components),dims
def publish():
    summary={}
    for key,group in models.items():
        bpy.ops.object.select_all(action='DESELECT')
        for ob in group:
            ob.select_set(True)
            if ob.name.startswith('shade'):
                if ob.name!='shade':
                    previous=bpy.data.objects.get('shade')
                    if previous:
                        previous.name='bedside lamp shade';previous.data.name=previous.name
                    ob.name='shade';ob.data.name='shade'
        bpy.context.view_layer.objects.active=group[0]
        bpy.ops.export_scene.gltf(filepath=str(root/'out'/('np-'+key+'.glb')),export_format='GLB',use_selection=True,export_yup=True,export_normals=True,export_texcoords=True,export_animations=False,export_skins=False,export_morph=False,export_cameras=False,export_lights=False,export_image_format='AUTO',export_draco_mesh_compression_enable=False,export_apply=True)
        summary[key]=check_glb(key)
    lines=['# Mountain hotel  ·  Room and corridor','',
        'All 14 files embed the same 1024 × 1024 sRGB JPEG. The paint regions have 10 texels of separation and share trim and material samples across pieces. The two lamp shades use the _shine suffix.','',
        '| Asset | Triangles | Limit | Loose shells | W × D × H in metres |','|:--|--:|--:|--:|:--|']
    for k,(ct,ns,d) in summary.items():
        lines.append(f'| np-{k} | {ct} | {budgets[k]} | {ns} | '+ ' × '.join(f'{v:.3f}' for v in d)+' |')
    lines+=['','Shell counts include the named moving parts and glass, with coincident UV splits welded per mesh. The frame has a 1.00 × 2.12 m clear opening, 120 mm casings and a 200 mm wall return.','',
        '## Where the limits show','',
        'The door levers are shallow relief to stay within 50 mm overall. The hydrangeas rely on painted florets and still show facets up close. The turned-back blanket has a few angular creases at the sides.','',
        'Rebuild from the project folder with `node blender.mjs make.py`.']
    Path('out/notes.md').write_text('\n'.join(lines)+'\n')
