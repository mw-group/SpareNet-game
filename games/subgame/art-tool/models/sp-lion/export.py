# Keep the source's 30 Hz sample streams and inverse bind data byte-exact.
# The two new Blender meshes replace the two draw calls on the common rig.
def read_glb(file):
    b=Path(file).read_bytes()
    magic,version,size,n,typ=struct.unpack_from('<4s4I',b)
    assert (magic,version,size)==(b'glTF',2,len(b))
    j=json.loads(b[20:20+n])
    return j,b[28+n:]
def chunk(typ,d,pad):
    d=d+pad*(-len(d)%4)
    return struct.pack('<I',len(d))+typ+d
def part(doc,bin,index):
    bv=doc['bufferViews'][index]
    return bin[bv['byteOffset']:bv['byteOffset']+bv['byteLength']]
def stream(doc,bin,index):
    ac=doc['accessors'][index]
    return part(doc,bin,ac['bufferView'])
ref='refs/sp-moves.glb'
out='out/sp-lion.glb'
doc,oldbin=read_glb(ref)
binary=bytearray()
skin=doc['skins'][0]
jointnames=[doc['nodes'][i]['name'] for i in skin['joints']]
doc['asset']['generator']='Blender 5.1 / Sunruff'
doc['materials']=[dict(name=n,pbrMetallicRoughness={'baseColorTexture':{'index':0},'metallicFactor':0},extensions={'KHR_materials_unlit':{}}) for n in ['body','team']]
doc['images'][0].update(name='Sunruff',mimeType='image/jpeg')
data={doc['images'][0]['bufferView']:Path('tmp/coat.jpg').read_bytes()}
def put(index,a):
    ac=doc['accessors'][index]
    ac['count']=len(a)
    if 'min' in ac:ac.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
    typ={5123:'<u2',5126:'<f4',5121:'u1'}[ac['componentType']]
    data[ac['bufferView']]=np.ascontiguousarray(a,dtype=typ).tobytes()
def axis(p):return [p[0],p[2],-p[1]]
def shell_count(faces):
    borders=collections.defaultdict(set)
    for a,b,c in faces:
        borders[a].update([b,c]);borders[b].update([a,c]);borders[c].update([a,b])
    n=0
    while borders:
        stack=[next(iter(borders))];n+=1
        while stack:stack.extend(borders.pop(stack.pop(),()))
    return n
shells=[]
for j,o in enumerate(objs):
    me=o.data
    g=doc['meshes'][j];g['name']=o.name
    prim=g['primitives'][0];att=prim['attributes']
    rows={};faces=[];pos=[];norm=[];weights=[];joints=[];uv=[]
    for l in me.loops:
        i=l.vertex_index
        st=me.uv_layers.active.data[l.index].uv
        key=(i,round(st.x,7),round(st.y,7))
        if key not in rows:
            rows[key]=len(pos)
            pos.append(axis(me.vertices[i].co));norm.append(axis(N[idx[j][i]]))
            uv.append([st.x,1-st.y])
            influences=[(jointnames.index(o.vertex_groups[a.group].name),a.weight) for a in me.vertices[i].groups]
            influences.sort(key=lambda it:-it[1])
            assert 1<=len(influences)<=4
            influences+=[(0,0.)]*(4-len(influences))
            ji,w=zip(*influences)
            joints.append(ji);weights.append(w)
        faces.append(rows[key])
    for k,a in zip(('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'),(pos,norm,uv,joints,weights)):put(att[k],np.array(a))
    put(prim['indices'],np.array(faces))
    shells.append(shell_count(F[G==j]))
    print('Mesh',o.name,len(pos),len(faces)//3,'shells',shells[-1],np.min(pos,axis=0),np.max(pos,axis=0))
for i,bv in enumerate(doc['bufferViews']):
    d=data.get(i,part(doc,oldbin,i))
    bv.update(byteLength=len(d),byteOffset=len(binary))
    binary.extend(d);binary.extend(bytes(-len(binary)%4))
doc['buffers'][0]['byteLength']=len(binary)
parts=chunk(b'JSON',json.dumps(doc,separators=(',',':')).encode(),b' ')+chunk(b'BIN\x00',binary,b'\0')
Path(out).write_bytes(struct.pack('<4sII',b'glTF',2,12+len(parts))+parts)
run('validate')
