"""Rebuild with node blender.mjs make.py. Optional -- proof produces extra turnarounds."""
import os,sys,time
from pathlib import Path
base=Path(__file__).resolve().parent
os.chdir(base)
sys.path.insert(0,str(base))
import bpy
import numpy as np
from math import radians
from mathutils import Matrix
import coast,pigments,check

start=time.perf_counter()
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.view_settings.view_transform='Standard'
sc.view_settings.look='None'
sc.render.dither_intensity=0.
Path('out').mkdir(exist_ok=True)
Path('tmp').mkdir(exist_ok=True)
def lin(c):
    c=np.array(c)/255
    return np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
def rgba(c):
    return (*lin(c),1.)
def atlas(models):
    brush=bpy.data.images.load(str(base/'paint.jpg'))
    brush.colorspace_settings.name='Non-Color'
    data=np.empty(brush.size[1]*brush.size[0]*4,dtype=np.float32)
    brush.pixels.foreach_get(data)
    src=data.reshape(brush.size[1],brush.size[0],4)[::-1,:,:3]*255
    print('Brush check',src.mean((0,1)))
    color=pigments.bake(models,src)
    img=bpy.data.images.new('Paint',512,512,float_buffer=True,alpha=False)
    img.pixels.foreach_set(np.dstack([lin(color[::-1]),np.ones((512,512))]).astype('f').ravel())
    sc.render.image_settings.file_format='JPEG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.quality=98
    img.save_render(str(base/'tmp/coast.jpg'),scene=sc)
    return bpy.data.images.load(str(base/'tmp/coast.jpg'))

def make_mesh(m,material):
    mesh=bpy.data.meshes.new(m.name)
    mesh.from_pydata(m.P.tolist(),[],m.F.tolist())
    mesh.update()
    layer=mesh.uv_layers.new(name='UV')
    uv=m.U/512
    uv[:,:,1]=1-uv[:,:,1]
    layer.data.foreach_set('uv',uv.astype('f').ravel())
    mesh.polygons.foreach_set('use_smooth',np.ones(len(m.F),dtype=bool))
    mesh.materials.append(material)
    print(m.name,len(m.F),'triangles',m.P.min(0),m.P.max(0))
    return mesh

def emissive(n,c):
    mat=bpy.data.materials.new(n)
    mat.use_nodes=True
    nt=mat.node_tree
    e=nt.nodes.new('ShaderNodeEmission')
    e.inputs[0].default_value=rgba(c)
    nt.links.new(e.outputs[0],nt.nodes['Material Output'].inputs[0])
    return mat

def scene_setup(material,img):
    nt=material.node_tree
    e=nt.nodes.new('ShaderNodeEmission')
    nt.links.new(img.outputs[0],e.inputs[0])
    nt.links.new(e.outputs[0],nt.nodes['Material Output'].inputs[0])
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.cycles.samples=4
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.world=bpy.data.worlds.new("Paper")
    sc.world.use_nodes=True
    sc.world.node_tree.nodes['Background'].inputs[0].default_value=rgba([254,247,229])
    cam=bpy.data.cameras.new('Ortho')
    camera=bpy.data.objects.new('Ortho',cam)
    sc.collection.objects.link(camera)
    sc.camera=camera
    cam.type='ORTHO'

def render(name,w,h,samples=4):
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.camera.data.ortho_scale=max(w,h)
    sc.camera.location=(w/2,h/2,1250)
    sc.camera.data.clip_end=3000
    sc.cycles.samples=samples
    sc.cycles.filter_width=1.18
    sc.render.filepath=str(base/(name+'.png'))
    bpy.ops.render.render(write_still=True)
    for obj in list(sc.objects):
        if obj!=sc.camera:bpy.data.objects.remove(obj,do_unlink=True)

def pose(key,x,y,scale,az=0,elev=0,ground=0,center=True):
    mesh=meshes[key]
    ob=bpy.data.objects.new(key,mesh)
    sc.collection.objects.link(ob)
    R=Matrix.Rotation(radians(elev-90),4,'X')@Matrix.Rotation(radians(-az),4,'Z')
    P=geo[key].P
    X=scale*(P@np.array(R[0][:3]))
    off=.5*(X.min()+X.max()) if center else 0
    ob.matrix_world=Matrix.Translation((x-off,y,ground))@R@Matrix.Scale(scale,4)
    return ob

def turntable():
    for i,(az,el) in enumerate([(0,0),(180,5),(90,0),(-90,0),(43,18),(-35,-24),(220,53),(135,-6)]):
        pose('m3-pine',230+(i%4)*460,615-520*(i//4),74,az,el)
    render('tmp/pines',1840,1060)

def distance():
    # 720 px viewport and 53.13 degree vertical field of view, 20 m and 60 m.
    for i,a in enumerate([0,45,90,135,180,225,270,315]):
        for j,n in enumerate(['m3-pine','m3-pine-far']):
            pose(n,120+(i%4)*420+202*j,477-258*(i//4),36,a,8)
            pose(n,100+i*203,103-79*j,12,a,0)
    render('tmp/compare',1680,704,8)

def small():
    for name in ['m3-dune','m3-weed']:
        for i,(az,el) in enumerate([(0,0),(180,6),(90,0),(-90,0),(38,12),(-39,21),(201,68),(145,20)]):
            pose(name,220+(i%4)*440,532-436*(i//4),340 if name=='m3-dune' else 462,az,el)
        render('tmp/'+name,1760,920)
def export_all():
    # Only the individual untransformed mesh is ever in the export scene.
    for key,mesh in meshes.items():
        mesh.name='hard'
        ob=bpy.data.objects.new('hard',mesh)
        sc.collection.objects.link(ob)
        bpy.context.view_layer.objects.active=ob
        ob.select_set(True)
        filepath=str(base/'out'/(key+'.glb'))
        bpy.ops.export_scene.gltf(filepath=filepath,export_format='GLB',use_selection=True,
                  export_yup=True, export_apply=True, export_normals=True, export_texcoords=True,
                  export_materials='EXPORT', export_image_format='AUTO', export_animations=False,
                  export_skins=False,export_morph=False,export_cameras=False,export_lights=False,
                  export_draco_mesh_compression_enable=False,export_extras=False)
        bpy.data.objects.remove(ob,do_unlink=True)
        mesh.name=key

def label(text,x,y,size,ink,align='LEFT',track=1.0):
    curve=bpy.data.curves.new('Type','FONT')
    curve.body=text
    curve.align_x=align
    curve.size=size
    curve.space_character=track
    curve.resolution_u=10
    curve.materials.append(ink)
    ob=bpy.data.objects.new('Type',curve)
    ob.location=(x,y,420)
    sc.collection.objects.link(ob)
    return ob

def inkline(points,w,ink):
    curve=bpy.data.curves.new('Rule','CURVE')
    curve.dimensions='3D'
    curve.bevel_depth=w*.5
    curve.bevel_resolution=2
    spline=curve.splines.new('POLY')
    spline.points.add(len(points)-1)
    for p,(x,y) in zip(spline.points,points):p.co=(x,y,0,1)
    ob=bpy.data.objects.new('Rule',curve)
    curve.materials.append(ink)
    ob.location.z=390
    sc.collection.objects.link(ob)

def ellipse_shadow(ink,x,y,w,h):
    mesh=bpy.data.meshes.new('Soft contact')
    mesh.from_pydata([(x-w,y-h,-500),(x+w,y-h,-500),(x+w,y+h,-500),(x-w,y+h,-500)],[],[(0,1,2,3)])
    uv=mesh.uv_layers.new()
    uv.data.foreach_set('uv',np.array([0,0,1,0,1,1,0,1],dtype='f'))
    mesh.materials.append(ink)
    sc.collection.objects.link(bpy.data.objects.new('Soft contact',mesh))

def shadow_ink():
    mat=emissive('Contact',(253,247,230))
    nt=mat.node_tree
    tex=nt.nodes.new('ShaderNodeTexCoord')
    length=nt.nodes.new('ShaderNodeVectorMath')
    length.operation='DISTANCE'
    length.inputs[1].default_value=(.5,.5,0.)
    nt.links.new(tex.outputs['UV'],length.inputs[0])
    grad=nt.nodes.new('ShaderNodeValToRGB')
    ramp=grad.color_ramp
    ramp.elements[0].color=rgba((132,100,59))
    ramp.elements[1].color=rgba((254,247,229))
    ramp.elements[1].position=.5
    ramp.elements.new(.106).color=rgba((181,157,113))
    ramp.elements.new(.25).color=rgba((235,219,186))
    ramp.elements.new(.403).color=rgba((253,244,222))
    ramp.interpolation='B_SPLINE'
    nt.links.new(length.outputs[1],grad.inputs[0])
    nt.links.new(grad.outputs[0],nt.nodes['Emission'].inputs[0])
    return mat

def board():
    import bmesh
    # For the presentation only, hide the buried parts at the local ground line.
    for k,mesh in list(meshes.items()):
        cut=mesh.copy()
        bm=bmesh.new()
        bm.from_mesh(cut)
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                    plane_co=(0,0,0),plane_no=(0,0,1),clear_inner=True)
        bm.to_mesh(cut)
        bm.free()
        meshes[k]=cut
    navy=emissive('Ink',(34,67,78))
    rust=emissive('Rust',(175,81,45))
    rule=emissive('Pale ochre',(204,174,127))
    contact=shadow_ink()
    def stage(k,x,y,size,az,el,w,h):
        ob=pose('m3-'+k,x,y,size,az,el)
        ellipse_shadow(contact,ob.matrix_world.translation.x+3,y,w,h)

    label('The drowned coast',48,1213,61,navy)
    label('LAND  03     /     PLANTS',617,1221,23,rust,track=1.19)
    label('UNLIT     /     512 x 512   SHARED ATLAS',1550,1221,21,navy,'RIGHT',1.13)
    for y in (1186,497):
        inkline([(49,y),(1551,y)],1.4,rule)
    inkline([(1211,534),(1211,1156)],1.3,rule)
    inkline([(800,45),(800,465)],1.3,rule)

    def heading(x,y,i,title,number):
        label(i,x,y,23,rust,'LEFT',1.08)
        label(title,x+55,y,36,navy)
        label(str(number)+' TRI',x+{'01':199,'02':256,'03':207,'04':214}[i],y+1,19,rust,track=1.10)
    heading(49,1134,'01','m3-pine',250)
    heading(1240,1134,'02','m3-pine-far',36)
    heading(49,444,'03','m3-dune',len(geo['m3-dune'].F))
    heading(843,444,'04','m3-weed',90)
    stage('pine',330,540,98,-5,4,127,15)
    stage('pine',914,540,98,151,12,133,19)
    stage('pine-far',1392,850,44,-5,4,75,9)
    stage('pine-far',1392,554,44,151,12,75,10)
    stage('dune',229,62,334,20,6,165,22)
    stage('dune',605,62,331,205,14,164,32)
    stage('weed',1002,65,463,-3,7,164,25)
    stage('weed',1387,65,458,182,12,168,33)
    render('out/sheet',1600,1280,24)

geo={m.name:m for m in [coast.pine(),coast.far(),coast.dune(),coast.weed()]}
texture=atlas(geo.values())
mat=bpy.data.materials.new('set')
mat.use_nodes=True
nt=mat.node_tree
im=nt.nodes.new('ShaderNodeTexImage')
im.image=texture
shader=nt.nodes['Principled BSDF']
nt.links.new(im.outputs[0],shader.inputs['Base Color'])
meshes={k:make_mesh(m,mat) for k,m in geo.items()}
export_all()
assert tuple(texture.size)==(512,512)
rows=check.verify(geo)
scene_setup(mat,im)
if 'proof' in args:
    turntable()
    small()
    distance()
board()
Path('out/notes.md').write_text("""# The drowned coast

All four models share one byte-identical 512 × 512 JPEG. Each has one mesh `hard` and one opaque, double-sided material `set`.

| Model | Triangles | Loose shells |
| --- | ---: | ---: |
""" + '\n'.join(rows) + """

Each pine is one closed surface, including the buried end. The grass has seven blades and two seed stalks. The kelp has six ribbons. The sheet shows the plants at ground level.

The 36-triangle pine fills the opening above the fork. The change is easiest to see against bright sky. Kelp blades can look thin edge-on. The pose combines upright and low fronds, with any tide response left to the game.
""",encoding='utf8')
print('elapsed',time.perf_counter()-start)
