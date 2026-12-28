"""Write the Blender skin with the original sampled transform tracks untouched."""
import bpy,numpy as np,json,struct,math
from collections import Counter
from __main__ import path
target='out/lh-kickabout-flowers3.glb'
original='refs/flowers3.glb'
def read(name):
    b=open(name,'rb').read()
    n=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+n]),b[28+n:]
def view(g,b,i):
    v=g['bufferViews'][i];off=v.get('byteOffset',0)
    return b[off:off+v['byteLength']]
def export(mesh,ob,rig):
    g,b=read(original)
    joint=[g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
    assert set(joint)==set(rig.data.bones.keys())
    # Reference uses one buffer view for each accessor. Rebuild only the primitive streams.
    p=g['meshes'][0]['primitives'][0]
    assert p['attributes']==dict(POSITION=0,NORMAL=1,COLOR_0=2,JOINTS_0=3,WEIGHTS_0=4)
    del p['attributes']['COLOR_0'];p['attributes']['TEXCOORD_0']=2
    groups=[joint.index(v.name) for v in ob.vertex_groups]
    pos=[];norm=[];t=[];j=[];w=[];inds=[];verts={}
    for face in mesh.polygons:
        for li in face.loop_indices:
            v=mesh.vertices[mesh.loops[li].vertex_index]
            uv=tuple(mesh.uv_layers.active.data[li].uv)
            key=v.index,uv
            if key not in verts:
                verts[key]=len(pos)
                x,y,z=v.co;pos.append((x,z,-y))
                x,y,z=v.normal;norm.append((x,z,-y))
                t.append((uv[0],1.-uv[1]))
                influences=sorted([(a.weight,groups[a.group]) for a in v.groups],reverse=True)
                assert 0<len(influences)<=4
                influences+=[(0,0)]*(4-len(influences))
                f,i=zip(*influences);w.append(np.array(f)/sum(f));j.append(i)
            inds.append(verts[key])
    arrays=[np.array(a,dtype=d) for a,d in zip([pos,norm,t,j,w,inds],['<f4','<f4','<f4','u1','<f4','<u2'])]
    for i,arr in enumerate(arrays):
        a=g['accessors'][i];assert a['bufferView']==i
        a['count']=len(arr)
        if i==0:a.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
        if i==2:a['type']='VEC2'
    out=bytearray()
    for i,v in enumerate(g['bufferViews']):
        buf=arrays[i].tobytes() if i<len(arrays) else view(g,b,i)
        v.update(byteOffset=len(out),byteLength=len(buf))
        out.extend(buf);out.extend(b'\0'*(-len(out)%4))
    im=open('tmp/wax.jpg','rb').read()
    g['images']=[dict(mimeType='image/jpeg',bufferView=len(g['bufferViews']),name='wax')]
    g['bufferViews'].append(dict(buffer=0,byteOffset=len(out),byteLength=len(im)))
    out.extend(im);out.extend(b'\0'*(-len(out)%4))
    g['buffers']=[dict(byteLength=len(out))]
    g['textures']=[dict(source=0,sampler=0)]
    g['samplers']=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)]
    mat=g['materials'][0]
    mat['pbrMetallicRoughness']['baseColorTexture']=dict(index=0)
    mat['doubleSided']=False
    mat['extensions']={'KHR_materials_unlit':{}}
    g['extensionsUsed']=['KHR_materials_unlit']
    g['asset']['generator']='Blender 5.1 / Market bakery'
    js=json.dumps(g,separators=(',',':')).encode('utf8');js+=b' '*(-len(js)%4)
    with open(target,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(out),len(js),b'JSON'))
        f.write(js);f.write(struct.pack('<I4s',len(out),b'BIN\0'));f.write(out)
