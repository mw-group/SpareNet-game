"""Build the player with node blender.mjs make.py
Optional views after -- are ref, test, paint, portrait, playing, stress and contact.
Use -- check for the rest mesh inspection or -- diag for action checks in Blender.
"""
import bpy,os,sys
from mathutils import Vector,Matrix
from math import pi
DIR=os.path.dirname(os.path.abspath(__file__))
os.chdir(DIR)
os.makedirs('out',exist_ok=True)
sys.path.insert(0,DIR)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print('args',args,DIR)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def imp(path):
    bpy.ops.import_scene.gltf(filepath=os.path.join(DIR,path),bone_heuristic='BLENDER', guess_original_bind_pose=True)
    rig=next(o for o in sc.objects if o.type=='ARMATURE')
    rig.data.pose_position='REST'
    bpy.context.view_layer.update()
    return rig,bpy.data.objects['body']
def render_list(obj,views,path,w=1400,h=600,mode='TEXTURE'):
    cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('lens'))
    sc.collection.objects.link(cam)
    cam.data.type='ORTHO'
    sc.camera=cam
    cam.location=(0,-6,0)
    cam.rotation_euler[0]=pi/2
    cam.data.ortho_scale=views[0]
    for j,(a,e,x,y,z) in enumerate(views[1:]):
        o=obj.copy()
        o.data=obj.data
        o.modifiers.clear()
        o.parent=None
        sc.collection.objects.link(o)
        o.matrix_world=Matrix.Translation((x,0,z)) @ Matrix.Rotation(-e,4,'X') @ Matrix.Rotation(a,4,'Z') @ Matrix.Translation((0,0,y))
    obj.hide_render=True
    sc.render.engine='BLENDER_WORKBENCH'
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.resolution_percentage=100
    sc.display.shading.light='FLAT'
    sc.display.shading.color_type=mode
    sc.world=bpy.data.worlds.new('world')
    sc.world.color=(.39,.44,.47)
    sc.display.render_aa='16'
    sc.view_settings.view_transform='Standard'
    sc.render.filepath=os.path.join(DIR,path)
    bpy.ops.render.render(write_still=True)
def reference():
    rig,o=imp('refs/bakery1.glb')
    print(o.matrix_world,rig.matrix_world,o.dimensions,o.bound_box[:],o.data.color_attributes.keys())
    for b in rig.data.bones:print(b.name,tuple(round(v,4) for v in b.head_local),tuple(round(v,4) for v in b.tail_local))
    print('ACTIONS',[(a.name,a.frame_range[:]) for a in bpy.data.actions])
    render_list(o,[4.94]+[(a,0,-1.86+1.24*i,0,-o.dimensions.z/2) for i,a in enumerate([0,pi/2,pi,-pi/2])],'ref.png',1660,740,'VERTEX')

def make():
    rig,obj=imp('refs/bakery1.glb')
    import mesh
    base=mesh.build(obj)
    mesh.clearance(base)
    if 'test' in args:
        mesh.diagnostic(obj,base)
        render_list(obj,[4.4]+[(a,0,-1.65+1.1*i,0,-.84) for i,a in enumerate([0,pi/2,pi,-pi/4])],'study.png',1810,815,'VERTEX')
        return
    final(rig,obj,base)
def final(rig,obj,base):
    if 'check' in args:return
    import paint
    import stage,glb
    if 'poses' in args:return glb.verify_poses()
    if 'diag' in args:
        stage.diagnose(rig,obj,base[2])
        return
    tex=paint.generate(base)
    mat=bpy.data.materials.get('wax') or bpy.data.materials.new('wax')
    mat.use_nodes=True
    nt=mat.node_tree
    nt.nodes.clear()
    surf=nt.nodes.new('ShaderNodeEmission')
    node=nt.nodes.new('ShaderNodeTexImage');node.image=tex
    nt.links.new(node.outputs[0],surf.inputs[0])
    nt.links.new(surf.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    nt.nodes.active=node
    obj.data.materials.append(mat)
    glb.dump(obj)
    glb.audit()
    if 'paint' not in args:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        global sc
        sc=bpy.context.scene
        rig,obj=imp(glb.OUT)
        view=next((k for k in ['contact','stress','playing','portrait'] if k in args),'sheet')
        getattr(stage,view)(rig,obj)
        return
    render_list(obj,[4.4]+[(a,0,-1.65+1.1*i,0,-.84) for i,a in enumerate([0,pi/2,pi,-pi/4])],'preview.png',1936,814)
if 'ref' in args:reference()
else:make()
