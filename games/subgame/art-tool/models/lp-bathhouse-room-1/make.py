"""Run with node blender.mjs make.py to build and verify all three outputs.
Use -- ref to inspect the original room or -- quick to reuse the baked atlas.
"""
import bpy,sys,os,math
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
for folder in ('out','tmp'):
    (root/folder).mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print('args',args)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def camera():
    global cam
    cam=bpy.data.objects.new('View',bpy.data.cameras.new('View'))
    sc.collection.objects.link(cam)
    sc.camera=cam
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.view_settings.view_transform='Standard'
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.render_aa='8'
    st=sc.display.shading
    st.light='FLAT'
    st.color_type='VERTEX' if 'ref' in args else 'TEXTURE'
    st.show_object_outline=False
    st.show_specular_highlight=False
    st.show_shadows=False
    st.background_type='WORLD'
    sc.world=bpy.data.worlds.new('Day')
    sc.world.color=(.68,.82,.92)
def shot(name,pos,target,w=1050,h=665,lens=24,ortho=None):
    cam.location=pos
    cam.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO' if ortho else 'PERSP'
    if ortho: cam.data.ortho_scale=ortho
    cam.data.lens=lens
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.filepath=str(root/('tmp/'+name+'.png'))
    bpy.ops.render.render(write_still=True)
if 'ref' in args:
    bpy.ops.import_scene.gltf(filepath=str(root/'refs/room1.glb'))
    camera()
    shot('ref_top',(0,0,22),(0,0,0),820,1080,ortho=18)
    shot('ref_1',(0,-4.6,1.65),(0,0,.9))
    shot('ref_2',(3.4,5.8,2.5),(-.8,-1,.5))
    shot('ref_side',(-12,-18,12),(0,0,.65),1100,910,ortho=20.8)
else:
    import subprocess
    sys.path.insert(0,str(root))
    if 'quick' not in args:
        subprocess.run(['python3','pigment.py'],check=True)
    from model import *
    ground()
    tex=bpy.data.images.load(str(root/'tmp/atlas.jpg'))
    hard=solid.build('hard','hard','solid',tex)
    if shine.count(): light=shine.build('hard-light','hard.001','lit_shine',tex)
    camera()
    shot('court',(0,-4.6,1.65),(0,0,.9),1152,720)
    shot('air',(10,-12,17),(0,0,0),1100,960,ortho=20.5)
    shot('corner',(-.04,2,1.41),(-2.4,4.7,.28),1000,660,33)
    shot('wall',(1.75,-3.7,1.32),(4.36,2.66,1.12),1100,730,28)
    shot('lantern',(.95,1.48,1.15),(3.23,3.5,.78),1000,800,47)
    shot('towel',(.98,3.3,.79),(2.2,4.5,.17),920,600,55)
    shot('bucket',(-1,3.41,.72),(-2.2,4.47,.17),920,600,55)
    import test
    test.check(hard,light)
    bpy.ops.export_scene.gltf(filepath=str(root/'tmp/working.glb'),export_format='GLB',export_texcoords=True,export_normals=True,export_tangents=False,export_vertex_color='NONE',export_cameras=False,export_lights=False,export_image_format='AUTO',export_yup=True,export_morph=False,export_animations=False)
    shot('back',(0,4.63,1.89),(.23,0,.68),1000,640,24)
    shot('left',(-4.48,1.95,1.41),(.14,-.55,.78),980,600,22)
    shot('right',(4.23,2.39,1.7),(-.39,.4,.39),980,600,22)
    shot('exterior',(-12,15,10),(0,0,.6),1120,800,ortho=20.36)
    subprocess.run(['python3','package_model.py'],check=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=str(root/'out/room1.glb'))
    for mat in bpy.data.materials:
        if mat.node_tree is not None:
            for nd in mat.node_tree.nodes:
                if nd.type=='TEX_IMAGE':
                    mat.node_tree.nodes.active=nd
    camera()
    sc.display.render_aa='32'
    sc.render.film_transparent=True
    shot('overview',(-17,12.5,16.8),(0,0,.5),2560,1792,ortho=21.26)
    sc.render.film_transparent=False
    shot('game',(-.21,-4.55,1.96),(.12,.41,.925),2016,1040,25)
    shot('detail',(.81,1.28,1.39),(2.95,3.4,.731),984,1040,58)
    subprocess.run(['python3','sheet.py'],check=True)
