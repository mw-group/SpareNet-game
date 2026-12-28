"""Rebuild both wheels with node blender.mjs make.py
Optional stages after -- are refs, geo, preview, paint, macro, export, road and sheet.
The regular build includes the references, close-ups and distance check in tmp/.
All delivery files are written to out/.
"""
import bpy, sys, os, math
import numpy as np
from mathutils import Matrix
from math import pi
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0,str(root))
(root/'out').mkdir(exist_ok=True)
(root/'tmp').mkdir(exist_ok=True)
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv
if not set(argv)&set('refs geo preview paint macro export road sheet'.split()):
    argv=['refs','paint','macro','export','road','sheet']

def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def emission(mat, tex, output='Color'):
    graph=mat.node_tree
    out=graph.nodes.new('ShaderNodeOutputMaterial')
    out.is_active_output=True
    shader=graph.nodes.new('ShaderNodeEmission')
    graph.links.new(tex.outputs[output],shader.inputs['Color'])
    graph.links.new(shader.outputs[0],out.inputs['Surface'])
def start(width,height,scale,bg=(.79,.84,.9),samples=4):
    scene=bpy.context.scene
    scene.world=bpy.data.worlds.new('sky')
    scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(*bg,1)
    scene.world.node_tree.nodes.get('Background').inputs[1].default_value=1
    scene.render.engine='CYCLES'
    scene.cycles.samples=samples
    scene.cycles.max_bounces=0
    scene.cycles.use_denoising=False
    scene.cycles.use_adaptive_sampling=False
    scene.render.resolution_x=width
    scene.render.resolution_y=height
    scene.render.resolution_percentage=100
    scene.view_settings.view_transform='Standard'
    scene.render.image_settings.file_format='PNG'
    bpy.ops.object.camera_add(location=(0,-5,0),rotation=(pi/2,0,0))
    scene.camera=bpy.context.object
    scene.camera.data.type='ORTHO'
    scene.camera.data.ortho_scale=scale
    return scene
def pose(obj,x,z,yaw,tilt=0,size=1):
    copy=obj.copy()
    bpy.context.scene.collection.objects.link(copy)
    copy.matrix_world=Matrix.Translation((x,0,z)) @ Matrix.Rotation(math.radians(tilt),4,'X') @ Matrix.Rotation(math.radians(yaw),4,'Z') @ Matrix.Scale(size,4)
    copy.hide_render=False
    return copy
def render(name):
    bpy.context.scene.render.filepath=str(root/name)
    bpy.ops.render.render(write_still=True)
def reference():
    clear()
    start(1600,824,2.96)
    for i,name in enumerate(('wheel','spin')):
        bpy.ops.import_scene.gltf(filepath=str(root/'refs'/(name+'.glb')))
        ob=bpy.context.selected_objects[0]
        print(name,ob.name,ob.data.name,ob.dimensions[:],ob.location[:],ob.data.color_attributes.keys())
        c=ob.data.color_attributes[0]
        mat=ob.active_material
        att=mat.node_tree.nodes.new('ShaderNodeVertexColor')
        att.layer_name=c.name
        emission(mat,att)
        ob.hide_render=True
        for x,angle,t in [(-1.09,-90,0),(-.47,0,0),(.13,-40,12),(.89,100,6),(1.31,180,0)]:
            pose(ob,x,.376-.752*i,angle,t)
    render('tmp/references.png')
if 'refs' in argv:
    reference()
if 'geo' in argv:
    import wheel
    clear()
    start(1550,884,2.58)
    for j in range(2):
        ob=wheel.make(j)
        mat=bpy.data.materials.new('silvers')
        mat.use_nodes=True
        gra=mat.node_tree
        geo=gra.nodes.new('ShaderNodeNewGeometry')
        vec=gra.nodes.new('ShaderNodeVectorMath')
        vec.operation='DOT_PRODUCT'
        vec.inputs[1].default_value=(-.28,-.64,.71)
        gra.links.new(geo.outputs['Normal'],vec.inputs[0])
        mad=gra.nodes.new('ShaderNodeMath')
        mad.operation='MULTIPLY_ADD'
        mad.inputs[1].default_value=.34
        mad.inputs[2].default_value=.355
        gra.links.new(vec.outputs['Value'],mad.inputs[0])
        emission(mat,mad,0)
        ob.data.materials.append(mat)
        ob.hide_render=True
        for x,ang,el in [(-.9,-90,0),(-.245,-49,17),(.28,0,0),(.875,118,5)]:
            pose(ob,x,.36-.72*j,ang,el)
    render('tmp/form.png')
def finish_material(img):
    mat=bpy.data.materials.new('solid')
    mat.use_nodes=True
    graph=mat.node_tree
    tex=graph.nodes.new('ShaderNodeTexImage')
    tex.image=img
    emission(mat,tex)
    return mat
def lineup():
    import wheel
    clear()
    start(1800,1072,2.54,samples=6)
    mat=finish_material(bpy.data.images.load(str(root/'tmp/Windbend.jpg')))
    for j in range(2):
        ob=wheel.make(j)
        ob.data.materials.append(mat)
        ob.hide_render=True
        for x,ang,el in [(-.893,-90,0),(-.22,-48,12),(.27,180*j,0),(.851,111,6)]:
            pose(ob,x,.365-.73*j,ang,el)
    render('tmp/line.png')
if 'preview' in argv or 'paint' in argv:
    import enamel
    clear()
    enamel.paint('tmp/Windbend.jpg',1 if 'preview' in argv else 2)
    lineup()
def closeup():
    import wheel
    clear()
    start(1740,1000,1.21,samples=10)
    mat=finish_material(bpy.data.images.load(str(root/'tmp/Windbend.jpg')))
    ob=wheel.make(False)
    ob.data.materials.append(mat)
    ob.hide_render=True
    pose(ob,-.25,0,-90)
    pose(ob,.347,0,-34,19)
    render('tmp/macro.png')
if 'macro' in argv:closeup()
def export_all():
    import wheel,delivery
    atlas=(root/'tmp/Windbend.jpg').read_bytes()
    for name in ('wheel','spin'):
        clear()
        ob=wheel.make(name=='spin')
        mat=finish_material(bpy.data.images.load(str(root/'tmp/Windbend.jpg')))
        ob.data.materials.append(mat)
        delivery.export_glb(ob,root/'out'/(name+'.glb'),atlas)
    delivery.report()
if 'export' in argv:
    export_all()
def reopen(name):
    # Deliberately render the shipping glTF after a round trip, using only
    # its embedded base colour as emission.
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.gltf(filepath=str(root/'out'/(name+'.glb')))
    ob=bpy.context.selected_objects[0]
    assert ob.type=='MESH'
    print('Reimported',name,len(ob.data.polygons),list(ob.dimensions))
    mat=ob.active_material
    tex=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
    assert list(tex.image.size)==[1024,1024]
    emission(mat,tex)
    ob.hide_render=True
    return ob

def road_test():
    clear()
    sc=start(1600,460,1,samples=20)
    sc.camera.data.type='PERSP'
    sc.camera.data.lens=27
    sc.camera.data.sensor_width=36
    sc.camera.data.clip_end=210
    for j,name in enumerate(('wheel','spin')):
        ob=reopen(name)
        for x,yaw,dist in [(70,0,5),(232,-90,5),(424,46,5),(579,180,5),
                          (731,90,5),(935,136,5),(1088,-90,10),(1205,36,10),
                          (1305,90,20),(1399,-90,35),(1480,60,70),(1550,90,150)]:
            d=dist/1200
            copy=pose(ob,(x-800)*d,(111-222*j)*d,yaw)
            copy.location.y=dist-5
    render('tmp/game.png')

def flat(rgb):
    c=np.asarray(rgb)/255.
    return np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
def ink(color):
    mat=bpy.data.materials.new('Proof')
    mat.use_nodes=True
    n=mat.node_tree.nodes.new('ShaderNodeRGB')
    n.outputs[0].default_value=(*flat(color),1.)
    emission(mat,n,0)
    return mat
def sheet():
    clear()
    W=1600; H=1336
    sc=start(W,H,1.6,samples=40)
    sc.render.filter_size=1.12
    sc.render.dither_intensity=.42
    # Graphic backdrop in the style of the rider turnaround.
    Y,X=np.mgrid[0:H,0:W]+.5
    rows=[(390,609,1250),(1016,609,1250)]
    mix=np.clip((Y-22)/650,0,1)[:,:,None]
    base=(1-mix)*[255,255,255]+mix*[232,238,247]
    base[Y>703]=[244,247,251]
    base[(abs(Y-703)<1)|((X>40)&(X<1560)&(abs(Y-78)<1))]=[193,208,229]
    blue=(10,82,224)
    navy=(15,31,70)
    pale=(66,91,137)
    for i in range(3):
        pos=X-39-i*17.5+(Y-57)*.3
        base[(pos>0)&(pos<12)&(Y>26)&(Y<59)]=[255,191,1] if i==0 else [10,82,224]
    for index,(y,x1,x2) in enumerate(rows):
        for x,rx in [(x1,153),(x2,167)]:
            # A quiet ellipse printed under each model to show its contact.
            dx=(X-x)/rx;dy=(Y-y-272)/12
            shade=.12*np.exp(-dx**2-dy**2)+.23*np.exp(-dx**2*4-dy**2*2.5)
            base-=shade[:,:,None]*[157,151,131]
        base[(X>=47)&(X<219)&(abs(Y-y-27)<1)]=[189,203,225]
        base[(X>=47)&(X<85)&(abs(Y-y-27)<1.5)]=[255,181,1]
    pixels=np.ones((H,W,4),np.float32)
    pixels[:,:,:3]=flat(base[::-1])
    bg=bpy.data.images.new('Paper',W,H,alpha=False,float_buffer=True)
    bg.pixels.foreach_set(pixels.ravel())
    bg.update()
    bpy.ops.mesh.primitive_plane_add(location=(0,.6,0),rotation=(pi/2,0,0),size=1)
    paper=bpy.context.object
    paper.scale=(W/1000,H/1000,1)
    paper.data.materials.append(finish_material(bg))
    def title(body,x,y,size,color,slant=0,spacing=1.,align='LEFT'):
        f=bpy.data.curves.new('caption','FONT')
        f.body=body
        f.size=size/1000
        f.space_character=spacing
        f.shear=slant
        f.align_x=align
        f.resolution_u=16
        f.materials.append(ink(color))
        o=bpy.data.objects.new(body,f)
        bpy.context.collection.objects.link(o)
        o.location=((x-W/2)/1000,.34,(H/2-y)/1000)
        o.rotation_euler.x=pi/2
    title('HARU',103,59,46,navy,.215,1.09)
    title('WINDBEND',263,59,46,blue,.215,1.09)
    title('WHEELS    /    02',1558,54,21,pale,0,1.23,'RIGHT')
    for j,(y,x1,x2) in enumerate(rows):
        name=['wheel','spin'][j]
        ob=reopen(name)
        title('0'+str(j+1),46,y-60,21,blue,0,1.22)
        title(name,43,y+6,64,navy,.19,1.035)
        title(str(len(ob.data.polygons))+' TRIANGLES',46,y+63,17.8,pale,0,1.13)
        pose(ob,(x1-800)/1000,(H/2-y)/1000,-90,0,.825)
        pose(ob,(x2-800)/1000,(H/2-y)/1000,43,12,.825)
    render('out/sheet.png')
    import struct
    assert struct.unpack_from('>II',(root/'out/sheet.png').read_bytes(),16)==(W,H)
if 'road' in argv:road_test()
if 'sheet' in argv:sheet()
