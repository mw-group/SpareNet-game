for key,ob in objs.items():
    tree=ob.active_material.node_tree
    img=tree.nodes['Pigment']
    emit=tree.nodes.new('ShaderNodeEmission')
    socket=img.outputs[0]
    if key=='team' and 'white' not in args:
        mx=tree.nodes.new('ShaderNodeMixRGB');mx.blend_type='MULTIPLY'
        mx.inputs[0].default_value=1
        mx.inputs[2].default_value=(.71,.016,.022,1)
        tree.links.new(socket,mx.inputs[1]);socket=mx.outputs[0]
    tree.links.new(socket,emit.inputs[0])
    tree.links.new(emit.outputs[0],tree.nodes['Material Output'].inputs[0])
scene.render.engine='CYCLES'
scene.cycles.samples=3
scene.cycles.use_denoising=False
scene.cycles.max_bounces=0
scene.cycles.filter_width=1.25
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
scene.render.film_transparent=True
scene.render.resolution_percentage=100
cam=bpy.data.cameras.new('Inspect')
eyeCam=bpy.data.objects.new('Inspect',cam);scene.collection.objects.link(eyeCam);scene.camera=eyeCam
def render(key,yaw=0,elev=0,width=600,height=800,span=1.52,target=(0,0,.68),distance=0):
    a=math.radians(yaw);b=math.radians(elev)
    direction=Vector((sin(a)*cos(b),-cos(a)*cos(b),sin(b)))
    eyeCam.location=Vector(target)+direction*(distance or 6)
    eyeCam.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
    cam.type='ORTHO' if not distance else 'PERSP'
    if distance:cam.lens=36*distance/span
    cam.ortho_scale=span
    scene.render.resolution_x=width;scene.render.resolution_y=height
    scene.render.filepath=str(BASE/('tmp/'+key+'.png'))
    bpy.ops.render.render(write_still=True)
    return readpic('tmp/'+key+'.png')
def flat(pic):
    return mix([244,220,194],pic[:,:,:3],pic[:,:,3]/255)
