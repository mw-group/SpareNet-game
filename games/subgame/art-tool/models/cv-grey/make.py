"""Run via node blender.mjs make.py [preview | final | mesh]."""
import bpy,sys,os,math,json,subprocess
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0,str(root))
mode=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for folder in ('tmp','out','renders'):Path(folder).mkdir(exist_ok=True)
from meshgen import build,conform
from layout import plan
def stage(*cmd):
    env=os.environ.copy()
    env.update(TMPDIR=str(root/'tmp'),MAGICK_TEMPORARY_PATH=str(root/'tmp'),MAGICK_THREAD_LIMIT='1',OMP_NUM_THREADS='1')
    env.pop('PYTHONHOME',None);env.pop('PYTHONPATH',None)
    env['PATH']='/opt/homebrew/bin:/usr/bin:/bin:'+env.get('PATH','')
    subprocess.run(cmd,cwd=str(root),env=env,check=True)
if not ('preview' in mode or 'mesh' in mode) or not Path('tmp/rays.jsonl').exists():
    stage('/bin/sh','check.sh')
    stage('python3','paint.py')
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
def v(p):return Vector((p[0],-p[2],p[1]))
mat=bpy.data.materials.new('Quarry')
mat.use_nodes=True
mat.use_backface_culling=True
tree=mat.node_tree
tex=tree.nodes.new('ShaderNodeTexImage')
tex.image=bpy.data.images.load(str(root/'tmp/grid.jpg'))
bs=tree.nodes.get('Principled BSDF')
bs.inputs['Roughness'].default_value=1
tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
shapes=conform(build())
tri=0
for name,faces in shapes.items():
    verts={}
    fs=[]
    for face,st in faces:
        fs.append([verts.setdefault(p,len(verts)) for p in face])
    m=bpy.data.meshes.new(name)
    m.from_pydata([v(pt) for pt in verts],[],fs)
    m.update()
    ob=bpy.data.objects.new(name,m)
    scene.collection.objects.link(ob)
    uv=m.uv_layers.new(name='Paint')
    for poly,(_,st) in zip(m.polygons,faces):
        for j,coord in zip(poly.loop_indices,st):uv.data[j].uv=coord
    ob.data.materials.append(mat)
    m.calc_loop_triangles()
    tri+=len(m.loop_triangles)
print('Model',tri,'triangles')
plan['ways']=list(map(json.loads,open('tmp/ways.jsonl')))
ways={k['name']:k for k in plan['ways']}
for k,l in [('A','north'),('B','south')]:
    a,b=ways['robbers-1-mid'],ways['cross-'+l]
    plan['ways'].append(dict(name='robbers-gallery-'+k,points=a['points']+b['points'][1:],length=round(a['length']+b['length'],4),time=round(a['time']+b['time'],5)))
plan['sights']=list(map(json.loads,open('tmp/rays.jsonl')))
with open('out/plan.json','w') as f:json.dump(plan,f,ensure_ascii=False,indent=2)
bpy.ops.export_scene.gltf(filepath=str(root/'out/cv-grey.glb'),export_format='GLB',export_yup=True,export_texcoords=True,export_normals=True,export_materials='EXPORT',export_image_format='JPEG',export_jpeg_quality=98,export_keep_originals=False,export_cameras=False,export_lights=False,export_animations=False,export_morph=False)
from package import unlit
unlit("out/cv-grey.glb")
# Colour-only look through a pinhole camera.
em=tree.nodes.new('ShaderNodeEmission')
tree.links.new(tex.outputs['Color'],em.inputs['Color'])
tree.links.new(em.outputs[0],tree.nodes.get('Material Output').inputs['Surface'])
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.samples=2 if 'preview' in mode else 5
scene.cycles.use_denoising=False
scene.cycles.max_bounces=0
scene.cycles.pixel_filter_type='BOX'
scene.world=bpy.data.worlds.new('Sky')
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.465,.666,.81,1)
scene.view_settings.view_transform='Standard'
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
cam=bpy.data.cameras.new('Survey')
ob=bpy.data.objects.new('Survey',cam)
scene.collection.objects.link(ob)
scene.camera=ob
cam.clip_start=.04;cam.clip_end=500
def frame(name,p,q,lens,w=1600,h=900,ortho=False):
    ob.location=v(p)
    ob.rotation_euler=(v(q)-v(p)).to_track_quat('-Z','Y').to_euler()
    cam.type='ORTHO' if ortho else 'PERSP'
    if ortho:cam.ortho_scale=lens
    else:cam.lens=lens
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    scene.render.filepath=str(root/('renders/'+name+'.png'))
    bpy.ops.render.render(write_still=True)
views={
'gate':((-29.45,1.65,1.1),(-22,2.35,6.35),17),
'yard':((-12.6,1.65,-2.42),(-2.7,4.05,-.8),15.2),
'vault':((3.72,1.65,-13.65),(-5.7,2.57,-19.73),18.5),
'lab':((17.9,1.65,-21.25),(16.65,1.98,-13.8),17),
'turbine':((-1.05,1.65,13.35),(-2.8,2.12,20.4),15.6),
'tunnel':((-26.4,-.85,16.12),(-20,-.4,18.37),18)}
if 'mesh' not in mode:
    for name,(p,q,lens) in views.items():
        frame(name,p,q,lens,*((960,540) if 'preview' in mode else (1600,900)))
    scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.012,.02,.028,1)
    for name,p,sz in [('front',(0,43,75),68),('back',(0,43,-75),68),('west',(-80,46,0),79),('east',(80,46,0),79),('axon',(-56,69,39),83),('top',(0,100,.00001),66)]:
        frame(name,p,(0,1,0),sz,1440,1100 if name in ('top','axon') else 860,True)
if not ('mesh' in mode or 'preview' in mode or 'build' in mode):
    stage('python3','publish.py')
