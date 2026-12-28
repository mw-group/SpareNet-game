import bpy,os,json,struct
def save():
 path=os.path.abspath('out/hall1.glb')
 bpy.ops.export_scene.gltf(filepath=path, export_format='GLB',export_yup=True, export_image_format='AUTO', export_normals=True,export_texcoords=True,export_cameras=False,export_lights=False,export_apply=True,export_morph=False,export_animations=False,export_skins=False,export_draco_mesh_compression_enable=False)
 with open(path,'rb') as f:
  d=f.read()
 size=int.from_bytes(d[12:16],'little')
 j=json.loads(d[20:20+size])
 assert all(t==j['textures'][0] for t in j['textures'])
 j['textures']=j['textures'][:1]
 for mat in j['materials']:
  mat['pbrMetallicRoughness']['baseColorTexture']['index']=0
  mat['extensions']={'KHR_materials_unlit':{}}
  mat['pbrMetallicRoughness']['metallicFactor']=0
  mat['pbrMetallicRoughness']['roughnessFactor']=1
 j['extensionsUsed']=['KHR_materials_unlit']
 # Record the room as unlit for ordinary asset viewers as well as the game.
 data=json.dumps(j,ensure_ascii=False,separators=(',',':')).encode()
 data+=b' '*(-len(data)%4)
 buf=d[20+size:]
 with open(path,'wb') as f:
  f.write(struct.pack('<4sIII4s',b'glTF',2,20+len(data)+len(buf),len(data),b'JSON')+data+buf)
