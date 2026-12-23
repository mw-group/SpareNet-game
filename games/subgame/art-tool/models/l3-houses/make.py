"""From this folder run node blender.mjs make.py
Optional trailing argument cottages, stone or props for a partial proof."""
import sys,os
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root); sys.path.insert(0,root)
import bpy,bmesh
import numpy as np
from math import *
from mathutils import Vector,Matrix
import palette
from cottages import cottage
extra=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
phase=next((x for x in extra if x in ['cottages','stone','props','lod']),'all')
scene=bpy.context.scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.view_settings.view_transform='Standard'
scene.view_settings.look='None'
scene.world=bpy.data.worlds.new('World')
scene.world.color=(.88,.832,.725)
def savejpeg(at):
    im=bpy.data.images.new('paint',width=1024,height=1024,alpha=False)
    im.colorspace_settings.name='Non-Color'
    im.pixels.foreach_set(np.concatenate([at[::-1]/255,np.ones((1024,1024,1))],axis=2).astype('f').ravel())
    im.update()
    scene.render.image_settings.file_format='JPEG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.image_settings.quality=98
    scene.view_settings.view_transform='Raw'
    im.save_render(os.path.abspath('tmp/set.jpg'),scene=scene)
    scene.view_settings.view_transform='Standard'
    scene.render.image_settings.file_format='PNG'
    return bpy.data.images.load(os.path.abspath('tmp/set.jpg'))
def build(s):
    me=bpy.data.meshes.new(s.name);me.from_pydata(s.points,[],[a for a,_,_ in s.faces])
    tex=me.uv_layers.new()
    tex.data.foreach_set('uv',np.array([(u,1-v) for _,q,_ in s.faces for (u,v) in q],dtype='f').ravel())
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='BEAUTY',ngon_method='BEAUTY')
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(me);bm.free()
    me.update()
    if not s.name.endswith("-far"):
        from trim import finish
        finish(me)
    me.materials.append(paint)
    ob=bpy.data.objects.new(s.name,me)
    bpy.context.collection.objects.link(ob)
    return ob
def export(ob):
    name=ob.name
    ob.select_set(True)
    bpy.context.view_layer.objects.active=ob
    ob.name='hard';ob.data.name='hard'
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('out/m3-'+name+'.glb'),export_format='GLB',use_selection=True,export_image_format='AUTO',export_yup=True,export_cameras=False,export_lights=False,export_texcoords=True,export_normals=True)
    ob.name=ob.data.name=name;ob.select_set(False)
def proof(objects,filename,angles,px=450):
    scene.render.engine='BLENDER_WORKBENCH'
    sh=scene.display.shading;sh.light='FLAT';sh.color_type='TEXTURE'
    sh.show_object_outline=False;sh.show_shadows=False;sh.show_cavity=False;sh.show_specular_highlight=False
    sh.background_type='WORLD'
    scene.display.render_aa='8'
    scene.render.resolution_percentage=100
    scene.render.resolution_x=px*len(angles)
    scene.render.resolution_y=px*len(objects)
    camdata=bpy.data.cameras.new('flat')
    cam=bpy.data.objects.new('flat',camdata);scene.collection.objects.link(cam)
    cam.location=(0,0,200);camdata.clip_end=500;camdata.type='ORTHO'
    camdata.ortho_scale=max(len(angles),len(objects))*10
    scene.camera=cam
    copies=[]
    for j,o in enumerate(objects):
        o.hide_render=True
        vs=np.array([v.co[:] for v in o.data.vertices])
        for i,(az,el) in enumerate(angles):
            mat=Matrix.Rotation(radians(el-90),4,'X')@Matrix.Rotation(radians(-az),4,'Z')
            xy=vs@np.array(mat)[:3,:3].T
            size=9.45/np.max(np.ptp(xy[:,:2],axis=0))
            ctr=(xy.max(0)+xy.min(0))/2
            pos=Vector(((i-(len(angles)-1)/2)*10,((len(objects)-1)/2-j)*10,0))
            cp=bpy.data.objects.new('test',o.data)
            scene.collection.objects.link(cp)
            cp.matrix_world=Matrix.Translation(pos-Vector(ctr)*size)@Matrix.Scale(size,4)@mat
            copies.append(cp)
    scene.render.filepath=os.path.abspath('tmp/'+filename+'.png')
    bpy.ops.render.render(write_still=True)
    for item in copies+[cam]:bpy.data.objects.remove(item,do_unlink=True)
    for o in objects:o.hide_render=False
paint=bpy.data.materials.new('set')
paint.use_nodes=True;paint.use_backface_culling=True
t=paint.node_tree.nodes.new('ShaderNodeTexImage');paint.node_tree.nodes.active=t
paint.node_tree.links.new(t.outputs[0],paint.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
at=palette.create()
models=[]
if phase in ('all','cottages','lod'):models+=[cottage(),cottage(True)]
if phase in ('all','stone','lod'):
    from sandstone import seamark,gate,room
    models+=[seamark(),gate(),room()]
if phase in ('all','props','lod'):
    from treasures import wheel,shutter,bell
    models+=[bell(),wheel(),shutter()]
obs={}
for s in models:
    from sculpt import sew
    sew(s)
    ee=s.check()
    open('tmp/'+s.name+'.txt','w').write('\n'.join(map(str,ee)))
    obs[s.name]=build(s)
if phase in ('all','lod'):
    from distance import distant
    for s in distant(obs,at):
        s.check()
        obs[s.name]=build(s)
t.image=savejpeg(at)
if "contacts" in extra:
    from contact import contacts
    for ob in obs.values():contacts(ob)
for ob in obs.values():export(ob)
if phase=='all':
    from board import compose
    compose(obs,proof)
else:
    proof([ob for name,ob in obs.items() if (phase!='lod' or name.endswith('-far'))],phase,[(0,7),(35,16),(94,2),(205,12)],505)
if phase=='all':
    from validate import notes
    notes()
