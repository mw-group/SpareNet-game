"""Run node blender.mjs make.py to bake, verify in Blender, and render plates.
Then python3 -B finish.py for the measured report and 1600 px layout.
"""
import sys, os
from pathlib import Path
ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
sys.dont_write_bytecode = True
sys.path[0:0] = [str(ROOT),str(ROOT/'refs')]
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from math import sin,cos,radians
from asset import File,build,SOURCE,OUT,Q,M
from collections import Counter

def armature():
    arm=bpy.data.armatures.new('sw-caller')
    ob=bpy.data.objects.new('sw-caller',arm)
    bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.objects.active=ob
    ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for name,(parent,h,t,r) in M.bones.items():
        b=arm.edit_bones.new(name)
        b.head=h*.001;b.tail=t*.001
        b.align_roll(Vector(r[:,2]))
        if parent:b.parent=arm.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    ob.rotation_mode='QUATERNION'
    for b in arm.bones:
        assert np.max(abs(np.array(b.matrix_local)[:3,:3]-M.bones[b.name][3]))<.00001,b.name
    return ob

def load_meshes(a,ob):
    # Read only from the accepted accessors, including all index splits.
    mat=bpy.data.materials.new(a.g['materials'][0]['name'])
    if mat.node_tree is None:mat.use_nodes=True
    nodes=mat.node_tree.nodes
    tex=nodes.new('ShaderNodeTexImage')
    jpg=ROOT/'tmp'/'accepted.jpg'
    jpg.write_bytes(a.view(a.g['images'][0]['bufferView']))
    tex.image=bpy.data.images.load(str(jpg))
    em=nodes.new('ShaderNodeEmission')
    mat.node_tree.links.new(tex.outputs[0],em.inputs[0])
    mat.node_tree.links.new(em.outputs[0],next(n for n in nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
    objects=[]
    for m,(p,n,uv,j,w,f) in zip(a.g['meshes'],a.meshes):
        me=bpy.data.meshes.new(m['name'])
        me.from_pydata(p@Q,[],f)
        mesh=bpy.data.objects.new(m['name'],me)
        bpy.context.collection.objects.link(mesh)
        me.materials.append(mat)
        layer=me.uv_layers.new(name='Ink')
        layer.data.foreach_set('uv',np.ascontiguousarray((uv[f]*[1,-1]+[0,1]).ravel(),dtype=np.float32))
        mesh.parent=ob
        groups=[mesh.vertex_groups.new(name=name) for name in M.bones]
        for i,(js,ws) in enumerate(zip(j,w)):
            for h,r in zip(js,ws):
                if r:groups[h].add([i],float(r),'REPLACE')
        mod=mesh.modifiers.new(name='Caller',type='ARMATURE')
        mod.object=ob
        objects.append(mesh)
    return objects

def bake(ob,src,name,T):
    # Invert edit rest matrices to get Blender's pose-bone offsets. The game
    # export uses the original parent bases in double precision (asset.build).
    ob.animation_data_create()
    action=bpy.data.actions.new(name)
    ob.animation_data.action=action
    action.use_fake_user=True
    rest={n:b.matrix_local.copy() for n,b in ob.data.bones.items()}
    last={}
    stamps=sorted(set(x for (clip,key),times in src.times.items() if clip==name for x in times))
    for i in stamps:
        i=float(i)
        world,_=src.play(name,i)
        pose={}
        carrier=Matrix(Q.T@world[0,:3,:3]@Q)
        ob.rotation_quaternion=carrier.to_quaternion()
        ob.keyframe_insert(data_path='rotation_quaternion',frame=i)
        basis=carrier.transposed()@Matrix(Q.T)
        for idx,(n,(parent,*_)) in enumerate(M.bones.items(),1):
            pose[n]=basis.to_4x4()@Matrix(world[idx])
            if parent:
                delta=rest[n].inverted()@rest[parent]@pose[parent].inverted()@pose[n]
            else:delta=rest[n].inverted()@pose[n]
            b=ob.pose.bones[n]
            loc,rot,sc=delta.decompose()
            if i:rot.make_compatible(last[n])
            last[n]=rot
            b.rotation_mode='QUATERNION'
            b.location=loc;b.rotation_quaternion=rot;b.scale=sc
            for path in ('location','rotation_quaternion','scale'):
                b.keyframe_insert(data_path=path,frame=i,group=n)
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for key in fc.keyframe_points:key.interpolation='LINEAR'
                    fc.update()
    return action

def verify(src,meshes,name,T):
    # Evaluate real Blender modifiers and the exported glTF hierarchy independently.
    lookup=[]
    for (p,*_),c in zip(src.meshes,src.compact):
        _,idx=np.unique(p,axis=0,return_inverse=True)
        lookup.append(idx.reshape(-1))
    err=0
    issues=[]
    for i in range(T+1):
        bpy.context.scene.frame_set(i)
        deps=bpy.context.evaluated_depsgraph_get()
        world,pieces=src.play(name,i)
        for obj,idx,(p,*_) in zip(meshes,lookup,pieces):
            ev=obj.evaluated_get(deps)
            xyz=np.empty(3*len(idx),np.float32)
            ev.data.vertices.foreach_get('co',xyz)
            mat=np.array(ev.matrix_world)
            xyz=(xyz.reshape(-1,3)@mat[:3,:3].T+mat[:3,3])*1000
            err=max(err,np.abs(xyz-p[idx]).max())
        points=np.vstack([e[0] for e in pieces])
        tris=np.vstack([pieces[0][2],pieces[1][2]+len(pieces[0][0])])
        tree=BVHTree.FromPolygons(points.tolist(),tris.tolist(),all_triangles=True)
        hits=[(u,v) for u,v in tree.overlap(tree) if u<v and not set(tris[u]).intersection(tris[v])]
        if hits:issues.append((i,len(hits)))
    print(name,'Blender vs GLB max mm',round(float(err),6),'BVH intersections',issues,flush=True)
    assert err<.01 and not issues
    # Include intermediate SLERP samples around both foot plants, as well as
    # the rapidly moving hand, where corner-cutting could enter the bell.
    for i in range(T):
        for sub in (.25,.5,.75):
            _,pieces=src.play(name,i+sub)
            points=np.vstack([e[0] for e in pieces])
            tree=BVHTree.FromPolygons(points.tolist(),tris.tolist(),all_triangles=True)
            hits=[(u,v) for u,v in tree.overlap(tree) if u<v and not set(tris[u]).intersection(tris[v])]
            if hits:issues.append((i+sub,len(hits)))
    print(name,'quarter frame crossings',issues,flush=True)
    return dict(error=float(err),hits=issues)

def studio(scene):
    scene.render.engine='CYCLES'
    scene.cycles.samples=6;scene.cycles.max_bounces=0
    scene.cycles.use_denoising=False;scene.cycles.filter_width=1.05
    scene.render.film_transparent=True
    scene.view_settings.view_transform='Standard'
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.render.resolution_percentage=100
    scene.render.dither_intensity=0.
    cam=bpy.data.objects.new('Review',bpy.data.cameras.new('Lens'))
    scene.collection.objects.link(cam);scene.camera=cam
    return cam

def render(scene,cam,filename,a,e,ctr,w,h,ppm):
    x,y=radians(a),radians(e)
    offset=Vector((sin(x)*cos(y),-cos(x)*cos(y),sin(y)))
    cam.location=Vector(ctr)+offset*5
    cam.rotation_euler=(-offset).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO'
    cam.data.ortho_scale=max(w,h)/ppm
    scene.render.resolution_x=w;scene.render.resolution_y=h
    scene.render.filepath=str(ROOT/'tmp'/(filename+'.png'))
    bpy.ops.render.render(write_still=True)

def run():
    for p in ('out','tmp'):Path(p).mkdir(exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30;scene.frame_start=0
    build()
    a=File()
    ob=armature();meshes=load_meshes(File(SOURCE),ob)
    actions={};stats={}
    for n,T in M.clips.items():
        scene.frame_end=T
        actions[n]=bake(ob,a,n,T)
        stats[n]=verify(a,meshes,n,T)
    import json
    (ROOT/'tmp'/'bvh.json').write_text(json.dumps(stats))
    if 'quick' in sys.argv: return
    cam=studio(scene)
    ob.animation_data.action=actions['idle']
    scene.frame_end=120;scene.frame_set(0)
    for i,(a,e) in enumerate([(0,0),(90,0),(180,0),(-42,5),(-90,1)]):
        render(scene,cam,'panel'+str(i),a,e,(0,-.187,.75),1024,1500,922)
    scene.frame_set(78)
    render(scene,cam,'glove',57,6,(.17,-.28,1.019),1320,1120,1250)
    ob.animation_data.action=actions['turn']
    scene.frame_set(26)
    render(scene,cam,'heels',-29,8,(0,-.17,.277),1280,896,1300)

def readback():
    """Optional second pass through Blender's native glTF 2.0 reader."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    result=bpy.ops.import_scene.gltf(filepath=str(OUT),import_pack_images=True)
    assert 'FINISHED' in result
    rig,=[obj for obj in scene.objects if obj.type=='ARMATURE']
    print('Imported',len(rig.data.bones),'bones',len(bpy.data.images),'images')
    print('Clips',[(act.name,tuple(act.frame_range)) for act in bpy.data.actions])
    assert set(rig.data.bones.keys())==set(M.bones)
    assert len(bpy.data.actions)==2
    print('Imported meshes',[(ob.name,len(ob.data.polygons),len(ob.data.loop_triangles)) for ob in bpy.data.objects if ob.type=='MESH'])
    # The glTF importer can create an icosphere display helper for joints.
    names={mesh['name'] for mesh in File().g['meshes']}
    assert sum(len(bpy.data.objects[n].data.loop_triangles) for n in names)==2194
    print('Bone displays',{b.custom_shape.name for b in rig.pose.bones if b.custom_shape})
    print('Game mesh nodes',names)

if __name__=='__main__':
    if 'readback' in sys.argv:readback()
    else:run()
