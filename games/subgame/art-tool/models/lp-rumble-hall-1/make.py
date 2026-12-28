import bpy, os, sys
from mathutils import Vector
root=os.path.dirname(os.path.realpath(__file__))
os.chdir(root)
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
sys.path.insert(0,root)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def camera():
    c=bpy.data.cameras.new('View')
    sc.camera=bpy.data.objects.new('View',c)
    sc.collection.objects.link(sc.camera)
    c.clip_start=.035
    sc.view_settings.view_transform='Standard'
    sc.render.engine='BLENDER_WORKBENCH'
    s=sc.display.shading
    s.light='FLAT'
    s.color_type='VERTEX'
    s.show_specular_highlight=False
    s.show_shadows=False
    s.show_cavity=False
    sc.display.render_aa='8'
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
def view(name,eye,look,lens=20,w=1100,h=600):
    c=sc.camera
    c.location=eye
    c.rotation_euler=(Vector(look)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    c.data.lens=lens
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.filepath=os.path.abspath('tmp/'+name+'.png')
    bpy.ops.render.render(write_still=True)
if 'ref' in args:
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('refs/hall1.glb'))
    for o in list(sc.objects):
        print(o.name,o.dimensions,o.location, list(o.data.color_attributes))
    camera()
    view('ref1',(0,6,1.6),(0,-15,1.5))
    view('ref2',(0,-20,1.5),(0,0,1.35))
    view('ref3',(-3.8,-10,1.3),(1,-17,1.6),16)
    view('ref4',(0,0,1.6),(0,6,1.55),16)
else:
    import hall
    hall.build()
    from export import save
    save()
    camera()
    sc.display.shading.color_type='TEXTURE'
    sc.display.shading.background_type='VIEWPORT'
    sc.display.shading.background_color=(.067,.103,.195)
    sc.world=bpy.data.worlds.new('Blue hour')
    sc.world.color=(.069,.10,.182)
    def run_views():
        view('inside',(0,4,1.32),(0,-9,.97),19,1500,830)
        view('play',(0,1.15,1.17),(0,-9,.86),17,1420,810)
        view('return',(-.05,3.28,.96),(1.35,1.65,.4),32,1100,680)
        view('back',(0,-16.7,1.28),(0,2,1.26),19,1200,630)
        view('deck',(-.315,-14.58,.986),(0,-17.5,.891),27,1080,620)
    run_views()
    view("side",(11,1,3.6),(0,-6,1.4),19,1280,680)
    view("near",(0,5.38,1.35),(0,-10,1.05),21,1600,878)
    view("right",(-1.67,1.56,.65),(-2.555,-.95,1.6),21,1000,680)
    import verify
    verify.finish()
    # Sheet photography from a clean import of the final glTF, including its embedded JPEG.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/hall1.glb'))
    for o in sc.objects:
        m=o.data.materials[0]
        nodes=m.node_tree.nodes
        nodes.active=next(n for n in nodes if n.type=='TEX_IMAGE')
        assert tuple(nodes.active.image.size)==(2048,2048)
    camera()
    sc.display.shading.color_type='TEXTURE'
    sc.render.film_transparent=True
    sc.display.render_aa='32'
    sc.world=bpy.data.worlds.new('Indigo')
    sc.world.color=(.016,.028,.084)
    view('hero',(0,4.90,1.29),(0,-11,.60),20.1,2400,1320)
    view('home',(0.19,-16.65,1.39),(0,0,1.16),17,1216,656)
    view('carousel',(-.13,3.17,1.17),(1.35,1.64,.422),31,940,656)
    view('marquee',(-.78,-14.35,1.10),(0,-17.52,.862),32,1012,656)
    c=sc.camera.data
    c.type='ORTHO'
    c.ortho_scale=35.4
    view('port',(-30,-19,9),(0,-7.25,1.58),26,2400,582)
    view('starboard',(36,-14,13),(0,-7.25,1.58),26,2400,582)
    view('oblique',(-8.6,11,6.4),(0,-5,1),22,1600,920)
    import subprocess
    subprocess.run(['python3','plate.py'],check=True)
