import numpy as np,struct,json
def readglb(path):
    data=open(path,'rb').read()
    j=struct.unpack_from('<I',data,12)[0]
    return json.loads(data[20:j+20]),data[28+j:]
def access(g,b,i):
    a=g['accessors'][i]
    v=g['bufferViews'][a['bufferView']]
    d={5126:'f',5121:'B',5123:'H',5125:'I'}[a['componentType']]
    return np.frombuffer(b,d,count=a['count']*{'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']],offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
def deliver(body,path):
    """Encode Blender's actual UV-split mesh; retain the original baked channels
    and inverse binds verbatim. Avoid a second lossy NLA and coordinate conversion."""
    g,old=readglb('refs/greens3.glb')
    boneids={g['nodes'][i]['name']:j for j,i in enumerate(g['skins'][0]['joints'])}
    m=body.data
    m.calc_loop_triangles()
    uv=m.uv_layers.active.data
    pts=[];ns=[];idx=[];tex=[];joints=[];wts=[];lookup={}
    for tri in m.loop_triangles:
        for k in tri.loops:
            v=m.loops[k].vertex_index
            ver=m.vertices[v]
            u,t=uv[k].uv
            if (v,u,t) not in lookup:
                lookup[v,u,t]=len(pts)
                x,y,z=ver.co
                pts.append((x,z,-y))
                x,y,z=ver.normal.normalized()
                ns.append((x,z,-y))
                tex.append((u,1-t))
                weights=sorted([(a.weight,boneids[body.vertex_groups[a.group].name]) for a in ver.groups],reverse=True)
                assert len(weights)<=4 and abs(sum(a for a,b in weights)-1)<.00001
                f,j=zip(*(weights+[(0,0)]*(4-len(weights))))
                joints.append(j);wts.append(f)
            idx.append(lookup[v,u,t])
    buf=bytearray()
    def block(data,target=None):
        while len(buf)%4:buf.append(0)
        bv=dict(buffer=0,byteOffset=len(buf),byteLength=len(data))
        if target:bv['target']=target
        g['bufferViews'].append(bv)
        buf.extend(data)
        return len(g['bufferViews'])-1
    def attr(i,items,ct,fmt):
        a=np.asarray(items,{5126:'<f4',5121:'u1',5123:'<u2'}[ct])
        view=block(a.tobytes(),34963 if i==5 else 34962)
        info=dict(bufferView=view,componentType=ct,count=len(a),type=fmt)
        if not i:
            info.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        g['accessors'][i]=info
    views=g['bufferViews']
    g['bufferViews']=[]
    attr(0,pts,5126,'VEC3');attr(1,ns,5126,'VEC3');attr(2,tex,5126,'VEC2')
    attr(3,joints,5121,'VEC4');attr(4,wts,5126,'VEC4');attr(5,idx,5123,'SCALAR')
    for bv in views[6:]:
        start=bv.get('byteOffset',0)
        block(old[start:start+bv['byteLength']])
    attrs=g['meshes'][0]['primitives'][0]['attributes']
    attrs['TEXCOORD_0']=attrs.pop('COLOR_0')
    g['materials'][0]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
    g['materials'][0]['doubleSided']=False
    jpeg=open('tmp/wax.jpg','rb').read()
    g['images']=[dict(bufferView=block(jpeg),mimeType='image/jpeg',name='wax')]
    g['textures']=[dict(source=0)]
    g['buffers'][0]['byteLength']=len(buf)
    while len(buf)%4:buf.append(0)
    s=json.dumps(g,separators=(',',':')).encode()
    s+=b' '*((-len(s))%4)
    with open(path,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(buf)+len(s),len(s),b'JSON'))
        f.write(s);f.write(struct.pack('<I4s',len(buf),b'BIN\0'));f.write(buf)
    print('glb',len(idx)//3,'triangles',len(pts),'vertices after UV split')
