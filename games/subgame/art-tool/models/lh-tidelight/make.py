"""Rebuild with node blender.mjs make.py
Optional preview passes after -- are ref, bones, quick, moves and detail.
The rebuild uses the supplied GLB and the saved concept as art sources.
"""
import bpy, os, sys
from mathutils import Vector,Matrix
from math import radians, pi
root=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,root)
def path(s): return os.path.join(root,s)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
args=[a for a in args if a!='--']
for directory in ['tmp','out']:os.makedirs(path(directory),exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
S.render.fps=24
bpy.ops.import_scene.gltf(filepath=path('refs/kid.glb'),bone_heuristic='BLENDER')
arm=next(o for o in S.objects if o.type=='ARMATURE')
arm.data.pose_position='REST'
def render(name,objects,angles,width,height,scale,center,vertex=False):
    S.render.engine='BLENDER_WORKBENCH'
    sh=S.display.shading;sh.light='FLAT';sh.color_type='VERTEX' if vertex else 'TEXTURE'
    sh.show_specular_highlight=False;sh.show_shadows=False;sh.show_cavity=False
    S.display.render_aa='16'
    S.view_settings.view_transform='Standard'
    S.world=bpy.data.worlds.new('Background');S.world.color=(.38,.46,.54)
    S.render.resolution_x=width;S.render.resolution_y=height;S.render.resolution_percentage=100
    cam=bpy.data.cameras.new("camera");cam.type='ORTHO';cam.ortho_scale=scale
    o=bpy.data.objects.new('cam',cam);S.collection.objects.link(o);S.camera=o
    o.location=(0,-10,0);o.rotation_euler[0]=pi/2
    temp=[]
    for obj in objects:
        obj.hide_render=True
        for i,(ang,tilt) in enumerate(angles):
            ob=bpy.data.objects.new('preview',obj.data);S.collection.objects.link(ob)
            ob.matrix_world=Matrix.Translation(((i+.5-len(angles)*.5)*scale/len(angles),0,0))@Matrix.Rotation(radians(tilt),4,'X')@Matrix.Rotation(radians(ang),4,'Z')@Matrix.Translation(-Vector(center))@obj.matrix_world
            temp.append(ob)
    S.render.filepath=path(name+'.png')
    bpy.ops.render.render(write_still=True)
    for ob in temp+[o]:bpy.data.objects.remove(ob,do_unlink=True)
if 'ref' in args:
    print('ARGS',args)
    bpy.context.view_layer.update()
    for b in arm.data.bones: print(b.name,*[tuple(round(c,4) for c in v) for v in [b.head_local,b.tail_local]])
    print([(a.name,list(a.frame_range)) for a in bpy.data.actions])
    obs=[o for o in S.objects if o.name in ('body','face','frame')]
    for o in obs: print(o.name,o.matrix_world,o.data.color_attributes.active_color)
    render('tmp/reference',obs,[(0,0),(90,0),(180,0),(270,0),(-140,17)],1850,620,8.4,(0,0,1.18),True)
if 'bones' in args: import pose;pose.check(path('refs/kid.glb'))
if not ('ref' in args or 'bones' in args):
    import sculpt as sc
    sc.geometry();sc.relax()
    import mesh,paint
    groups=mesh.build()
    import weights
    weights.refine(groups,path)
    assert not mesh.diagnose(groups,verbose=True)
    tex=paint.bake(groups,path,'quick' in args)
    obs=mesh.objects(groups,arm,tex)
    render('tmp/turn',obs,[(0,0),(-90,0),(180,0),(46,5),(-140,15)],2000,630,8.46,(0,0,1.18))
    if 'detail' in args:render('tmp/detail',obs,[(0,0),(58,0),(-108,6),(165,4)],2400,905,4.26,(0,0,1.43))
    if 'moves' in args: import proofs;proofs.turn(groups,obs,path,render)
    if not args or 'export' in args:
        import package,inspectgeo
        inspectgeo.audit(groups)
        package.export(arm,obs,path)
    if not args or 'sheet' in args:
        import sheet
        sheet.draw(path)
    if not args or 'verify' in args or 'export' in args:
        import verify
        verify.report(path)
