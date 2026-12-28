"""Vesper billiard set. Run with node blender.mjs make.py for all deliverables.
Optional single steps: refs, study, export, audit, sheet.
"""
import os,sys
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0,str(root))
import bpy
from mathutils import Vector, Matrix

names=['cue-ebony','cue-maple','cue-plum','cue-sea','lamp']
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for workdir in ('tmp','out'):
    (root/workdir).mkdir(exist_ok=True)
scene=bpy.context.scene

def blank():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global scene
    scene=bpy.context.scene

def render_setup():
    scene.render.engine="CYCLES"
    scene.cycles.device='CPU'
    scene.cycles.samples=4
    scene.cycles.use_denoising=False
    scene.cycles.max_bounces=0
    scene.render.film_transparent=True
    scene.view_settings.view_transform='Standard'
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.world=bpy.data.worlds.new('Unlit')
    scene.world.color=(0,0,0)
    cd=bpy.data.cameras.new("Ortho")
    cd.type='ORTHO'
    scene.camera=bpy.data.objects.new('Ortho',cd)
    scene.collection.objects.link(scene.camera)
def emission(mat):
    t=mat.node_tree
    out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL')
    surf=t.nodes.new('ShaderNodeEmission')
    tex=next(n for n in t.nodes if n.type=='TEX_IMAGE')
    t.links.new(tex.outputs['Color'],surf.inputs[0])
    t.links.new(surf.outputs[0],out.inputs[0])

def load(folder):
    objs=[]
    for name in names:
        bpy.ops.import_scene.gltf(filepath=str(root/folder/(name+'.glb')),merge_vertices=False)
        ob=bpy.data.objects[name]
        objs.append(ob)
        emission(ob.active_material)
    return objs

def snap(name,obs,look,center,span,w,h,up=(0,0,1),spp=4):
    for ob in scene.objects:
        if ob.type in ['MESH','FONT']: ob.hide_render=ob not in obs
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    scene.cycles.samples=spp
    cam=scene.camera
    cam.data.ortho_scale=span*max(w,h)/w
    z=Vector(look).normalized()
    x=Vector(up).cross(z).normalized()
    y=z.cross(x)
    cam.matrix_world=Matrix([x,y,z]).transposed().to_4x4()
    cam.location=Vector(center)+z*6
    scene.render.filepath=str(root/'tmp'/(name+'.png'))
    bpy.ops.render.render(write_still=True)

def reference():
    blank()
    render_setup()
    obs=load('refs')
    for i,ob in enumerate(obs[:-1]):
        ob.location.z=0.11-i*.074
    snap('originals',obs[:-1],(1,0,0),(0,.73,0),1.54,1680,345)
    lamp=obs[-1:]
    snap('oldlamp',lamp,(0,-1,.12),(0,0,1.69),2.24,1080,740)
    snap('oldlampbelow',lamp,(.44,-1,-.48),(0,0,1.23),2.18,1250,470)

def inspectmesh(ob):
    import bmesh
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    print('nonmanifold',sum(not e.is_manifold for e in bm.edges),'bad orientation',sum(not e.is_contiguous for e in bm.edges),'signedVolume',bm.calc_volume(signed=True))
    print('dim',ob.dimensions[:])
    bm.free()

def build():
    import model,paint
    blank()
    im=paint.bake(root,2)
    obs=[]
    for i,key in enumerate(names):
        mat=bpy.data.materials.new(key+'_shine')
        t=mat.node_tree
        bsdf=t.nodes.get('Principled BSDF')
        bsdf.inputs['Metallic'].default_value=0
        bsdf.inputs['Roughness'].default_value=.5
        tex=t.nodes.new('ShaderNodeTexImage')
        tex.image=im
        t.links.new(tex.outputs[0],bsdf.inputs['Base Color'])
        ob=(model.cue(i) if i<4 else model.lamp()).object(key,mat)
        inspectmesh(ob)
        obs.append(ob)
    return obs

def previews(obs):
    render_setup()
    for ob in obs:emission(ob.active_material)
    lamp=obs[-1:]
    snap('above',lamp,(-.44,-1,.33),(0,0,1.188),2.15,1600,620,spp=10)
    snap('below',lamp,(.52,1,-.38),(0,0,1.194),2.06,1600,650,spp=10)
    snap('face',lamp,(0,-1,.035),(0,0,1.208),.66,760,562,spp=12)
    snap('front',lamp,(0,-1,0),(0,0,1.6975),2.21,1270,886,spp=9)

def cue_previews(obs):
    group=obs[:-1]
    for i,ob in enumerate(group):
        ob.location.z=.117-i*.078
    snap('cues',group,(1,0,0),(0,.73,0),1.53,1820,372,spp=12)
    snap('backs',group,(-1,0,0),(0,1.1,0),.78,1700,678,spp=12)
    snap('cuetip',group,(1,-.45,.06),(0,.074,0),.191,550,860,spp=12)
    snap('butt',group,(1,.63,.06),(0,1.311,0),.346,1000,856,spp=12)

def study(obs):
    lamp=obs[-1:]
    snap('end',lamp,(1,-.01,-.025),(0,0,1.164),.602,640,542,spp=16)
    snap('far',lamp,(.196,-1,-.18),(0,0,1.69),2.42,380,264,spp=16)
    snap('reverse',lamp,(-.24,1,-.31),(0,0,1.186),2.16,1440,420,spp=12)
    group=obs[:-1]
    for i,ob in enumerate(group):
        ob.location.z=0
        ob.location.x=.105-.07*i
    snap('cuefront',group,(0,-1,0),(0,0,0),.283,750,120,spp=12)
    snap('cuerear',group,(0,1,0),(0,0,0),.283,750,120,spp=12)
    snap('quarters',group,(0,.46,-1),(0,1.06,0),.795,1550,600,(1,0,0),spp=12)

def export(obs):
    for ob in obs:
        bpy.ops.object.select_all(action='DESELECT')
        ob.select_set(True)
        bpy.context.view_layer.objects.active=ob
        ok=bpy.ops.export_scene.gltf(
            filepath=str(root/'out'/(ob.name+'.glb')),export_format='GLB',
            use_selection=True,export_apply=True,export_yup=True,
            export_image_format='AUTO',export_jpeg_quality=98,
            export_texcoords=True,export_normals=True,
            export_materials='EXPORT',export_animations=False,export_morph=False,
            export_skins=False,export_lights=False,export_cameras=False,
            export_draco_mesh_compression_enable=False)
        assert 'FINISHED' in ok

def presentation():
    import plate
    blank()
    render_setup()
    obs=load('out')
    plate.view_files(root,names,snap,obs)
    plate.sheet(root,names)

def main():
    steps=args or ['export','audit','sheet']
    if 'refs' in steps:
        reference()
    if 'export' in steps:
        export(build())
    if 'audit' in steps:
        import audit
        audit.audit(root,names)
    if 'sheet' in steps:
        presentation()
    if 'study' in steps:
        obs=build()
        previews(obs)
        cue_previews(obs)
        study(obs)

main()
