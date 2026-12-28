"""Write Blender's GLBs and verify serialized data, including the actual embedded image."""
import bpy,json,struct,hashlib
from pathlib import Path
import numpy as np
from collections import Counter
from layout import cells, padding
from check import check

def unpack(file):
    b=Path(file).read_bytes()
    magic,v,size,n,t=struct.unpack_from('<4sIII4s',b)
    assert magic==b'glTF' and v==2 and size==len(b) and t==b'JSON'
    g=json.loads(b[20:20+n])
    size,t=struct.unpack_from('<I4s',b,20+n)
    assert t==b'BIN\0'
    data=b[28+n:]
    assert len(data)==size
    return g,data
def export(file,ob):
    ob.select_set(True)
    bpy.context.view_layer.objects.active=ob
    bpy.ops.export_scene.gltf(filepath=str(file.resolve()),export_format='GLB',
         use_selection=True,export_image_format='AUTO',export_yup=True,
         export_normals=True,export_texcoords=True,export_animations=False,
         export_morph=False,export_cameras=False,export_lights=False,export_skins=False,
         export_draco_mesh_compression_enable=False)
    g,data=unpack(file)
    # Keep base colour readable as-is by both the game and standard unlit viewers.
    mat=g['materials'][0]
    mat['extensions']={'KHR_materials_unlit':{}}
    mat['pbrMetallicRoughness']['metallicFactor']=0
    mat['pbrMetallicRoughness']['roughnessFactor']=1
    g['extensionsUsed']=['KHR_materials_unlit']
    j=json.dumps(g,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4)
    file.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(data),len(j),b'JSON')+j+struct.pack('<I4s',len(data),b'BIN\0')+data)
def inspect(file,new):
    g,b=unpack(file)
    def view(vi):
        v=g['bufferViews'][vi]
        s=v.get('byteOffset',0)
        return b[s:s+v['byteLength']]
    def vals(ai):
        acc=g['accessors'][ai]
        return np.frombuffer(view(acc['bufferView']),dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[acc['componentType']],offset=acc.get('byteOffset',0)).reshape(acc['count'],-1)
    assert len(g['nodes'])==len(g['meshes'])==len(g['materials'])==1
    node=g['nodes'][0]
    assert not any(k in node for k in ('matrix','rotation','translation','scale'))
    mesh=g['meshes'][node['mesh']]
    p=mesh['primitives'][0]
    names=[node['name'],mesh['name'],g['materials'][p['material']]['name']]
    a=p['attributes']
    pos=vals(a['POSITION'])
    bbox=np.array([pos.min(axis=0),pos.max(axis=0)])
    indices=vals(p['indices']).astype(int).reshape(-1,3)
    info=dict(names=names,bbox=bbox,dims=bbox[1]-bbox[0],tris=len(indices))
    if not new:return info
    assert len(mesh['primitives'])==1 and set(a)=={'POSITION','TEXCOORD_0','NORMAL'}
    assert not set(g).intersection(['cameras','skins','animations']) and 'targets' not in p
    assert g['extensionsUsed']==['KHR_materials_unlit']
    assert g['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']==0
    assert len(g['images'])==len(g['textures'])==1
    image=g['images'][0]
    assert image['mimeType']=='image/jpeg'
    jpg=view(image['bufferView'])
    assert jpg==Path('tmp/atlas.jpg').read_bytes()
    info['digest']=hashlib.sha256(jpg).hexdigest()
    assert np.allclose(np.linalg.norm(vals(a['NORMAL']),axis=1),1,atol=.001)
    tc=vals(a['TEXCOORD_0'])*1024
    # Each triangle fits a single atlas cell, inset six pixels from every side.
    valid=np.zeros(len(indices),dtype=bool)
    for x,y,w,h in cells.values():
        lo=np.array([x,y])+padding-.001
        hi=np.array([x+w,y+h])-padding+.001
        valid|=np.all((tc>=lo)&(tc<=hi),axis=1)[indices].all(axis=1)
    assert np.all(valid)
    xyz,ids=np.unique(pos,return_inverse=True,axis=0)
    tri=ids.reshape(-1)[indices]
    links=Counter((int(t[j]),int(t[(j+1)%3])) for t in tri for j in range(3))
    assert all(k==1 and links[v,u]==1 for (u,v),k in links.items())
    assert len(set(tuple(sorted(t)) for t in tri))==len(tri)
    from clearance import check_distance
    info["gap"]=check_distance(xyz,tri)
    comp=np.arange(len(xyz))
    for u,v in links:
        if comp[u]!=comp[v]:comp[comp==comp[u]]=comp[v]
    info['count']=len(set(comp))
    info['minedge']=min(np.linalg.norm(xyz[u]-xyz[v]) for u,v in links)
    assert info['minedge']>=.01
    assert info['count']==3
    print(file,names,info['count'],'shells. Texture digest',info['digest'])
    return info

def fmt(p):return ', '.join(f'{q:.5f}' for q in p)
def box(b):return f'({fmt(b[0])}) to ({fmt(b[1])})'
def write_report(names):
    rows=[]
    bounds=[]
    digests=set()
    for i,n in enumerate(names):
        old=inspect('refs/'+n+'.glb',False)
        new=inspect('out/'+n+'.glb',True)
        budget=[890,840,1070][i]
        assert old['names']==new['names']==['hull','hull','solid']
        assert new['tris']<=budget
        diff=np.abs((new['dims']/old['dims'])-1)*100
        assert max(diff)<2
        digests.add(new['digest'])
        rows.append(f"| {n} | {new['tris']} / {budget} | {new['count']} | {diff.max():.4f}% | {1000*new['minedge']:.1f} mm | {1000*new['gap']:.1f} mm |")
        bounds.append(f"| {n} | {box(old['bbox'])} | {box(new['bbox'])} |")
    assert len(digests)==1
    Path('out/notes.md').write_text(f"""# Island mail cockpits

| Asset | Triangles / limit | Loose shells | Largest size change on any axis | Shortest edge | Clearance |
| --- | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(rows)}

## Export checks

I read the original and exported GLBs back from disk. For each pair, the single object and mesh are both named `hull`, the material is `solid`, and the transform is identity at (0, 0, 0). The nose points toward Blender −Y, or +Z in the Y-up GLB. The reference origin stays at the pilot.

Bounds below give the minimum and maximum in GLB metres, ordered X, Y, Z.

| Asset | Reference | Export |
| --- | --- | --- |
{chr(10).join(bounds)}

Each file embeds the same 1024 × 1024 RGB JPEG at quality 97 in the unlit base colour slot. Shared and mirrored parts reuse their UVs. Atlas cells have six pixels of bleed per side, giving 12 pixels between adjacent designs.

`{digests.pop()}` (SHA-256 of the JPEG)

The cockpit, hood and windscreen frame form one shell. Each wing forms another, including Clover’s brace or Walnut’s engine. The open viewing gaps follow the references. The geometric edge check welds identical positions across UV splits. All edges have two opposing uses. Clearance is the smallest measured distance between triangles without shared vertices. Blender found no intersections between such triangles. The meshes include normals and UVs, with no vertex colours, shape keys, cameras, lights or Draco.

## Finish

I would like a smoother outline on the back of Walnut’s engine pods. The smallest brass fittings soften at very close range. I used the same five instruments and map pocket in all three cabins.

## Rebuild

Run `node blender.mjs make.py` in the project folder. The built-in image tool supplied the artwork in `concept.png` and `doors.png`. The original prompts are in `concept-prompt.txt` and `doors-prompt.txt`. The script uses the local Python 3 with Pillow and NumPy to bake the atlas and lay out the sheet. Blender builds the meshes, exports, reopens and renders them in flat texture mode. Use `node blender.mjs make.py -- refs` for the original views.
""")
