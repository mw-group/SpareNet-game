"""Encode Blender's evaluated triangles, corner normals and UVs in glTF 2.0.
Reuse the original JPEG bytes for every container, including the lamp shade.
"""
from collections import Counter
import hashlib
jpeg=Path('tmp/hotel.jpg').read_bytes()
def yup(p):return [p[0],p[2],-p[1]]
def encode(key,objs):
    buff=bytearray()
    doc={
      'asset':{'version':'2.0','generator':'Hotel Edelweiss / Blender '+bpy.app.version_string},
      'scene':0,'scenes':[{'nodes':list(range(len(objs)))}],
      'nodes':[],'meshes':[],'materials':[],
      'textures':[{'source':0}],
      'images':[{'name':'Edelweiss','bufferView':0,'mimeType':'image/jpeg'}],
      'extensionsUsed':['KHR_materials_unlit'],
      'accessors':[],'bufferViews':[]}
    def view(payload,target=None):
        v={'buffer':0,'byteOffset':len(buff),'byteLength':len(payload)}
        if target:v['target']=target
        doc['bufferViews'].append(v)
        buff.extend(payload);buff.extend(bytes(-len(buff)%4))
        return len(doc['bufferViews'])-1
    view(jpeg)
    def array(values,dim=3,bounds=False):
        buf=np.asarray(values,dtype='<f4' if dim>1 else '<u2')
        acc={'bufferView':view(buf.tobytes(),34962 if dim>1 else 34963),
             'type':{3:'VEC3',2:'VEC2',1:'SCALAR'}[dim],'count':len(buf),
             'componentType':5126 if dim>1 else 5123}
        if bounds:acc.update(min=buf.min(axis=0).tolist(),max=buf.max(axis=0).tolist())
        doc['accessors'].append(acc)
        return len(doc['accessors'])-1
    for i,ob in enumerate(objs):
        data=ob.data
        mat=int(ob['warm'])
        if mat==len(doc['materials']):
            doc['materials'].append({'name':'Edelweiss'+('_shine' if mat else ''),'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0},'extensions':{'KHR_materials_unlit':{}}})
        n={'name':ob.name,'mesh':i}
        if ob.location.length>0:n['translation']=yup(ob.location)
        doc['nodes'].append(n)
        pos=[];nor=[];uv=[];idx=[];seen={}
        tex=data.uv_layers.active.data
        for tri in data.loop_triangles:
            for k in tri.loops:
                v=data.loops[k].vertex_index
                xyz=yup(data.vertices[v].co)
                direction=yup(data.corner_normals[k].vector)
                assert Vector(direction).length>.99,(ob.name,k)
                u,w=tex[k].uv[:]
                code=(v,*direction,u,w)
                if code not in seen:
                    seen[code]=len(pos);pos.append(xyz);nor.append(direction);uv.append((u,1-w))
                idx.append(seen[code])
        primitive={'attributes':{'POSITION':array(pos,3,True),'NORMAL':array(nor),'TEXCOORD_0':array(uv,2)},'indices':array(idx,1),'material':mat}
        doc['meshes'].append({'name':ob.name,'primitives':[primitive]})
    doc['buffers']=[{'byteLength':len(buff)}]
    meta=json.dumps(doc,separators=(',',':'),allow_nan=False).encode()
    meta+=b' '*(-len(meta)%4)
    raw=struct.pack('<4sIII4s',b'glTF',2,28+len(meta)+len(buff),len(meta),b'JSON')+meta+struct.pack('<I4s',len(buff),b'BIN\0')+buff
    path=Path('out/np-'+key+'.glb')
    path.write_bytes(raw)
    return path
def verify(path,key):
    raw=path.read_bytes()
    magic,ver,total,n,chunk=struct.unpack_from('<4sIII4s',raw)
    assert total==len(raw) and magic==b'glTF' and chunk==b'JSON' and ver==2
    tree=json.loads(raw[20:20+n]);buf=raw[n+28:]
    assert len(buf)==tree['buffers'][0]['byteLength']
    def view(v):
        info=tree['bufferViews'][v];o=info['byteOffset']
        return buf[o:o+info['byteLength']]
    def get(i):
        a=tree['accessors'][i]
        return np.frombuffer(view(a['bufferView']),dtype='<f4' if a['componentType']==5126 else '<u2').reshape(a['count'],-1)
    assert len(tree['images'])==1 and view(tree['images'][0]['bufferView'])==jpeg
    points=[];tris=0;shells=0
    for i,node in enumerate(tree['nodes']):
        me=tree['meshes'][node['mesh']];pr=me['primitives'][0]
        assert node['name']==me['name']
        attr=pr['attributes']
        xyz=get(attr['POSITION'])+node.get('translation',[0,0,0])
        uv=get(attr['TEXCOORD_0'])
        assert np.allclose(np.linalg.norm(get(attr['NORMAL']),axis=1),1,atol=1e-4)
        assert uv.min()>=0 and uv.max()<=1
        faces=get(pr['indices']).reshape(-1,3)
        tris+=len(faces)
        points.extend(xyz)
        weld,ids=np.unique(xyz,axis=0,return_inverse=True)
        welded=ids.flatten()[faces]
        edge=Counter((i,j) for a,b,c in welded for i,j in [(a,b),(b,c),(c,a)])
        assert all(c==1 and edge[b,a]==1 for (a,b),c in edge.items()),key
        adj=[set() for _ in weld]
        for a,b in edge:adj[a].add(b)
        unseen=set(range(len(weld)))
        while unseen:
            shells+=1;stack=[unseen.pop()]
            while stack:
                q=adj[stack.pop()]&unseen;unseen-=q;stack.extend(q)
    lim,*sizes=specs[key]
    dims=np.ptp(points,axis=0)[[0,2,1]]
    assert np.max(np.abs(dims/np.array(sizes)-1))<.03
    assert tris<=lim and shells==sum(obj['shells'] for obj in models[key])
    print('Validated',key,tris,shells,dims)
    return '| np-'+key+' | '+str(tris)+' / '+str(lim)+' | '+str(shells)+' | '+' × '.join('%.3f'%x for x in dims)+' |'
notes=['# Dining room and lift','','One 1024 × 1024 JPEG, quality 99, embedded byte-for-byte in every file. Reused swatches have 12 pixels between their sampling bounds. Shells are counted after welding UV and normal splits. Dimensions are width × depth × height in metres.','','| File | Triangles / limit | Shells | Size |','|---|---:|---:|---|']
for key in specs:
    notes.append(verify(encode(key,models[key]),key))
notes.extend(['','The gate scales from its lower left edge. The glazed leaf pivots on the left. The open piano lid rotates around local X. The entrance bolt slides along X. Only the lift shade uses `Edelweiss_shine`.','','The painted keys and fork slots look flat at grazing angles. The goblet is opaque, and the towel stacks rely on painted folds. The chair and stool retain a few angular curves up close.','','Rebuild with `node blender.mjs make.py`. The sheet uses unlit orthographic views scaled separately for readability.'])
Path('out/notes.md').write_text('\n'.join(notes)+'\n')
print('Atlas SHA-256',hashlib.sha256(jpeg).hexdigest())
