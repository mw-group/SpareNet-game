"""Build and audit the seven Tallow props. Run node blender.mjs make.py from this directory."""
import os,sys,math
import bpy
from mathutils import Matrix
from math import pi
base=os.path.abspath(os.path.dirname(__file__))
os.chdir(base)
os.makedirs('out',exist_ok=True)
sys.path.insert(0,base)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
args=[a for a in args if a!='--']
keys=['door-gate','door-iron','door-wood','door-wax','pillar','seal','valve']
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
def render_set(folder,views,file,scale=1):
    cam=bpy.data.cameras.new('Study')
    eye=bpy.data.objects.new('Eye',cam);scene.collection.objects.link(eye)
    scene.camera=eye
    cam.type='ORTHO'
    cam.ortho_scale=max(2.4*len(keys),3.8*len(views))
    eye.rotation_euler=(pi/2,0,0)
    eye.location=(0,-28,0)
    scene.world=bpy.data.worlds.new('Ground')
    scene.world.color=(.065,.082,.112)
    W=scene.world
    W.use_nodes=True
    W.node_tree.nodes.get('Background').inputs[0].default_value=(.057,.072,.1,1)
    for i,key in enumerate(keys):
        bpy.ops.import_scene.gltf(filepath=base+'/'+folder+'/p-'+key+'.glb')
        objects=list(bpy.context.selected_objects)
        for ob in objects:
            mat=ob.data.materials[0]
            nodes=mat.node_tree.nodes
            out=next(n for n in nodes if n.type=='OUTPUT_MATERIAL')
            emit=nodes.new('ShaderNodeEmission')
            if folder=='refs':
                tex=nodes.new('ShaderNodeVertexColor')
                tex.layer_name=ob.data.color_attributes[0].name
            else:tex=next(n for n in nodes if n.type=='TEX_IMAGE')
            mat.node_tree.links.new(tex.outputs[0],emit.inputs[0])
            mat.node_tree.links.new(emit.outputs[0],out.inputs[0])
            for j,(az,el) in enumerate(views):
                copy=ob.copy()
                scene.collection.objects.link(copy)
                R=Matrix.Rotation(math.radians(el),4,'X') @ Matrix.Rotation(math.radians(az),4,'Z')
                ind=ordered.index(key);s=[1,1,1,1,1,2.05,2.05][ind]
                copy.matrix_world=Matrix.Translation(((i-(len(keys)-1)*.5)*2.4,0,(len(views)/2-.5-j)*3.8))@R@Matrix.Diagonal((s,s,s,1))@Matrix.Translation((0,0,-[1.58,1.55,1.55,1.5,1.7,.65,.63][ind]))@ob.matrix_world
            ob.hide_render=True;ob.select_set(False)
    scene.render.engine='CYCLES'; scene.cycles.samples=3; scene.cycles.use_denoising=False
    scene.render.resolution_x=int(len(keys)*240*scale);scene.render.resolution_y=int(380*len(views)*scale)
    scene.render.resolution_percentage=100;scene.render.filepath=base+'/'+file+'.png'
    scene.view_settings.view_transform='Standard'
    bpy.ops.render.render(write_still=True)
ordered=keys.copy()
if 'look' in args:
    keys=[k for k in keys if k in args]
    render_set('out',[(0,0),(53,12),(-126,-9)],'look',1.8)
elif 'detail' in args:
    import gallery;gallery.close()
elif 'range' in args:
    import gallery;gallery.far()
elif 'paint' in args:
    import paint;paint.create()
elif 'study' in args:
    render_set('out',[(0,0),(48,14),(90,0),(180,0),(-115,-18)],'study',1.14)
elif 'refs' in args:
    render_set('refs',[(0,0),(48,14),(180,0)],'reference')
else:
    import build
    build.run(args)
