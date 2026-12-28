"""Run with node blender.mjs make.py to regenerate all deliverables.
The original design turnaround (concept.png) is the source for projection paint.
Use -- ref for the reference plates or -- clay for a geometry review.
Use -- fast for a paint iteration on the last full UV unwrap.
"""
import bpy, os, sys, math
from mathutils import Vector
from math import sin,cos,pi
import numpy as np
from pathlib import Path
here=Path(__file__).resolve().parent
for name in ("out","tmp"):(here/name).mkdir(exist_ok=True)
os.chdir(here)
sys.path.insert(0,str(here))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=24
bpy.ops.import_scene.gltf(filepath=str(here/'refs/crust.glb'))
rig=next(o for o in sc.objects if o.type=='ARMATURE')
rig.data.pose_position='REST'
def camera():
    c=bpy.data.cameras.new('lens')
    obj=bpy.data.objects.new('camera',c)
    sc.collection.objects.link(obj)
    sc.camera=obj
    c.type='ORTHO'
    sc.view_settings.view_transform='Standard'
    sc.render.film_transparent=True
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.shading.light='FLAT'
    sc.display.shading.color_type='VERTEX'
    sc.display.render_aa='8'
    return obj
def render(cam,a,name,w=600,h=700,scale=2.23,elev=0,z=1.04):
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.resolution_percentage=100
    cam.data.ortho_scale=scale
    cam.location=(6*sin(a),-6*cos(a),z+6*elev)
    cam.rotation_euler=(Vector((0,0,z))-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=str(here/('tmp/'+name+'.png'))
    bpy.ops.render.render(write_still=True)
if 'ref' in args:
    for b in rig.data.bones: print(b.name,tuple(round(v,4) for v in b.head_local),tuple(round(v,4) for v in b.tail_local))
    for o in sc.objects:
        if o.type=='MESH':
            print(o.name,o.data.color_attributes[:],o.matrix_world)
            for vg in o.vertex_groups:
                pts=np.array([v.co[:] for v in o.data.vertices for g in v.groups if g.group==vg.index and g.weight>.4])
                if len(pts): print(vg.name,len(pts),np.around(pts.min(0),3),np.around(pts.max(0),3))
    print([(a.name,a.frame_range[:]) for a in bpy.data.actions])
    cam=camera()
    for i,a in enumerate([0,pi/2,pi,-pi/2,pi/4]):
        render(cam,a,'ref%d'%i,540,585,2.23,.06 if i==4 else 0)
else:
    from sculpt import create,S,H
    for o in list(sc.objects):
        if o.type=='MESH':bpy.data.objects.remove(o,do_unlink=True)
    for m in list(bpy.data.meshes):bpy.data.meshes.remove(m)
    models=create()
    for name,m in models.items():
        obj=m.obj
        obj.parent=rig
        obj.modifiers.new('crust','ARMATURE').object=rig
        for b in rig.data.bones:obj.vertex_groups.new(name=b.name)
        for i,w in enumerate(m.w):
            for k,v in w.items():obj.vertex_groups[k].add([i],v,'REPLACE')
        mat=bpy.data.materials['eyes_shine' if name=='glow' else 'wax']
        m.me.materials.append(mat)
    def check():
        from mathutils.bvhtree import BVHTree
        pts=[]; f=[]; ids=[];groups=[]
        for m in models.values():
            f.extend(m.f+len(pts));pts.extend(m.v);ids.extend(m.part);groups.extend([m.name]*len(m.f))
        tree=BVHTree.FromPolygons(pts,f,all_triangles=True)
        hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(tuple(pts[a]) for a in f[i]).intersection(tuple(pts[a]) for a in f[j])]
        from collections import Counter
        print('intersect',len(hits),Counter((ids[i],ids[j]) for i,j in hits))
        for i,j in hits[:100]:
            if np.mean([pts[k][0] for k in f[i]])>0: print(ids[i],ids[j],np.array([pts[k] for k in f[i]]).round(1),np.array([pts[k] for k in f[j]]).round(1))
        for i,j in set((int(a),int(b)) for g in f for a,b in zip(g,np.roll(g,1))):
            if np.linalg.norm(np.array(pts[i])-pts[j])<.008*S:print('short',pts[i],pts[j])
    check()
    if 'pose' in args or not args:
        from posecheck import test
        collisions=test(models,rig,sc)
        assert not any(collisions[key] for key in ('walk','idle','attack','hit'))
    if 'clay' in args:
        cam=camera()
        sh=sc.display.shading
        sh.light='STUDIO'
        sh.color_type='SINGLE'
        sh.single_color=(.8,.57,.3)
        sh.show_cavity=True
        sh.cavity_type='BOTH'
        for i,a in enumerate([0,pi/2,pi,pi*.22]):
            render(cam,a,'clay%d'%i,920,910,2.29,.04)
    if 'clay' not in args and 'check' not in args:
        from atlas import layout
        layout(models,'fast' in args)
        if 'uv' not in args:
            from paint import bake
            bake(models,reuse="quick" in args)
            cam=camera()
            sc.display.shading.color_type='TEXTURE'
            sc.render.image_settings.file_format='PNG'
            sc.render.image_settings.color_mode='RGBA'
            for i,a in enumerate([0,pi/2,pi,-pi/2,pi*.22]):
                render(cam,a,'paint%d'%i,940,990,2.24,.03)
            from package import export,dst
            export(models)
            from audit import write_notes
            write_notes()
            if 'motions' in args or 'sheet' in args or not args:
                bpy.ops.wm.read_factory_settings(use_empty=True)
                sc=bpy.context.scene;sc.render.fps=24
                bpy.ops.import_scene.gltf(filepath=str(here/dst))
                rig=next(o for o in sc.objects if o.type=='ARMATURE')
                cam=camera()
                sc.display.shading.color_type='TEXTURE'
                for m in bpy.data.materials:
                    if m.node_tree:
                        for n in m.node_tree.nodes:
                            if n.type=='TEX_IMAGE':m.node_tree.nodes.active=n
                rig.animation_data.use_nla=False
                for a in bpy.data.actions if 'motions' in args else []:
                    rig.animation_data.action=a
                    rig.animation_data.action_slot=a.slots[0]
                    frames={'attack':[1,10,18,24,30,37,45],'walk':[1,8,16,23,30,38,45],'hit':[1,4,7,10,13],
                        'idle':[1,25,70],'melt':[1,8,14,20,26,31,35],'rise':[1,8,14,20,26,31,39]}
                    for frame in frames[a.name]:
                        sc.frame_set(frame)
                        render(cam,.46,a.name+str(frame),510,550,2.75,.075,1.08)
                from gallery import run
                run(sc,cam,rig,render)
