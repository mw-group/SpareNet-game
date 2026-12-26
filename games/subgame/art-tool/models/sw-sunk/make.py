"""Rebuild with node blender.mjs make.py, then python3 sheet.py for layout.
Uses Blender 5.1, its bundled NumPy, and the original turnaround in concept.png.
"""
import os,sys,struct,json
from pathlib import Path
import bpy,bmesh
from mathutils import Matrix,Quaternion,Vector
from mathutils.bvhtree import BVHTree
here=Path(__file__).resolve().parent
os.chdir(here);sys.path.insert(0,str(here))
from control import *
from pigment import bake
from uvtest import inspect
out=here/'out';tmp=here/'tmp'
out.mkdir(exist_ok=True);tmp.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30;scene.frame_start=0;scene.frame_end=90
scene.unit_settings.system='METRIC'
def pixels(img):
    w,h=img.size
    a=np.empty(w*h*4,dtype='f')
    img.pixels.foreach_get(a)
    return (a.reshape(h,w,4)[::-1,:,:3]@np.array([.299,.587,.114]))*255
def ink(models):
    ref=bpy.data.images.load(str(here/'concept.png'))
    gray=bake(models,pixels(ref),3)
    img=bpy.data.images.new('Riverbed',width=512,height=512,alpha=False,float_buffer=False)
    data=np.ones((512,512,4),dtype='f')
    data[:,:,:3]=gray[::-1,:,None]/255.
    img.pixels.foreach_set(data.ravel());img.update()
    img.filepath_raw=str(tmp/'riverbed.jpg');img.file_format='JPEG';img.save(quality=98)
    img=bpy.data.images.load(str(tmp/'riverbed.jpg'))
    ink=bpy.data.materials.new('Riverbed')
    if not ink.node_tree:ink.use_nodes=True
    tex=ink.node_tree.nodes.new('ShaderNodeTexImage');tex.image=img;tex.interpolation='Linear'
    bs=ink.node_tree.nodes.get('Principled BSDF')
    ink.node_tree.links.new(tex.outputs[0],bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value=1
    return ink,tex
def bind(models,material):
    rig=bpy.data.objects.new('sw-sunk',bpy.data.armatures.new('sw-sunk'))
    bpy.context.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig
    rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
    for n,(parent,a,b) in bones.items():
        bn=rig.data.edit_bones.new(n);bn.head=a;bn.tail=b
        if parent:bn.parent=rig.data.edit_bones[parent]
        bn.align_roll(Vector((0,1,0)) if abs(unit(b-a)[1])<.9 else Vector((0,0,1)))
    bpy.ops.object.mode_set(mode='OBJECT')
    rig.data.display_type='STICK';rig.show_in_front=True
    objects={}
    for name,m in models.items():
        me=bpy.data.meshes.new(name);me.from_pydata(m.xyz.tolist(),[],m.f.tolist());me.update()
        assert not me.validate()
        ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
        ob.parent=rig;ob.modifiers.new('sw-sunk','ARMATURE').object=rig
        for n in bones:ob.vertex_groups.new(name=n)
        for i,q in enumerate(m.w):
            assert len(q)<=4 and abs(sum(q.values())-1)<.00001
            for n,t in q.items():ob.vertex_groups[n].add([i],float(t),'REPLACE')
        for p in me.polygons:p.use_smooth=True
        me.materials.append(material)
        uv=me.uv_layers.new(name='Wash')
        flat=(m.uv/512*v(1,-1)+v(0,1)).astype('f')
        uv.data.foreach_set('uv',flat.ravel())
        bm=bmesh.new();bm.from_mesh(me)
        bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
        tr=BVHTree.FromBMesh(bm)
        crosses=[(a,b) for a,b in tr.overlap(tr) if a<b and not set(bm.faces[a].verts)&set(bm.faces[b].verts)]
        tight=[]
        for a in bm.verts:
            for co,N,i,d in tr.find_nearest_range(a.co,.006):
                f=bm.faces[i]
                if a in f.verts or N.dot(a.normal)<.64:continue
                if any(e.other_vert(a) in f.verts for e in a.link_edges):continue
                tight.append((a.index,i,round(d,4)))
        print(name,'boundary edges',sum(e.is_boundary for e in bm.edges),'crossings',crosses[:6],'tight',len(tight),tight[:8])
        bm.free()
        objects[name]=ob
    bpy.context.view_layer.update()
    return rig,objects
def export():
    bpy.ops.export_scene.gltf(filepath=str(tmp/'bind.glb'),export_format='GLB',export_animations=False,export_yup=True,export_image_format='JPEG',export_jpeg_quality=98,export_skins=True,export_extras=False,export_attributes=False,export_normals=True,export_texcoords=True,export_all_influences=False,export_rest_position_armature=True)
    f=(tmp/'bind.glb').read_bytes()
    size=struct.unpack_from('<I',f,12)[0]
    return json.loads(f[20:20+size]),bytearray(f[28+size:])
def pack(g,buf):
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode()
    s+=b' '*(-len(s)%4);buf+=b'\x00'*(-len(buf)%4)
    (out/'sw-sunk.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\x00')+buf)
def animate(rig,g,buf):
    joints=g['skins'][0]['joints'];ids={g['nodes'][i]['name']:i for i in joints}
    print('skin',ids)
    assert set(ids)==set(bones)
    assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    g['extensionsUsed']=list(dict.fromkeys(g.get('extensionsUsed',[])+['KHR_materials_unlit']))
    g['materials'][0].setdefault('extensions',{})['KHR_materials_unlit']={}
    g['animations']=[]
    B={n:np.array(b.matrix_local.to_3x3()) for n,b in rig.data.bones.items()}
    def access(arr,kind):
        a=np.ascontiguousarray(arr,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes));buf.extend(a.tobytes())
        spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(a),componentType=5126)
        if kind=='SCALAR':spec.update(min=[float(a.min())],max=[float(a.max())])
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    rig.animation_data_create()
    for key,tmax in lengths.items():
        action=bpy.data.actions.new(key);action.use_fake_user=True;rig.animation_data.action=action
        ts=np.arange(tmax+1);frames=[motion(key,t) for t in ts]
        anim=dict(name=key,channels=[],samplers=[]);g['animations'].append(anim)
        if key=='ripples':anim['extras']={'speed_mps':2.5}
        times=access(ts/30,'SCALAR')
        def channel(n,path,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=times,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for n,(parent,a,b) in bones.items():
            pb=rig.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[n]]
            x,y,z,w=node.get('rotation',[0,0,0,1]);basis=Quaternion((w,x,y,z))
            loc0=Vector(node.get('translation',(0.,0.,0.)))
            rot=[];pos=[];sc=[]
            for f in frames:
                pr=f.R[parent].T if parent else I
                q=Matrix(B[n].T@pr@f.R[n]@B[n]).to_quaternion()
                if rot and q.dot(rot[-1])<0:q.negate()
                rot.append(q)
                delta=pr@(f.P[n]-f.P[parent])-(a-bones[parent][1]) if parent else O
                pos.append(Vector(B[n].T@delta))
                sc.append(Vector(np.diag(B[n].T@np.diag(f.sc[n])@B[n]) if n in ('wave','wake') else (1,1,1)))
            # Exact first difference at the seam after 30 Hz sampling
            for arr in [pos,sc]:
                dp=(arr[1]-arr[-2])*.5
                arr[1]=arr[0]+dp;arr[-2]=arr[0]-dp;arr[-1]=arr[0]
            d=rot[-2].rotation_difference(rot[0]).slerp(rot[0].rotation_difference(rot[1]),.5)
            rot[1]=rot[0]@d;rot[-2]=rot[0]@d.inverted();rot[-1]=rot[0]
            turns=[]
            for i,t in enumerate(ts):
                pb.rotation_quaternion=rot[i];pb.location=pos[i];pb.scale=sc[i]
                for k in ['rotation_quaternion','location','scale']:pb.keyframe_insert(k,frame=int(t),group=n)
                q=basis@rot[i];q.normalize()
                turns.append([q.x,q.y,q.z,q.w])
            channel(n,'rotation',turns)
            if any(p.length>1e-7 for p in pos):channel(n,'translation',[tuple(loc0+basis@p) for p in pos])
            if n in ('wave','wake'):channel(n,'scale',[tuple(p) for p in sc])
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
        scene.frame_set(0)
        print('baked',key,action.frame_range[:],len(anim['channels']))
        rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis=Matrix.Identity(4)
    scene.frame_set(0);bpy.context.view_layer.update()
    pack(g,buf)
def qa(models):
    m=models['body']
    def test(P):
        t=BVHTree.FromPolygons(P.tolist(),m.f.tolist(),all_triangles=True)
        return [(a,b) for a,b in t.overlap(t) if a<b and not set(m.f[a])&set(m.f[b])]
    for key in tests:
        pose=testpose(key);P=pose.skin(m)
        print('stress',key,'crossings',test(P)[:10],'wrists',pose.P['handL'].round(3),pose.P['handR'].round(3))
    for key,tmax in lengths.items():
        hits=[];peaks=[]
        for t in range(tmax+1):
            f=motion(key,t);P=f.skin(m);x=test(P)
            if x:hits.append((t,x[:1]))
            peaks.append(P[:,2].max())
        print(key,'peak z',max(peaks),'frames with intersections',len(hits),hits[:4])
def turns(objects,mat,tex):
    # One emission-only Cycles image. The deliverable sheet is independently
    # rasterized from the actual binary by sheet.py to catch export errors.
    from mathutils import Euler
    for n in ('wave','wake'):objects[n].hide_render=True
    ob=objects['body']
    for md in list(ob.modifiers):ob.modifiers.remove(md)
    ob.parent=None
    ns=mat.node_tree.nodes;em=ns.new('ShaderNodeEmission')
    mat.node_tree.links.new(tex.outputs[0],em.inputs[0])
    mat.node_tree.links.new(em.outputs[0],ns.get('Material Output').inputs['Surface'])
    for j,a in enumerate([0,45,90,135,180,225,270,315]):
        obj=ob if not j else ob.copy()
        if j:bpy.context.collection.objects.link(obj)
        obj.rotation_euler.z=-np.deg2rad(a)
        obj.location=((j%4-1.5)*1.04,0,(.5-j//4)*1.90)
    camera=bpy.data.objects.new('Review',bpy.data.cameras.new('Review'))
    bpy.context.collection.objects.link(camera);scene.camera=camera;camera.location=(0,-8,.875)
    camera.rotation_euler=Euler((pi/2,0,0))
    camera.data.type='ORTHO';camera.data.ortho_scale=4.16
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=3
    scene.cycles.use_denoising=False
    scene.render.resolution_x=1792;scene.render.resolution_y=1636;scene.render.resolution_percentage=100
    scene.world=bpy.data.worlds.new('Grey');scene.world.color=(.21586,)*3
    scene.view_settings.view_transform='Standard'
    scene.render.filepath=str(tmp/'cycles.png')
    bpy.ops.render.render(write_still=True)
models=objects();inspect(models)
material,texture=ink(models)
arm,obs=bind(models,material)
g,buf=export()
animate(arm,g,buf)
# Keep a portable editable scene alongside the render checks.
texture.image.pack()
if hasattr(bpy.context.preferences.filepaths,'file_preview_type'):
    bpy.context.preferences.filepaths.file_preview_type='NONE'
bpy.ops.wm.save_as_mainfile(filepath=str(tmp/'sw-sunk.blend'))
qa(models)
turns(obs,material,texture)
