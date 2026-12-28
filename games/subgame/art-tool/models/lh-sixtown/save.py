"""Blender exports actions and skinned primitives. Restore exact source sample
values, preserving STEP interpolation, source time origin and inverse binds.
Only the new mesh buffers and referenced source animation buffers are packed.
"""
import bpy, os, struct, json, copy
from gdata import read,get
import numpy as np
def export(s,arm):
    arm.data.pose_position='POSE'
    bpy.context.view_layer.update()
    glb=os.path.abspath("tmp/author.glb")
    bpy.ops.export_scene.gltf(filepath=glb,export_format='GLB',export_image_format='JPEG',export_jpeg_quality=98,export_yup=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_all_influences=False)
    arm.data.pose_position='REST'
    bpy.context.view_layer.update()
    src,sdata=read('refs/man.glb')
    model,mdata=read(glb)
    print('exported actions',[a['name'] for a in model['animations']])
    assert sorted(a['name'] for a in src['animations'])==sorted(a['name'] for a in model['animations'])
    g={k:copy.deepcopy(v) for k,v in src.items() if k in ('scene','scenes','nodes','skins','animations')}
    g.update(asset=dict(version="2.0",generator="Blender 5.1 | Six Town / Postal"),accessors=[],bufferViews=[])
    payload=bytearray()
    def add(data,other={}):
        payload.extend(b'\0'*(-len(payload)%4))
        idx=len(g['bufferViews'])
        g['bufferViews'].append(dict(other,buffer=0,byteLength=len(data),byteOffset=len(payload)))
        payload.extend(data)
        return idx
    remap={}
    def accessor(j,d,i):
        if (id(j),i) in remap:return remap[id(j),i]
        a=j['accessors'][i].copy()
        v=j['bufferViews'][a['bufferView']]
        start=v.get('byteOffset',0)
        a['bufferView']=add(d[start:start+v['byteLength']],v)
        g['accessors'].append(a)
        remap[id(j),i]=len(g['accessors'])-1
        return len(g['accessors'])-1
    jointnames=lambda file:[file['nodes'][i]['name'] for i in file['skins'][0]['joints']]
    mj=jointnames(model);sj=jointnames(src)
    print('joint orders',mj,sj)
    assert sorted(mj)==sorted(sj)
    g['skins'][0]['inverseBindMatrices']=accessor(src,sdata,src['skins'][0]['inverseBindMatrices'])
    for act in g['animations']:
        for sampler in act['samplers']:
            for key in ('input','output'):sampler[key]=accessor(src,sdata,sampler[key])
    g['meshes']=[]
    for old in src['meshes']:
        mesh=next(m for m in model['meshes'] if m['name']==old['name'])
        m=copy.deepcopy(mesh)
        g['meshes'].append(m)
        for p in m['primitives']:
            p['material']=0
            p['indices']=accessor(model,mdata,p['indices'])
            attrs=p['attributes']
            assert set(attrs)==set(['POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0']),attrs
            for key,i in list(attrs.items()):
                if key=='JOINTS_0' and mj!=sj:
                    j=get(model,mdata,i)
                    data=np.asarray([sj.index(n) for n in mj],dtype=j.dtype)[j].tobytes()
                    attrs[key]=len(g['accessors'])
                    g['accessors'].append(dict(model['accessors'][i],bufferView=add(data,dict(target=34962)),byteOffset=0))
                else:attrs[key]=accessor(model,mdata,i)
    g['images']=[dict(name='Postal',bufferView=add(open('tmp/postal.jpg','rb').read()),mimeType='image/jpeg')]
    g['textures']=[dict(source=0)]
    g['materials']=src['materials']
    g['materials'][0]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
    payload.extend(b'\0'*(-len(payload)%4))
    g['buffers']=[{'byteLength':len(payload)}]
    js=json.dumps(g,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with open('out/lh-sixtown.glb','wb') as fh:
        fh.write(struct.pack('<4sIIII',b'glTF',2,28+len(js)+len(payload),len(js),0x4E4F534A))
        fh.write(js);fh.write(struct.pack('<II',len(payload),0x004E4942));fh.write(payload)
