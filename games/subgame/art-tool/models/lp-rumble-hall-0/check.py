import bpy, numpy as np, mathutils, bmesh, collections
from mathutils.bvhtree import BVHTree
from mathutils import Vector
def geometry():
    parts=[];coords=[];tri=[];effects=[];normals=[]
    for ob in bpy.context.scene.objects:
        if ob.type!='MESH':continue
        me=ob.data;offset=len(coords)
        bm=bmesh.new()
        bm.from_mesh(me)
        print(ob.name,'non-manifold edges (excluding open boundaries)',sum(len(e.link_faces)>2 for e in bm.edges))
        bad=[e for e in bm.edges if e.is_manifold and not e.is_contiguous]
        print('Winding mismatches',len(bad),[tuple(round(x,3) for x in e.verts[0].co) for e in bad[:10]])
        bm.free()
        coords.extend([v.co.copy() for v in me.vertices])
        layer=me.uv_layers.active
        import palette as P
        for t in me.loop_triangles:
            tri.append([i+offset for i in t.vertices])
            st=[layer.data[i].uv for i in t.loops]
            xx=sum(q.x for q in st)*2048/3;yy=sum(q.y for q in st)*2048/3
            key=next((k for k,(x,y,w,h) in P.boxes.items() if x<=xx<=x+w and y<=yy<=y+h),None)
            parts.append(key)
            normals.append(t.normal.copy())
            if t.area<1e-9:effects.append('zero area '+key)
            if abs((st[1]-st[0]).cross(st[2]-st[0]))<1e-12:effects.append('zero uv area '+key)
    print('Degenerate faces',collections.Counter(effects))
    assert not effects
    tree=BVHTree.FromPolygons(coords,tri,all_triangles=True)
    info=collections.defaultdict(list)
    for i,j in tree.overlap(tree):
        if i>=j or set(tri[i])&set(tri[j]):continue
        a,b=sorted([parts[i],parts[j]])
        key=(a,b,'parallel' if abs(normals[i].dot(normals[j]))>.999 else 'touch')
        info[key].append((i,j))
    print('Contact candidates')
    def fmt(i):return ' / '.join(' '.join('%.4f'%c for c in coords[k]) for k in tri[i])
    with open('tmp/contacts','w') as f:
        for k,v in sorted(info.items()):
            assert k[2]!='parallel',k
            print(k,len(v),file=f)
            for i,j in v[:2]:print(fmt(i),' \n',fmt(j),file=f)

from pathlib import Path
import struct, json
def single_sampler():
    # Blender writes one identical texture descriptor per material, sharing the JPEG.
    # Keep one GLTF texture index as well as one image.
    f=Path('out/hall0.glb')
    raw=f.read_bytes()
    n=struct.unpack_from('<I',raw,12)[0]
    gltf=json.loads(raw[20:20+n])
    assert len(gltf['images'])==1
    assert all(t==gltf['textures'][0] for t in gltf['textures'])
    gltf['textures']=gltf['textures'][:1]
    for mat in gltf['materials']:
        assert 'KHR_materials_unlit' in mat['extensions']
        mat['pbrMetallicRoughness']={'baseColorTexture':{'index':0}}
    s=json.dumps(gltf,separators=(',',':')).encode('utf-8')
    s+=b' '*(-len(s)%4)
    blob=raw[20+n:]
    f.write_bytes(struct.pack('<4sIII4s',b'glTF',2,20+len(s)+len(blob),len(s),b'JSON')+s+blob)
def validate():
    from inspect_ref import read,components
    import palette as P
    def inspect(path,final=False):
        js,access=read(path)
        items={}
        for node in js['nodes']:
            assert set(node)=={'name','mesh'}
            mesh=js['meshes'][node['mesh']]
            pr,=mesh['primitives']
            mat=js['materials'][pr['material']]
            att=pr['attributes']
            t=access(pr['indices']).reshape(-1,3)
            v=access(att['POSITION'])
            if final:
                assert set(att)=={'POSITION','NORMAL','TEXCOORD_0'}
                assert np.isfinite(v).all()
                norm=access(att['NORMAL'])
                assert np.allclose(np.linalg.norm(norm,axis=1),1,atol=.002)
                st=access(att['TEXCOORD_0']); assert st.min()>0 and st.max()<1
                assert not pr.get('targets') and 'KHR_draco_mesh_compression' not in js.get('extensionsUsed',[])
                assert mat['pbrMetallicRoughness']=={'baseColorTexture':{'index':0}}
                assert 'KHR_materials_unlit' in mat['extensions']
            shells=components(v,t)
            items[node['name']]=(mesh['name'],mat['name'],np.array([v.min(0),v.max(0)]),len(t),len(shells),v)
        if final:
            assert not any(k in js for k in ['cameras','animations','skins'])
            assert len(js['materials'])==len(js['meshes'])==2
            assert len(js['textures'])==len(js['images'])==1
            im=js['images'][0]
            assert im['mimeType']=='image/jpeg'
            raw=Path(path).read_bytes()
            buf=js['bufferViews'][im['bufferView']]
            start=28+struct.unpack_from('<I',raw,12)[0]+buf.get('byteOffset',0)
            pic=raw[start:start+buf['byteLength']]
            assert pic==Path('tmp/Wharf.jpg').read_bytes()
            h,w=struct.unpack_from('>HH',pic,pic.index(b'\xff\xc0')+5)
            assert w==h==2048
            rects=list(P.boxes.values())
            for j,(x,y,u,v) in enumerate(rects):
                assert x>=0 and y>=0 and x+u<=2048 and y+v<=2048
                for a,b,c,d in rects[j+1:]:
                    assert min(x+u,a+c)<=max(x,a) or min(y+v,b+d)<=max(y,b)
        return items
    ref=inspect('refs/hall0.glb');new=inspect('out/hall0.glb',True)
    assert set(ref)==set(new)
    total=sum(row[3] for row in new.values()); shells=sum(row[4] for row in new.values())
    assert total<=20920
    rows=[];boxes=[]
    def fmt(v):return '('+', '.join('%.6f'%i for i in v)+')'
    for k in ref:
        r=ref[k];m=new[k]
        assert r[:2]==m[:2] and abs(r[2]-m[2]).max()<.00001
        rows.append(f'| {k} | {m[0]} | {m[1]} | {r[3]:,} | {m[3]:,} | {m[4]} |')
        boxes.append(f'| {k} | {fmt(m[2][0])} | {fmt(m[2][1])} | {abs(r[2]-m[2]).max()*1000:.4f} |')
    v=new['hard'][5][:,[0,2,1]]*[1,-1,1]
    # Check the deck, inner lip, strike opening, end wall and well landmarks in metres.
    for x,y,z in [(.864,.005,0),(.765,-.010,.043),(.777,-2.99,.055),(.765,-17.99,.043),(.78,-20.4,1.15),(.78,-20.36,.162),(.78,-19.30,-.281),(.76,-17.454,0),(4.6,.005,.005),(4.596,8.995,0)]:
        for side in [1,-1]:
            assert np.any(np.all(np.isclose(v,[side*x,y,z],atol=2e-6),axis=1)),(x,y,z)
    v=new['hard-light'][5];assert new['hard-light'][4]==48
    # Reference and replacement lamp extents for all 48, not just the group.
    for x in [-2.8,2.8]:
        for j in range(24):
            z=.925+.85*j
            for v in [ref['hard-light'][5],new['hard-light'][5]]:
                lamp=v[(abs(v[:,0]-x)<.10)&(abs(v[:,2]-z)<.10)]
                assert np.allclose(lamp.max(0)-lamp.min(0),[.1,.1,.1],atol=.00001)
    nl=chr(10)
    notes=f"""# hall0

{total:,} triangles of 20,920. Both materials use the same embedded 2048 × 2048 JPEG in Base Color. The atlas has 10 px between packed regions. Repeated parts reuse their UVs.

## Export compared with refs/hall0.glb

The script read both GLBs. Object, mesh and material names and assignments match. The {shells} loose shells below are connected components after joining identical positions per mesh to ignore UV and normal splits.

| Object | Mesh | Material | Old triangles | New triangles | New shells |
|---|---|---|---:|---:|---:|
{nl.join(rows)}

The bounds below are in metres in glTF XYZ, with Y up. Both files have identity node transforms and origins at (0, 0, 0). The approach is at negative Z and the pins at positive Z.

| Object | Minimum in both files | Maximum in both files | Largest change in mm |
|---|---|---|---:|
{nl.join(boxes)}

Checks passed for deck height, lane lip and pit landmarks, all 48 lamp bounds, UVs and normals. The GLB has no vertex colours, cameras, lights, skins, morphs, animation or Draco. The centre is left open for the separate lane as in the reference.

## Art review

The finger holes are painted and look shallow at grazing angles. The approach boards soften in extreme close-ups. I kept the floor open underneath since the player sees it from above.

Rebuild with `node blender.mjs make.py`. The built-in image tool supplied the concept and oak grain. Their prompts are in `concept.txt`.
"""
    Path('out/notes.md').write_text(notes)
    print(notes)
