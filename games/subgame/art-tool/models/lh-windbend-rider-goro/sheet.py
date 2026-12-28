import bpy, os, sys, math
from mathutils import Vector,Matrix
import numpy as np
from finish import target
def posecheck(sc,setupcam,render):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(target))
    arm=next(i for i in sc.objects if i.type=='ARMATURE')
    objs=[i for i in sc.objects if i.type=='MESH' and i.name in ('frame','frame-light')]
    for ob in sc.objects:ob.hide_render=True
    for ob in objs:
        for mat in ob.data.materials:
            nd=mat.node_tree.nodes
            nd.active=next(i for i in nd if i.type=='TEX_IMAGE')
    import __main__
    __main__.sc=sc
    setupcam(1600,1216,16)
    arm.animation_data_create()
    from motion import setact
    def view(a,f,angle,pitch,X,Y,w,h):
        setact(sc,arm,a,f)
        dep=bpy.context.evaluated_depsgraph_get()
        mm=Matrix.Rotation(math.radians(pitch),4,'X')@Matrix.Rotation(math.radians(angle),4,'Z')
        parts=[]
        for ob in objs:
            o=ob.evaluated_get(dep)
            m=bpy.data.meshes.new_from_object(o,depsgraph=dep)
            new=bpy.data.objects.new('view',m);sc.collection.objects.link(new)
            parts.append(new)
        pts=np.array([mm@v.co for v in parts[0].data.vertices])
        low=pts.min(0);high=pts.max(0);c=(low+high)/2;size=high-low
        k=min(w/size[0],h/size[2])*.01
        for o in parts:o.matrix_world=Matrix.Translation((X*.01-8,0,6.08-Y*.01))@Matrix.Scale(k,4)@Matrix.Translation(-Vector(c))@mm
    if 'options' in sys.argv:
        for i,(f,a,p) in enumerate([(14,14,37),(15,-16,45),(18,0,44),(20,-18,61),(23,-10,41),(29,-31,72),(32,-21,66),(37,-34,74),(49,-45,69)]):
            view('fall',f,a,p,268+532*(i%3),203+405*(i//3),502,368)
        render('tmp/options.png')
        return
    for p in [(0,0,150,292,279,374),(-90,0,556,292,503,365),(180,0,963,292,267,374),(-39,14,1361,292,443,381)]:
        view(None,0,*p)
    for j,(a,f,az,el) in enumerate([('wait',14,39,9),('lean',2,214,21),('air',5,-67,9),('stunt',12,-63,12),('fall',37,3,57),('cheer',20,19,11)]):
        view(a,f,az,el,276+(j%3)*524,692+(j//3)*326,488,256)
    if 'distance' in sys.argv:
        for o in sc.objects:o.hide_render=True
        setact(sc,arm,'lean',16)
        for o in objs:o.hide_render=False
        cam=sc.camera
        cam.hide_render=False
        cam.data.type='PERSP'
        cam.data.angle=math.radians(67)
        for i,d in enumerate([3.,5.]):
            cam.location=(.12,d,.97+d*.43)
            cam.rotation_euler=(Vector((0,0,.97))-cam.location).to_track_quat('-Z','Y').to_euler()
            sc.render.resolution_x=1000;sc.render.resolution_y=562
            render('tmp/race%d.png'%i)
        return
    layout(sc)
    sc.display.render_aa='32'
    render('out/sheet.png')

def layout(sc):
    materials={}
    def mat(color):
        if color in materials:return materials[color]
        m=bpy.data.materials.new('ink '+color);materials[color]=m
        vec=np.array(list(bytes.fromhex(color)))/255
        m.diffuse_color=(*((vec+.055)/1.055)**2.4,1)
        return m
    def xy(x,y,layer):return ((x-800)*.01,layer,(608-y)*.01)
    def block(x,y,w,h,c,offset=0,layer=4):
        mesh=bpy.data.meshes.new('Rule')
        mesh.from_pydata([xy(x+offset,y,layer),xy(x,y+h,layer),xy(x+w,y+h,layer),xy(x+w+offset,y,layer)],[],[(0,1,2,3)])
        obj=bpy.data.objects.new('Rule',mesh);sc.collection.objects.link(obj)
        mesh.materials.append(mat(c))
        return mesh
    def label(s,x,y,sz,c,align='CENTER',slant=0,spacing=1.2):
        font=bpy.data.curves.new('Display','FONT');font.body=s;font.size=sz*.01;font.align_x=align;font.align_y='CENTER'
        font.shear=slant;font.space_character=spacing
        o=bpy.data.objects.new('Display',font);sc.collection.objects.link(o)
        o.rotation_euler[0]=math.pi/2;o.location=xy(x,y,3.85)
        font.materials.append(mat(c))
    coal='201E30';red='DA2332';navy='4C5267';gray='D1D6DF';yellow='FFB51D'
    sc.world.color=(.916,.933,.956)
    bg=block(-4,-4,1608,549,'FFFFFF',layer=4.6)
    sky=bpy.data.images.new('ground',4,128,alpha=False)
    sky.colorspace_settings.name='Non-Color'
    t=np.linspace(0,1,128)[:,None,None]
    sky.pixels.foreach_set(np.broadcast_to([.941,.947,.964,1]+t*[.059,.053,.036,0],(128,4,4)).astype('f').flatten())
    material=bg.materials[0];material.use_nodes=True;node=material.node_tree.nodes.new('ShaderNodeTexImage');node.image=sky
    material.node_tree.nodes.active=node;node.extension='EXTEND'
    layer=bg.uv_layers.new(name='UVMap')
    layer.data.foreach_set('uv',np.float32([0,1,0,0,1,0,1,1]))
    for i,c in enumerate([yellow,red,red]):block(38+i*18,28,13,31,c,9)
    label('GORO',103,42,60,coal,'LEFT',.22,1.09)
    label('WINDBEND',324,42,60,red,'LEFT',.22,1.09)
    label('RIDER   /   05',1559,46,25,navy,'RIGHT',0,1.32)
    block(40,77,1520,1.5,'C2C7D2')
    block(0,544,1600,2,'C4CAD6')
    for x in (538,1062):block(x,574,1.25,601,gray)
    block(40,870,1520,1.25,gray)
    for x,s in zip([150,556,963,1361],['FRONT','PROFILE','REAR','THREE QUARTER']):
        label(s,x,509,22,navy)
    for i,s in enumerate(['WAIT','LEAN','AIR','STUNT','FALL','CHEER']):
        label(s,276+i%3*524,843+i//3*326,23,red)
