"""Serialize the triangulated Blender surfaces. The same raw JPEG gets embedded in each BIN."""
import struct,json,hashlib
def serialise(M,folder):
    jpg=Path('tmp/winter.jpg').read_bytes()
    binbuf=bytearray()
    meshes=[];views=[];access=[];nodes=[];mats=[]
    def add(raw,target=0):
        while len(binbuf)%4:binbuf.append(0)
        views.append(dict(buffer=0,byteOffset=len(binbuf),byteLength=len(raw)))
        if target:views[-1]['target']=target
        binbuf.extend(raw)
        return len(views)-1
    def attribute(seq,length):
        index=length==1
        a=np.array(seq,dtype='<u2' if index else '<f4')
        attr=dict(bufferView=add(a.tobytes(),34963 if index else 34962),componentType=5123 if index else 5126,count=len(a),type=['','SCALAR','VEC2','VEC3'][length])
        if length==3:
            attr.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        access.append(attr)
        return len(access)-1
    def yup(v):return (v.x,v.z,-v.y)
    for m in M.objs:
        mat=m.materials[0].name
        title=mat if mat=='team' else M.name if not nodes else mat.removesuffix('_shine')
        verts=[];normals=[];tex=[];ind=[];shared={}
        for tri in m.loop_triangles:
            for i in tri.loops:
                vi=m.loops[i].vertex_index
                uv=m.uv_layers.active.data[i].uv
                key=(vi,*uv)
                if key not in shared:
                    shared[key]=len(shared)
                    verts.append(yup(m.vertices[vi].co))
                    normals.append(yup(m.vertices[vi].normal))
                    tex.append((uv.x,1-uv.y))
                ind.append(shared[key])
        prim=dict(attributes=dict(POSITION=attribute(verts,3),NORMAL=attribute(normals,3),TEXCOORD_0=attribute(tex,2)),indices=attribute(ind,1),material=len(mats),mode=4)
        mats.append(dict(name=mat,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0),extensions={'KHR_materials_unlit':{}}))
        nodes.append(dict(mesh=len(meshes),name=title))
        meshes.append(dict(name=title,primitives=[prim]))
    image=add(jpg)
    gltf=dict(asset=dict(version='2.0',generator='Blender 5.1 / Hearthside'),extensionsUsed=['KHR_materials_unlit'],scene=0,scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=meshes,materials=mats,textures=[dict(sampler=0,source=0)],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],images=[dict(name='Hearthside',mimeType='image/jpeg',bufferView=image)],buffers=[dict(byteLength=len(binbuf))],bufferViews=views,accessors=access)
    js=json.dumps(gltf,separators=(',',':')).encode()
    js+=b' '*((-len(js))%4);binbuf.extend(bytes((-len(binbuf))%4))
    (folder/(M.name+'.glb')).write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(binbuf),len(js),b'JSON')+js+struct.pack('<I4s',len(binbuf),b'BIN\x00')+binbuf)
if not any(t in args for t in ['draft','reuse','noexport']):
    for M in assets.values():serialise(M,out)
    log('exported unlit GLBs')
    import verify
    counts=verify.verify(out)
    sizes=['2.799 m high','3.008 m high, 2.991 m opening at ground level','2.403 m high','1.600 m wide','0.989 m wide','1.201 m long including rope','5.000 m between ties at 2.600 m']
    notes=['# Hearthside','',
           'All seven GLBs embed the same 1024 × 1024 JPEG at quality 98. Atlas patches have 10 px of separation. Repeated parts reuse the same UVs.','',
           '| Model | Triangles | Limit | Shells | Size above snow |',
           '| --- | ---: | ---: | ---: | --- |']
    for (name,M),size in zip(assets.items(),sizes):
        n,shells=counts[name]
        notes.append(f'| {name} | {n} | {M.lim} | {shells} | {size} |')
    notes+=['','Shells are counted per mesh after joining UV seams. Set snow level at Y = 0 in the GLBs. Grounded pieces extend 10 cm below it. The arch banner clears 1.59 m at the centre. The bunting rope extends 2.3 cm past each tie.',
        '', 'The flag, arch and bunting each have a separate near-white `team` mesh and material. `amber_shine` covers the lantern head. `ember_shine` covers the logs and coals. Flames belong to the game effect.',
        '', '## What I would refine', '',
        'The wreath and rolled ski tips look faceted up close. The bench fringe and fir needles lose depth when seen edge-on. The sheet adds contact shadows on the paper only.','']
    (out/'notes.md').write_text('\n'.join(notes))
