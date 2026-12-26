"""Rebuild with node blender.mjs make.py, then python3 -B sheet.py to independently read the binary and lay out the sheet."""
import os,sys,json,struct
import bpy,bmesh,numpy as np
from mathutils import Matrix,Vector,Quaternion
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rig,cloth,washes
from rig import bones
from tests import inspect
path=os.path.abspath
os.makedirs('out',exist_ok=True);os.makedirs('tmp',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30
scene.frame_start=0;scene.frame_end=150
scene.frame_set(0)

def grayscale(name):
    src=bpy.data.images.load(path(name))
    src.colorspace_settings.name='Non-Color'
    px=np.empty(len(src.pixels),np.float32);src.pixels.foreach_get(px)
    sheet=px.reshape(src.size[1],src.size[0],4)[::-1,:,:3]@[76.245,149.685,29.07]
    print('Grisaille',sheet.min(),sheet.mean(),sheet.max())
    bpy.data.images.remove(src)
    return sheet

def texture(m):
    gray=washes.bake(m,grayscale('concept-v2.png'),grayscale('fold.png'),4)
    img=bpy.data.images.new('Linen',width=512,height=512,alpha=False)
    rgba=np.ones((512,512,4),dtype=np.float32);rgba[:,:,:3]=gray[::-1,:,None]/255
    img.pixels.foreach_set(rgba.ravel())
    img.file_format='JPEG'
    img.filepath_raw=path('tmp/linen.jpg')
    img.save(quality=99)
    bpy.data.images.remove(img)
    img=bpy.data.images.load(path('tmp/linen.jpg'))
    mat=bpy.data.materials.new('Washed linen')
    mat.use_nodes=True;mat.use_backface_culling=True
    nt=mat.node_tree
    tex=nt.nodes.new('ShaderNodeTexImage');tex.image=img
    nt.links.new(tex.outputs[0],nt.nodes.get('Principled BSDF').inputs['Base Color'])
    tex.location=(-520,340)
    return mat

def mesh(m,mat):
    me=bpy.data.meshes.new('body')
    me.from_pydata(m.P.tolist(),[],[f[0] for f in m.faces]);me.update()
    uv=me.uv_layers.new(name='Wash')
    a=np.array([f[1] for f in m.faces])/512
    a[:,:,1]=1-a[:,:,1]
    uv.data.foreach_set('uv',a.astype('f').ravel())
    me.materials.append(mat)
    ob=bpy.data.objects.new('body',me)
    bpy.context.collection.objects.link(ob)
    groups={n:ob.vertex_groups.new(name=n) for n in bones}
    for i,w in enumerate(m.W):
        assert abs(sum(w.values())-1)<.00001 and len(w)<=4
        for n,k in w.items():groups[n].add([i],k,'REPLACE')
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.normal_update()
    layer=bm.loops.layers.uv.active
    for e in bm.edges:
        assert e.is_manifold
        for v in e.verts:
            a,b=[next(l[layer].uv for l in f.loops if l.vert==v) for f in e.link_faces]
            if (a-b).length>1.e-6:e.seam=True
    for f in bm.faces:f.smooth=True
    for e in bm.edges:e.smooth=not e.seam and e.calc_face_angle()<1.18
    bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
    bvh=BVHTree.FromBMesh(bm)
    near=[]
    for v in bm.verts:
        for co,n,i,d in bvh.find_nearest_range(v.co,.006):
            f=bm.faces[i]
            if v in f.verts or n.dot(v.normal)<.6:continue
            if any(e.other_vert(v) in f.verts for e in v.link_edges):continue
            near.append((v.index,i,round(d,6)))
    print('6 mm check',len(near),near[:10],'volume',bm.calc_volume(signed=True))
    assert not near
    bm.to_mesh(me);bm.free()
    me.update()
    return ob

def bind(ob):
    arm=bpy.data.objects.new('sw-hungout',bpy.data.armatures.new('sw-hungout'))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(p,a,b) in bones.items():
        bone=arm.data.edit_bones.new(n)
        bone.head=a;bone.tail=b
        bone.align_roll(Vector((0.,1.,0.)) if n not in ('root','all') else Vector((0.,-1.,0.)))
        if p:bone.parent=arm.data.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    ob.parent=arm;ob.modifiers.new('Linen','ARMATURE').object=arm
    bpy.context.view_layer.update()
    return arm
def glb(arm,ob):
    bpy.ops.export_scene.gltf(filepath=path('tmp/base.glb'),export_format='GLB',export_animations=False,export_yup=True,
        export_image_format='JPEG',export_jpeg_quality=99,export_skins=True,export_attributes=False,export_normals=True,
        export_texcoords=True,export_all_influences=False,export_rest_position_armature=True)
    data=open('tmp/base.glb','rb').read()
    length=struct.unpack_from('<I',data,12)[0]
    g=json.loads(data[20:20+length])
    buf=bytearray(data[28+length:])
    ids={n['name']:i for i,n in enumerate(g['nodes'])}
    print('nodes',ids,'materials',g['materials'])
    assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    g['extensionsUsed']=sorted(set(g.get('extensionsUsed',[])+['KHR_materials_unlit']))
    g['materials'][0].setdefault('extensions',{})['KHR_materials_unlit']={}
    g['materials'][0]['pbrMetallicRoughness'].pop('roughnessFactor',None)
    def store(a,kind):
        v=np.asarray(a,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=v.nbytes))
        buf.extend(v.tobytes())
        spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(v),componentType=5126)
        if kind=='SCALAR':spec.update(min=[float(v.min())],max=[float(v.max())])
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    time=store(np.arange(151)/30,'SCALAR')
    anim=dict(name='hangs',channels=[],samplers=[])
    g['animations']=[anim]
    def channel(n,path,values):
        anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
        anim['samplers'].append(dict(input=time,output=store(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
    act=bpy.data.actions.new('hangs');act.use_fake_user=True
    arm.animation_data_create();arm.animation_data.action=act
    poses=[rig.hangs(t) for t in range(151)]
    for n,(parent,h,tail) in bones.items():
        B=np.array(arm.data.bones[n].matrix_local.to_3x3())
        pb=arm.pose.bones[n]
        pb.rotation_mode='QUATERNION'
        node=g['nodes'][ids[n]]
        x,y,z,w=node.get('rotation',(0,0,0,1))
        basis=Quaternion((w,x,y,z))
        trans=Vector(node.get('translation',(0,0,0)))
        prev=None
        rot=[];pos=[];scl=[]
        for t,f in enumerate(poses):
            R=f.R[parent] if parent else rig.I
            q=Matrix(B.T@R.T@f.R[n]@B).to_quaternion()
            if prev and q.dot(prev)<0:q.negate()
            prev=q
            # All targets are reachable, so the solved links have constant length.
            ps=B.T@(R.T@(f.P[n]-f.P[parent])-(h-bones[parent][1])) if parent else np.zeros(3)
            assert abs(ps).max()<1e-5
            sc=np.diag(B.T@f.S[n]@B) if n.startswith('hand') else np.ones(3)
            pb.location=(0,0,0);pb.rotation_quaternion=q;pb.scale=sc
            for field in ('location','rotation_quaternion','scale'):
                pb.keyframe_insert(field,frame=t,group=n)
            q=basis@q
            rot.append((q.x,q.y,q.z,q.w))
            pos.append(list(trans))
            scl.append(sc)
        channel(n,'translation',pos);channel(n,'rotation',rot);channel(n,'scale',scl)
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for key in fc.keyframe_points:key.interpolation='LINEAR'
    scene.frame_set(0)
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode()
    s+=b' '*(-len(s)%4);buf+=b'\0'*(-len(buf)%4)
    with open('out/sw-hungout.glb','wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
    print('action',act.frame_range[:],'samples',len(poses),'size',os.stat('out/sw-hungout.glb').st_size)
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version=0
    if hasattr(bpy.context.preferences.filepaths,'file_preview_type'):bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=path('tmp/hungout.blend'))

def quality(m,ob):
    fs=[list(p.vertices) for p in ob.data.polygons];shared=[set(f) for f in fs]
    def check(P):
        tree=BVHTree.FromPolygons(P.tolist(),fs,all_triangles=True)
        return [(i,j) for i,j in tree.overlap(tree) if i<j and shared[i].isdisjoint(shared[j])]
    rest_hits=check(m.P)
    print('bind intersections',rest_hits[:10])
    assert not rest_hits
    uv=ob.data.uv_layers.active
    v=[(*a.uv,0) for a in uv.data]
    tree=BVHTree.FromPolygons(v,[(3*i,3*i+1,3*i+2) for i in range(len(fs))],all_triangles=True)
    overlaps=[(i,j) for i,j in tree.overlap(tree) if i<j and shared[i].isdisjoint(shared[j])]
    print('UV overlaps',overlaps[:15])
    assert not overlaps
    frames={};errors=[];hits=[]
    for t in range(151):
        scene.frame_set(t)
        ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        pts=np.empty(len(m.P)*3,dtype='f')
        ev.data.vertices.foreach_get('co',pts)
        P=pts.reshape(-1,3)
        if not t%15:frames[t]=P
        pairs=check(P)
        if pairs:hits.append((t,pairs[:3]))
        errors.append(np.max(abs(rig.hangs(t).deform(m)-P)))
    print('clip collisions',len(hits),hits[:4],'max skin error',max(errors))
    assert not hits and max(errors)<1e-5
    poses={}
    for n,p in rig.testposes().items():
        v=p.deform(m)
        pairs=check(v)
        print(n,'collisions',pairs[:10],'floor',v[:,2].min())
        assert not pairs and v[:,2].min()>=0
        poses[n]=v
    scene.frame_set(0)
    return poses,frames
def gallery(ob,mat,poses,frames):
    # One Cycles emission contact print, assembled from actual evaluated meshes.
    from math import radians,cos,sin
    ob.hide_render=True
    nt=mat.node_tree
    sh=nt.nodes.new('ShaderNodeEmission')
    tex=next(n for n in nt.nodes if n.type=='TEX_IMAGE')
    nt.links.new(tex.outputs[0],sh.inputs[0]);nt.links.new(sh.outputs[0],nt.nodes.get('Material Output').inputs[0])
    def add(P,x,z,w,h,a=0,e=0):
        T=rig.rx(-e)@rig.rz(-a)
        v=P@T.T
        s=min(w/np.ptp(v[:,0]),h/np.ptp(v[:,2]))
        v=(v-(v.min(0)+v.max(0))*.5)*s+[x,0,z]
        me=ob.data.copy();me.vertices.foreach_set('co',v.astype('f').ravel());me.update()
        o=bpy.data.objects.new('proof',me)
        bpy.context.collection.objects.link(o)
    for j,angle in enumerate([0,45,90,135,180,225,270,315]):
        add(frames[0],1+2*j,6.8,1.82,5.95,angle)
    for j,(p,a,e) in enumerate(zip(poses.values(),[65,148,-18,0,-35],[9,32,-10,0,46])):
        add(p,.98+j*2.05,1.88,1.89,3.14,a,e)
    for j,p in enumerate(list(frames.values())[:10]):
        add(p,10.65+j*.554,1.88,.49,1.93,15)
    cam=bpy.data.cameras.new('proof');cam.type='ORTHO';cam.ortho_scale=16
    c=bpy.data.objects.new('proof camera',cam);c.location=(8,-20,5);c.rotation_euler=(radians(90),0,0)
    bpy.context.collection.objects.link(c);scene.camera=c
    scene.world=bpy.data.worlds.new('grey');scene.world.color=(.32,.32,.32)
    scene.view_settings.view_transform='Standard'
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=3;scene.cycles.use_denoising=False
    scene.cycles.max_bounces=0
    scene.render.resolution_x=2240;scene.render.resolution_y=1400;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.filepath=path('tmp/blender.png')
    bpy.ops.render.render(write_still=True)
m=cloth.make()
inspect(m)
mat=texture(m)
ob=mesh(m,mat)
arm=bind(ob)
glb(arm,ob)
gallery(ob,mat,*quality(m,ob))
with open('out/notes.md','w') as fp:
    fp.write("""# The Hung-Out

1,596 triangles in one skinned mesh. Three closed shells, one continuous cloth body and two wooden pegs. One 512 × 512 grayscale JPEG with about 9 pixels between UV islands.

The cloth is 62 cm wide. The shoulder joints are 1.95 m above the toes, which clear the floor by 10.6 cm. The cloth clips to the line at 2.30 m. Only the neck and head changed rest pose.

The five-second `hangs` loop is baked at 30 fps. At full curl the fingertips fold as one with the cloth. I would like a little more separation there.
""")
