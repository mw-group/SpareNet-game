"""Rebuild with node blender.mjs make.py
Optional inspection arguments: ref, test, detail, range, macro, poses, more, check.
The shader sources are the two paintings saved alongside this script.
"""
import bpy,os,sys,math,mathutils, numpy as np
from mathutils import Vector,Matrix
from math import sin,cos,pi
wd=os.path.dirname(os.path.abspath(__file__))
os.chdir(wd)
os.makedirs("tmp",exist_ok=True)
os.makedirs("out",exist_ok=True)
sys.path.insert(0,wd)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=24
def read(path):
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path),bone_heuristic='BLENDER')
    arm=bpy.data.objects['chandler']
    arm.data.pose_position='REST'
    bpy.context.view_layer.update()
    return arm
def camera(w,h,scale,z,ang=0):
    sc=bpy.context.scene; sc.render.engine='CYCLES'
    sc.cycles.samples=3
    sc.cycles.use_denoising=False
    sc.view_settings.view_transform='Standard'
    sc.world=bpy.data.worlds.new('Backdrop')
    sc.world.color=(.055,.069,.095)
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.resolution_percentage=100
    bpy.ops.object.camera_add(location=(12*sin(ang),-12*cos(ang),z),rotation=(pi/2,0,ang))
    sc.camera=bpy.context.object
    sc.camera.data.type='ORTHO'
    sc.camera.data.ortho_scale=scale
def render(name):
    sc=bpy.context.scene; sc.render.filepath=os.path.abspath(name+'.png')
    bpy.ops.render.render(write_still=True)
def emit(m,node):
    nt=m.node_tree
    em=nt.nodes.new('ShaderNodeEmission')
    nt.links.new(node.outputs[0],em.inputs[0])
    nt.links.new(em.outputs[0],nt.nodes.get('Material Output').inputs[0])
def ref():
    arm=read('refs/chandler.glb')
    for b in arm.data.bones: print(b.name,tuple(round(v,4) for v in b.head_local),tuple(round(v,4) for v in b.tail_local))
    for a in bpy.data.actions: print(a.name,a.frame_range)
    for name in ['body','glow','shell']:
        ob=bpy.data.objects[name]
        c=ob.data.color_attributes[0]
        m=ob.data.materials[0]
        n=m.node_tree.nodes.new("ShaderNodeVertexColor")
        n.layer_name=c.name
        emit(m,n)
        vv=ob.data.vertices
        links=[set() for v in vv]
        for e in ob.data.edges:
            i,j=e.vertices
            links[i].add(j)
            links[j].add(i)
        unseen=set(range(len(vv)))
        while unseen:
            i=unseen.pop()
            island={i}
            q=[i]
            while q:
                more=links[q.pop()]&unseen
                unseen-=more
                island|=more
                q+=list(more)
            x=np.array([vv[j].co for j in island])
            print(name,len(island),x.min(0).round(3),x.max(0).round(3))
        for i,an in enumerate([0,-pi/2,-pi,-.72]):
            copy=ob.copy()
            sc.collection.objects.link(copy)
            copy.rotation_mode='XYZ'; copy.rotation_euler[2]=an
            copy.location.x=[-4.18,-1.88,.5,3.56][i]
        ob.hide_render=True
    camera(1680,670,11.8,1.95)
    render('tmp/old')
if 'ref' in args: ref()
if not 'ref' in args:
    import sculpture as S
    model=S.model()
    if 'reuse' not in args:
        import paint
        paint.paint(model)
    im=bpy.data.images.load(os.path.abspath('tmp/atlas.jpg'))
    m=bpy.data.materials.new('unlit')
    m.use_nodes=True
    n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=im
    emit(m,n)
    def uvs(i):
        f=S.faces[i]; x,y,w,h=S.charts[f[1]]
        return [((x+u[0]*w)/1024,1-(y+u[1]*h)/1024) for u in f[2]]
    layer=model.uv_layers.new(name='Pigment')
    for p in model.polygons:
        for k,uv in zip(p.loop_indices,uvs(p.index)):layer.data[k].uv=uv
    model.materials.append(m)
    if 'test' in args:
        for i,a in enumerate([0,-pi/2,pi,-.72]):
            copy=bpy.data.objects.new('study',model)
            sc.collection.objects.link(copy)
            copy.rotation_euler.z=a
            copy.location.x=[-4.43,-1.92,.63,3.92][i]
        camera(2080,780,12.35,1.96)
        render('tmp/study')
    else:
        import rig
        arm=read(rig.src)
        rig.export(arm,model,uvs)
        import verify
        verify.report()
        if 'check' in args or not args:
            counts=rig.check(arm,model)
            rig.clearance(model)
            assert not any(hits for (clip,_),hits in counts.items() if clip not in ('melt','rise'))
        if 'macro' in args or 'range' in args or 'more' in args or 'detail' in args or 'poses' in args or not args or 'sheet' in args:
            import gallery
            gallery.turn(read,camera,render,emit,args)
