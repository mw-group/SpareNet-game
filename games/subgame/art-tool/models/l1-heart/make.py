"""Run with node blender.mjs make.py. Options: study, flight, compare, sheet, build, proof."""
import os,sys,time
from pathlib import Path
start=time.monotonic()
root=Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0,str(root))
from paint import *
from pack import pack
from distant import bake
import preview
import bpy
from mathutils import Vector, Matrix
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[-1] if args else 'all'
def elapsed():
    return round(time.monotonic()-start,2)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.samples=3
scene.cycles.use_denoising=False
scene.cycles.max_bounces=0
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
scene.render.film_transparent=True
scene.view_settings.view_transform='Standard'
scene.view_settings.look='None'
scene.render.dither_intensity=0
def save_atlas(arr):
    pic=bpy.data.images.new('Wick',width=512,height=512,alpha=False)
    pic.colorspace_settings.name='Non-Color'
    pic.pixels.foreach_set(np.dstack((sat(arr/255),np.ones((512,512)))).astype('f').reshape(-1))
    pic.file_format='JPEG'
    pic.filepath_raw=str(root/'tmp/set.jpg')
    scene.render.image_settings.quality=99
    pic.save(quality=99)
    return bpy.data.images.load(pic.filepath_raw,check_existing=False)
def emission(tex):
    mat=bpy.data.materials.new('set')
    if not mat.use_nodes:mat.use_nodes=True
    tree=mat.node_tree
    tree.nodes.clear()
    emi=tree.nodes.new('ShaderNodeEmission')
    out=tree.nodes.new('ShaderNodeOutputMaterial')
    tree.links.new(emi.outputs[0],out.inputs[0])
    if hasattr(tex,'pixels'):
        img=tree.nodes.new('ShaderNodeTexImage');img.image=tex
        tree.links.new(img.outputs[0],emi.inputs[0])
    else:emi.inputs[0].default_value=(*tex,1)
    return mat
def blender_mesh(m):
    data=bpy.data.meshes.new(m.name)
    data.from_pydata(m.p,[],m.f)
    data.update()
    assert not data.validate(verbose=True)
    layer=data.uv_layers.new()
    layer.data.foreach_set('uv',(np.array(m.uv,dtype='f')/512.).ravel())
    data.update()
    for p in data.polygons:p.use_smooth=True
    return data
def place(data,mat,loc=(0,0,0),rot=None,scale=1):
    ob=bpy.data.objects.new(data.name,data)
    scene.collection.objects.link(ob)
    if len(data.materials)==0:data.materials.append(mat)
    ob.location=loc
    if rot is not None: ob.rotation_euler=rot.to_euler()
    ob.scale=(scale,)*3
    return ob
def orient(az,el,roll=0):
    return Matrix.Rotation(roll*pi/180,3,'Y')@Matrix.Rotation(el*pi/180,3,'X')@Matrix.Rotation(-az*pi/180,3,'Z')
def render(name,width,height,scale):
    cam=bpy.data.cameras.new('Print')
    cam.type='ORTHO'
    cam.ortho_scale=scale*max(width,height)/width
    cam.clip_end=10000
    ob=bpy.data.objects.new('Print',cam)
    scene.collection.objects.link(ob)
    ob.location=(0,-scale*2,0)
    ob.rotation_euler.x=pi/2
    scene.camera=ob
    scene.render.resolution_x=width
    scene.render.resolution_y=height
    scene.render.filepath=str(root/name)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(ob,do_unlink=True)
    print(name,elapsed(),flush=True)
def study():
    for j,(az,el) in enumerate([(0,5),(45,11),(90,4),(155,17),(180,3),(270,3),(320,19),(210,47)]):
        for data in models['heart']:
            place(data,ink,((j%4-1.5)*3.3,0,.15-(j//4)*3.6),orient(az,el))
    render('tmp/study.png',1664,908,13.2)
def flight():
    for j,(az,el) in enumerate([(90,2),(-79,22),(58,-13),(-121,43)]):
        place(models['bird'][0],ink,((j%2-.5)*.808,0,.54-j//2*.36),orient(az,el))
    for j,(az,el) in enumerate([(0,71),(167,-64)]):
        place(models['wing'][0],ink,((j-.5)*.805+(.307 if j else -.307),0,-.362),orient(az,el),1.39)
    render('tmp/flight.png',1500,1270,1.626)
def main():
    global ink,models
    for p in ('out','tmp'):Path(p).mkdir(exist_ok=True)
    if mode=='proof':
        return preview.proof(place,orient,emission,render)
    atlas_rgb=atlas(2)
    parts={'heart':[ribs(),post()],'bird':[bird()],'wing':[wing()]}
    parts['heart-far']=[distant(parts["heart"][0])]
    bake(atlas_rgb,parts['heart'],parts['heart-far'][0])
    tex=save_atlas(atlas_rgb)
    ink=emission(tex)
    models={name:[blender_mesh(m) for m in items] for name,items in parts.items()}
    print('Ready',elapsed())
    if mode in ('all','build'):
        for name,mm in models.items():pack(name,mm,'tmp/set.jpg')
    if mode in ('all','sheet'):preview.sheet(models,ink,place,orient,emission,render)
    elif mode=='compare':preview.comparison(models,ink,place,orient,emission,render)
    elif mode=="flight":flight()
    elif mode=="study":study()
    if mode=='all':
        from verify import verify
        verify()
        (root/'out'/'notes.md').write_text("""# Bramble heart and paper bird

| File | Triangles | Loose shells |
| --- | ---: | ---: |
| heart.glb | 1,496 | 2 |
| heart-far.glb | 120 | 1 |
| bird.glb | 90 | 1 |
| wing.glb | 24 | 1 |

Every file embeds the same 512 × 512 JPEG. The eight stems, roots, crown and claws share one continuous surface with 1,376 triangles. The letter bundle uses the other 120 triangles and the `lit_shine` material.

The near heart is open underneath. The closed far shell reaches the same depth. The sheet shows the plant above ground and includes a flight pose assembled from the separate bird and wing.

The crown and thorn tips look angular on the far shell. A slight silhouette change is still possible at 60 m. The wax and paper folds soften up close.
""",encoding='utf8')
if __name__=='__main__':main()
