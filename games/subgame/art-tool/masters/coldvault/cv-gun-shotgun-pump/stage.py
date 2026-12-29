import blf,imbuf
scn=bpy.context.scene
scn.render.engine='CYCLES';scn.cycles.samples=3;scn.cycles.use_denoising=False
scn.render.film_transparent=True
scn.render.image_settings.file_format='PNG';scn.render.image_settings.color_mode='RGBA'
scn.view_settings.view_transform='Standard'
scn.render.resolution_percentage=100
def emit(file):
    mat=bpy.data.materials.new(file);mat.use_nodes=True
    tree=mat.node_tree
    tex=tree.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(os.path.abspath(file))
    em=tree.nodes.new('ShaderNodeEmission')
    tree.links.new(tex.outputs[0],em.inputs[0])
    tree.links.new(em.outputs[0],tree.nodes.get('Material Output').inputs[0])
    return mat
def link(name,data):
    ob=bpy.data.objects.new(name,data);scn.collection.objects.link(ob);return ob
cam=link('Print camera',bpy.data.cameras.new('Print camera'));scn.camera=cam
cam.data.clip_start=.006
def lighting():
    scn.world=bpy.data.worlds.new('Studio')
    scn.world.use_nodes=True
    scn.world.node_tree.nodes.get('Background').inputs[0].default_value=(.47,.53,.63,1)
    def softbox(loc,color,energy,width,height):
        light=link("soft",bpy.data.lights.new("soft","AREA"))
        light.location=loc
        light.rotation_euler=(-V(loc)).to_track_quat('-Z','Y').to_euler()
        light.data.shape='RECTANGLE';light.data.size=width;light.data.size_y=height
        light.data.energy=energy;light.data.color=color
    softbox((-1.15,-.8,1.7),(1,.855,.699),65,2.2,1.4)
    softbox((1.3,.1,1.),(.78,.89,1),50,1.7,1.4)
    softbox((.5,1.35,.29),(1,.77,.54),33,2.3,.55)
    softbox((-.35,-.3,-1.2),(.77,.85,1),15,2.6,.25)
    scn.cycles.max_bounces=2
lighting()
if 'clay' in argv:
    gunmat=bpy.data.materials.new("Clay");gunmat.use_nodes=True
    surf=gunmat.node_tree.nodes.get('Principled BSDF')
    surf.inputs['Base Color'].default_value=(.175,.192,.214,1)
    surf.inputs['Metallic'].default_value=.47
    surf.inputs['Roughness'].default_value=.37
    scn.cycles.samples=6
else:gunmat=emit('tmp/field.jpg')
for p in vm+wm:
    p.ob=link(p.name,p.me);p.me.materials.append(gunmat)
def viewset(objects,frames=None):
    for p in vm+wm:
        p.ob.hide_render=p not in objects or (p.bone==41 and frames is None)
        p.ob.matrix_world=frames[p.bone] if frames else M.Identity(4)
def picture(w,h):
    scn.render.resolution_x=w;scn.render.resolution_y=h
    scn.render.filepath=os.path.abspath('tmp/sweep-frame.png' if 'sweep' in argv else 'tmp/sheet-frame.png' if 'sheet' in argv else 'tmp/render.png')
    bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(scn.render.filepath)
    buf=np.empty(w*h*4,np.float32);im.pixels.foreach_get(buf)
    bpy.data.images.remove(im)
    return buf.reshape(h,w,4)[::-1].copy()
def comp(pic,back):
    return mix(np.array(back),pic[:,:,:3]*255,pic[:,:,3])
def ortho(objs,w,h,pos,scale,target=(0,.179,-.02)):
    viewset(objs)
    cam.data.type='ORTHO';cam.data.sensor_fit='HORIZONTAL';cam.data.ortho_scale=scale
    cam.location=V(target)+V(pos).normalized()*2
    cam.rotation_euler=(-V(pos)).to_track_quat('-Z','Y').to_euler()
    return picture(w,h)
def firstperson(w,h):
    cam.data.type='PERSP'
    cam.data.sensor_fit='VERTICAL'
    cam.data.lens=cam.data.sensor_height/(2*tan(radians(32.5)))
    cam.location=(0,0,0);cam.rotation_euler=(pi/2,0,pi)
    return picture(w,h)
if 'proof' in argv:
    grey=[180,177,166]
    aa=[comp(ortho(objs,1500,442,angle,sz),grey) for objs,angle,sz in [(vm,(1,0,0),1.05),(wm,(-1,0,0),1.05),(vm,(-1,-.73,.21),1.06),(vm,(1,.53,-.19),1.06)]]
    aa.append(np.hstack([comp(ortho(vm,500,500,di,.28,t),grey) for di,t in [((0,1,0),(0,0,-.02)),((0,-1,0),(0,0,-.02)),((1,0,.22),(0,.11,.02))]]))
    saveimage('tmp/proof.png',np.vstack(aa))

