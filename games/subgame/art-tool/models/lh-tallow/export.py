# Preserve sampled tracks, local transforms, bind matrices, and skin joint order bit for bit.
# Only geometry accessor slots and the base colour are replaced.
source='refs/walker0.glb'
target='out/lh-tallow.glb'
doc,orig=readglb(source)
binary=bytearray()
def view(payload,target=None):
    binary.extend(b'\0'*(-len(binary)%4))
    record=dict(buffer=0,byteOffset=len(binary),byteLength=len(payload))
    if target:record['target']=target
    binary.extend(payload)
    return record
for n,item in enumerate(doc['bufferViews']):
    if n>=13 or n==6:
        off=item.get('byteOffset',0)
        doc['bufferViews'][n]=view(orig[off:off+item['byteLength']])
def attribute(n,rows,dtype,ty,tar=34962,bounds=False):
    a=np.asarray(rows,dtype=dtype)
    record=dict(bufferView=n,componentType={'<f4':5126,'<u2':5123,'u1':5121}[dtype],count=len(rows),type=ty)
    if bounds:record.update(min=a.min(0).tolist(),max=a.max(0).tolist())
    doc['accessors'][n]=record
    doc['bufferViews'][n]=view(a.tobytes(),tar)
jointnums={doc['nodes'][idx]['name']:k for k,idx in enumerate(doc['skins'][0]['joints'])}
def yup(v):return [v[0],v[2],-v[1]]
for k,ob in enumerate(models):
    mat=doc['materials'][k]
    mat.pop('emissiveFactor',None)
    mat['pbrMetallicRoughness']['baseColorTexture']={'index':0}
    prim=doc['meshes'][k]['primitives'][0]
    prim['attributes']['TEXCOORD_0']=prim['attributes'].pop('COLOR_0')
    verts=[];normals=[];uvs=[];joints=[];weights=[];indices=[]
    split={}
    data=ob.data
    for p in data.polygons:
        for l in p.loop_indices:
            u,vv=data.uv_layers[0].data[l].uv
            index=data.loops[l].vertex_index
            id0=(index,u,vv)
            if id0 not in split:
                split[id0]=len(verts)
                vt=data.vertices[index]
                verts.append(yup(vt.co))
                normals.append(yup(vt.normal))
                uvs.append([u,1-vv])
                js=[(jointnums[ob.vertex_groups[a.group].name],a.weight) for a in vt.groups]
                assert len(js)<=4 and abs(sum(i[1] for i in js)-1)<.00001
                js=sorted(js,key=lambda a:-a[1])+[(0,0)]*(4-len(js))
                joints.append([i[0] for i in js]);weights.append([i[1] for i in js])
            indices.append(split[id0])
    off=k*7
    attribute(off,verts,'<f4','VEC3',bounds=True)
    attribute(off+1,normals,'<f4','VEC3')
    attribute(off+2,uvs,'<f4','VEC2')
    attribute(off+3,joints,'u1','VEC4')
    attribute(off+4,weights,'<f4','VEC4')
    attribute(off+5,indices,'<u2','SCALAR',34963)
doc['images']=[dict(bufferView=len(doc['bufferViews']),mimeType='image/jpeg',name='Tallow')]
doc['bufferViews'].append(view(open('atlas.jpg','rb').read()))
doc['textures']=[dict(source=0)]
doc['asset']['generator']='Blender 5.1 / Tallow'
doc['buffers']=[dict(byteLength=len(binary))]
js=json.dumps(doc,separators=(',',':')).encode()
js+=b' '*(-len(js)%4)
binary.extend(b'\0'*(-len(binary)%4))
with open(target,'wb') as fh:
    fh.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(binary),len(js),b'JSON')+js+struct.pack('<I4s',len(binary),b'BIN\x00')+binary)
exec(open('check.py').read())
