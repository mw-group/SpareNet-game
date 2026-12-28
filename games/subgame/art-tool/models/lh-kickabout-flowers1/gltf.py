"""Write Blender's evaluated bind mesh to the existing GLB rig.
The source animations are already sampled at 12 Hz. Preserve them losslessly,
including the static channels and the original one-frame time offset."""
import numpy as np,json,struct,os
ref='refs/flowers1.glb'
path='out/lh-kickabout-flowers1.glb'
def readfile(f):
    data=open(f,'rb').read()
    length=struct.unpack_from('<I',data,12)[0]
    return json.loads(data[20:20+length]),data[28+length:]
def dump(gl,binary):
    binary+=b'\0'*(-len(binary)%4)
    gl['buffers']=[{'byteLength':len(binary)}]
    j=json.dumps(gl,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4)
    with open(path,'wb') as f:
        f.write(struct.pack('<4s3I4s',b'glTF',2,28+len(j)+len(binary),len(j),b'JSON'))
        f.write(j);f.write(struct.pack('<I4s',len(binary),b'BIN\0'));f.write(binary)
def export(body):
    gl,bin0=readfile(ref)
    me=body.data
    bone=[gl['nodes'][i]['name'] for i in gl['skins'][0]['joints']]
    joints=[];weights=[]
    for v in me.vertices:
        w=sorted([(attr.weight,bone.index(body.vertex_groups[attr.group].name)) for attr in v.groups],reverse=True)
        assert len(w)<=4 and abs(1-sum(a for a,b in w))<1e-5
        w+=[(0.,0)]*(4-len(w))
        joints.append([b for a,b in w]);weights.append([a for a,b in w])
    uv=me.uv_layers.active.data
    tid={};vert=[];idx=[]
    for tr in me.loop_triangles:
        for i,l in zip(tr.vertices,tr.loops):
            u,v=uv[l].uv
            key=(i,u,1-v)
            if key not in tid:
                tid[key]=len(vert)
                vert.append(key)
            idx.append(tid[key])
    ids=np.array([k[0] for k in vert])
    def convert(seq):
        return [[v[0],v[2],-v[1]] for v in seq]
    pos=convert([me.vertices[i].co for i in ids])
    normal=convert([me.vertices[i].normal.normalized() for i in ids])
    groups=[pos,normal,[(u,v) for i,u,v in vert],np.array(joints)[ids],np.array(weights)[ids],idx]
    binary=bytearray()
    def view(data,target=None):
        binary.extend(b'\0'*(-len(binary)%4))
        info=dict(buffer=0,byteOffset=len(binary),byteLength=len(data))
        if target:info['target']=target
        binary.extend(data)
        return info
    views=gl['bufferViews']
    # Original mesh occupies accessors/views 0..5
    for i,(data,t,comp,kind) in enumerate(zip(groups,['<f4','<f4','<f4','u1','<f4','<u2'],[5126,5126,5126,5121,5126,5123],['VEC3','VEC3','VEC2','VEC4','VEC4','SCALAR'])):
        array=np.array(data,dtype=t)
        info=dict(bufferView=i,componentType=comp,count=len(data),type=kind)
        if i==0:
            info['min']=array.min(axis=0).tolist();info['max']=array.max(axis=0).tolist()
        gl['accessors'][i]=info
        views[i]=view(array.tobytes(),34963 if i==5 else 34962)
    for v in views[6:]:
        start=v.get('byteOffset',0)
        v.update(view(bin0[start:start+v['byteLength']]))
    attrs=gl['meshes'][0]['primitives'][0]['attributes']
    attrs['TEXCOORD_0']=attrs.pop('COLOR_0')
    gl['materials'][0]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
    gl['textures']=[dict(source=0)]
    gl['images']=[dict(bufferView=len(views),mimeType='image/jpeg',name='Daisy')]
    views.append(view(open('tmp/petal.jpg','rb').read()))
    dump(gl,binary)
