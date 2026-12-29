file='out/cv-cop-4'+('-far' if stage=='far' else '')+'.glb'
bpy.ops.import_scene.gltf(filepath=os.path.abspath(file),bone_heuristic='BLENDER',merge_vertices=True)
rig=next(o for o in sc.objects if o.type=='ARMATURE')
body=next(o for o in sc.objects if o.type=='MESH')
rig.data.pose_position='REST'
sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA'
sc.world=bpy.data.worlds.new('ambient');sc.world.color=(.48,.52,.61)
sc.view_settings.view_transform='Standard'
sc.render.engine='CYCLES'
sc.cycles.samples=5
sc.cycles.max_bounces=2;sc.cycles.diffuse_bounces=1
sc.cycles.use_denoising=True
def area(xyz,power,size,rgb):
    lamp=bpy.data.lights.new('softbox',type='AREA')
    lamp.energy=power;lamp.shape='DISK';lamp.size=size;lamp.color=rgb
    o=bpy.data.objects.new(lamp.name,lamp);sc.collection.objects.link(o)
    o.location=xyz;o.rotation_euler=(Vector((0,0,1.2))-o.location).to_track_quat('-Z','Y').to_euler()
area((-1.9,-2.1,3.35),120,2.0,(1,.88,.76))
area((2,-1.45,1.8),54,2.5,(.69,.8,1))
area((1.35,1.32,2.8),140,1.6,(1,.84,.66))
area((-1.6,1.54,1.7),73,1.4,(.68,.82,1))
def flat():
    for mat in body.data.materials:
        nodes=mat.node_tree.nodes;links=mat.node_tree.links
        base=next(n for n in nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].links[0].from_socket
        out=next(n for n in nodes if n.type=='OUTPUT_MATERIAL')
        em=nodes.new('ShaderNodeEmission');links.new(base,em.inputs[0]);links.new(em.outputs[0],out.inputs[0])
    sc.cycles.samples=2;sc.cycles.use_denoising=False
    sc.view_settings.view_transform='Standard'
def bust(a,tag):
    camera(a,(0,-.01,1.562),.48,580,810,2);snap(tag)
if stage=='look':
    for a in [0,57]:
        bust(a,'look'+str(a))
    camera(-27,(0,0,.89),1.88,515,1140);snap('look3')
    flat()
    for i,a in enumerate([0,90,180,-35,-90]):
        camera(a,(0,0,.89),1.88,475,1050);snap('flat'+str(i))
    bust(15,'lookflat')
if stage=='far':
    flat()
    for i,a in enumerate([0,90,180,-35]):
        camera(a,(0,0,.89),1.88,300,620);snap('far'+str(i))
if stage in ('action','sheet','check'):
    exec(compile(open('poses.py').read(),'poses.py','exec'))
if stage=='detail':
    sc.world.color=(.345,.373,.434)
    sc.view_settings.view_transform='Khronos PBR Neutral'
    sc.cycles.samples=10
    for a in [0,37,90,161,-65]:
        camera(a,(0,-.004,1.635),.319,640,736,2)
        snap('detail'+str(a))
    flat()
    for a in [0,44,90,180]:
        camera(a,(0,-.004,1.635),.319,640,736,2)
        snap('base'+str(a))
