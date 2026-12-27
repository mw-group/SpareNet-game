"""Rebuild with node blender.mjs make.py from this directory."""
import sys,os
from pathlib import Path
home=Path(__file__).absolute().parent
os.chdir(home);sys.path.insert(0,str(home))
import bpy,bmesh,subprocess
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
from form import *
from breeze import pose,lengths
import pack
from collections import Counter
scene=None
python='/opt/homebrew/bin/python3'
def run(*args):
    subprocess.run([python,'-B',*args],cwd=home,check=True)
def create(m):
    # Paint is a deterministic local stage run with the host's Pillow and numpy.
    run('-c',"from pigment import *; m=build(); np.save('tmp/uv.npy',paint(m)[2])")
    uv=np.load('tmp/uv.npy')
    used=np.unique(m.f)
    ix={q:i for i,q in enumerate(used)}
    mesh=bpy.data.meshes.new('body')
    mesh.from_pydata([m.p[i] for i in used],[],[tuple(ix[q] for q in row) for row in m.f])
    texcoords=mesh.uv_layers.new(name='Ink')
    for i,poly in enumerate(mesh.polygons):
        poly.use_smooth=True
        for j,l in enumerate(poly.loop_indices):
            u,v=uv[i,j];texcoords.data[l].uv=(u,1-v)
    mesh.update()
    ob=bpy.data.objects.new('body',mesh)
    bpy.context.collection.objects.link(ob)
    for name in bones:ob.vertex_groups.new(name=name)
    for j,v in enumerate(used):
        assert len(m.w[v])<=4 and abs(sum(m.w[v].values())-1)<1e-5
        for key,weight in m.w[v].items():ob.vertex_groups[key].add([j],float(weight),'REPLACE')
    mat=bpy.data.materials.new('Silt and sedge');mat.use_nodes=True
    mat.use_backface_culling=False
    tree=mat.node_tree;tex=tree.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(str(home/'tmp/sedge.jpg'))
    tex.location=(-530,310);tree.nodes.active=tex
    tree.links.new(tex.outputs['Color'],tree.nodes.get('Principled BSDF').inputs['Base Color'])
    mat.diffuse_color=(1,1,1,1)
    mesh.materials.append(mat)
    rig=bpy.data.objects.new('sw-planted',bpy.data.armatures.new('sw-planted'))
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active=rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for name,(parent,b,e) in bones.items():
        bone=rig.data.edit_bones.new(name)
        bone.head=b;bone.tail=e
        bone.align_roll(Vector(Z if abs(unit(e-b)@Z)<.9 else Y))
        if parent:bone.parent=rig.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    ob.parent=rig;ob.modifiers.new('sw-planted','ARMATURE').object=rig
    rig.show_in_front=True
    bpy.context.view_layer.update()
    return rig,ob,used
def check(ob,m):
    bm=bmesh.new();bm.from_mesh(ob.data)
    bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
    tree=BVHTree.FromBMesh(bm)
    close=[];seen=set();shells=[]
    for a in bm.verts:
        if a not in seen:
            seen.add(a);which=[a]
            for v in which:
                for e in v.link_edges:
                    b=e.other_vert(v)
                    if b not in seen:seen.add(b);which.append(b)
            shells.append(len(which))
        for co,n,i,d in tree.find_nearest_range(a.co,.006):
            f=bm.faces[i]
            if a in f.verts or n.dot(a.normal)<.65:continue
            if any(e.other_vert(a) in f.verts for e in a.link_edges):continue
            close.append((a.index,i,m.tags[i],d))
    def disjoint(i,j):return i<j and not set(bm.faces[i].verts).intersection(bm.faces[j].verts)
    hits=[(i,j) for i,j in tree.overlap(tree) if disjoint(i,j)]
    uv=bm.loops.layers.uv.active
    ps=[(*l[uv].uv,0) for f in bm.faces for l in f.loops]
    uvtr=BVHTree.FromPolygons(ps,[(i,i+1,i+2) for i in range(0,len(ps),3)],all_triangles=True)
    overlaps=[(i,j) for i,j in uvtr.overlap(uvtr) if disjoint(i,j)]
    print('BLENDER CHECKS',len(bm.faces),'triangles',len(shells),'shells',shells)
    print('near',len(close),close[:12],'crosses',len(hits),hits[:8],'uv overlaps',len(overlaps),overlaps[:5])
    bm.free()
    indices=np.array(m.f)
    def compare(P):
        tr=BVHTree.FromPolygons(P.tolist(),m.f,all_triangles=True)
        return [(i,j) for i,j in tr.overlap(tr) if i<j and not set(m.f[i]).intersection(m.f[j])]
    from breeze import test
    for side in sides:
        contacts=[]
        for ang in range(80,-101,-1):
            pairs=compare(test(side,ang).skin(m))
            if pairs:contacts.append((ang,len(pairs),[(m.tags[i],m.tags[j]) for i,j in pairs[:2]]))
        print('Sweep contacts',side,len(contacts),contacts[:6])
    print('Fold contacts',len(compare(test(hug=True).skin(m))))
    submerged=test(sink=True).skin(m)
    under=compare(submerged)
    print('Submerged, excluding pairs below grade',Counter((m.tags[i],m.tags[j]) for i,j in under if min(submerged[indices[i],2].max(),submerged[indices[j],2].max())>0))
    for action,T in lengths.items():
        events=[]
        for t in range(T+1):
            fr=pose(action,t)
            pairs=compare(fr.skin(m))
            if pairs:events.append((t,len(pairs),[(m.tags[i],m.tags[j]) for i,j in pairs[:2]]))
        print('Intersections',action,len(events),events[:2])
def publish(arm,m,used):
    bpy.ops.export_scene.gltf(filepath=str(home/'tmp/bind.glb'),export_format='GLB',export_yup=True,export_animations=False,export_image_format='JPEG',export_jpeg_quality=97,export_skins=True,export_extras=False,export_attributes=False,export_normals=True,export_texcoords=True,export_all_influences=False,export_rest_position_armature=True)
    g,buf=pack.read('tmp/bind.glb')
    assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    ids={n['name']:i for i,n in enumerate(g['nodes'])}
    mat=g['materials'][0]
    mat['doubleSided']=True
    mat.setdefault('extensions',{})['KHR_materials_unlit']={}
    g.setdefault('extensionsUsed',[]).append('KHR_materials_unlit')
    g['animations']=[]
    print('bind',ids,mat)
    arm.animation_data_create()
    R={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    for action,T in lengths.items():
        act=bpy.data.actions.new(action);act.use_fake_user=True
        arm.animation_data.action=act
        clip=dict(name=action,channels=[],samplers=[])
        g['animations'].append(clip)
        # uneven driver keys, then bake at 30Hz and preserve subframe control peaks
        beats=[.5,19.5,37.5,72.5,85.5,108.5,133.5,T-.5] if T==150 else [.5,14.5,32.5,55.5,79.5,T-.5]
        times=np.unique(np.r_[np.arange(0,T+1),beats])
        frames=[pose(action,t) for t in times]
        source=pack.add(g,buf,times/30,'SCALAR')
        def channel(key,path,x):
            pathid=pack.add(g,buf,x,'VEC4' if path=='rotation' else 'VEC3')
            clip['channels'].append(dict(sampler=len(clip['samplers']),target=dict(node=ids[key],path=path)))
            clip['samplers'].append(dict(input=source,output=pathid,interpolation='LINEAR'))
        for name,(parent,head,tail) in bones.items():
            pb=arm.pose.bones[name];pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[name]]
            x,y,z,w=node.get('rotation',[0,0,0,1])
            basis=Quaternion((w,x,y,z));bind=Vector(node.get('translation',(0,0,0)))
            def local(p):
                if not parent:return Quaternion((1,0,0,0)),Vector((0,0,0))
                rot=p.R(parent).T@p.R(name)
                loc=p.R(parent).T@(p.at(name)-p.at(parent))-(head-bones[parent][1])
                return Matrix(R[name].T@rot@R[name]).to_quaternion(),Vector(R[name].T@loc)
            ql=[local(f) for f in frames]
            q0,p0=ql[0]
            tangent=q0.rotation_difference(ql[1][0]).slerp(ql[-2][0].rotation_difference(q0),.5)
            dp=.5*(ql[1][1]-ql[-2][1])
            ql[1]=(q0@tangent,p0+dp);ql[-2]=(q0@tangent.inverted(),p0-dp)
            ql[-1]=ql[0]
            rotations=[];locations=[];prev=None
            motion=name.startswith('grass') or name=='trunk'
            for t,(q,l) in zip(times,ql):
                if prev and q.dot(prev)<0:q.negate()
                prev=q
                pb.rotation_quaternion=q
                pb.keyframe_insert('rotation_quaternion',frame=float(t),group=name)
                j=basis@q
                rotations.append((j.x,j.y,j.z,j.w))
                if motion:
                    pb.location=l;pb.keyframe_insert('location',frame=float(t),group=name)
                    locations.append(bind+basis@l)
            channel(name,'rotation',rotations)
            if motion:channel(name,'translation',locations)
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
        print('clip',act.name,list(act.frame_range),len(times),'baked times')
        arm.animation_data.action=None
    for pb in arm.pose.bones:pb.matrix_basis=Matrix.Identity(4)
    bpy.context.scene.frame_set(0)
    pack.save(g,buf,'out/sw-planted.glb')
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(home/'tmp/sw-planted.blend'))
def workbench(ob,arm):
    # Separate proof stage, no cameras in the export. All eight views in one render.
    from drawparams import cameras
    scene=bpy.context.scene;scene.render.engine='BLENDER_WORKBENCH'
    scene.view_settings.view_transform='Standard'
    sd=scene.display.shading;sd.light='FLAT';sd.color_type='TEXTURE';sd.show_specular_highlight=False
    sd.show_shadows=False;sd.show_cavity=False
    scene.world=bpy.data.worlds.new('Paper');scene.world.color=(.235,.223,.204)
    sd.background_type='WORLD'
    scene.render.resolution_x=1856;scene.render.resolution_y=2160;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.render.filepath=str(home/'tmp/blender.png')
    camera=bpy.data.objects.new('Ortho',bpy.data.cameras.new('Ortho'))
    scene.collection.objects.link(camera);scene.camera=camera;camera.location=(0,0,18)
    camera.data.type='ORTHO';camera.data.ortho_scale=10.
    arm.hide_render=True;ob.hide_render=True
    for j,(angle,elev,x,y,scale) in enumerate(cameras()):
        obj=bpy.data.objects.new('Proof',ob.data)
        scene.collection.objects.link(obj)
        obj.matrix_world=Matrix.Translation(Vector((x,y,0)))@Matrix.Scale(scale,4)@Matrix.Rotation(radians(-90+elev),4,'X')@Matrix.Rotation(radians(-angle),4,'Z')@Matrix.Translation(Vector((0,0,-.6)))
    bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.render.fps=30;scene.frame_start=0;scene.frame_end=150
    Path('tmp').mkdir(exist_ok=True);Path('out').mkdir(exist_ok=True)
    m=build();arm,ob,used=create(m)
    check(ob,m)
    publish(arm,m,used)
    run('verify.py')
    run('proof.py')
    try:workbench(ob,arm)
    except Exception as e:print('Workbench warning',repr(e))
