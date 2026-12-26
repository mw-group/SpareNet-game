"""Rebuild the entire model with node blender.mjs make.py in this folder."""
import bpy
import sys,os,json,struct,subprocess,shutil
from pathlib import Path
from mathutils import Matrix,Quaternion,Vector
from mathutils.bvhtree import BVHTree
here=Path(__file__).resolve().parent
os.chdir(here)
sys.path.insert(0,str(here))
from plate import *
for folder in ('tmp','out'):Path(folder).mkdir(exist_ok=True)
def outside(filename):
    interp=shutil.which('python3')
    if not interp or 'Blender' in interp or 'usr/bin' in interp:interp='/opt/homebrew/bin/python3'
    subprocess.run([interp,filename],cwd=here,check=True)
def unpack(path):
    p=Path(path).read_bytes()
    size=struct.unpack_from('<I',p,12)[0]
    return json.loads(p[20:20+size]),bytearray(p[28+size:])
def write(path,g,data):
    g['buffers'][0]['byteLength']=len(data)
    raw=json.dumps(g,separators=(',',':')).encode()
    raw+=b' '*(-len(raw)%4)
    data+=b'\0'*(-len(data)%4)
    Path(path).write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(raw)+len(data),len(raw),b'JSON')+raw+struct.pack('<I4s',len(data),b'BIN\0')+data)
flip=np.diag([1.,-1.,1.])
def geometry(name,P,T,uv):
    me=bpy.data.meshes.new(name)
    me.from_pydata(P.tolist(),[],T.tolist())
    ob=bpy.data.objects.new(name,me)
    bpy.context.collection.objects.link(ob)
    layer=me.uv_layers.new()
    layer.data.foreach_set('uv',(uv.reshape(-1,2)*[1/1024,-1/1024]+[0,1]).astype('f').ravel())
    me.update()
    return ob
def shader(name,image,printproof=False):
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    mat.use_backface_culling=True
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    src=nodes.new('ShaderNodeTexImage');src.image=image
    if printproof:
        emit=nodes.new('ShaderNodeEmission')
        links.new(src.outputs[0],emit.inputs[0])
        links.new(emit.outputs[0],nodes.get('Material Output').inputs['Surface'])
    else:
        pr=nodes.get('Principled BSDF');pr.inputs['Roughness'].default_value=1
        links.new(src.outputs[0],pr.inputs['Base Color'])
    return mat
def make_skin(models,uv,img):
    arm=bpy.data.objects.new('sw-ladler',bpy.data.armatures.new('sw-ladler'))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True);arm.show_in_front=True
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(p,a,b) in bones.items():
        bone=arm.data.edit_bones.new(n)
        bone.head=flip@a;bone.tail=flip@b
        if p:bone.parent=arm.data.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    for name,m,u,material in zip(['body','lead'],models,uv,['Ash','Porcelain_shine']):
        ob=geometry(name,m.P@flip,m.T[:,::-1],u[:,::-1])
        ob.parent=arm
        for n in bones:ob.vertex_groups.new(name=n)
        for j,w in enumerate(m.W):
            for n,r in w.items():ob.vertex_groups[n].add([j],r,'REPLACE')
        ob.modifiers.new('sw-ladler','ARMATURE').object=arm
        for p in ob.data.polygons:p.use_smooth=True
        ob.data.materials.append(shader(material,img))
        print('surface',name,len(ob.data.polygons),'tris',len(ob.data.vertices),'verts')
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=str(here/'tmp/skin.glb'),export_format='GLB',export_animations=False,export_yup=True,export_image_format='JPEG',export_jpeg_quality=98,export_skins=True,export_attributes=False,export_normals=True,export_texcoords=True,export_all_influences=False,export_rest_position_armature=True)
    return arm

def bake_actions(arm):
    g,buf=unpack('tmp/skin.glb')
    print('glb materials',g['materials'])
    assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    # Blender can emit multiple texture records referencing the same JPEG.
    assert all(tex==g['textures'][0] for tex in g['textures'])
    g['textures']=g['textures'][:1]
    for mat in g['materials']:
        mat.setdefault('extensions',{})['KHR_materials_unlit']={}
        mat['pbrMetallicRoughness']['baseColorTexture']['index']=0
    if 'KHR_materials_unlit' not in g.setdefault('extensionsUsed',[]):g['extensionsUsed'].append('KHR_materials_unlit')
    ids={node['name']:i for i,node in enumerate(g['nodes']) if i in g['skins'][0]['joints']}
    assert set(bones)<=ids.keys()
    g['animations']=[]
    def add(values,kind):
        a=np.asarray(values,'<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes))
        buf.extend(a.tobytes())
        d=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(a),componentType=5126)
        if kind=='SCALAR':d.update(min=[float(a.min())],max=[float(a.max())])
        g['accessors'].append(d)
        return len(g['accessors'])-1
    # Store local keys in both the source rig and the GLB. Use its exported
    # joint bases to avoid extra resampling of contacts by the exporter.
    U={n:np.array(b.matrix_local.to_3x3()).T@flip for n,b in arm.data.bones.items()}
    arm.animation_data_create()
    for clip,T in clips.items():
        action=bpy.data.actions.new(clip);action.use_fake_user=True
        arm.animation_data.action=action
        step={'shuffle':.5,'hurries':.25}.get(clip,1.)
        times=np.unique(np.r_[0,.08,np.arange(step,T,step),T-.08,T])
        if clip=='shuffle':
            times=np.unique(np.r_[times,.25,24.25,24.75])
        poses=[load_pose(clip,t) for t in times]
        anim=dict(name=clip,channels=[],samplers=[])
        g['animations'].append(anim)
        input_id=add(times/30,'SCALAR')
        def channel(n,path,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=input_id,output=add(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for n,(parent,head,tail) in bones.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[n]]
            x,y,z,w=node.get('rotation',[0,0,0,1])
            basis=Quaternion((w,x,y,z))
            ref=Vector(node.get('translation',(0,0,0)))
            def local(p):
                parentR=p.r(parent) if parent else I
                q=Matrix(U[n]@parentR.T@p.r(n)@U[n].T).to_quaternion()
                loc=Vector(U[n]@parentR.T@(p.p(n)-(p.parent(n) if parent else head)))
                return q,loc
            rotations,locs=map(list,zip(*(local(p) for p in poses)))
            # Periodic position and angular tangents on either side of the join.
            q0=rotations[0]
            delta=q0.rotation_difference(rotations[1]).slerp(rotations[-2].rotation_difference(q0),.5)
            rotations[1]=q0@delta;rotations[-2]=q0@delta.inverted()
            v0=locs[0];d=(locs[1]-locs[-2])*.5
            locs[1]=v0+d;locs[-2]=v0-d
            hasloc=n in ('hips','root','handle1','bowl','footL','footR')
            qprev=None;R=[];P=[];S=[]
            for t,q,loc,p in zip(times,rotations,locs,poses):
                if qprev is not None and q.dot(qprev)<0:q.negate()
                qprev=q
                pb.rotation_quaternion=q
                pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
                qr=basis@q;qr.normalize();R.append([qr.x,qr.y,qr.z,qr.w])
                if hasloc:
                    pb.location=loc;pb.keyframe_insert('location',frame=float(t),group=n)
                    P.append(ref+basis@loc)
                if n=='lead':
                    scale=[1. if p.fill else 0.]*3
                    S.append(scale);pb.scale=scale;pb.keyframe_insert('scale',frame=float(t),group=n)
            channel(n,'rotation',R)
            if hasloc:channel(n,'translation',P)
            if S:channel(n,'scale',S)
        for lay in action.layers:
            for strip in lay.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for key in fc.keyframe_points:key.interpolation='LINEAR'
        print('action',clip,action.frame_range[:],len(times),'samples')
        arm.animation_data.action=None
    write('out/sw-ladler.glb',g,buf)
    arm.animation_data.action=bpy.data.actions['holds']
    bpy.context.scene.frame_set(0)
    if hasattr(bpy.context.preferences.filepaths,'file_preview_type'):
        try:bpy.context.preferences.filepaths.file_preview_type='NONE'
        except TypeError:pass
    bpy.ops.wm.save_as_mainfile(filepath=str(here/'tmp/sw-ladler.blend'))

def validate(m,u):
    V=m.P.tolist();F=m.T.tolist();sets=list(map(set,F))
    def cross(P):
        tree=BVHTree.FromPolygons(P,F,all_triangles=True)
        return [(i,j) for i,j in tree.overlap(tree) if i<j and sets[i].isdisjoint(sets[j])]
    def near(P):
        tree=BVHTree.FromPolygons(P,F,all_triangles=True)
        bad=[];adj=defaultdict(set)
        for t in F:
            for i in t:adj[i].update(t)
        for i,p in enumerate(P):
            for co,n,j,d in tree.find_nearest_range(p,.006):
                if not adj[i].isdisjoint(sets[j]):continue
                if Vector(m.N[i]).dot(n)>.60:bad.append((i,j,d))
        return bad
    print('rest intersections',cross(V)[:12],'tight pairs',near(V)[:12])
    tex=BVHTree.FromPolygons([(*a,0.) for a in u.reshape(-1,2)],np.arange(3*len(F)).reshape(-1,3).tolist(),all_triangles=True)
    print('uv collisions',[(i,j) for i,j in tex.overlap(tex) if i<j and sets[i].isdisjoint(sets[j])][:12])
    for n in hard:
        p=stress(n);P=posed(m,p)
        print(n,'intersections',len(cross(P.tolist())),'rim',p.p('bowl').round(4),'z min',P[:,2].min())
    for n,T in clips.items():
        errs=[]
        for t in np.arange(T):
            p=load_pose(n,float(t));P=posed(m,p)
            a=cross(P.tolist())
            if a:errs.append((int(t),len(a)))
        print(n,'collisions',errs)

def render(models,uv,img):
    # One multi-view emission pass, with each exposure transformed into
    # its own part of the film gate. This camera never enters the GLB.
    sc=bpy.context.scene
    for ob in list(sc.objects):ob.hide_render=True
    atlas=[];faces=[];UV=[];j=0
    for Q in layout(models):
        Q[:,1]=Height-Q[:,1]
        Q[:,2]*=100
        atlas.append(Q)
        for m,u in zip(models,uv):
            faces.append(m.T[:,::-1]+j);UV.append(u[:,::-1]);j+=len(m.P)
    ob=geometry('exposures',np.vstack(atlas),np.vstack(faces),np.vstack(UV))
    ob.data.materials.append(shader('proof',img,True))
    cam=bpy.data.objects.new('proofCamera',bpy.data.cameras.new('film'))
    bpy.context.collection.objects.link(cam)
    cam.data.type='ORTHO';cam.data.ortho_scale=Height
    cam.data.clip_end=3000
    cam.location=(W/2,Height/2,1200)
    sc.camera=cam
    sc.render.engine='CYCLES';sc.cycles.device='CPU'
    sc.cycles.samples=2;sc.cycles.use_denoising=False;sc.cycles.max_bounces=0
    sc.render.film_transparent=True;sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.render.resolution_x=W*2;sc.render.resolution_y=Height*2;sc.render.resolution_percentage=100
    sc.render.filepath=str(here/'tmp/exposures.png')
    bpy.ops.render.render(write_still=True)
    outside('sheet.py')
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30;bpy.context.scene.frame_start=0;bpy.context.scene.frame_end=90
    outside('pigment.py')
    models=[body(),milk()]
    uv=[np.load('tmp/uv%d.npy'%i) for i in range(2)]
    img=bpy.data.images.load(str(here/'tmp/ink.jpg'))
    validate(models[0],uv[0])
    arm=make_skin(models,uv,img)
    bake_actions(arm)
    render(models,uv,img)
    outside('verify.py')
main()
