"""Build a temporary unlit review scene directly from the exported glTF streams."""
import bpy, math, numpy as np
from pathlib import Path
from source import Glb,path_a
from mathutils import Vector
from math import sin,cos,pi
def add(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj

def start(w,h,span,elev=0,samples=5):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='CYCLES'
    s.cycles.device='CPU'
    s.cycles.samples=samples
    s.cycles.use_adaptive_sampling=False
    s.cycles.use_denoising=False
    s.cycles.max_bounces=0
    s.cycles.filter_width=1.1
    s.render.resolution_x=w;s.render.resolution_y=h
    s.render.resolution_percentage=100
    s.render.film_transparent=True
    s.view_settings.view_transform='Standard'
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGBA'
    s.render.image_settings.color_depth='8'
    s.render.dither_intensity=0
    camera=add(bpy.data.objects.new('proof camera',bpy.data.cameras.new('proof')))
    s.camera=camera;camera.data.type='ORTHO'
    camera.data.ortho_scale=span*max(1,h/w)
    camera.location=(0,-20*cos(elev),20*sin(elev))
    camera.rotation_euler=(pi/2-elev,0,0)
    return s

def emission(texture=None,col=None):
    mat=bpy.data.materials.new('Unlit')
    mat.use_nodes=True
    nt=mat.node_tree
    nt.nodes.clear()
    e=nt.nodes.new('ShaderNodeEmission')
    if texture is not None:
        t=nt.nodes.new('ShaderNodeTexImage')
        t.image=bpy.data.images.load(str(texture.resolve()))
        t.interpolation='Linear'
        t.extension='EXTEND'
        nt.links.new(t.outputs['Color'],e.inputs['Color'])
    else:
        e.inputs['Color'].default_value=(*col,1)
    nt.links.new(e.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs['Surface'])
    return mat

def character(folder,i):
    a=Glb(folder/f'man{i}b.glb' if folder else path_a(i))
    tex=Path(f'tmp/loading{i}.jpg')
    tex.write_bytes(a.image())
    mesh=bpy.data.meshes.new(f'man{i}b')
    p=a.arr('POSITION')[:,[0,2,1]].copy();p[:,1]*=-1
    idx=a.arr('idx').reshape(-1,3)
    mesh.from_pydata(p.tolist(),[],idx.tolist())
    uv=a.arr('TEXCOORD_0').copy()
    uv[:,1]=1-uv[:,1]
    layer=mesh.uv_layers.new()
    layer.uv.foreach_set('vector',uv[idx.ravel()].ravel())
    mesh.materials.append(emission(tex))
    mesh.update()
    return mesh

def figure(mesh,x,z,angle):
    obj=add(bpy.data.objects.new(mesh.name,mesh))
    obj.rotation_euler.z=math.radians(angle)
    obj.location=(x,0,z)
    return obj

def render_to(filename):
    s=bpy.context.scene
    s.render.filepath=str(Path(filename).resolve())
    bpy.ops.render.render(write_still=True)

def proofs(folder,postfix=''):
    for j in (0,3):
        s=start(1710,2184,4.32,samples=6)
        for row in range(3):
            mesh=character(folder,j+row)
            for c,angle in enumerate([0,52,90,180,235,270]):
                figure(mesh,(c-2.5)*.72,(1-row)*1.84-.892,angle)
        render_to(f'tmp/proof{j}{postfix}.png')

def backdrop(w,h,span,tilt,feet):
    # Warm sand stage with soft grounding under the players' bare feet. This
    # is only the background in the proof camera, never part of a player.
    y,x=np.ogrid[:h,:w]
    grad=np.clip(.6-.28*y/h+.36*((x-w/2)/(.5*w))**2,0,1)
    paper=np.array([255.,250.,236.])+(np.array([231.,242.,244.])-np.array([255.,250.,236.]))*grad[:,:,None]
    depth=np.zeros((h,w),np.float32)
    for cx,cy,factor in feet:
        d=np.exp(-((x-cx)/(factor*92))**2-((y-cy-1)/(factor*9))**2)
        d=.105*d
        for side in (-1,1):
            d+=.23*np.exp(-((x-cx-37*factor*side)/(factor*23))**2-((y-cy)/(4.3*factor))**2)
        depth+=d
    paper+=(np.array([102,72,65])-paper)*depth[:,:,None]
    buf=np.ones((h,w,4),np.float32)
    buf[:,:,:3]=((paper[::-1]/255+.055)/1.055)**2.4
    img=bpy.data.images.new('Court backdrop',width=w,height=h,float_buffer=True)
    img.pixels.foreach_set(buf.ravel())
    mat=emission(col=(1,1,1))
    t=mat.node_tree.nodes.new('ShaderNodeTexImage')
    t.image=img;t.extension='EXTEND'
    mat.node_tree.links.new(t.outputs['Color'],mat.node_tree.nodes.get('Emission').inputs['Color'])
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,1.5*cos(tilt),-1.5*sin(tilt)),rotation=(pi/2-tilt,0,0))
    obj=bpy.context.object
    obj.scale=(span,h*span/w,1)
    obj.data.materials.append(mat)

def label(name,x,y,size,tilt,mat):
    curve=bpy.data.curves.new('Label','FONT')
    curve.body=name
    curve.align_x='CENTER'
    curve.align_y='CENTER'
    curve.size=size
    curve.offset=.0007
    curve.space_character=1.04
    curve.materials.append(mat)
    ob=add(bpy.data.objects.new('Label',curve))
    ob.location=(x,y*sin(tilt),y*cos(tilt))
    ob.rotation_euler=(pi/2-tilt,0,0)
    return ob

def sheet(folder):
    w=1600;h=1330;px=310;tilt=.074
    s=start(w,h,w/px,tilt,samples=24)
    ink=emission(col=(.014,.032,.108))
    feet=[]
    for i in range(6):
        mesh=character(folder,i)
        row,col=divmod(i,3)
        cx=w/2+(col-1)*524
        floor=596+row*652
        for offset,angle in zip([-122,122],[10,198]):
            x=cx+offset
            figure(mesh,(x-w/2)/px,(h/2-floor)/(px*cos(tilt)),angle)
            feet.append((x,floor+.9,1))
        label(f'man{i}b',(cx-w/2)/px,(h/2-floor-37)/px,34/px,tilt,ink)
    backdrop(w,h,w/px,tilt,feet)
    render_to(folder/'sheet.png')

def distance(folder,postfix=''):
    # 45 degrees vertical field of view. Two back rows at measured depths
    # as well as mixed-team comparison through a real perspective camera.
    w,h=1200,750
    s=start(w,h,6,samples=10)
    s.camera.data.type='PERSP'
    s.camera.data.lens=36/(2*math.tan(math.radians(22.5))*w/h)
    s.camera.location=(0,0,1.75)
    s.camera.rotation_euler.x=math.radians(78)
    for i in range(6):
        mesh=character(folder,i)
        row,col=divmod(i,3)
        ob=figure(mesh,[-2.65,-.55,1.55,-1,.3,1.66][i],0,[179,167,198,198,170,188][i])
        ob.location.y=8-row*3
    s.world=bpy.data.worlds.new('Sand')
    s.world.use_nodes=True
    s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.88,.82,.71,1)
    s.render.film_transparent=False
    render_to('tmp/distance'+postfix+'.png')
    for o in list(s.objects):
        if o.type=='MESH':o.hide_render=True
    for i,(who,x,d,angle) in enumerate([(0,-1.38,5,195),(3,1.38,5,158),(1,-.87,8,-12),(4,.87,8,8)]):
        mesh=character(folder if i<2 else None,who)
        ob=figure(mesh,x,0,angle)
        ob.location.y=d
    render_to('tmp/teams'+postfix+'.png')

def closeup(folder):
    s=start(1470,430,1.77,samples=12)
    for n,i in enumerate((0,1,4)):
        mesh=character(folder,i)
        for row,angle in enumerate((30,)):
            figure(mesh,(n-1)*.59,-1.187,angle)
    render_to('tmp/edges.png')

def readback(folder):
    """Import as glTF (including the skin) and render a frame from each of
    six different actions. The cast and the camera here are proof-only."""
    s=start(1850,1210,5.3,.03,8)
    for i,pose in enumerate(('ready','serve','pass','set','cheer','spike')):
        for obj in bpy.context.selected_objects:obj.select_set(False)
        old=set(bpy.data.objects)
        path=folder/f'man{i}b.glb'
        result=bpy.ops.import_scene.gltf(filepath=str(path.resolve()),merge_vertices=True)
        assert result=={'FINISHED'}
        new=set(bpy.data.objects)-old
        arm=next(obj for obj in new if obj.type=='ARMATURE')
        person=next(obj for obj in new if obj.type=='MESH' and len(obj.data.polygons)>5000)
        print('Imported',path.name,len(arm.data.bones),'bones',len(person.data.polygons),'faces')
        anim=arm.animation_data
        assert len(person.data.polygons)==len(Glb(path).arr("idx"))//3
        assert len(anim.nla_tracks)==13 and len(arm.data.bones)==14
        action=next(t.strips[0].action for t in anim.nla_tracks if t.name.startswith(pose))
        anim.action=action
        if len(action.slots):anim.action_slot=action.slots[0]
        anim.use_nla=False
        first,last=action.frame_range
        s.frame_set(round(.56*first+.44*last))
        bpy.context.view_layer.update()
        obj=person.evaluated_get(bpy.context.evaluated_depsgraph_get())
        geo=bpy.data.meshes.new_from_object(obj)
        geo.transform(obj.matrix_world)
        geo.materials.clear()
        tex=Path(f'tmp/loading{i}.jpg')
        tex.write_bytes(Glb(path).image())
        geo.materials.append(emission(tex))
        for ob in new:ob.hide_render=True
        # Fit each preview to its cell without altering the imported model.
        actor=figure(geo,0,0,[160,25,185,5,205,145][i])
        bpy.context.view_layer.update()
        co=np.array([list(actor.matrix_world@v.co) for v in geo.vertices])
        span=np.ptp(co,axis=0)
        size=min(1.6/span[0],1.63/span[2])
        center=(co.max(0)+co.min(0))/2
        actor.scale=(size,)*3
        actor.location=((i%3-1)*1.74-size*center[0],0,.852-(i//3)*1.7-size*center[2])
    render_to(f'tmp/pose-{folder.name}.png')
