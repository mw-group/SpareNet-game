"""Blender 5.1. Run with node blender.mjs make.py. Directory-local outputs only."""
import os,sys,subprocess,json
from pathlib import Path
sys.dont_write_bytecode=True
home=Path(__file__).absolute().parent
os.chdir(home);sys.path.insert(0,str(home))
import bpy
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
from motion import *
from stats import skin
import pack
from collections import defaultdict
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
Path('tmp').mkdir(exist_ok=True);Path('out').mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.render.fps=30;scene.frame_start=0;scene.frame_end=108
m=build()
p0=np.array(m.p)
faces=np.array(m.f)
move=skin(m)
# Split triangle masks at the continuous shoulder joint, never cut the skin.
tags=np.array(m.tags)
def region(i,k):
    g=tags[i]
    if g=='bough'+k or g.startswith('digit'+k):
        return 'socket'+k if abs(p0[faces[i],0]).mean()<.61 else 'arm'+k
    return ''
parts=[region(i,'R') or region(i,'L') or ('body' if tags[i] in ['earth','crown'] else 'stone' if tags[i].startswith('stone') else 'cloth' if tags[i].startswith('band') else 'grass') for i in range(len(faces))]
def check_cross(p):
    tree=BVHTree.FromPolygons(p.tolist(),m.f,all_triangles=True)
    hit=defaultdict(list)
    for i,j in tree.overlap(tree):
        if i>j or not set(m.f[i]).isdisjoint(m.f[j]):continue
        x,y=parts[i],parts[j]
        if y.startswith(('arm','socket')):x,y,i,j=y,x,j,i
        if not x.startswith(('arm','socket')) or y=='grass':continue
        kind=x+'-'+y if y in ('body','stone','cloth') else ('self' if x[-1]==y[-1] else 'L-R')
        hit[kind].append((i,j))
    return hit
def diagnose():
    for n in argv[1:] or T:
        d=defaultdict(list)
        for t in range(T[n]+1):
            f=motion(n,t);p=move(f)
            for kind,pairs in check_cross(p).items():
                i,j=pairs[0]
                d[kind].append((t,len(pairs),str(tags[j]),round(float(abs(p0[faces[i],0]).mean()),3)))
        print(n, {key:(len(val),val[0],max(val,key=lambda it:it[1]),val[-1]) for key,val in d.items()})
if 'check' in argv:diagnose()
from reader import data,imagebytes,tracks,unique_ids,basefile
def studio(g,b):
    # Pose the accepted data in Blender. Keep split normals, UVs, weights and
    # inverse binds in the original binary, so export never reprocesses the art.
    rig=bpy.data.objects.new('sw-planted',bpy.data.armatures.new('sw-planted'))
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active=rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for name,(parent,beg,end) in bones.items():
        eb=rig.data.edit_bones.new(name)
        eb.head=beg;eb.tail=end
        eb.align_roll(Vector(Z if abs(unit(end-beg)@Z)<.9 else Y))
        if parent:eb.parent=rig.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    prim=g['meshes'][0]['primitives'][0];attr=prim['attributes']
    mesh=bpy.data.meshes.new('body')
    indices=data(g,b,prim['indices']).reshape(-1,3)
    verts=data(g,b,attr['POSITION'])[:,[0,2,1]]*[1,-1,1]
    mesh.from_pydata(verts.tolist(),[],indices.tolist())
    ob=bpy.data.objects.new('body',mesh);scene.collection.objects.link(ob)
    ob.parent=rig;ob.modifiers.new('sw-planted','ARMATURE').object=rig
    uv=data(g,b,attr['TEXCOORD_0'])[indices.ravel()].copy();uv[:,1]=1-uv[:,1]
    layer=mesh.uv_layers.new(name='Ink');layer.data.foreach_set('uv',uv.ravel())
    for j in g['skins'][0]['joints']:ob.vertex_groups.new(name=g['nodes'][j]['name'])
    for i,(js,ws) in enumerate(zip(data(g,b,attr['JOINTS_0']),data(g,b,attr['WEIGHTS_0']))):
        for j,w in zip(js,ws):
            if w:ob.vertex_groups[int(j)].add([i],float(w),'REPLACE')
    mat=bpy.data.materials.new(g['materials'][0]['name']);mat.use_nodes=True
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage')
    file=home/'tmp'/'sedge.jpg';file.write_bytes(imagebytes(g,b))
    tex.image=bpy.data.images.load(str(file));tex.image.pack()
    mat.node_tree.nodes.active=tex
    mat.node_tree.links.new(tex.outputs['Color'],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    mesh.materials.append(mat)
    rig.show_in_front=True;rig.animation_data_create()
    bpy.context.view_layer.update()
    return rig,ob
def samples(n):
    L=T[n]
    b=[.5,L-.5]
    if n in ['mows','mows2']:b.extend([38.4,1.65*30,49.65,40.5]);b.extend(np.arange(38,58,.25))
    if n=='beats':b.extend([19.8,28.2,33.6]);b.extend(np.arange(28,35,.2))
    if n=='hurt':b.extend(np.arange(0,15,.5))
    if n=='settles':b.extend(np.arange(63,71,.5))
    if n=='killed':b.extend(np.arange(17,24,.5));b.extend([31.5,17.6])
    return np.unique(np.round(np.r_[b,np.arange(L+1)],4))
def publish(g,b,arm,ob):
    ids={n['name']:i for i,n in enumerate(g['nodes'])}
    _,start=tracks(g,b,g['animations'][0])
    # Discard both former clips, including their time and value buffers.
    stop=g['animations'][0]['samplers'][0]['input']
    cut=g['accessors'][stop]['bufferView']
    b=b[:g['bufferViews'][cut]['byteOffset']]
    g['animations']=[];g['accessors']=g['accessors'][:stop];g['bufferViews']=g['bufferViews'][:cut]
    R={n:np.array(bone.matrix_local.to_3x3()) for n,bone in arm.data.bones.items()}
    ids_src=unique_ids(m,g,b)
    checks={}
    for n,L in T.items():
        ts=samples(n)
        frames=[motion(n,0 if t<=.5 else L if t>=L-.5 else t) for t in ts]
        act=bpy.data.actions.new(n);act.use_fake_user=True
        arm.animation_data.action=act
        clip=dict(name=n,channels=[],samplers=[])
        g['animations'].append(clip)
        src=pack.add(g,b,ts/30,'SCALAR')
        def write(k,path,values):
            out=pack.add(g,b,values,'VEC4' if path=='rotation' else 'VEC3')
            clip['channels'].append(dict(sampler=len(clip['samplers']),target=dict(node=ids[k],path=path)))
            clip['samplers'].append(dict(input=src,output=out,interpolation='LINEAR'))
        for k,(parent,head,tail) in bones.items():
            pb=arm.pose.bones[k];pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[k]];x,y,z,w=node.get('rotation',[0,0,0,1])
            basis=Quaternion((w,x,y,z));bind=Vector(node.get('translation',(0,0,0)))
            dynamic=k in ('trunk','spine','chest','armL','armR','shoulderL','shoulderR') or k.startswith('grass')
            rotations=[];locations=[];prev=None
            for t,f in zip(ts,frames):
                if parent:
                    rel=f.R(parent).T@f.R(k)
                    q=Matrix(R[k].T@rel@R[k]).to_quaternion()
                    d=f.R(parent).T@(f.at(k)-f.at(parent))-(head-bones[parent][1])
                    loc=Vector(R[k].T@d)
                else:q=Quaternion((1,0,0,0));loc=Vector((0,0,0))
                if prev is not None and q.dot(prev)<0:q.negate()
                prev=q
                pb.rotation_quaternion=q
                pb.keyframe_insert('rotation_quaternion',frame=float(t),group=k)
                j=basis@q
                rotations.append((j.x,j.y,j.z,j.w))
                if dynamic:
                    pb.location=loc;pb.keyframe_insert('location',frame=float(t),group=k)
                    locations.append(list(bind+basis@loc))
                else:assert loc.length<.00001,(n,k,t,loc)
            for path,values in [('rotation',rotations),('translation',locations)]:
                if not values:continue
                # Preserve the source sample (including its tiny settling offset).
                anchor=start[ids[k],path][0] if (ids[k],path) in start else np.array(bind)
                if k=='root' or k=='trunk' and (path=='rotation' or n not in ['settles','die']):
                    values=[anchor]*len(ts)
                if n not in ['killed','rise']:values[0]=values[1]=anchor
                if n in ['notice','mows','mows2','beats','hurt','rise']:values[-2]=values[-1]=anchor
                if path=='rotation':
                    for i in range(1,len(ts)):
                        if np.dot(values[i-1],values[i])<0:values[i]=-np.array(values[i])
                    assert np.max(abs(np.linalg.norm(values,axis=1)-1))<1e-5
                write(k,path,values)
        for layer in act.layers:
            for st in layer.strips:
                for bag in st.channelbags:
                    for fc in bag.fcurves:
                        for key in fc.keyframe_points:key.interpolation='LINEAR'
        # Check with the evaluated Blender armature itself.
        err=0;events=Counter()
        pp=[]
        for t,f in zip(ts,frames):
            p=move(f)
            hits=check_cross(p)
            for label in hits:events[label]+=1
            scene.frame_set(int(t),subframe=float(t%1))
            obj=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
            points=np.empty((len(ids_src),3),np.float32)
            obj.data.vertices.foreach_get('co',points.ravel())
            err=max(err,float(np.max(abs(points-p[ids_src]))))
            pp.append(p[ids_src])
        np.save('tmp/'+n+'.npy',np.asarray(pp,np.float32))
        checks[n]={'cross':dict(events),'Blender_error':err}
        print(n,'Blender',act.frame_range[:],len(ts),'keys, err',err,'contacts',events,flush=True)
        assert err<.00004
        arm.animation_data.action=None
    pack.save(g,b,'out/sw-moves-planted.glb')
    Path('tmp/check.json').write_text(json.dumps(checks))
    arm.animation_data.action=bpy.data.actions['mows'];scene.frame_set(0)
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.filepaths.file_preview_type="NONE"
    bpy.ops.wm.save_as_mainfile(filepath=str(home/'tmp/animation.blend'))
def workbench(arm,ob):
    scene.render.engine='BLENDER_WORKBENCH';scene.view_settings.view_transform='Standard'
    sd=scene.display.shading;sd.light='FLAT';sd.color_type='TEXTURE';sd.show_specular_highlight=False
    sd.show_shadows=False;sd.show_cavity=False
    scene.world=bpy.data.worlds.new('Paper');scene.world.color=(.52,.53,.46);sd.background_type='WORLD'
    scene.render.resolution_x=1800;scene.render.resolution_y=1200;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.render.filepath=str(home/'tmp/blender.png')
    cam=bpy.data.objects.new('Proof',bpy.data.cameras.new('Proof'));scene.collection.objects.link(cam)
    scene.camera=cam;cam.location=(0,0,18);cam.data.type='ORTHO';cam.data.ortho_scale=12
    arm.hide_render=True;ob.hide_render=True
    for n,t,x,y,s,ang,el in [('notice',0,-2.94,3,.91,0,10),('mows',30,-2.1,.75,1.15,0,22),('mows2',30,-4.1,-1.55,1.15,0,22),('beats',24,2.84,1.36,1.42,0,7),('beats',41,3.15,-2.26,1.46,-28,32),('die',107,-2.47,-3.35,1,87,6)]:
        arm.animation_data.action=bpy.data.actions[n];scene.frame_set(t)
        dup=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        o=bpy.data.objects.new(n,dup);scene.collection.objects.link(o)
        o.matrix_world=Matrix.Translation(Vector((x,y,0)))@Matrix.Scale(s,4)@Matrix.Rotation(radians(-90+el),4,'X')@Matrix.Rotation(radians(-ang),4,'Z')@Matrix.Translation(Vector((0,0,-.57 if n!='beats' or t>30 else -1.65)))
    bpy.ops.render.render(write_still=True)
if not argv or 'bake' in argv:
    g,b=basefile();arm,ob=studio(g,b)
    publish(g,b,arm,ob)
    workbench(arm,ob)
    if not argv:subprocess.run(['/opt/homebrew/bin/python3','-B','report.py'],cwd=home,check=True)
