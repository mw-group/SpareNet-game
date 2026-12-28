"""GLB geometry from Blender and lossless transfer of the original sampled action data."""
import bpy, json, struct, numpy as np, pose,copy
def export(arm,obs,path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in [arm]+obs:
        o.hide_render=False;o.select_set(True)
    bpy.context.view_layer.objects.active=arm
    arm.data.pose_position='POSE'
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=path('tmp/bind.glb'),export_format='GLB',use_selection=True,export_yup=True,export_normals=True,export_texcoords=True,export_force_sampling=True,export_animations=True,export_animation_mode='ACTIONS',export_image_format='JPEG',export_jpeg_quality=98,export_skins=True,export_influence_nb=4)
    arm.data.pose_position='REST'
    g,gb=pose.readfile(path('tmp/bind.glb'));r,rb=pose.readfile(path('refs/kid.glb'))
    print([m['name'] for m in g['meshes']],[a['name'] for a in g['animations']],g['images'],g['materials'])
    assert {m['name'] for m in g['meshes']}=={m['name'] for m in r['meshes']}
    assert {a['name'] for a in g['animations']}=={a['name'] for a in r['animations']}
    assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    # Repack; Blender's importer/exporter rounds frame origins, quaternions and scales.
    # Retain the reference bind matrices, hierarchy, timestamps and sampled values bit-for-bit.
    out={k:copy.deepcopy(r[k]) for k in ('scene','scenes','nodes','skins','animations','materials')}
    out.update(asset=g['asset'],meshes=[],accessors=[],bufferViews=[],textures=[{'source':0,'sampler':0}],samplers=[{'magFilter':9729,'minFilter':9987}])
    blob=bytearray()
    def view(data,target=None):
        blob.extend(bytes((-len(blob))%4))
        v={'buffer':0,'byteOffset':len(blob),'byteLength':len(data)}
        if target:v['target']=target
        blob.extend(data);out['bufferViews'].append(v)
        return len(out['bufferViews'])-1
    def add(a,d,target=None):
        m=copy.deepcopy(a)
        m.pop('byteOffset',None)
        m['bufferView']=view(d.tobytes(),target)
        out['accessors'].append(m)
        return len(out['accessors'])-1
    def joints(d):
        return [d['nodes'][i]['name'] for i in d['skins'][0]['joints']]
    jmap=np.array([joints(r).index(name) for name in joints(g)])
    for m in r['meshes']:
        geom=next(o for o in g['meshes'] if o['name']==m['name'])
        assert len(geom['primitives'])==1
        p=geom['primitives'][0]
        attributes={}
        for key,i in p['attributes'].items():
            assert key in ('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0')
            a=g['accessors'][i]
            d=pose.acc(g,gb,i)
            if key=='JOINTS_0':d=jmap[d].astype(d.dtype)
            attributes[key]=add(a,d,34962)
        i=p['indices']
        out['meshes'].append({'name':m['name'],'primitives':[{'attributes':attributes,'indices':add(g['accessors'][i],pose.acc(g,gb,i),34963),'material':m['primitives'][0]['material']}]})
    seen={}
    def original(i):
        if i not in seen:seen[i]=add(r['accessors'][i],pose.acc(r,rb,i))
        return seen[i]
    out['skins'][0]['inverseBindMatrices']=original(r['skins'][0]['inverseBindMatrices'])
    for a in out['animations']:
        for s in a['samplers']:
            for k in ('input','output'):s[k]=original(s[k])
    # Blender's glTF add-on can silently use JPEG 75. Set the encoder explicitly.
    S=bpy.context.scene
    settings=S.render.image_settings
    settings.file_format='JPEG';settings.quality=98;settings.color_mode='RGB'
    bpy.data.images.load(path('tmp/paint.png')).save_render(path('tmp/high.jpg'),scene=S)
    jpeg=open(path('tmp/high.jpg'),'rb').read()
    settings.file_format='PNG';settings.color_mode='RGBA'
    out['images']=[{'name':'Tidelight','mimeType':'image/jpeg','bufferView':view(jpeg)}]
    for m in out['materials']:m['pbrMetallicRoughness']['baseColorTexture']={'index':0}
    blob.extend(bytes((-len(blob))%4));out['buffers']=[{'byteLength':len(blob)}]
    txt=json.dumps(out,separators=(',',':')).encode()
    txt+=b' '*((-len(txt))%4)
    with open(path('out/lh-tidelight.glb'),'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(txt)+len(blob),len(txt),b'JSON')+txt+struct.pack('<I4s',len(blob),b'BIN\x00')+blob)
