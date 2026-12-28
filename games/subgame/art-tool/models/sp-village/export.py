"""Straight export from Blender loop triangles. Preserve the JPEG verbatim,
without material conversion, scene nodes, animation or implicit transforms."""
def output(m):
    def yup(v):return (v[0],v[2],-v[1])
    buf=bytearray()
    views=[];accessors=[];prims=[];materials=[]
    def push(data,target=None):
        view=dict(buffer=0,byteOffset=len(buf),byteLength=len(data))
        if target:view['target']=target
        buf.extend(data)
        buf.extend(bytes(-len(buf)%4))
        views.append(view)
        return len(views)-1
    def accessor(a,typ,position=False):
        index=typ=='SCALAR'
        ar=np.asarray(a,dtype='<u2' if index else '<f4')
        val=dict(bufferView=push(ar.tobytes(),34963 if index else 34962),componentType=5123 if index else 5126,count=len(ar),type=typ)
        if position:
            val.update(min=ar.min(axis=0).tolist(),max=ar.max(axis=0).tolist())
        accessors.append(val)
        return len(accessors)-1
    # Retain bevel normals, splitting only at UV seams and material boundaries
    normals=[yup(v.normal.normalized()) for v in m.me.vertices]
    for slot in range(max(m.slot)+1):
        mat=dict(name=mats[slot].name,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0.0),
                 extensions={'KHR_materials_unlit':{}})
        materials.append(mat)
        used={};xyz=[];normal=[];uv=[];indices=[]
        for tri in m.me.loop_triangles:
            if m.slot[tri.polygon_index]!=slot:continue
            for ix,loop in zip(tri.vertices,tri.loops):
                u,v=m.tex[loop]
                key=ix,round(u,8),round(v,8)
                if key not in used:
                    used[key]=len(xyz)
                    xyz.append(yup(m.verts[ix]));normal.append(normals[ix]);uv.append((u,1-v))
                indices.append(used[key])
        assert np.allclose(np.linalg.norm(normal,axis=1),1,atol=1.e-5)
        assert 0<np.min(uv) and 1>np.max(uv)
        attrs=dict(POSITION=accessor(xyz,'VEC3',True),NORMAL=accessor(normal,'VEC3'),TEXCOORD_0=accessor(uv,'VEC2'))
        prims.append(dict(attributes=attrs,indices=accessor(indices,'SCALAR'),material=slot))
    img=push(open('fair.jpg','rb').read())
    g=dict(asset=dict(version='2.0',generator='Snowdrop Fair / Blender '+bpy.app.version_string),
           extensionsUsed=['KHR_materials_unlit'],scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name=m.name,mesh=0)],
           meshes=[dict(name=m.name,primitives=prims)],materials=materials,
           textures=[dict(source=0,sampler=0)],samplers=[dict(minFilter=9987,magFilter=9729,wrapS=33071,wrapT=33071)],
           images=[dict(name='Winter dye',mimeType='image/jpeg',bufferView=img)],accessors=accessors,bufferViews=views,buffers=[dict(byteLength=len(buf))])
    raw=json.dumps(g,separators=(',',':')).encode()
    raw+=b' '*(-len(raw)%4)
    with open('out/'+m.name+'.glb','wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,len(raw)+len(buf)+28,len(raw),b'JSON'))
        f.write(raw)
        f.write(struct.pack('<I4s',len(buf),b'BIN\0'));f.write(buf)
for m in models.values():
    output(m)
