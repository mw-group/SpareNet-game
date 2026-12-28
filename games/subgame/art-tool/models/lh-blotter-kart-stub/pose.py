import bpy,os,math,sys
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
from math import pi
import numpy as np
from collections import Counter
from deliver import target
poses=[('idle',18,196,17),('lean',1,-37,12),('air',5,41,17),('hit',5,-28,12),('lean',31,146,15),('cheer',18,26,15)]
def inspect():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(target),merge_vertices=True)
    ob=bpy.data.objects['body']
    rig=bpy.data.objects['driver']
    for o in s.objects:o.hide_render=True
    for t in rig.animation_data.nla_tracks:t.mute=True
    print('import',len(ob.data.vertices),ob.modifiers[:],rig.animation_data.action)
    s.render.engine='BLENDER_WORKBENCH'
    sh=s.display.shading
    sh.light='FLAT'
    sh.color_type='TEXTURE'
    sh.show_cavity=False
    s.view_settings.view_transform='Standard'
    s.render.resolution_percentage=100
    s.render.film_transparent=True
    # Evaluate all motion frames on the final GLB in Blender, including the extreme poses.
    def pose(action,frame):
        rig.data.pose_position='POSE' if action else 'REST'
        if action:
            a=bpy.data.actions[action]
            rig.animation_data.action=a
            rig.animation_data.action_slot=a.slots[0]
            s.frame_set(int(frame),subframe=float(frame%1))
        deps=bpy.context.evaluated_depsgraph_get()
        obj=ob.evaluated_get(deps)
        return obj
    import form as f
    if 'fast' not in sys.argv:
        checked=0
        for a in bpy.data.actions:
            errors=[]
            for fr in np.arange(a.frame_range[0],a.frame_range[1]+.1,.5):
                obj=pose(a.name,fr)
                mesh=obj.data
                if fr==1:print(a.name,'center',list(rig.pose.bones['head'].head))
                pts=[p.co for p in mesh.vertices]
                F=[list(p.vertices) for p in mesh.polygons]
                tree=BVHTree.FromPolygons(pts,F,all_triangles=True)
                # ignore pairs meeting along a surface edge or at a UV split
                crosses=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(F[i])&set(F[j])]
                ct=Counter((f.parts[i],f.parts[j]) for i,j in crosses)
                if crosses and (not errors or sum(ct.values())>max(map(lambda c:sum(c.values()),errors))):
                    open("tmp/"+a.name+"-clip","w").write(str(fr)+"\n"+"\n".join(str((i,j,f.parts[i],f.parts[j],f.faces[i],f.faces[j])) for i,j in crosses))
                errors.append(ct)
                checked+=1
            print(a.name,'peak contacts',{k:max(e[k] for e in errors) for k in set().union(*errors)})
            assert not any(errors),a.name
        print('Validated',checked,'motion samples on the imported GLB')
    bpy.ops.object.camera_add(location=(0,-30,0),rotation=(pi/2,0,0))
    s.camera=bpy.context.object
    s.camera.data.type='ORTHO'
    def snapshot(cells,cols,rows,name,sz=960):
        step=2.58
        objects=[]
        for i,(action,fr,yaw,pitch) in enumerate(cells):
            live=pose(action,fr)
            mesh=bpy.data.meshes.new_from_object(live)
            new=bpy.data.objects.new('view',mesh)
            s.collection.objects.link(new);objects.append(new)
            pos=((i%cols-(cols-1)/2)*step,0,((rows-1)/2-i//cols)*step)
            new.matrix_world=Matrix.Translation(pos)@Matrix.Rotation(pitch*pi/180,4,'X')@Matrix.Rotation(yaw*pi/180,4,'Z')@Matrix.Translation((0,0,-1.06))
        s.camera.data.ortho_scale=cols*step
        s.render.resolution_x=sz*cols;s.render.resolution_y=sz*rows
        s.render.filepath=os.path.abspath('tmp/'+name+'.png')
        bpy.ops.render.render(write_still=True)
        for o in objects:bpy.data.objects.remove(o,do_unlink=True)
    snapshot([(None,0,a,e) for a,e in [(0,1),(90,2),(180,2),(-37,18)]],4,1,'hero',1280)
    snapshot(poses,3,2,'poses',792)
    snapshot([(None,0,a,e) for a,e in [(38,17),(142,18),(225,24),(0,0)]],2,2,'check',804)
    import subprocess
    subprocess.run(['/opt/homebrew/bin/python3','plate.py'],check=True)
