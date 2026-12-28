"""Run node blender.mjs make.py to rebuild the complete delivery.
Optional diagnostic passes after -- are original, clay, motion, test, verify.
The saved concept is a source texture. See concept-prompt.txt.
"""
import sys,os,bpy,math
from mathutils import Vector,Matrix
import numpy as np
base=os.path.dirname(os.path.abspath(__file__))
os.chdir(base)
sys.path.insert(0,base)
os.makedirs("tmp",exist_ok=True)
os.makedirs("out",exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
ref=os.path.abspath('refs/kart-gomu.glb')
def load(path):
    bpy.ops.import_scene.gltf(filepath=path)
    arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    arm.data.pose_position='REST'
    bpy.context.view_layer.update()
    body=next(o for o in bpy.context.scene.objects if o.type=='MESH')
    return arm,body
def camera(width,height,scale,target):
    sc=bpy.context.scene
    sc.render.engine='BLENDER_WORKBENCH'
    sc.render.resolution_x=width
    sc.render.resolution_y=height
    sc.render.resolution_percentage=100
    sc.render.film_transparent=True
    sc.view_settings.view_transform='Standard'
    sh=sc.display.shading
    sh.light='FLAT'
    sh.color_type='VERTEX'
    sh.show_specular_highlight=False
    sh.show_shadows=False
    sh.show_cavity=False
    sc.display.render_aa='16'
    bpy.ops.object.camera_add(location=(target[0],target[1]-12,target[2]),rotation=(math.pi/2,0,0))
    sc.camera=bpy.context.object
    sc.camera.data.type='ORTHO'
    sc.camera.data.ortho_scale=scale
    return sc
def render(sc,path):
    sc.render.filepath=os.path.abspath(path)
    bpy.ops.render.render(write_still=True)
def initial():
    arm,body=load(ref)
    print(os.getcwd(),body.name,body.matrix_world,body.data.color_attributes.keys())
    for b in arm.data.bones:print(b.name, b.head_local[:],b.tail_local[:])
    for a in bpy.data.actions:print(a.name,a.frame_range[:])
    sc=camera(1650,920,5.9,(0,0,0))
    for x,z,az,el in [(-1.95,.85,0,0),(0,.85,-90,0),(1.95,.85,180,0),(-1.95,-.8,90,0),(0,-.8,37,23),(1.95,-.8,-143,30)]:
        ob=body.copy()
        sc.collection.objects.link(ob)
        ob.parent=None
        ob.modifiers.clear()
        ob.matrix_world=Matrix.Translation((x,0,z))@Matrix.Rotation(math.radians(el),4,'X')@Matrix.Rotation(math.radians(az),4,'Z')@Matrix.Translation((0,0,-.9))
    body.hide_render=True
    render(sc,'original.png')
if 'original' in args:initial()
def gallery(ob,texture=False,path='clay.png'):
    sc=camera(1680,1000,5.6,(0,0,0))
    sh=sc.display.shading
    if texture:sh.color_type='TEXTURE'
    else:
        sh.light='STUDIO';sh.color_type='SINGLE';sh.single_color=(.83,.79,.7)
        sh.show_cavity=True
    sc.world=bpy.data.worlds.new('Paper')
    sc.world.color=(.165,.195,.24)
    sc.render.film_transparent=False
    for x,z,az,el in [(-1.9,.85,0,0),(0,.85,-90,0),(1.9,.85,180,0),(-1.9,-.82,90,9),(0,-.82,36,21),(1.9,-.82,-152,26)]:
        cp=ob.copy()
        sc.collection.objects.link(cp)
        cp.parent=None;cp.modifiers.clear()
        cp.matrix_world=Matrix.Translation((x,0,z))@Matrix.Rotation(math.radians(el),4,'X')@Matrix.Rotation(math.radians(az),4,'Z')@Matrix.Translation((0,0,-.91))
    ob.hide_render=True
    render(sc,path)
def build():
    import form as g
    arm,ob=load(ref)
    g.driver()
    g.kart()
    g.clean()
    assert not g.diagnose(verbose=8)
    me=bpy.data.meshes.new('Gomu')
    me.from_pydata(g.V,[],g.F)
    me.update()
    for p in me.polygons:p.use_smooth=True
    ob.data=me
    for name in ["cart","body","head","armL","armR"]:ob.vertex_groups.new(name=name)
    uv=me.uv_layers.new(name='Atlas')
    uv.uv.foreach_set('vector',(np.array(g.UV,dtype='f')/1024).ravel())
    for i,w in enumerate(g.W):
        for j,val in w.items():ob.vertex_groups[['cart','body','head','armL','armR'][j]].add([i],val,'REPLACE')
    if 'clay' in args:gallery(ob);return
    import deliver
    if "verify" in args:
        import quality
        quality.audit(ref);return
    if 'motion' in args:
        deliver.check(arm,ob,g)
        sc=camera(1740,1140,8,(0,0,0))
        sh=sc.display.shading
        sh.light='STUDIO';sh.color_type='SINGLE';sh.single_color=(.83,.79,.7)
        sh.show_cavity=True
        sc.world=bpy.data.worlds.new('Paper')
        sc.world.color=(.165,.195,.24)
        sc.render.film_transparent=False
        items=[]
        for j,(act,f,az,el) in enumerate([('cheer',1,0,0),('cheer',11,55,12),('cheer',20,180,7),('cheer',6,-90,8),('lean',1,0,14),('lean',10,65,9),('lean',16,-24,29),('lean',31,25,11),('air',4,34,17),('hit',10,124,8),('hit',8,0,8),('hit',16,48,11)]):
            items.append(((j%4-1.5)*2,(1-j//4)*1.7,act,f,az,el,1))
        deliver.views(arm,ob,sc,items)
        render(sc,'actions.png')
        return
    import paint,quality
    count=deliver.check(arm,ob,g)
    paint.bake(ob,g)
    deliver.write(ref,ob)
    quality.notes(ref,count)
    if 'test' in args:gallery(ob,True,'look.png');return
    import sheet
    bpy.ops.wm.read_factory_settings(use_empty=True)
    arm,ob=load(os.path.abspath(deliver.target))
    sheet.proof(arm,ob,camera,render)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    arm,ob=load(os.path.abspath(deliver.target))
    sheet.distance(arm,ob,camera,render)
if 'original' not in args:build()
