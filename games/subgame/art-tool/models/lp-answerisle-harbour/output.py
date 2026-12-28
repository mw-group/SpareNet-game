from pathlib import Path
import bpy,paint,forms,json,struct
import numpy as np
from inspectref import read
root=Path(__file__).resolve().parent
def bake():
    a=paint.make()
    im=bpy.data.images.new('Harbour',1024,1024,alpha=False,is_data=True)
    rgba=np.ones((1024,1024,4),np.float32);rgba[:,:,:3]=a/255.
    im.pixels.foreach_set(rgba.ravel())
    im.update()
    scene=bpy.context.scene
    fmt=scene.render.image_settings
    fmt.file_format='JPEG'
    fmt.quality=99
    fmt.color_mode='RGB'
    scene.view_settings.view_transform='Raw'
    scene.render.dither_intensity=0
    im.save_render(str(root/'tmp/harbour.jpg'),scene=scene)
    bpy.data.images.remove(im)
def build(name,lim):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    im=bpy.data.images.load(str(root/'tmp/harbour.jpg'))
    mats=[]
    for k in ('solid','lit_shine'):
        mat=bpy.data.materials.new(k)
        mat.use_nodes=True
        node=mat.node_tree.nodes.new('ShaderNodeTexImage')
        node.image=im
        bsdf=mat.node_tree.nodes.get('Principled BSDF')
        mat.node_tree.links.new(node.outputs[0],bsdf.inputs['Base Color'])
        mat.use_backface_culling=True
        mats.append(mat)
    forms.start()
    getattr(forms,name)()
    assert forms.count()<=lim
    forms.create(mats)
    print('MAKE',name,forms.count(),lim,flush=True)
    bpy.ops.export_scene.gltf(filepath=str(root/'out'/(name+'.glb')),export_format='GLB',export_image_format='AUTO',export_texcoords=True,export_normals=True,export_apply=True,export_cameras=False,export_lights=False,export_yup=True,export_animations=False,export_draco_mesh_compression_enable=False)
    # Blender creates one identical texture descriptor per material. Keep one
    # descriptor as well as just one JPEG payload on the two-material ferry.
    path=root/'out'/(name+'.glb')
    j,_,binary=read(path)
    if len(j['textures'])>1:
        assert all(item==j['textures'][0] for item in j['textures'])
        j['textures']=j['textures'][:1]
        for mat in j['materials']:mat['pbrMetallicRoughness']['baseColorTexture']['index']=0
        header=json.dumps(j,separators=(',',':')).encode()
        header+=b' '*(-len(header)%4)
        path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(binary),len(header),b'JSON')+
            header+struct.pack('<I4s',len(binary),b'BIN\0')+binary)
