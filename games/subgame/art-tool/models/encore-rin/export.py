# Export the armature and the single render mesh. Use the encoded JPEG for both primitives.
import json,struct
path=os.path.abspath("out/encore-rin.glb")
for mt in me.materials:
    links=mt.node_tree.links;nodes=mt.node_tree.nodes
    bs=nodes.new("ShaderNodeBsdfPrincipled")
    links.new(next(n for n in nodes if n.type=="TEX_IMAGE").outputs[0],bs.inputs['Base Color'])
    links.new(bs.outputs[0],next(n for n in nodes if n.type=="OUTPUT_MATERIAL").inputs[0])
bpy.context.view_layer.objects.active=rig
obj.select_set(True);rig.select_set(True)
sc.frame_set(0)
bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',use_selection=True,export_yup=True,
  export_texcoords=True,export_normals=True,export_image_format='JPEG',export_jpeg_quality=100,
  export_materials='EXPORT',export_animations=True,export_frame_range=True,export_skins=True,
  export_animation_mode='ACTIONS',export_force_sampling=True,export_morph=False,export_cameras=False,export_lights=False)
for mt in me.materials:
    nt=mt.node_tree
    nt.links.new(next(n for n in nt.nodes if n.type=='EMISSION').outputs[0],next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
data=open(path,'rb').read()
ln=struct.unpack_from('<I',data,12)[0];gl=json.loads(data[20:20+ln]);binbuf=data[28+ln:]
assert len(gl['animations'])==len(gl['meshes'])==len(gl['images'])==len(gl['skins'])==1
gl['animations'][0]['name']='idle';gl['meshes'][0]['name']='body'
assert {m['name'] for m in gl['materials']}=={'body','light_shine'}
assert len(set(t['source'] for t in gl['textures']))==1
gl['textures']=gl['textures'][:1]
for m in gl['materials']:
    m['pbrMetallicRoughness']['baseColorTexture']['index']=0
    assert 'baseColorTexture' in m['pbrMetallicRoughness']
    m['extensions']={'KHR_materials_unlit':{}}
    m.pop('doubleSided',None)
gl['extensionsUsed']=list(set(gl.get('extensionsUsed',[]))|{'KHR_materials_unlit'})
assert gl['images'][0]['mimeType']=='image/jpeg'
js=json.dumps(gl,separators=(',',':')).encode()
js+=b' '*(-len(js)%4)
with open(path,'wb') as f:
    f.write(struct.pack('<4s4I',b'glTF',2,len(js)+len(binbuf)+28,len(js),0x4e4f534a));f.write(js)
    f.write(struct.pack('<II',len(binbuf),0x004e4942));f.write(binbuf)
print('glb:',os.stat(path).st_size,'bytes',len(gl['skins'][0]['joints']),'joints')
