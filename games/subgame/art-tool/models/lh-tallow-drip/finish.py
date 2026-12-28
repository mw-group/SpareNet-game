from paint import *
def loadpic(path):
    image=bpy.data.images.load(os.path.abspath(path))
    image.colorspace_settings.name='Non-Color'
    data=np.empty(image.size[1]*image.size[0]*4,np.float32)
    image.pixels.foreach_get(data)
    return data.reshape(image.size[1],image.size[0],4)[::-1,:,:3]*255
def savepic(data,path,ft='JPEG'):
    h,w=data.shape[:2]
    img=bpy.data.images.new('pixels',w,h,alpha=False,float_buffer=True)
    img.colorspace_settings.name='Non-Color'
    buf=np.ones((h,w,4),np.float32)
    buf[:,:,:3]=data[::-1]/255
    img.pixels.foreach_set(buf.ravel())
    sc.view_settings.view_transform='Raw'
    sc.render.image_settings.file_format=ft
    sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.quality=98
    img.save_render(os.path.abspath(path),scene=sc)
    bpy.data.images.remove(img)
    sc.view_settings.view_transform='Standard'
savepic(bake(loadpic),'wax.jpg')
for o in ['body','glow']:
    ob=bpy.data.objects[o];me=ob.data
    bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(me)
teximg=bpy.data.images.load(os.path.abspath('wax.jpg'))
obs=[]
for mode,name in enumerate(['body','glow']):
    inds=np.where(np.array(M)==mode)[0];fs=faces[inds]
    used,compact=np.unique(fs.flatten(),return_inverse=True)
    me=bpy.data.meshes.new(name)
    me.from_pydata((verts[used]*.001).tolist(),[],compact.reshape(-1,3).tolist())
    me.polygons.foreach_set('use_smooth',np.ones(len(inds),bool))
    layer=me.uv_layers.new()
    texcoords=atlas[inds].reshape(-1,2)/1024
    texcoords[:,1]=1-texcoords[:,1]
    layer.data.foreach_set('uv',np.array(texcoords.ravel(),np.float32))
    ob=bpy.data.objects.new(name,me)
    sc.collection.objects.link(ob)
    mat=bpy.data.materials[['wax','eyes_shine'][mode]]
    me.materials.append(mat)
    nodes=mat.node_tree.nodes
    inode=nodes.new('ShaderNodeTexImage')
    inode.image=teximg
    nodes.active=inode
    mat.node_tree.links.new(inode.outputs[0],nodes.get('Principled BSDF').inputs['Base Color'])
    ob.parent=rig
    for b in rig.data.bones:ob.vertex_groups.new(name=b.name)
    for i,j in enumerate(used):
        for b,w in W[j].items():ob.vertex_groups[b].add([i],w,'REPLACE')
    ob.modifiers.new('drip',type='ARMATURE').object=rig
    obs.append(ob)
bpy.context.view_layer.update()
if 'proof' in args:
    cam_render('proof.png',obs,[0,90,180,-38],2000,770,5.05,.89,.04)
elif 'close' in args:
    cam_render('close.png',obs,[0,47,90,154],2000,840,1.63,1.455,.045)
else:
    exec(open('publish.py').read())
